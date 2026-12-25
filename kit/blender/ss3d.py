"""ShipShow's helpers for a Blender scene. Runs inside Blender (bpy); kit/blender/run.py loads it.

A scene script (videos/<name>/blender/<shot>.py) does `from ss3d import *` and defines `build(shot)`:
make the objects, light them, then hand `shot.animate` one function of time. Nothing here reads a
file, the network or a clock, so the same script and beats always draw the same frames.

Sizes: 1 unit is whatever suits the shot (a centimetre for a lock, a metre for a room). Lights are given
as brightness ON THE SUBJECT, never in watts, so a shot is exposed the same at any scale.
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

__all__ = ["math", "bpy", "Vector", "Matrix", "clamp", "ease", "lerp", "mix", "metal", "paint", "clay", "wood", "plaster",
           "glass", "glow", "material", "box", "cylinder", "lathe", "sphere", "plate", "tube", "mesh", "group", "cut", "keep",
           "soften", "smooth", "bake", "copy", "softbox", "lamp", "sun", "world", "haze", "camera", "look"]


# ---- numbers

def clamp(t, a=0.0, b=1.0):
    return max(a, min(b, t))


def ease(t):
    """0 to 1, slow at both ends."""
    t = clamp(t)
    return t * t * t * (t * (6 * t - 15) + 10)


def lerp(a, b, t):
    return a + (b - a) * t


def mix(a, b, t):
    """Between two points or colours."""
    return tuple(x + (y - x) * t for x, y in zip(a, b))


# ---- materials

def _link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def _nodes(m):
    if not m.node_tree:
        m.use_nodes = True
    return m.node_tree


def material(name, color, metallic=0.0, rough=0.5, bump=0.0, grain=8.0, vary=0.0, stretch=(1, 1, 1), coat=0.0):
    """A surface. `bump` and `vary` add seeded noise so nothing looks like plastic: `grain` is how fine it is in the
    object's own units (higher is finer), `stretch` pulls it along an axis (brushed metal, wood)."""
    m = bpy.data.materials.new(name)
    nt = _nodes(m)
    b = nt.nodes["Principled BSDF"]
    color = tuple(color)[:3]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    if not (bump or vary):
        return m
    tc, mp, n = (nt.nodes.new(f"ShaderNode{k}") for k in ("TexCoord", "Mapping", "TexNoise"))
    mp.inputs["Scale"].default_value = stretch
    n.inputs["Scale"].default_value = grain
    n.inputs["Detail"].default_value = 6
    nt.links.new(tc.outputs["Object"], mp.inputs[0])
    nt.links.new(mp.outputs[0], n.inputs["Vector"])
    if bump:
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        bp.inputs["Distance"].default_value = 0.3 / grain
        nt.links.new(n.outputs[0], bp.inputs["Height"])
        nt.links.new(bp.outputs[0], b.inputs["Normal"])
    if vary:
        r = nt.nodes.new("ShaderNodeMapRange")
        r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = 0.3, 0.7
        r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = max(0.04, rough - vary), min(1, rough + vary)
        nt.links.new(n.outputs[0], r.inputs[0])
        nt.links.new(r.outputs[0], b.inputs["Roughness"])
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.inputs[6].default_value = (*[c * (1 - vary) for c in color], 1)
        mx.inputs[7].default_value = (*[min(1, c * (1 + vary)) for c in color], 1)
        nt.links.new(n.outputs[0], mx.inputs[0])
        nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    return m


METALS = {"brass": (0.80, 0.50, 0.17), "steel": (0.62, 0.64, 0.67), "copper": (0.80, 0.33, 0.16), "iron": (0.16, 0.16, 0.17)}


def metal(kind="steel", rough=0.26, brushed=None, grain=6.0):
    """brass, steel, copper, iron, or a colour. `brushed` is the axis the brushing runs along: "x", "y" or "z"."""
    color = METALS[kind] if isinstance(kind, str) else kind
    stretch = {None: (1, 1, 1), "x": (0.06, 1, 1), "y": (1, 0.06, 1), "z": (1, 1, 0.06)}[brushed]
    return material("metal", color, 1.0, rough, 0.06 if brushed else 0.03, grain, 0.06, stretch)


def paint(color, rough=0.45, grain=6.0):
    return material("paint", color, 0.0, rough, 0.04, grain, 0.05, coat=0.15)


def clay(color=(0.55, 0.26, 0.15), grain=5.0):
    return material("clay", color, 0.0, 0.78, 0.22, grain, 0.10)


def wood(color=(0.16, 0.065, 0.03), along="z", grain=4.0):
    stretch = {"x": (0.06, 1, 1), "y": (1, 0.06, 1), "z": (1, 1, 0.06)}[along]
    return material("wood", color, 0.0, 0.42, 0.25, grain, 0.30, stretch, 0.2)


def plaster(color=(0.62, 0.60, 0.56), grain=2.0):
    return material("plaster", color, 0.0, 0.88, 0.18, grain, 0.06)


def glass(color=(0.9, 0.95, 1.0), rough=0.05):
    m = material("glass", color, 0.0, rough)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["IOR"].default_value = 1.3
    m.use_raytrace_refraction = True
    return m


class Glow:
    """A lit surface. `.material` goes on the object; set `.level` inside the animate function (0 is off)."""

    def __init__(self, color, level):
        self.material = material("glow", color, 0.0, 0.5)
        b = self.material.node_tree.nodes["Principled BSDF"]
        b.inputs["Emission Color"].default_value = (*tuple(color)[:3], 1)
        self._socket = b.inputs["Emission Strength"]
        self._socket.default_value = level

    level = property(lambda self: self._socket.default_value, lambda self, v: setattr(self._socket, "default_value", max(0.0, v)))


def glow(color=(1, 0.62, 0.3), level=4.0):
    return Glow(color, level)


# ---- shapes

def mesh(name, verts, faces, mat=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.validate()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)   # booleans and bevels need every face to look outwards
    bm.to_mesh(me)
    bm.free()
    o = _link(bpy.data.objects.new(name, me))
    if mat:
        me.materials.append(getattr(mat, "material", mat))
    return o


def smooth(o):
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def _smooth_round_parts(o):
    """After a cut: smooth only faces that carry on round a curve. A cut face is one flat piece with holes in it, and
    smoothing that one shades it in triangles."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    for f in bm.faces:
        f.smooth = any(len(e.link_faces) == 2 and 0.01 < e.calc_face_angle(0) < math.radians(35) for e in f.edges)
    bm.to_mesh(o.data)
    bm.free()
    return o


def soften(o, width, segments=3):
    """A rounded edge. Every hard edge gets one: it is what catches the light and makes a thing look made."""
    b = o.modifiers.new("bevel", "BEVEL")
    b.width, b.segments, b.limit_method, b.angle_limit = width, segments, "ANGLE", math.radians(35)
    # Weighted by area, so a big flat face stays flat next to its rounded edge (hardened normals tore on cut faces).
    w = o.modifiers.new("normals", "WEIGHTED_NORMAL")
    w.weight, w.keep_sharp = 100, True
    return _smooth_round_parts(o) if o.get("ss_cut") else smooth(o)


def box(size, at=(0, 0, 0), mat=None, bevel=None, name="box"):
    """A box by its size and centre."""
    x, y, z = (v / 2 for v in size)
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    o = mesh(name, v, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat)
    o.location = at
    bevel = min(size) * 0.04 if bevel is None else bevel
    return soften(o, bevel) if bevel else o


def lathe(profile, at=(0, 0, 0), mat=None, axis="z", sides=72, round_=False, bevel=0.0, name="lathe"):
    """A turned shape from [(radius, along the axis), ...]: a pot, a knob, a pin, a leg. Closed at both ends, or a
    ring (a rim, a hoop) when the last point is the first again."""
    ring = len(profile) > 3 and tuple(profile[0]) == tuple(profile[-1])
    profile = profile[:-1] if ring else profile
    v, f = [], []
    for r, h in profile:
        for i in range(sides):
            a = 2 * math.pi * i / sides
            c, s = max(r, 1e-4) * math.cos(a), max(r, 1e-4) * math.sin(a)
            v.append({"z": (c, s, h), "y": (c, h, s), "x": (h, c, s)}[axis])
    n = len(profile)
    for j in range(n if ring else n - 1):
        a, b = j * sides, (j + 1) % n * sides
        for i in range(sides):
            k = (i + 1) % sides
            f.append((a + i, a + k, b + k, b + i))
    if not ring:
        f += [tuple(range(sides)), tuple(range((n - 1) * sides, n * sides))]
    o = mesh(name, v, f, mat)
    o.location = at
    if bevel:
        soften(o, bevel)
    return smooth(o) if round_ else o


def cylinder(radius, length, at=(0, 0, 0), mat=None, axis="z", bevel=None, sides=72, name="cylinder"):
    """A cylinder by its centre."""
    bevel = min(radius, length) * 0.06 if bevel is None else bevel
    return lathe([(radius, -length / 2), (radius, length / 2)], at, mat, axis, sides, bevel=bevel, name=name)


def sphere(radius, at=(0, 0, 0), mat=None, squash=1.0, name="sphere"):
    n = 24
    prof = [(radius * math.sin(math.pi * i / n), -radius * squash * math.cos(math.pi * i / n)) for i in range(n + 1)]
    return lathe(prof, at, mat, sides=48, round_=True, name=name)


def plate(outline, thickness, at=(0, 0, 0), mat=None, bevel=0.0, name="plate"):
    """A flat shape cut from a sheet: `outline` is [(x, z), ...] facing the viewer (-y), `thickness` runs along y."""
    n, h = len(outline), thickness / 2
    v = [(x, -h, z) for x, z in outline] + [(x, h, z) for x, z in outline]
    o = mesh(name, v, [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], mat)
    o.location = at
    return soften(o, bevel) if bevel else o


def tube(points, radius, mat=None, name="tube"):
    """A wire, a cable, a spring, a handle: a round tube through the points."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", radius, 4, True
    sp = cu.splines.new("POLY")
    sp.points.add(len(points) - 1)
    for p, q in zip(sp.points, points):
        p.co = (*q, 1)
    if mat:
        cu.materials.append(getattr(mat, "material", mat))
    return _link(bpy.data.objects.new(name, cu))


def group(*objects, at=(0, 0, 0), name="group"):
    """An empty that carries the objects: move, turn or scale it and they follow. `at` is its pivot."""
    g = _link(bpy.data.objects.new(name, None))
    g.location = at
    bpy.context.view_layer.update()
    for o in objects:
        if o.parent is None:
            o.parent = g
            o.matrix_parent_inverse = g.matrix_world.inverted()
    return g


def bake(o):
    """Apply the modifiers now, so a boolean is solved once and not on every frame."""
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    o.modifiers.clear()
    o.data = me
    return o


def _boolean(o, tools, op):
    own = [m for m in o.modifiers if m.type in ("BEVEL", "WEIGHTED_NORMAL")]   # cut first, bevel after: the new edges are rounded too
    bevels = [(m.width, m.segments) for m in own if m.type == "BEVEL"]
    for m in own:
        o.modifiers.remove(m)
    for t in tools:
        md = o.modifiers.new("cut", "BOOLEAN")
        md.object, md.operation, md.solver = t, op, "EXACT"
    bpy.context.view_layer.update()
    bake(o)
    for t in tools:
        t.hide_render = t.hide_viewport = True
    o["ss_cut"] = True
    for w, s in bevels:
        soften(o, w, s)
    return bake(o) if bevels else o


def cut(o, *tools):
    """Cut the tools out of the object. The tools disappear."""
    return _boolean(o, tools, "DIFFERENCE")


def keep(o, tool):
    """Keep only what lies inside the tool: a section, a half."""
    return _boolean(o, (tool,), "INTERSECT")


def copy(o, at=None):
    """Another one that shares the mesh, so a hundred cost little more than one."""
    c = _link(o.copy())
    if at is not None:
        c.location = at
    return c


# ---- light, air, camera

def _aim(o, at):
    o.rotation_euler = (Vector(at) - Vector(o.location)).to_track_quat("-Z", "Y").to_euler()


def softbox(at, aim=(0, 0, 0), size=2.0, level=1.0, color=(1, 1, 1), tall=None, seen=0.4):
    """A soft panel. `level` is the brightness on what it is aimed at (1 is a full key light, 0.3 a fill), whatever the
    distance. `seen` is how strongly the panel itself mirrors in polished surfaces."""
    d = bpy.data.lights.new("softbox", "AREA")
    d.color, d.size, d.specular_factor = tuple(color)[:3], size, seen
    if tall:
        d.shape, d.size_y = "RECTANGLE", tall
    o = _link(bpy.data.objects.new("softbox", d))
    o.location = at
    _aim(o, aim)
    d.energy = level * 14.0 * ((Vector(aim) - Vector(at)).length_squared + size * (tall or size) / 4)
    return o


def lamp(at, reach=2.0, level=1.0, color=(1, 0.62, 0.32), radius=None):
    """A bulb. `reach` is the distance at which `level` 1 lights a surface fully."""
    d = bpy.data.lights.new("lamp", "POINT")
    d.color, d.energy, d.shadow_soft_size = tuple(color)[:3], level * 40.0 * reach * reach, radius or reach * 0.05
    o = _link(bpy.data.objects.new("lamp", d))
    o.location = at
    return o


def sun(direction=(-0.4, 0.6, -0.7), level=1.0, color=(1, 0.93, 0.82), softness=2.0):
    """Daylight, the same everywhere. `direction` is the way it travels; `softness` in degrees."""
    d = bpy.data.lights.new("sun", "SUN")
    d.color, d.energy, d.angle = tuple(color)[:3], 4.0 * level, math.radians(softness)
    o = _link(bpy.data.objects.new("sun", d))
    o.rotation_euler = Vector(direction).to_track_quat("-Z", "Y").to_euler()
    return o


def world(color, level=0.3):
    """The light that comes from everywhere, and what is seen past the last object."""
    w = bpy.data.worlds.new("world")
    bpy.context.scene.world = w
    b = _nodes(w).nodes["Background"]
    b.inputs[0].default_value, b.inputs[1].default_value = (*tuple(color)[:3], 1), level
    return w


def haze(size, at=(0, 0, 0), density=0.02, forward=0.4):
    """Air that shows a beam of light. `density` is per unit, so halve it when the room doubles. Costs render time."""
    o = box(size, at, bevel=0, name="haze")
    m = bpy.data.materials.new("haze")
    nt = _nodes(m)
    nt.nodes.clear()
    v, out = nt.nodes.new("ShaderNodeVolumeScatter"), nt.nodes.new("ShaderNodeOutputMaterial")
    v.inputs["Density"].default_value, v.inputs["Anisotropy"].default_value = density, forward
    nt.links.new(v.outputs[0], out.inputs["Volume"])
    o.data.materials.append(m)
    return o


def camera(lens=45, blur=0.0):
    """The shot's camera; place it with `look` inside the animate function. `lens` in mm on a 36 mm frame: 24 is wide,
    85 is close. `blur` is how soft things away from the focus get: 0 none, 0.3 gentle, 1 a macro shot. It is a share of
    the focus distance, so it looks the same at any scale."""
    c = bpy.data.cameras.new("camera")
    c.lens = lens
    o = _link(bpy.data.objects.new("camera", c))
    bpy.context.scene.camera = o
    o["ss_blur"] = float(blur)
    c.dof.use_dof = blur > 0
    return o


def look(cam, at, aim, focus=None):
    """Put the camera at a point, looking at another, in focus on `focus` (a point; the aim when left out)."""
    cam.location = at
    _aim(cam, aim)
    d = max(1e-3, (Vector(focus if focus is not None else aim) - Vector(at)).length)
    cam.data.dof.focus_distance = d
    cam.data.clip_start, cam.data.clip_end = d / 200, d * 400
    if cam["ss_blur"] > 0:
        # Blender works the aperture out in metres; scaling it by the distance keeps the look when the units change.
        cam.data.dof.aperture_fstop = max(0.001, cam.data.lens / 1000 / (0.035 * cam["ss_blur"] * d))
    return cam
