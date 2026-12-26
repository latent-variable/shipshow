"""The field of possibilities. A coin; then the whole field turns over like a coin and lands beside itself, and again, and again; then no end to it."""
from bl import *; import s4num as q
ST = {}; W_ = 960
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def ngon(k): return 128 if k < 5 else 48 if k < 9 else 24 if k < 12 else 16 if k < 15 else 32
def coins(k):
    """Every coin after k doublings: signs and place. Odd doublings turn over to the right, even ones away from us."""
    S = np.array([[1, 1, 1]], np.float32); P = np.array([[0, 0, 0]], np.float32)
    for i in range(k): ax, e = hinge(i); S2, P2 = S.copy(), P.copy(); S2[:, ax] *= -1; S2[:, 2] *= -1; P2[:, ax] = 2 * e - P2[:, ax]; S, P = np.r_[S, S2], np.r_[P, P2]
    return S, P
def dims(k): return (k + 1) // 2, k // 2                      # doublings so far in x and in y
def hinge(i): a, b = dims(i); ax = i % 2; n = 2 ** (b if ax else a); return ax, (n - .5) * q.SP
def field(name, k, mats, n=None):
    n = n or ngon(k); S, P = coins(k); a = np.arange(n) * 2 * np.pi / n; c, s = np.cos(a), np.sin(a); h = q.TH / 2; b = .045
    ring = lambda r, z: np.c_[c * r, s * r, np.full(n, z)]
    V = np.r_[ring(1 - b, h), ring(1, h - b), ring(1, b - h), ring(1 - b, -h), [[0, 0, h], [0, 0, -h]]].astype(np.float32); m = len(V); j = (np.arange(n) + 1) % n; i = np.arange(n)
    Q = np.concatenate([np.c_[(r + 1) * n + i, (r + 1) * n + j, r * n + j, r * n + i] for r in range(3)]); T = np.r_[np.c_[i, j, np.full(n, 4 * n)], np.c_[3 * n + j, 3 * n + i, np.full(n, 4 * n + 1)]]
    N_ = len(P); v = (V[None] * S[:, None] + P[:, None]).reshape(-1, 3); flat = np.tile(V, (N_, 1)); flat[:, 2] = np.sign(flat[:, 2]); off = (np.arange(N_) * m)[:, None, None]
    me = bpy.data.meshes.new(name); qf = (Q[None] + off).reshape(-1, 4); tf = (T[None] + off).reshape(-1, 3); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); li = np.r_[qf.ravel(), tf.ravel()].astype(np.int32); me.loops.add(len(li)); me.loops.foreach_set('vertex_index', li)
    me.polygons.add(len(qf) + len(tf)); me.polygons.foreach_set('loop_start', np.r_[np.arange(len(qf)) * 4, len(qf) * 4 + np.arange(len(tf)) * 3].astype(np.int32)); at = me.attributes.new('flat', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', flat.astype(np.float32).ravel()); me.update(calc_edges=True); me.materials.append(mats)
    return me
def obj(name, me): o = bpy.data.objects.new(name, me); link(o, 'coin'); o.hide_render = True; return o
def build():
    k = N('coin'); k.b.inputs['Base Color'].default_value = (.82, .82, .82, 1); k.b.inputs['Roughness'].default_value = .42; k.b.inputs['Metallic'].default_value = .35
    a = k.n('Attribute', attribute_name='flat'); o = k.t.nodes.new('ShaderNodeOutputAOV'); o.aov_name = 'flat'; k.l(a.outputs['Vector'], o.inputs['Color']); geo = k.n('NewGeometry'); vt = k.n('VectorTransform'); vt.vector_type = 'NORMAL'
    g = N('ground'); g.b.inputs['Base Color'].default_value = (.60, .60, .60, 1); g.b.inputs['Roughness'].default_value = .8
    raw('Ground', [(-3000, -3000, -q.TH / 2), (3000, -3000, -q.TH / 2), (3000, 3000, -q.TH / 2), (-3000, 3000, -q.TH / 2)], [(0, 1, 2, 3)], g.m, 'ground', smooth=False)
    ST['me'] = [field('F%d' % i, i, k.m) for i in range(16)]; ST['A'] = [obj('A%d' % i, m) for i, m in enumerate(ST['me'])]; ST['B'] = [obj('B%d' % i, m) for i, m in enumerate(ST['me'])]; ST['big'] = obj('Big', field('Big', 0, k.m, 256))
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = 4.2; l.angle = math.radians(1.0); s = link(bpy.data.objects.new('sun', l)); ST['sun'] = s
    ST['k'] = area((0, 0, 5), (0, 0, 0), 3, 100); ST['r'] = area((0, 0, 5), (0, 0, 0), 3, 100); bpy.context.scene.world.node_tree.nodes['Background'].inputs[0].default_value = (.045, .045, .045, 1); ST['cam'] = camera((0, -5, 5), (0, 0, 0), 32)
def pose(t):
    s = q.shot(t); c = ST['cam']
    for o in ST['A'] + ST['B'] + [ST['big']]: o.hide_render = True
    bpy.data.objects['Ground'].hide_render = s == 0
    for n in ('k', 'r'): ST[n].hide_render = s != 0
    ST['sun'].hide_render = s == 0
    if s == 0:                                                     # thrown up at us, hangs a moment, and goes
        o = ST['big']; o.hide_render = False; u = t / q.A0; z = 2.45 - 2.75 * abs(2 * u - .92) ** 2.4; w = 6.283 * (.10 + 2.6 * (u - .10 * math.sin(u * 6.283) * 1.35)); y = 7.0 - 2.5 * math.sin(min(1, u * 1.04) * math.pi) ** 1.3
        o.matrix_world = Matrix.Translation((-.75 + 1.3 * u, y, z - 2.1)) @ Matrix.Rotation(.42, 4, 'Y') @ Matrix.Rotation(w, 4, 'X') @ Matrix.Rotation(.35 + .5 * u, 4, 'Z')
        aim(c, (0, 0, -.3), (0, 6, .45), roll=6 - 10 * u); c.data.lens = 34; aim(ST['k'], (-4.5, 1.0, 3.8), (0, 4.8, .2)); ST['k'].data.energy = 900; aim(ST['r'], (5, 8.5, -1.5), (0, 4.8, 0)); ST['r'].data.energy = 330; return
    aim(ST['sun'], (0, 0, 0), (.80, .36, -.27) if s == 2 else (.80, .30, -.40))
    if s == 1:
        t -= q.A0; k = sum(t >= a for a in q.AT) - 1; k = min(max(k, 0), 14); u = 0 if t < q.AT[0] else min(1, (t - q.AT[k]) / q.DUR[k]); ST['A'][k].hide_render = False
        if t >= q.AT[0]:
            B = ST['B'][k]; B.hide_render = False; ax, e = hinge(k); r = math.pi * (u ** 1.5 if k < 9 else u); h = Matrix.Translation((e, 0, 0) if ax == 0 else (0, e, 0)); B.matrix_world = h @ Matrix.Rotation(r if ax == 0 else -r, 4, 'Y' if ax == 0 else 'X') @ h.inverted() @ Matrix()
        g = k + ease(u); a, b = dims(k); nx, ny = 2.0 ** a, 2.0 ** b
        if k % 2 == 0: nx *= 1 + ease(u)
        else: ny *= 1 + ease(u)
        cx, cy = (nx - 1) * q.SP / 2, (ny - 1) * q.SP / 2; g_ = min(g, 7.0) + .42 * max(0, g - 7.0); d = 5.6 * 2 ** (g_ * .5); f = 1.0 - .62 * ease((g - 7) / 6)      # past seven the camera cannot keep up
        cx, cy = min(cx, d * .75 + 2), min(cy, d * (.55 + .3 * ease((g - 7) / 6)) + 1); an = math.radians(-24 + 9.5 * g); el = math.radians(56 - 29 * ease((g - 4) / 10)); at = Vector((cx, cy, 0)); p = at + d * Vector((math.sin(an) * math.cos(el) * .7, -math.cos(an) * math.cos(el), math.sin(el))); aim(c, p, at, roll=-9 + 1.1 * g); c.data.lens = 32; return
    ST['A'][15].hide_render = False; B = ST['B'][15]; B.hide_render = False; B.matrix_world = Matrix.Translation((0, 128 * q.SP, 0)); t -= q.B0; u = t / (q.T - q.B0); y = 24 * q.SP + 150 * u ** 1.25; x = 27.5 * q.SP + 2.0 * math.sin(u * 3.2); z = 1.05 + 9.5 * u ** 2.6
    aim(c, (x, y, z), (x + 6 * (1 - u) + 5.5 * u, y + 40, z - 3.4 - 1.5 * u), roll=13 * math.sin(u * math.pi * 1.1) - 2); c.data.lens = 24
