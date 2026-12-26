"""Things in the film: the city, the table and what is on it."""
from bl import *
import json


def city_mat(name, lit, power, pal, haze=(.010, .022, .028), hazed=700, seed=0, wall=(.012, .015, .017), size=(2.4, 3.4), pane=(.52, .52), power_far=None):
    k = N(name); uv = k.n('UVMap', uv_map='m'); at = k.n('Attribute', attribute_name='bid')
    sx = k.n('SeparateXYZ'); k.l(uv.outputs[0], sx.inputs[0])
    u, v = k.math('DIVIDE', sx.outputs[0], size[0]), k.math('DIVIDE', sx.outputs[1], size[1])
    fu, fv = k.math('FRACT', u), k.math('FRACT', v)
    inx = k.math('LESS_THAN', k.math('ABSOLUTE', k.math('SUBTRACT', fu, .5)), pane[0] / 2); iny = k.math('LESS_THAN', k.math('ABSOLUTE', k.math('SUBTRACT', fv, .5)), pane[1] / 2)
    side = k.math('GREATER_THAN', sx.outputs[1], 1.2); win = k.math('MULTIPLY', k.math('MULTIPLY', inx, iny), side)
    cv = k.n('CombineXYZ'); k.l(k.math('FLOOR', u), cv.inputs[0]); k.l(k.math('FLOOR', v), cv.inputs[1]); k.l(k.math('ADD', at.outputs['Fac'], seed), cv.inputs[2])
    wn = k.n('TexWhiteNoise'); wn.noise_dimensions = '3D'; k.l(cv.outputs[0], wn.inputs[0]); on = k.math('LESS_THAN', wn.outputs[0], lit)
    sc = k.n('SeparateColor'); k.l(wn.outputs[1], sc.inputs[0])
    cr = k.n('ValToRGB'); cr.color_ramp.interpolation = 'CONSTANT'; e = cr.color_ramp.elements
    while len(e) < len(pal): e.new(.5)
    for i, c in enumerate(pal): e[i].position = i / len(pal); e[i].color = (*c, 1)
    k.l(sc.outputs[0], cr.inputs[0]); br = k.math('ADD', k.math('MULTIPLY', k.math('POWER', sc.outputs[1], 2.0), .8), .2)
    k.b.inputs['Base Color'].default_value = (*wall, 1); k.b.inputs['Roughness'].default_value = .75
    k.l(cr.outputs[0], k.b.inputs['Emission Color']); k.l(k.math('MULTIPLY', k.math('MULTIPLY', win, on), k.math('MULTIPLY', br, power)), k.b.inputs['Emission Strength'])
    geo = k.n('NewGeometry'); ln = k.n('VectorMath', operation='LENGTH'); k.l(geo.outputs['Position'], ln.inputs[0])
    f = k.math('SUBTRACT', 1.0, k.math('EXPONENT', k.math('DIVIDE', ln.outputs['Value'], -hazed)))
    em = k.n('Emission'); em.inputs[0].default_value = (*haze, 1); em.inputs[1].default_value = 1
    mx = k.n('MixShader'); k.l(f, mx.inputs[0]); k.l(k.b.outputs[0], mx.inputs[1]); k.l(em.outputs[0], mx.inputs[2]); k.l(mx.outputs[0], k.out.inputs[0])
    return k.m


def blocks(name, B, mat, tag):
    """B: rows of (cx, cy, wx, wy, z0, z1, id). Walls carry coordinates in metres."""
    V, F_, UV, ID = [], [], [], []
    for cx, cy, wx, wy, z0, z1, bid in B:
        x, y = wx / 2, wy / 2; c = [(-x, -y), (x, -y), (x, y), (-x, y)]
        for i in range(4):
            a, b = c[i], c[(i + 1) % 4]; L = math.hypot(b[0] - a[0], b[1] - a[1]); o = len(V)
            V += [(cx + a[0], cy + a[1], z0), (cx + b[0], cy + b[1], z0), (cx + b[0], cy + b[1], z1), (cx + a[0], cy + a[1], z1)]; F_.append((o, o + 1, o + 2, o + 3))
            h = z1 - z0; UV += [(i * 100, h), (i * 100 + L, h), (i * 100 + L, 0), (i * 100, 0)]
        o = len(V); V += [(cx + a, cy + b, z1) for a, b in c]; F_.append((o, o + 1, o + 2, o + 3)); UV += [(0, 0)] * 4; ID += [bid] * 20
    ob = raw(name, V, np.array(F_), mat, tag, smooth=False); me = ob.data
    if len(me.loops) != len(UV): print('Error city uv', len(me.loops), len(UV))
    l = me.uv_layers.new(name='m'); l.data.foreach_set('uv', np.array(UV, np.float32).ravel())
    a = me.attributes.new('bid', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.array(ID, np.float32)); return ob


def city(center=(0, 0), ground=-32, near=45, far=1900, seed=4, mats=None, clear=None, tall=1.0, tag='city', arc=None):
    """Streets of blocks round `center`; clear(x, y) keeps the view open."""
    g = np.random.default_rng(seed); rings = {'near': [], 'mid': [], 'far': []}; n = 0
    pitch = 34
    R = int(far / pitch)
    for i in range(-R, R + 1):
        for j in range(-R, R + 1):
            x, y = i * pitch + (i // 3) * 14, j * pitch + (j // 4) * 18; r = math.hypot(x, y)
            if r < near or r > far or (arc and not arc(x, y)): continue
            if r > 700 and g.random() < .35: continue
            if clear and clear(x, y): continue
            h = (g.gamma(3.2, 8.5) + 10) * tall * (1 + .9 * math.exp(-((x + 260) ** 2 + (y - 800) ** 2) / 1.6e5)); h = min(h, 130)
            wx, wy = g.uniform(18, 31), g.uniform(18, 31); k = 'near' if r < 160 else 'mid' if r < 520 else 'far'; n += 1; b = n % 977
            rings[k].append((center[0] + x, center[1] + y, wx, wy, ground, ground + h, b))
            if g.random() < .55: rings[k].append((center[0] + x + g.uniform(-4, 4), center[1] + y + g.uniform(-4, 4), wx * g.uniform(.3, .6), wy * g.uniform(.3, .6), ground + h, ground + h + g.uniform(3, 9), b + 1000))
    return [blocks('City ' + k, B, mats[k] if isinstance(mats, dict) else mats, tag) for k, B in rings.items() if B]


NIGHT = [(1.0, .62, .30), (.95, .70, .42), (.45, .80, .85), (.30, .62, .70), (1.0, .50, .20), (.70, .85, .85)]


def table_things(lamp_at=(-.42, .10), lamp=55, laptop=(-.02, .0, 0), glass=(.36, -.12), drive=(.22, -.2, 20), t=.75, scale=1):
    wood = mat('table', (.050, .028, .017), .34, vary=.12, bump=.25, bscale=30, coat=.15)
    box('Table', (0, 0, t - .015), (1.35, .82, .03), wood, 'table', .006, flow='along:x')
    dark = mat('dark', (.012, .012, .013), .5)
    for x in (-.6, .6):
        for y in (-.35, .35): box('Leg', (x, y, (t - .03) / 2), (.05, .05, t - .03), dark, 'black')


def lamp(at, power, t=.75, r=.115, h=.33, lean=(0, 0), tag='set'):
    x, y = at; br = mat('lampmetal', (.030, .055, .050), .28, .3, coat=.6); inn = mat('lampin', (.9, .75, .5), .5)
    lathe('Lamp base', [(0, 0), (.075, 0), (.08, .006), (.078, .014), (.02, .022), (.008, .03), (.007, h + .04), (0, h + .04)], br, tag, loc=(x, y, t))
    o = lathe('Lamp shade', [(.022, .075), (.03, .073), (.05, .06), (.085, .03), (r, -.012), (r + .003, -.018), (r - .001, -.018), (.083, .026), (.048, .055), (.0, .066)], br, tag, loc=(x + lean[0], y + lean[1], t + h))
    ball('Bulb', (x + lean[0], y + lean[1], t + h + .012), .024, emis('bulb', (1, .62, .28), 60), 'glow')
    point((x + lean[0], y + lean[1], t + h - .022), power, WARM, .018); return o


def tumbler(at, t=.75, r=.040, h=.092, fill=.026, S=1):
    g = mat('glass', (.97, 1, .99), .015, trans=1, ior=1.48); x, y = at
    n = 48; a = np.arange(n) * 2 * np.pi / n
    prof = [(0, 0), (r * .86, 0), (r * .92, .003), (r, h), (r - .0012, h + .001), (r - .0025, h), (r * .92 - .004, .016), (r * .80, .0125), (0, .0125)]
    o = lathe('Glass', [(a_ * S, b * S) for a_, b in prof], g, 'glassware', 72, (x, y, t + .0004))
    w = mat('whisky', (.86, .36, .075), .02, trans=1, ior=1.36); ri = r * .92 - .0042
    lathe('Whisky', [(0, .0131 * S), (r * .79 * S, .0131 * S), (ri * S, .0165 * S), ((ri + (r * .08) * fill / h) * S, fill * S), (0, fill * S)], w, 'glassware', 72, (x, y, t + .0004))
    return o


def drive(at, yaw=0, t=.75, led=(1, .02, .012), power=40, cable=None):
    M = Matrix.Translation((*at, t)) @ Matrix.Rotation(math.radians(yaw), 4, 'Z')
    body = mat('drive', (.055, .060, .062), .38, .9, bump=.05); blk = mat('driveblk', (.008, .008, .009), .3)
    a = box('Drive', (0, 0, .0085), (.078, .115, .015), body, 'subject', .0028); b = box('Drive foot', (0, 0, .001), (.07, .105, .002), blk, 'black')
    e = box('Drive face', (0, -.0576, .0085), (.066, .001, .0095), blk, 'subject', .0004)
    l = ball('Light', (.024, -.0583, .0088), .0021, emis('led', led, power), 'led')
    p = [a, b, e, l]
    for i in range(7): p.append(box('Vent', (-.024 + i * .0045, -.0583, .0085), (.0016, .0004, .0055), mat('v', (.001,) * 3, .9), 'black'))
    for o in p: o.matrix_world = M @ (o.matrix_world if o.matrix_world != Matrix() else Matrix.Translation(o.location))
    q = M @ Vector((.024, -.066, .0088)); point(q, .02 * power / 40, led, .002)
    if cable: tubes('Cable', [([M @ Vector((0, .0575, .008))] + [Vector(c) for c in cable], .0019)] if len(cable) < 5 else [(cable, .0019)], mat('cable', (.01, .01, .011), .45), 'set', 8)
    return M


def laptop(M, on=1.0, power=2.2, words=True, open_=108):
    al = mat('alu', (.10, .105, .11), .36, .85); bk = mat('keys', (.006, .006, .007), .5)
    def put(o): o.matrix_world = M @ o.matrix_basis; return o
    put(box('Laptop base', (0, 0, .0075), (.312, .218, .013), al, 'set', .004))
    for r in range(5):
        n = 13
        for c in range(n): put(box('Key', (-.127 + c * .02117, .068 - r * .019, .0145), (.0182, .0162, .0016), bk, 'key', .0006))
    put(box('Pad', (0, -.062, .0142), (.105, .062, .0006), mat('pad', (.06, .062, .065), .3, .5), 'set', .0004))
    H = M @ Matrix.Translation((0, .109, .013)) @ Matrix.Rotation(math.radians(-(open_ - 90)), 4, 'X')
    o = box('Lid', (0, .003, .103), (.312, .005, .206), al, 'set', .002); o.matrix_world = H @ o.matrix_basis
    k = N('screen'); tc = k.n('TexCoord'); k.b.inputs['Base Color'].default_value = (.002, .002, .002, 1); k.b.inputs['Emission Color'].default_value = (*SCREEN, 1); k.b.inputs['Emission Strength'].default_value = power * on
    o = box('Screen', (0, -.0002, .104), (.296, .0008, .186), k.m, 'read'); o.matrix_world = H @ o.matrix_basis
    if words:
        ink = emis('ink', (.004, .012, .014), 1)
        for w, z, s in (('Incorrect password', .112, .0165), ('attempt 4,116', .086, .0095)):
            t = text(w, s, ink); t.matrix_world = H @ Matrix.Translation((0, -.0012, z)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
    return H


def text(s, size, mat, tag='read', align='CENTER', font=None):
    c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.size = size; c.align_x = align; c.align_y = 'CENTER'; c.extrude = .00004
    if font: c.font = bpy.data.fonts.load(font)
    o = bpy.data.objects.new('Text ' + s, c); link(o, tag); c.materials.append(mat); return o


def person(at, yaw, pose, table=None, col=(.045, .055, .062), hands=(), gaze=(0, 0), headrot=None, J=None):
    """Her, in the robe. at: floor point under the hips."""
    import body
    J = J or (body.SEAT if pose == 'seat' else body.STAND)
    W = Matrix.Translation((*at, 0)) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ CM
    rb = mat('robe', col, .85, bump=.35, bscale=5); npz('Robe', f'robe-{pose}.npz', rb, 'cloth', M=W)
    p, nod, turn = J['head']; nod, turn = headrot or (nod, turn)
    # the head's own neck meets the collar: it tilts about the base of the neck
    H = W @ Matrix.Translation(Vector(p)) @ Matrix.Rotation(math.radians(turn), 4, 'Z') @ Matrix.Rotation(math.radians(nod), 4, 'X')
    head(H, gaze); return W, H


def hand_at(name, M, mirror=False, ring_=True, tag='skin'):
    sk = bpy.data.materials.get('hand') or mat('hand', vcol=True, rough=.45, spec=.4, sss=.003, bump=.12, bscale=6)
    X = M @ (Matrix.Scale(-1, 4, (0, 1, 0)) if mirror else Matrix()) @ CM
    npz('Hand ' + name, f'hand-{name}.npz', sk, tag, M=X)
    if ring_ and not mirror: ring(json.load(open(HERE + f'/mesh/hand-{name}.json')), X)
    return X


def rain_on_glass(seed=2, area_=(-.62, .40, 1.25, 1.95), n=420, runs=26):
    """Beads and runs of water standing on the outside of the glass."""
    g = np.random.default_rng(seed); w = mat('water', (1, 1, 1), .0, trans=1, ior=1.33); V, F_, o = [], [], 0
    S, R = 14, 7; th = np.arange(S) * 2 * np.pi / S; ph = np.linspace(0, np.pi / 2, R)
    def bead(x, z, a, b, d):
        nonlocal o
        for p in ph: V.extend((x + a * math.cos(p) * math.cos(t), -.0006 - d * math.sin(p), z + b * math.cos(p) * math.sin(t) * (1.25 if math.sin(t) < 0 else .9)) for t in th)
        F_.extend((o + i * S + j, o + i * S + (j + 1) % S, o + (i + 1) * S + (j + 1) % S, o + (i + 1) * S + j) for i in range(R - 1) for j in range(S)); o += S * R
    x0, x1, z0, z1 = area_
    for _ in range(n):
        r = g.gamma(2.0, .00055) + .0006; bead(g.uniform(x0, x1), g.uniform(z0, z1), r, r * g.uniform(1, 1.35), r * .55)
    raw('Beads', V, F_, w, 'water')
    C = []
    for _ in range(runs):
        x = g.uniform(x0, x1); z = g.uniform(z0 + .15, z1 + .1); L = g.uniform(.12, .6); m = 40; zz = z - np.linspace(0, L, m); xx = x + np.cumsum(g.normal(0, .0007, m)) ; r = g.uniform(.0009, .0019)
        C.append((np.stack([xx, np.full(m, -.0004), zz], 1), r * np.interp(np.linspace(0, 1, m), [0, .85, 1], [.25, .8, 1.9]) * (1 + .3 * np.sin(np.linspace(0, 20, m) + x * 90))))
    tubes('Runs', C, w, 'water', 10)


def chair(at, yaw):
    m = mat('chair', (.022, .014, .010), .4); M = Matrix.Translation((*at, 0)) @ Matrix.Rotation(math.radians(yaw), 4, 'Z')
    T = lambda pts: [M @ Vector(p) for p in pts]
    c = [(T([(x, y, 0), (x * .95, y * .95, .45)]), .015) for x in (-.19, .19) for y in (-.19,)]
    c += [(T([(x, .23, 0), (x, .20, .45), (x * .95, .27, .9)]), .016) for x in (-.19, .19)]
    a = np.linspace(-.18, .18, 9); c += [(T([(x, .245 + .05 * (1 - (x / .18) ** 2), z) for x in a]), .02) for z in (.86, .72, .60)]
    tubes('Chair', c, m, 'set', 8); o = box('Seat', (0, 0, .45), (.42, .42, .03), m, 'set', .01); o.matrix_world = M @ o.matrix_basis


