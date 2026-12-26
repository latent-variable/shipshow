"""Inside the archive. One bank of racks, then all of them. Metres, aisle along +y."""
from bl import *
import s5num as q
ST = {}; U = 21; H0 = .10; PU = .0985
INFO = {}; DATA = False
HX, HY, HU = q.AIS / 2, 9 * q.W_ + .5 * q.W_, 12              # the first light: which rack, which unit
RED = Vector((HX - .008, HY - .205, H0 + HU * PU + .062)); INFO['lamp'] = np.array(RED)


def many(name, parts, mat, tag, attr=None):
    """parts: array (n, 6) of boxes x0 x1 y0 y1 z0 z1."""
    b = np.asarray(parts, np.float32); n = len(b); v = np.stack([np.stack([b[:, i], b[:, j], b[:, k]], -1) for k in (4, 5) for i, j in ((0, 2), (1, 2), (1, 3), (0, 3))], 1)
    f = (np.array([(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])[None] + (np.arange(n) * 8)[:, None, None]).reshape(-1, 4)
    o = raw(name, v.reshape(-1, 3), f, mat, tag, smooth=False)
    if attr is not None: a = o.data.attributes.new('on', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.repeat(attr, 8).astype(np.float32))
    return o


def build():
    g = np.random.default_rng(3); dark = mat('rack', (.026, .028, .030), .34, .55, vary=.08, bscale=9); face = mat('unit', (.040, .043, .046), .30, .7, vary=.10, bscale=25); blk = mat('hole', (.004, .004, .004), .9)
    frame, unit, hole, hand, led, ph, tops, tp = [], [], [], [], [], [], [], []
    for r, xc in enumerate(q.ROWX):
        for s in (-1, 1):
            near = abs(xc + s * .55) < 1.0; xf = xc + s * .55; X = lambda a, b: (min(xf + s * a, xf + s * b), max(xf + s * a, xf + s * b))
            for i in range(q.NR if near else 74):
                y0 = i * q.W_; frame += [(*X(-.55, 0), y0, y0 + .030, 0, 2.24), (*X(-.55, 0), y0, y0 + q.W_, 2.16, 2.24), (*X(-.55, 0), y0, y0 + q.W_, 0, .09)]
                if not near: unit.append((*X(-.5, -.03), y0 + .03, y0 + q.W_, .09, 2.16))
                for u in range(U):
                    z = H0 + u * PU
                    if near and i < 60:
                        d = -.028 + (.006 * g.random()); unit.append((*X(-.5, d), y0 + .034, y0 + q.W_ - .006, z, z + PU - .007))
                        if i < 34:
                            for k in range(4): hole.append((*X(d, d + .0012), y0 + .075 + k * .118, y0 + .075 + k * .118 + .104, z + .018, z + PU - .030))
                            for yy in (.045, .565): hand.append((*X(d, d + .020), y0 + yy, y0 + yy + .010, z + .012, z + PU - .020))
                    elif near: unit.append((*X(-.5, -.03), y0 + .034, y0 + q.W_ - .006, z, z + PU - .007))
                    yl = y0 + .10 + (.20 if (u * 7 + i * 3) % 5 == 0 else 0)
                    me = near and s == -1 and xc > 0 and i == 9 and u == HU
                    if me: continue
                    led.append((*X(-.024, -.014), yl, yl + (.030 if near else .055), z + .055, z + .062 if near else z + .068))
                    # when it goes: outward from the first one, down its own bank, then every bank
                    dy = abs((i + .5) * q.W_ - HY); jit = g.random()
                    if near and xc > 0 and s == -1: t0 = 3.95 + (1 - (1 - min(dy / 48, 1)) ** .6) * 1.7 + abs(u - HU) * .012 + jit * .08
                    elif near: t0 = 4.75 + (1 - (1 - min(dy / 48, 1)) ** .6) * 1.25 + jit * .10
                    else: t0 = 6.95 + 2.1 * (math.hypot(xc - HX, (i + .5) * q.W_ - HY - 14) / 38) ** .85 + jit * .16
                    ph.append(t0)
                    if u == 0:
                        tops.append((*X(-.050, -.012), y0 + .04, y0 + q.W_ - .02, 2.243, 2.247)); tp.append(max(t0, 6.8) if not near else 6.75 + 1.1 * (abs((i + .5) * q.W_ - HY) / 48) + jit * .1)
    many('Racks', frame, dark, 'rack'); many('Units', unit, face, 'rack'); many('Holes', hole, blk, 'rack'); many('Handles', hand, dark, 'rack')
    k = N('led'); k.t.nodes.remove(k.b); at = k.n('Attribute', attribute_name='on'); tv = k.n('Value'); ST['t'] = tv; e = k.n('Emission'); e.inputs[0].default_value = (.90, .96, 1.0, 1)
    age = k.math('SUBTRACT', tv.outputs[0], at.outputs['Fac']); on = k.math('GREATER_THAN', age, 0.0); pop = k.math('ADD', 1.0, k.math('MULTIPLY', 3.0, k.math('EXPONENT', k.math('MULTIPLY', k.math('MAXIMUM', age, 0.0), -9.0)))); ST['gain'] = k.n('Value'); k.l(k.math('MULTIPLY', k.math('MULTIPLY', on, pop), ST['gain'].outputs[0]), e.inputs[1]); k.l(e.outputs[0], k.out.inputs[0])
    many('Lights', led, k.m, 'led', np.array(ph)); ST['tops'] = many('Tops', tops, k.m, 'led', np.array(tp))
    ST['one'] = emis('one', (1, .02, .01), 60); box('The light', RED, (.008, .011, .011), ST['one'], 'led', .002); ST['pt'] = point(RED + Vector((-.02, 0, 0)), .05, (1, .03, .015), .004)
    # floor of steel tiles, with a dull shine; ceiling, trays, pipes
    k = N('floor'); tc = k.n('TexCoord'); br = k.n('TexBrick'); br.offset = 0; k.l(tc.outputs['Object'], br.inputs[0])
    for n, v in (('Scale', 1.0), ('Mortar Size', .0035), ('Brick Width', .6), ('Row Height', .6)): br.inputs[n].default_value = v
    br.inputs['Color1'].default_value = (.060, .062, .064, 1); br.inputs['Color2'].default_value = (.050, .052, .055, 1); br.inputs['Mortar'].default_value = (.004, .004, .004, 1); k.l(br.outputs[0], k.b.inputs['Base Color'])
    no = k.n('TexNoise', Scale=2.2, Detail=6.0); k.l(tc.outputs['Object'], no.inputs['Vector']); mr = k.n('MapRange'); mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[3].default_value, mr.inputs[4].default_value = .3, .7, .10, .26; k.l(no.outputs[0], mr.inputs[0]); k.l(mr.outputs[0], k.b.inputs['Roughness'])
    raw('Floor', [(-40, -12, 0), (40, -12, 0), (40, 80, 0), (-40, 80, 0)], [(0, 1, 2, 3)], k.m, 'floor', smooth=False)
    con = mat('con', (.05, .052, .055), .8); ST['ceil'] = raw('Ceiling', [(-40, -12, 7), (40, -12, 7), (40, 80, 7), (-40, 80, 7)], [(3, 2, 1, 0)], con, 'rack', smooth=False)
    many('Trays', [(x - .22, x + .22, -2, 62, 2.62, 2.68) for x in q.ROWX], dark, 'rack'); ST['beams'] = many('Beams', [(-26, 26, y, y + .25, 6.2, 6.7) for y in np.arange(-2, 62, 6)], dark, 'rack')
    C = [([(x + dx, -2, 2.72), (x + dx + g.normal(0, .02), 20, 2.72), (x + dx, 60, 2.72)], .016) for x in q.ROWX for dx in np.linspace(-.16, .16, 6)] + [([(x, -4, 4.6), (x, 64, 4.6)], .16) for x in np.arange(-22, 23, 5.3)]
    ST['pipes'] = tubes('Pipes', C, dark, 'rack', 10)
    ST['fill'] = area((0, 62, 3.0), (0, 0, 1.0), (3, 2.4), 55, (.45, .75, .85)); ST['side'] = area((-.6, HY - 2.6, 2.4), RED, (.25, .5), 1.3, (.55, .80, .90)); ST['up'] = area((0, 30, 6.8), (0, 30, 0), (40, 60), 130, (.35, .60, .72))
    ST['cam'] = camera((0, 0, 1), (0, 10, 1), 30, f=2.0, focus=(0, 5, 1)); ST['cam'].data.clip_start = .01


def pose(t):
    c = ST['cam']; c.matrix_world = Matrix(); ST['t'].outputs[0].default_value = t; e = ST['one'].node_tree.nodes['Emission']; w = t > q.ONE
    e.inputs[0].default_value = (.92, .97, 1, 1) if w else (1, .02, .01, 1); e.inputs[1].default_value = (60 if ((t * .8) % 1) < .62 or t > 2.0 else 4) if not w else 70 * (1 + 4 * math.exp(-(t - q.ONE) * 7))
    ST['pt'].data.color = (.9, .96, 1) if w else (1, .03, .015); ST['pt'].data.energy = .05 * e.inputs[1].default_value / 60 * (1.8 if w else 1)
    d = c.data.dof
    if t < q.CUT1:
        k = q.ease(t, -1.5, q.CUT1 + .6); at = RED + Vector((-.62 + .30 * k, -.92 + .42 * k, .16 - .10 * k)); aim(c, at, RED + Vector((0, .16 - .10 * k, -.018)), roll=3); c.data.lens = 50; d.aperture_fstop = 1.8; d.focus_distance = (RED - at).length
        ST['gain'].outputs[0].default_value = 9
    elif t < q.CUT2:
        k = q.ease(t, q.CUT1 - 1, q.CUT2 + .3); at = Vector((-.10, .6 + 3.0 * k, .10 + .10 * k)); aim(c, at, (0, 40, 1.36), roll=0); c.data.lens = 21; d.aperture_fstop = 11; d.focus_distance = 7; ST['gain'].outputs[0].default_value = 15
    else:
        u = min(1, (t - q.CUT2) / 3.8); k = 1 - (1 - u) ** 2.2; at = Vector((HX - 1.2 * (1 - k), HY + 1.0 + 13 * k, 7.5 + 37 * k)); aim(c, at, at + Vector((.10 - .10 * k, .55 * (1 - k) + .12, -1)), roll=0); c.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(math.radians(-24 + 40 * k), 4, 'Z') @ Matrix.Translation(-at) @ c.matrix_world
        c.data.lens = 26; d.aperture_fstop = 22; d.focus_distance = 20; ST['gain'].outputs[0].default_value = 11
    ST['side'].hide_render = t >= q.CUT1
    up_ = t >= q.CUT2; ST['tops'].hide_render = not up_
    for n in ('ceil', 'beams', 'pipes'): ST[n].hide_render = up_
    ST['up'].hide_render = up_
