"""Shared Blender helpers: metres, z up."""
import math, os, sys
import bpy, numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, 'paint')]
LOCK = os.path.expanduser('~/.cache/shipshow/blender/turn')


def fresh(size=(1920, 1080), samples=96, exposure=0.0, look='AgX - Medium High Contrast', turn=True):
    if turn:
        import ss_turn; ss_turn.take(LOCK)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    p = bpy.context.preferences.addons['cycles'].preferences if 'cycles' in bpy.context.preferences.addons else None
    if p is None:
        bpy.ops.preferences.addon_enable(module='cycles'); p = bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type = 'METAL'; p.refresh_devices()
    for d in p.devices: d.use = d.type == 'METAL'
    s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles
    c.device = 'GPU'; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .02
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_use_gpu = True; c.max_bounces = 8; c.transparent_max_bounces = 24
    c.sample_clamp_indirect = 4; c.caustics_reflective = c.caustics_refractive = False
    s.render.resolution_x, s.render.resolution_y = size
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = look; s.view_settings.exposure = exposure
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
    s.frame_start = s.frame_end = 1
    return s


def link(o, tag=None, flow=None):
    bpy.context.scene.collection.objects.link(o)
    if tag: o['paint'] = tag
    if flow: o['paint_flow'] = flow
    return o


def raw(name, v, f, mat=None, tag=None, flow=None, col=None, smooth=True, M=None):
    me = bpy.data.meshes.new(name); v = np.asarray(v, np.float32)
    if isinstance(f, np.ndarray):
        n, k = f.shape
        me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel())
        me.loops.add(n * k); me.loops.foreach_set('vertex_index', f.ravel().astype(np.int32))
        me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(0, n * k, k, dtype=np.int32))
        me.update(calc_edges=True); me.validate()
    else:
        me.from_pydata([tuple(map(float, a)) for a in v], [], f); me.update()
    if col is not None:
        a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
        a.data.foreach_set('color', np.c_[col, np.ones(len(col))].astype(np.float32).ravel())
    if smooth: me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
    o = bpy.data.objects.new(name, me)
    if mat: me.materials.append(mat)
    if M is not None: o.matrix_world = M
    return link(o, tag, flow)


def npz(name, path, mat, tag, flow=None, M=None):
    d = np.load(os.path.join(HERE, 'mesh', path))
    return raw(name, d['v'], d['f'], mat, tag, flow, d['c'] if 'c' in d.files else None, M=M)


def box(name, c, s, mat, tag='set', bevel=0, rot=(0, 0, 0), flow=None):
    x, y, z = (a / 2 for a in s)
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    f = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    o = raw(name, v, f, mat, tag, flow, smooth=False); o.location = c; o.rotation_euler = [math.radians(a) for a in rot]
    if bevel:
        m = o.modifiers.new('b', 'BEVEL'); m.width = bevel; m.segments = 3; m.limit_method = 'ANGLE'
        o.data.polygons.foreach_set('use_smooth', np.ones(6, bool))
        m2 = o.modifiers.new('n', 'WEIGHTED_NORMAL')
    return o


def lathe(name, prof, mat, tag='set', n=64, loc=(0, 0, 0), flow='around:z'):
    a = np.arange(n) * 2 * np.pi / n; v = []
    for r, z in prof: v += [(r * math.cos(t), r * math.sin(t), z) for t in a]
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)]
    o = raw(name, v, f, mat, tag, flow); o.location = loc
    return o


def tubes(name, curves, mat, tag, sides=5, flow=None, M=None, col=None):
    """curves: list of (points (n,3), radii (n))"""
    V, Fc, C, off = [], [], [], 0
    for ci, (p, r) in enumerate(curves):
        p = np.asarray(p, float); n = len(p); r = np.broadcast_to(r, (n,))
        t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-12
        u = np.cross(t, (0.13, .21, .97)); u /= np.linalg.norm(u, axis=1, keepdims=True) + 1e-12; w = np.cross(t, u)
        a = np.arange(sides) * 2 * np.pi / sides
        V.append((p[:, None] + r[:, None, None] * (np.cos(a)[None, :, None] * u[:, None] + np.sin(a)[None, :, None] * w[:, None])).reshape(-1, 3))
        i, j = np.meshgrid(np.arange(n - 1), np.arange(sides), indexing='ij'); k = (j + 1) % sides
        Fc.append(np.stack([i * sides + j, i * sides + k, (i + 1) * sides + k, (i + 1) * sides + j], -1).reshape(-1, 4) + off); off += n * sides
        if col is not None: C.append(np.tile(col[ci], (n * sides, 1)))
    return raw(name, np.concatenate(V), np.concatenate(Fc), mat, tag, flow, np.concatenate(C) if col is not None else None, M=M)


# ---- materials
class N:
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree
        s.b = s.t.nodes.get('Principled BSDF'); s.out = next(n for n in s.t.nodes if n.type == 'OUTPUT_MATERIAL')
    def n(s, kind, **kw):
        x = s.t.nodes.new('ShaderNode' + kind)
        for k, v in kw.items():
            if hasattr(x, k): setattr(x, k, v)
            else: x.inputs[k.replace('_', ' ')].default_value = v
        return x
    def l(s, a, b): s.t.links.new(a, b)
    def math(s, op, a, b=0.0):
        x = s.t.nodes.new('ShaderNodeMath'); x.operation = op
        for i, v in enumerate((a, b)):
            if hasattr(v, 'links') or hasattr(v, 'is_linked'): s.l(v, x.inputs[i])
            else: x.inputs[i].default_value = v
        return x.outputs[0]


def mat(name, col=(.5, .5, .5), rough=.6, metal=0, spec=.5, emit=None, power=0, bump=0, bscale=200, trans=0, coat=0, vcol=False, sss=0, ior=1.45, vary=0):
    k = N(name); b = k.b.inputs
    b['Base Color'].default_value = (*col, 1); b['Roughness'].default_value = rough; b['Metallic'].default_value = metal
    b['Specular IOR Level'].default_value = spec; b['IOR'].default_value = ior; b['Transmission Weight'].default_value = trans; b['Coat Weight'].default_value = coat
    if emit: b['Emission Color'].default_value = (*emit, 1); b['Emission Strength'].default_value = power
    if vcol:
        a = k.n('Attribute', attribute_name='Col'); k.l(a.outputs['Color'], b['Base Color'])
    if sss:
        b['Subsurface Weight'].default_value = 1; b['Subsurface Radius'].default_value = (1, .32, .16); b['Subsurface Scale'].default_value = sss
    if bump or vary:
        tc = k.n('TexCoord'); no = k.n('TexNoise', Scale=bscale, Detail=5.0); k.l(tc.outputs['Object'], no.inputs['Vector'])
        if bump:
            bp = k.n('Bump', Strength=bump, Distance=.002); k.l(no.outputs['Fac'], bp.inputs['Height']); k.l(bp.outputs[0], b['Normal'])
        if vary:
            mr = k.n('MapRange'); mr.inputs[1].default_value, mr.inputs[2].default_value = .3, .7
            mr.inputs[3].default_value, mr.inputs[4].default_value = max(.02, rough - vary), min(1, rough + vary); k.l(no.outputs['Fac'], mr.inputs[0]); k.l(mr.outputs[0], b['Roughness'])
    return k.m


def emis(name, col, power):
    k = N(name); k.t.nodes.remove(k.b); e = k.n('Emission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = power
    k.l(e.outputs[0], k.out.inputs[0]); return k.m


def eye_mat():
    """Iris and pupil by angle from the look axis (-y of the eyeball)."""
    k = N('eye'); tc = k.n('TexCoord'); sx = k.n('SeparateXYZ'); k.l(tc.outputs['Object'], sx.inputs[0])
    r = k.math('SQRT', k.math('ADD', k.math('MULTIPLY', sx.outputs[0], sx.outputs[0]), k.math('MULTIPLY', sx.outputs[2], sx.outputs[2])))
    front = k.math('LESS_THAN', sx.outputs[1], 0.0)
    cr = k.n('ValToRGB'); e = cr.color_ramp; e.elements[0].position = 0; e.elements[0].color = (.002, .002, .002, 1)
    e.elements[1].position = 1; e.elements[1].color = (.50, .43, .40, 1)
    for p, c in ((.165, (.002, .002, .002)), (.19, (.085, .050, .022)), (.38, (.060, .036, .018)), (.455, (.012, .008, .006)), (.50, (.40, .34, .31))):
        x = e.elements.new(p); x.color = (*c, 1)
    k.l(k.math('MULTIPLY', r, 1.0 / .0125), cr.inputs[0]); mx = k.n('MixRGB'); k.l(front, mx.inputs[0]); mx.inputs[1].default_value = (.45, .36, .33, 1); k.l(cr.outputs[0], mx.inputs[2])
    k.l(mx.outputs[0], k.b.inputs['Base Color']); k.b.inputs['Roughness'].default_value = .25; k.b.inputs['Coat Weight'].default_value = 1; k.b.inputs['Coat Roughness'].default_value = .02
    return k.m


# ---- light and camera
def aim(o, at, to, roll=0):
    at, to = Vector(at), Vector(to); o.matrix_world = Matrix.Translation(at) @ (to - at).to_track_quat('-Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(math.radians(roll), 4, 'Z')
    return o


def camera(at, to, mm=35, roll=0, f=None, focus=None, shift=(0, 0)):
    c = bpy.data.cameras.new('cam'); c.lens = mm; c.sensor_width = 36; c.clip_start = .005; c.clip_end = 5000; c.shift_x, c.shift_y = shift
    if f: c.dof.use_dof = True; c.dof.aperture_fstop = f; c.dof.focus_distance = (Vector(focus or to) - Vector(at)).length
    o = link(bpy.data.objects.new('cam', c)); aim(o, at, to, roll); bpy.context.scene.camera = o; return o


def area(at, to, size, power, col=(1, 1, 1), spread=180, cam=False):
    l = bpy.data.lights.new('area', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = size if isinstance(size, tuple) else (size, size); l.energy = power; l.color = col; l.spread = math.radians(spread)
    o = link(bpy.data.objects.new('area', l)); aim(o, at, to); o.visible_camera = cam; return o


def spot(at, to, power, col=(1, 1, 1), angle=45, blend=.3, r=.02):
    l = bpy.data.lights.new('spot', 'SPOT'); l.energy = power; l.color = col; l.spot_size = math.radians(angle); l.spot_blend = blend; l.shadow_soft_size = r
    o = link(bpy.data.objects.new('spot', l)); return aim(o, at, to)


def point(at, power, col=(1, 1, 1), r=.02):
    l = bpy.data.lights.new('pt', 'POINT'); l.energy = power; l.color = col; l.shadow_soft_size = r; o = link(bpy.data.objects.new('pt', l)); o.location = at; return o


def ball(name, c, r, mat, tag='subject', M=None, seg=48):
    me = bpy.data.meshes.new(name); import bmesh; b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=seg, v_segments=seg // 2, radius=r); b.to_mesh(me); b.free()
    me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.materials.append(mat); o = bpy.data.objects.new(name, me); link(o, tag)
    o.matrix_world = (M or Matrix()) @ Matrix.Translation(c); return o


def save(path, size=None):
    s = bpy.context.scene
    if size: s.render.resolution_x, s.render.resolution_y = size
    s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGB'; s.render.filepath = os.path.join(HERE, path); bpy.ops.render.render(write_still=True)


WARM = (1.0, .56, .24); COLD = (.30, .62, .72); SCREEN = (.46, .86, .95)


def head(M, gaze=(0, 0), clay=False, hair=True, skin_tag='skin', who='her'):
    """Put her head in the world. M maps head centimetres to the world."""
    sk = mat('skin', vcol=not clay, col=(.45, .42, .40), rough=.47, spec=.42, sss=0 if clay else .0045, bump=.12, bscale=6)
    out = [npz('Head ' + who, who + '-head.npz', sk, skin_tag, M=M)]
    em = eye_mat(); S = M.to_scale()[0]
    for s in (1, -1):
        o = ball('Eye%+d' % s, (0, 0, 0), .012, em, 'eye'); g = (math.radians(gaze[0]), math.radians(gaze[1]))
        o.matrix_world = M @ Matrix.Translation((3.12 * s, -6.75, 0)) @ Matrix.Rotation(g[0], 4, 'Z') @ Matrix.Rotation(-g[1], 4, 'X') @ Matrix.Scale(100, 4)
        out.append(o)
        a_ = np.arange(40) * 2 * np.pi / 40; V_ = [(0, -.01212, 0)] + [(.0121 * math.sin(p) * math.cos(t), -.0121 * math.cos(p) - .00002, .0121 * math.sin(p) * math.sin(t)) for p in (.16, .30, .50) for t in a_]
        F_ = [(0, 1 + i, 1 + (i + 1) % 40) for i in range(40)] + [(1 + r * 40 + i, 41 + r * 40 + i, 41 + r * 40 + (i + 1) % 40, 1 + r * 40 + (i + 1) % 40) for r in range(2) for i in range(40)]
        q_ = raw('Iris%+d' % s, V_, F_, em, 'iris'); q_.matrix_world = o.matrix_world; out.append(q_)
    if hair:
        hm = mat('hair', vcol=True, rough=.38, spec=.5); out.append(npz('Hair ' + who, who + '-hair.npz', hm, 'hair', M=M))
        d = np.load(os.path.join(HERE, 'mesh/loose.npz')) if who == 'her' else None
        if d: out.append(tubes('Loose', list(zip(d['p'], d['r'])), hm, 'wisp', M=M, col=d['c']))
    return out
CM = Matrix.Scale(.01, 4)


def ring(info, M):
    at, d = info['ring']; bpy.ops.mesh.primitive_torus_add(major_radius=.86, minor_radius=.13, major_segments=64, minor_segments=16)
    o = bpy.context.object; o.name = 'Ring'; o['paint'] = 'jewel'; o.data.materials.append(mat('gold', (.95, .60, .22), .16, 1)); bpy.ops.object.shade_smooth()
    o.matrix_world = M @ Matrix.Translation(at) @ Vector(d).to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((.98, .94, 1.35, 1)); return o
