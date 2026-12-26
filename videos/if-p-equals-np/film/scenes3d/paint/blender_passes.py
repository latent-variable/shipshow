"""Write the passes paint.py needs, from any Blender scene.

    blender -b scene.blend --python blender_passes.py -- OUT [--frames 1-240] [--size 1920x1080] [--data-size 2560x1440]

or from a scene script:

    import blender_passes
    blender_passes.render("passes", frames=range(1, 241), size=(1920, 1080))

Tag things with custom properties on the object or on a collection it is in:
    obj["paint"] = "subject"          # ground, set, subject, read, skin, cloth, hair (default: set)
    obj["paint_flow"] = "around:y"    # optional: form, sweep, along:x|y|z, around:x|y|z (the object's own axes)
Cuts are taken from timeline markers that change the camera, plus scene["paint_cuts"] (a list of first frames).
The scene is put back as it was afterwards.
"""
import json
import os
import sys

import bpy
import numpy as np

DEFORMS = {"ARMATURE", "CLOTH", "SOFT_BODY", "MESH_DEFORM", "SURFACE_DEFORM", "LATTICE", "CURVE", "SIMPLE_DEFORM", "NODES",
           "HOOK", "CAST", "WAVE", "SHRINKWRAP", "LAPLACIANDEFORM", "MESH_CACHE", "MESH_SEQUENCE_CACHE", "WARP",
           "DISPLACE", "SMOOTH", "CORRECTIVE_SMOOTH", "LAPLACIANSMOOTH", "OCEAN", "EXPLODE"}
DRAWN = {"MESH", "CURVE", "SURFACE", "FONT", "META", "CURVES"}


def _prop(o, key):
    if key in o:
        return str(o[key])
    for c in o.users_collection:
        if key in c:
            return str(c[key])
    return ""


def _deforms(o):
    if o.type != "MESH":
        return False
    return bool(o.data.shape_keys) or any(m.type in DEFORMS and m.show_render for m in o.modifiers)


def _material(name, deforming, attr="rest_position"):
    """Emits nothing to look at; hands out the object's number and the point's rest coordinates."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    nt.links.new(nt.nodes.new("ShaderNodeEmission").outputs[0], nt.nodes.new("ShaderNodeOutputMaterial").inputs[0])
    if deforming:
        rest = nt.nodes.new("ShaderNodeAttribute")
        rest.attribute_name = attr
        rest_out = rest.outputs["Vector"]
    else:
        rest_out = nt.nodes.new("ShaderNodeTexCoord").outputs["Object"]
    num = nt.nodes.new("ShaderNodeObjectInfo").outputs["Object Index"]
    for aov, socket, pin in (("paint_rest", rest_out, "Color"), ("paint_id", num, "Value")):
        out = nt.nodes.new("ShaderNodeOutputAOV")
        out.aov_name = aov
        nt.links.new(socket, out.inputs[pin])
    return m


def _read_exr(path):
    import OpenImageIO as oiio
    i = oiio.ImageInput.open(path)
    names, pixels = [], []
    while True:
        names += list(i.spec().channelnames)
        pixels.append(i.read_image(i.current_subimage(), 0, 0, i.spec().nchannels, "float"))
        if not i.seek_subimage(i.current_subimage() + 1, 0):
            break
    i.close()
    pixels = np.concatenate(pixels, 2)

    def get(tag, chans):
        return np.stack([pixels[..., next(k for k, n in enumerate(names) if tag in n and n.endswith("." + c))] for c in chans], -1)
    rest = get("paint_rest", "RGB")
    ident = np.rint(pixels[..., next(k for k, n in enumerate(names) if "paint_id" in n)]).astype(np.uint16)
    return ident, rest


def _pack(ident, rest, count):
    """Rest coordinates in 16 bits, inside the box each object fills in this frame."""
    flat, ids = rest.reshape(-1, 3), ident.ravel()
    lo, hi = np.full((count, 3), np.inf, np.float32), np.full((count, 3), -np.inf, np.float32)
    np.minimum.at(lo, ids, flat)
    np.maximum.at(hi, ids, flat)
    lo[~np.isfinite(lo)] = 0
    hi[~np.isfinite(hi)] = 1
    hi = np.maximum(hi, lo + 1e-4)
    q = (rest - lo[ident]) / (hi - lo)[ident]
    return np.rint(np.clip(q, 0, 1) * 65535).astype(np.uint16), lo, hi


def render(out, frames=None, size=(1920, 1080), data_size=None, color=True, scene=None):
    s = scene or bpy.context.scene
    r = s.render
    frames = list(frames if frames is not None else range(s.frame_start, s.frame_end + 1))
    data_size = data_size or (size[0] * 4 // 3, size[1] * 4 // 3)
    os.makedirs(os.path.join(out, "color"), exist_ok=True)
    os.makedirs(os.path.join(out, "data"), exist_ok=True)
    things = sorted((o for o in s.objects if o.type in DRAWN), key=lambda o: o.name)
    keep = dict(res=(r.resolution_x, r.resolution_y, r.resolution_percentage), path=r.filepath, blur=r.use_motion_blur,
                filt=r.filter_size, index=[o.pass_index for o in things], fmt=r.image_settings.file_format,
                media=getattr(r.image_settings, "media_type", None), depth=r.image_settings.color_depth,
                mode=r.image_settings.color_mode)
    rest_was = [(o, o.add_rest_position_attribute) for o in things if o.type == "MESH"]
    for n, o in enumerate(things, 1):
        o.pass_index = n
    for o, _ in rest_was:
        o.add_rest_position_attribute = True

    objects = {}
    for o in things:
        entry = {"name": o.name, "tag": _prop(o, "paint"), "flow": _prop(o, "paint_flow")}
        pts = np.array([tuple(v) for v in o.bound_box], np.float32)
        entry["box"] = [pts.min(0).tolist(), pts.max(0).tolist()]
        objects[o.pass_index] = entry
    cuts, camera = set(s.get("paint_cuts", [])), None
    for m in sorted(s.timeline_markers, key=lambda m: m.frame):
        if m.camera and m.camera != camera:
            cuts.add(m.frame)
            camera = m.camera
    json.dump({"fps": round(r.fps / r.fps_base), "cuts": sorted(int(c) for c in cuts), "objects": objects},
              open(os.path.join(out, "scene.json"), "w"), indent=1)

    r.resolution_percentage = 100
    r.use_motion_blur = False
    if color:
        r.resolution_x, r.resolution_y = size
        if keep["media"]:
            r.image_settings.media_type = "IMAGE"
        r.image_settings.file_format, r.image_settings.color_mode, r.image_settings.color_depth = "PNG", "RGB", "16"
        for f in frames:
            s.frame_set(f)
            r.filepath = os.path.join(out, "color", f"{f:04d}.png")
            bpy.ops.render.render(write_still=True, scene=s.name)

    # ---- the data pass: every surface swapped for one that reports what and where it is
    view = s.view_settings
    was = dict(view=view.view_transform, look=view.look, exposure=view.exposure, gamma=view.gamma, curves=view.use_curve_mapping,
               comp=r.use_compositing, seq=r.use_sequencer, dither=r.dither_intensity)
    mats = {False: _material("paint data", False), True: _material("paint data (deforming)", True), "flat": _material("paint data (flat)", True, "flat")}
    # a thing with no material slot gets an empty one on its data (which others may share), taken away again after
    bare = list({o.data: None for o in things if not o.material_slots})
    for d in bare:
        if not d.materials:
            d.materials.append(None)
    bpy.context.view_layer.update()
    slots = []
    for o in things:
        m = mats["flat" if "flat" in o else _deforms(o)]
        for i, slot in enumerate(o.material_slots):
            slots.append((o, i, slot.link, slot.material))
            slot.link = "OBJECT"
            slot.material = m
    aovs = []
    layer = bpy.context.view_layer
    for name, kind in (("paint_rest", "COLOR"), ("paint_id", "VALUE")):
        a = layer.aovs.add()
        a.name, a.type = name, kind
        aovs.append(a)
    cameras = [o for o in s.objects if o.type == "CAMERA"]
    dof = [(c, c.data.dof.use_dof) for c in cameras]
    for c in cameras:
        c.data.dof.use_dof = False
    samples = None
    if hasattr(s, "eevee") and r.engine.startswith("BLENDER_EEVEE"):
        samples, s.eevee.taa_render_samples = s.eevee.taa_render_samples, 1
    elif r.engine == "CYCLES":
        samples, s.cycles.samples = s.cycles.samples, 1
    r.resolution_x, r.resolution_y = data_size
    r.filter_size = 0.0
    r.dither_intensity = 0.0
    r.use_compositing = r.use_sequencer = False
    view.view_transform, view.look, view.exposure, view.gamma, view.use_curve_mapping = "Raw", "None", 0, 1, False
    if keep["media"]:
        r.image_settings.media_type = "MULTI_LAYER_IMAGE"
    r.image_settings.file_format, r.image_settings.color_depth = "OPEN_EXR_MULTILAYER", "32"
    part = os.path.join(out, "data", "part.exr")
    try:
        for f in frames:
            s.frame_set(f)
            r.filepath = part
            bpy.ops.render.render(write_still=True, scene=s.name)
            ident, rest = _read_exr(part)
            q, lo, hi = _pack(ident, rest, len(things) + 1)
            np.savez_compressed(os.path.join(out, "data", f"{f:04d}.npz"), id=ident, rest=q, lo=lo, hi=hi)
    finally:
        if os.path.exists(part):
            os.remove(part)
        for o, i, link, mat in slots:
            o.material_slots[i].link = "OBJECT"
            o.material_slots[i].material = None
            o.material_slots[i].link = link
            if link == "OBJECT":
                o.material_slots[i].material = mat
        for d in bare:
            d.materials.clear()
        for a in aovs:
            layer.aovs.remove(a)
        for m in mats.values():
            bpy.data.materials.remove(m)
        for c, v in dof:
            c.data.dof.use_dof = v
        if samples is not None:
            if r.engine == "CYCLES":
                s.cycles.samples = samples
            else:
                s.eevee.taa_render_samples = samples
        r.resolution_x, r.resolution_y, r.resolution_percentage = keep["res"]
        r.filepath, r.use_motion_blur, r.filter_size = keep["path"], keep["blur"], keep["filt"]
        r.use_compositing, r.use_sequencer, r.dither_intensity = was["comp"], was["seq"], was["dither"]
        view.view_transform, view.look = was["view"], was["look"]
        view.exposure, view.gamma, view.use_curve_mapping = was["exposure"], was["gamma"], was["curves"]
        if keep["media"]:
            r.image_settings.media_type = keep["media"]
        r.image_settings.file_format = keep["fmt"]
        r.image_settings.color_mode, r.image_settings.color_depth = keep["mode"], keep["depth"]
        for o, n in zip(things, keep["index"]):
            o.pass_index = n
        for o, v in rest_was:
            o.add_rest_position_attribute = v


def _main():
    import argparse
    p = argparse.ArgumentParser(prog="blender_passes.py")
    p.add_argument("out")
    p.add_argument("--frames")
    p.add_argument("--size", default="1920x1080")
    p.add_argument("--data-size")
    a = p.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    frames = None
    if a.frames:
        lo, _, hi = a.frames.partition("-")
        frames = range(int(lo), int(hi or lo) + 1)

    def wh(t):
        return tuple(int(v) for v in t.split("x"))
    render(os.path.abspath(a.out), frames, wh(a.size), wh(a.data_size) if a.data_size else None)


if __name__ == "__main__":
    _main()
