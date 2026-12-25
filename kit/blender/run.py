"""Draw one ShipShow Blender scene. Started by bin/blender.mjs, never by hand:

    Blender -b --factory-startup --offline-mode --python-exit-code 3 --python run.py -- <job.json>

The job names the scene script, its length, beats, theme colours and quality, and what to write: stills at given
times, or the clip as one-second pieces (a stopped render carries on at the piece it was in). Prints `SS {json}`
lines that bin/blender.mjs reads: one per piece, and a last one with the times it took and where each pin was.
"""
import importlib.util
import json
import os
import resource
import sys
import time

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
job = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf8"))
sys.dont_write_bytecode = True
sys.path[:0] = [HERE, os.path.dirname(job["script"])]
import ss_turn  # noqa: E402  (beside this file, on the path from here on)

ss_turn.take(job["turn"])


def say(**k):
    print("SS " + json.dumps(k), flush=True)


class Shot:
    """What a scene script is given."""

    def __init__(self):
        self.length = job["length"]      # seconds
        self.fps = job["fps"]
        self.beats = job["beats"]        # {name: seconds into the shot}, from the voice
        self.draft = job["quality"] != "final"
        self.fn = None
        self.pins = {}

    def beat(self, name):
        """When the voice reaches this beat, in seconds into the shot."""
        if name not in self.beats:
            raise SystemExit(f'the script asks for beat "{name}", which data-beats does not name (it has: {", ".join(self.beats) or "none"})')
        return self.beats[name]

    def after(self, name, seconds=0.8, delay=0.0):
        """A function of time: 0 before the beat, 1 when `seconds` have passed since it, eased between."""
        from ss3d import ease
        start = self.beat(name) + delay
        return lambda t: ease((t - start) / seconds)

    def color(self, token):
        """A theme colour ("accent", "bg", "ink", "card", "good"...) as Blender wants it."""
        if token not in job["colors"]:
            raise SystemExit(f'no theme colour "{token}" (there are: {", ".join(job["colors"])})')
        srgb = job["colors"][token]
        return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb)

    def file(self, path):
        """A picture or texture beside the script. Its bytes are part of what decides whether the scene is drawn again."""
        if path not in job["files"]:
            raise SystemExit(f'shot.file("{path}") must be written as a plain string, so the build can see it')
        return job["files"][path]

    def pin(self, name, where):
        """Follow a thing on screen, so the page can put a label on it: an object, a point, or a function of time."""
        self.pins[name] = where

    def animate(self, fn):
        """fn(t) sets where everything is at `t` seconds. It must depend on t alone: frames are drawn in any order."""
        self.fn = fn


# ---- movement: run the function once per frame and key only what changed

def channels():
    out = {}
    for o in bpy.data.objects:
        k = o.name
        out[k, "o", "location"] = (o, tuple(o.location))
        out[k, "o", "rotation_euler"] = (o, tuple(o.rotation_euler))
        out[k, "o", "scale"] = (o, tuple(o.scale))
        out[k, "o", "hide_render"] = (o, o.hide_render)
    for l in bpy.data.lights:
        out[l.name, "l", "energy"] = (l, l.energy)
        out[l.name, "l", "color"] = (l, tuple(l.color))
    for c in bpy.data.cameras:
        out[c.name, "c", "lens"] = (c, c.lens)
        for p in ("focus_distance", "aperture_fstop"):
            out[c.name, "c", "dof." + p] = (c, getattr(c.dof, p))
    for m in bpy.data.materials:
        if m.node_tree:
            for n in m.node_tree.nodes:
                for i, s in enumerate(n.inputs):
                    if hasattr(s, "default_value") and not s.is_linked:
                        v = s.default_value
                        out[m.name, "m", n.name, i] = (s, v if isinstance(v, (int, float, bool, str)) or v is None else tuple(v))
    return out


def bake(shot, frames):
    """Keys for every value fn moves. Plain keys, so motion blur sees the movement between two frames."""
    first, last = {}, {}
    for f in range(1, frames + 1):
        shot.fn((f - 1) / shot.fps)
        bpy.context.view_layer.update()
        track(shot, f)
        for k, (owner, v) in channels().items():
            if k not in first:
                first[k] = v
            elif v != last[k][1] or k in moving:
                if k not in moving:
                    moving[k] = (owner, [(1, first[k])] + ([(f - 1, last[k][1])] if f > 2 else []))
                moving[k][1].append((f, v))
            last[k] = (owner, v)
    for k, (owner, keys) in moving.items():
        path = "default_value" if k[1] == "m" else k[2]
        target, prop = (owner.dof, path[4:]) if path.startswith("dof.") else (owner, path)
        for f, v in keys:
            setattr(target, prop, v)
            target.keyframe_insert(prop, frame=f)


moving, tracks = {}, {}


def track(shot, f):
    s = bpy.context.scene
    for name, w in shot.pins.items():
        p = w((f - 1) / shot.fps) if callable(w) else w.matrix_world.translation if hasattr(w, "matrix_world") else w
        c = world_to_camera_view(s, s.camera, Vector(p))
        tracks.setdefault(name, []).append([round(c.x * 1920, 1), round((1 - c.y) * 1080, 1), 1 if c.z > 0 else 0])


# ---- the renderer

def settings(engine, samples):
    s, r = bpy.context.scene, bpy.context.scene.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = job["width"], job["height"], 100
    r.fps, r.fps_base, r.use_motion_blur = job["fps"], 1.0, job["quality"] == "final"
    r.motion_blur_shutter = 0.4
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    s.display_settings.display_device = "sRGB"
    r.engine = engine
    if engine == "CYCLES":
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for kind in ("METAL", "OPTIX", "CUDA", "HIP", "ONEAPI"):
            try:
                prefs.compute_device_type = kind
            except TypeError:
                continue
            prefs.get_devices()
            got = [d for d in prefs.devices if d.type == kind]
            for d in prefs.devices:
                d.use = d.type == kind
            if got:
                s.cycles.device = "GPU"
                break
        s.cycles.samples, s.cycles.use_adaptive_sampling, s.cycles.adaptive_threshold = samples, True, 0.03
        s.cycles.use_denoising, s.cycles.denoiser, s.cycles.max_bounces = True, "OPENIMAGEDENOISE", 6
        s.cycles.seed = 0
        r.use_persistent_data = True
    else:
        s.eevee.taa_render_samples = samples
        s.eevee.use_raytracing = True
        s.eevee.use_shadows = True
        if job["quality"] == "final":
            s.eevee.shadow_pool_size = "2048"   # MB. At the default 512 a corridor of 18 lamps ran out at 1080p and drew hard wrong patches
        if any(m.node_tree and any(n.type == "VOLUME_SCATTER" for n in m.node_tree.nodes) for m in bpy.data.materials):
            cam = s.camera
            s.eevee.volumetric_tile_size = "4"
            s.eevee.volumetric_end = max((o.matrix_world.translation - cam.matrix_world.translation).length + max(o.dimensions) for o in s.objects if o.type == "MESH")


def main():
    t0 = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    spec = importlib.util.spec_from_file_location("ss_scene", job["script"])
    scene = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(scene)
    if not hasattr(scene, "build"):
        raise SystemExit("the script has no build(shot)")
    s = bpy.context.scene
    s.render.resolution_x, s.render.resolution_y = 1920, 1080   # pins are in the page's pixels, whatever size is drawn
    shot = Shot()
    scene.build(shot)
    if s.camera is None:
        raise SystemExit("the script makes no camera (cam = camera(...))")
    if shot.fn is None:
        raise SystemExit("the script never calls shot.animate(fn)")
    frames = max(1, round(shot.length * shot.fps))
    s.frame_start, s.frame_end = 1, frames
    bake(shot, frames)
    s.frame_set(1)
    engine = getattr(scene, "ENGINE", "EEVEE").upper()
    if engine not in ("EEVEE", "CYCLES"):
        raise SystemExit(f'ENGINE = "{engine}": it is "EEVEE" or "CYCLES"')
    samples = job["samples"] or getattr(scene, "SAMPLES", 64 if engine == "EEVEE" else 96)
    settings("BLENDER_EEVEE" if engine == "EEVEE" else "CYCLES", samples)
    built, r = time.time() - t0, s.render
    drawn = 0
    if job["stills"]:
        r.image_settings.file_format = "PNG"
        for t, out in job["stills"]:
            s.frame_set(min(frames, max(1, round(t * shot.fps) + 1)))
            r.filepath = out
            bpy.ops.render.render(write_still=True)
            drawn += 1
            say(still=out)
    else:
        r.image_settings.media_type = "VIDEO"
        r.image_settings.file_format = "FFMPEG"
        ff = r.ffmpeg
        ff.format, ff.codec, ff.constant_rate_factor, ff.gopsize = "MPEG4", "H264", "PERC_LOSSLESS", job["fps"]
        ff.ffmpeg_preset, ff.audio_codec = "GOOD", "NONE"
        s.frame_step = job["step"]
        r.fps = job["fps"] // job["step"]
        size = job["fps"]
        pieces = -(-frames // size)
        for i in range(pieces):
            out = os.path.join(job["pieces"], f"{i:04d}.mp4")
            if os.path.exists(out):
                continue
            s.frame_start, s.frame_end = i * size + 1, min(frames, (i + 1) * size)
            part = os.path.join(job["pieces"], f"part-{i:04d}.mp4")
            r.filepath = part
            bpy.ops.render.render(animation=True)
            os.replace(part, out)
            drawn += len(range(s.frame_start, s.frame_end + 1, job["step"]))
            say(piece=i + 1, of=pieces, seconds=round(time.time() - t0, 1))
    took = time.time() - t0 - built
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (2 ** 30 if sys.platform == "darwin" else 2 ** 20)
    say(done=True, engine=engine, samples=samples, frames=frames, drawn=drawn, build=round(built, 1), draw=round(took, 1),
        memory=round(peak, 2), pins=tracks, blender=bpy.app.version_string)


main()
