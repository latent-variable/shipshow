"""The archive at night. Metres; the camera looks along +y."""
from bl import *
B = Vector((90, 1350, 0)); SZ = (980, 330, 128); LAMP = Vector((90 - 300, 1350 - 90, SZ[2] + 46)); T = 11.0
INFO = dict(lamp=np.array(LAMP)); ST = {}


def roadx(y): return 9 + 60 * (np.clip(y, 0, None) / 1200) ** 1.6
def big(x, y): return 2.0 * np.sin(x * .006 + .8) * np.sin(y * .0045 + .5) * np.clip(y / 300, 0, 1)
def ground(x, y):
    fine = .35 * np.sin(x * .11 + 1) * np.sin(y * .07) + .16 * np.sin(x * .43 + y * .21) + .07 * np.sin(x * 1.3 - y * .9)
    off = np.clip((np.abs(x - roadx(y)) - 4.0) / 7, 0, 1); off = off * off * (3 - 2 * off)
    return big(x, y) + fine * off * np.clip(1.6 - y / 160, 0, 1) - .12 * np.clip((np.abs(x - roadx(y)) - 4) / 1.5, 0, 1)


def build():
    s = bpy.context.scene; s.camera and None; g = np.random.default_rng(5)
    sand = mat('sand', (.23, .185, .145), .95, bump=.9, bscale=1.3)
    for k, (x0, x1, y0, y1, nx, ny) in dict(near=(-150, 170, -8, 150, 800, 520), mid=(-900, 1100, 148, 1300, 700, 300), far=(-9000, 9000, 1290, 9500, 200, 120)).items():
        X, Y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny)); Z = ground(X, Y) - dict(near=0, mid=.03, far=.1)[k]
        i, j = np.meshgrid(np.arange(ny - 1), np.arange(nx - 1), indexing='ij'); q = i * nx + j
        raw('Ground ' + k, np.stack([X, Y, Z], -1).reshape(-1, 3), np.stack([q, q + 1, q + nx + 1, q + nx], -1).reshape(-1, 4), sand, 'g')
    # hills behind, lower than they look
    hx = np.linspace(-9000, 9000, 700); hill = mat('hill', (.05, .05, .055), 1)
    for n, (y, h, sd) in enumerate(((7200, 330, 1), (9500, 560, 2))):
        r = np.random.default_rng(sd); z = sum(r.normal() * 0 + (h / (k + 1) ** 1.15) * np.abs(np.sin(hx * (k + 1) * .00042 + r.uniform(0, 7))) for k in range(14)) * .42
        raw('Hills %d' % n, np.r_[np.c_[hx, 0 * hx + y, 0 * hx - 30], np.c_[hx, 0 * hx + y, z]], np.array([(i, i + 1, i + 701, i + 700) for i in range(699)]), hill, 'hill', smooth=False)
    # the building: panels, buttresses, roof plant. Nothing that opens.
    con = mat('concrete', (.17, .17, .17), .8, bump=.3, bscale=.05); dk = mat('seam', (.03, .03, .03), .9)
    box('Archive', (B.x, B.y, SZ[2] / 2), SZ, con, 'hall'); fy = B.y - SZ[1] / 2
    for i in range(50): box('Rib', (B.x - SZ[0] / 2 + 10 + i * 19.6, fy - 1.6, SZ[2] / 2 - 4), (3.2, 3.2, SZ[2] - 8), con, 'hall')
    box('Band', (B.x, fy - 2.5, SZ[2] - 9), (SZ[0] + 6, 6, 5), con, 'hall'); box('Plinth', (B.x, fy - 5, 5), (SZ[0] + 14, 12, 10), con, 'hall')
    box('Step', (B.x + 120, B.y + 30, SZ[2] + 14), (560, 200, 28), con, 'hall')
    for i in range(9): lathe('Tower', [(0, 0), (15, 0), (13, 16), (14.5, 26), (12, 26), (0, 25)], con, 'hall', 24, (B.x - 90 + i * 52, B.y - 90, SZ[2]))
    mast = [([(LAMP.x + dx, LAMP.y + dy, SZ[2]), (LAMP.x + dx * .15, LAMP.y + dy * .15, LAMP.z)], .5) for dx in (-4, 4) for dy in (-4, 4)]
    tubes('Mast', mast, dk, 'hall', 5); ball('Lamp', LAMP + Vector((0, 0, 2)), 2.6, emis('lampred', (1, .03, .012), 900), 'lamp', seg=16)
    ST['lamp'] = point(LAMP + Vector((0, -7, 4)), 5e6, (1, .035, .015), 2.0)
    # road, straight at it
    ry = np.r_[np.linspace(-8, 140, 120), np.linspace(150, fy - 14, 60)]; rx = roadx(ry); rz = ground(rx, ry) + .05
    road = mat('road', (.035, .036, .038), .45, vary=.12, bump=.4, bscale=6); w = 4.2; n = len(ry)
    raw('Road', np.r_[np.c_[rx - w, ry, rz], np.c_[rx + w, ry, rz]], np.array([(i, n + i, n + i + 1, i + 1) for i in range(n - 1)]), road, 'road')
    raw('Dashes', np.concatenate([[(np.interp(y + d, ry, rx) + e, y + d, np.interp(y + d, ry, rz) + .02) for d, e in ((0, -.07), (0, .07), (3, .07), (3, -.07))] for y in np.arange(-6, 130, 9)]), np.arange(0, 4 * len(np.arange(-6, 130, 9))).reshape(-1, 4), mat('white', (.5, .5, .46), .7), 'road', smooth=False)
    # fence, close: posts, strands, barbs leaning out
    FZ = .35; wire = mat('wire', (.22, .23, .24), .38, .8); C = []; fy2 = 13.5; px = np.arange(-54, 5, 3.2); gate = [p for p in px]
    for x in np.r_[px, np.arange(14.5, 60, 3.2)]:
        z = FZ; C += [([(x, fy2, z - .9), (x, fy2, z + 3.0), (x + .0, fy2 - .5, z + 3.6)], .034)]
    for h, y_ in [(.7 + .62 * i, 0) for i in range(4)] + [(3.18, -.15), (3.36, -.32), (3.55, -.47)]:
        for lo, hi in ((-54, float(px[-1])), (14.5, 60)):
            x = np.linspace(lo, hi, 150); C.append((np.c_[x, 0 * x + fy2 + y_, FZ + h - .03 * np.abs(np.sin((x + 54) * np.pi / 3.2))], np.where(x < 99, .0085 if h < 3 else .010, 0)))
    for y_, h in ((-.15, 3.18), (-.32, 3.36), (-.47, 3.55)):
        for x in np.arange(-54, float(px[-1]), .28): z = FZ + h; C.append(([(x - .035, fy2 + y_, z - .05), (x + .035, fy2 + y_, z + .05)], .006))
    tubes('Fence', C, wire, 'fence', 5)
    # dry brush
    C = []; bm = mat('brush', (.12, .10, .065), .9)
    for i in range(620):
        y = 1.6 + 60 * g.random() ** 1.8; x = g.uniform(-1, 1) * (7 + y * .95) - 2; 
        if abs(x - np.interp(y, ry, rx)) < 5.2: continue
        z = float(ground(x, y)); s_ = g.uniform(.16, .55)
        for _ in range(26 if y < 20 else 12):
            d = g.normal(0, 1, 2) * .55; k = np.linspace(0, 1, 5)[:, None]; tip = np.array([d[0], d[1], g.uniform(.6, 1.1)]) * s_
            C.append((np.array([x, y, z - .02]) + k * tip + k ** 2 * np.array([d[0], d[1], -.25]) * s_ * .6, np.linspace(.0045, .0015, 5) * (1 + y * .02)))
    tubes('Brush', C, bm, 'brush', 4)
    # the car, far off
    ST['car'] = e = bpy.data.objects.new('car', None); link(e); blk = mat('car', (.02, .02, .022), .3)
    for o in (box('Car', (0, 0, .75), (4.5, 1.8, .7), blk, 'car', .2), box('Cab', (.2, 0, 1.25), (2.3, 1.6, .6), blk, 'car', .2)): o.parent = e
    hd = emis('head', (1, .86, .66), 1500)
    for y in (-.65, .65): o = ball('Headlamp', (0, 0, 0), .16, hd, 'headlamp', seg=12); o.matrix_world = Matrix.Translation((-2.3, y, .75)); o.parent = e
    ST['beam'] = b = spot((-2.5, 0, 1.0), (-60, 6, 2.5), 1.6e6, (1, .84, .62), 62, .7, .2); b.parent = e
    # sky
    w = bpy.context.scene.world; nt = w.node_tree; nd = nt.nodes; bg = nd['Background']; tc = nd.new('ShaderNodeTexCoord'); sx = nd.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sx.inputs[0])
    cr = nd.new('ShaderNodeValToRGB'); nt.links.new(sx.outputs[2], cr.inputs[0]); el = cr.color_ramp.elements
    el[0].position = 0; el[1].position = 1
    ST['ramp'] = cr
    mp = nd.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (2.2, 2.2, 13); nt.links.new(tc.outputs['Generated'], mp.inputs[0]); no = nd.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 2.1; no.inputs['Detail'].default_value = 9; no.inputs['Roughness'].default_value = .62; nt.links.new(mp.outputs[0], no.inputs['Vector']); ST['cloud'] = mp
    def m(op, a, b=0.0):
        x = nd.new('ShaderNodeMath'); x.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            else: nt.links.new(v, x.inputs[i])
        return x.outputs[0]
    ST['fx'] = fx = nd.new('ShaderNodeValue'); ST['fp'] = fp = nd.new('ShaderNodeValue'); ST['fa'] = fa = nd.new('ShaderNodeValue')
    dx = m('MULTIPLY', m('SUBTRACT', sx.outputs[0], fx.outputs[0]), 4.2); dz = m('MULTIPLY', m('SUBTRACT', sx.outputs[2], .055), 9.0)
    gl = m('EXPONENT', m('MULTIPLY', m('ADD', m('MULTIPLY', dx, dx), m('MULTIPLY', dz, dz)), -1.0)); cl = m('POWER', m('MAXIMUM', m('SUBTRACT', no.outputs[0], .30), 0.0), 1.6)
    fl = m('MULTIPLY', m('MULTIPLY', gl, m('ADD', m('MULTIPLY', cl, 6.0), .10)), fp.outputs[0]); cc = nd.new('ShaderNodeCombineColor')
    for i, k in enumerate((.62, .80, 1.0)): nt.links.new(m('MULTIPLY', fl, k), cc.inputs[i])
    # thin cloud over the ordinary night too
    base = nd.new('ShaderNodeVectorMath'); base.operation = 'SCALE'; nt.links.new(cr.outputs[0], base.inputs[0]); nt.links.new(m('ADD', m('MULTIPLY', cl, 3.2), .55), base.inputs['Scale'])
    ad = nd.new('ShaderNodeVectorMath'); ad.operation = 'ADD'; nt.links.new(base.outputs[0], ad.inputs[0]); nt.links.new(cc.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], bg.inputs[0])
    night(); ST['cam'] = camera((0, 0, 1), (0, 100, 5), 30); ST['cam'].data.clip_end = 30000


def night():
    e = ST['ramp'].color_ramp.elements; e[0].color = (.0062, .0100, .0118, 1); e[1].color = (.0006, .0012, .0019, 1); e[1].position = .45


from s1num import ease, flash, lamp


def pose(t):
    k = ease(t, -2, T + 1.5)
    ST['cam'].matrix_world = Matrix.Identity(4); aim(ST['cam'], (-9.5 + 10.5 * k, -3.0 + 5.0 * k, .52 + 3.9 * k * k), (18 + 14 * k, 1200, 128 - 8 * k))
    ST['lamp'].data.energy = 5e6 * lamp(t) * 1.5; bpy.data.materials['lampred'].node_tree.nodes['Emission'].inputs[1].default_value = 900 * lamp(t)
    u = (t - 2.6) / 9.0; x = 560 - 700 * u; ST['car'].matrix_world = Matrix.Translation((x, B.y - SZ[1] / 2 - 62, float(ground(x, 1120)) + .1)); on = t > 2.6
    ST['beam'].data.energy = 1.6e6 if on else 0
    for o in ST['car'].children: o.hide_render = not on and o.type == 'MESH'
    ST['fx'].outputs[0].default_value = .16 if t < 8 else -.30; ST['fp'].outputs[0].default_value = flash(t) * .80; ST['cloud'].inputs['Location'].default_value = (t * .004, 0, 0)


def dawn(t):
    """The same place, first light."""
    pose(t); ST['fp'].outputs[0].default_value = 0; ST['beam'].data.energy = 0
    for o in ST['car'].children: o.hide_render = True
    el = ST['ramp'].color_ramp.elements; el[0].color = (.95, .46, .23, 1); el[1].color = (.055, .10, .19, 1); el[1].position = .42; e = el.new(.10); e.color = (.52, .36, .34, 1)
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = 1.5; l.color = (1, .56, .30); l.angle = .01; o = link(bpy.data.objects.new('sun', l)); aim(o, (0, 0, 0), (-.95, .22, -.075)); ST['lamp'].data.energy = 5e5
