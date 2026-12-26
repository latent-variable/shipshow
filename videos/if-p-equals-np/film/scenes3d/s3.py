"""The mining hall: rows of machines, nobody there. Three lights, coded red, green and blue, for the ink pass to read apart."""
from bl import *
import s3num as q
INFO = dict(led=q.LED); ST = {}


def grid(name, base_v, base_f, at, flip, mat, tag, uv=None):
    n, k = len(at), len(base_v); v = np.repeat(base_v[None], n, 0).copy(); v[:, :, 0] *= flip[:, None]; v += at[:, None, :]
    f = [tuple(a) for a in base_f]; F_ = np.array(f); fl = np.where(flip[:, None, None] > 0, F_[None], F_[None][:, :, ::-1]) + (np.arange(n) * k)[:, None, None]
    o = raw(name, v.reshape(-1, 3), fl.reshape(-1, F_.shape[1]), mat, tag, smooth=False)
    if uv is not None:
        a = o.data.attributes.new('m', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.tile(uv, (n, 1)).astype(np.float32).ravel())
    return o


def cube(x0, x1, y0, y1, z0, z1):
    v = np.array([(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], np.float32); return v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


def build():
    g = np.random.default_rng(2); P, s = q.M[:, :3], q.M[:, 3]; grey = mat('grey', (.5, .5, .5), .7); dk = mat('dk', (.22, .22, .22), .6); black = mat('bk', (.02, .02, .02), .9)
    v, f = cube(-.36, 0, -.125, .125, -.15, .15); grid('Machines', v, f, P, s, grey, 'machine')
    # a round mouth with a turning fan in it
    n = 36; a = np.arange(n) * 2 * np.pi / n; R = .098
    ring = np.array([(.004, r * math.cos(t) - .014, r * math.sin(t) - .02) for r in (R, R * 1.13) for t in a] + [(.016, r * math.cos(t) - .014, r * math.sin(t) - .02) for r in (R, R * 1.13) for t in a], np.float32)
    grid('Rims', ring, [(i, (i + 1) % n, n + (i + 1) % n, n + i)[::-1] for i in range(0)] + [(2 * n + i, 3 * n + i, 3 * n + (i + 1) % n, 2 * n + (i + 1) % n) for i in range(n)] + [(n + i, n + (i + 1) % n, 3 * n + (i + 1) % n, 3 * n + i)[::-1] for i in range(n)], P, s, dk, 'rim')
    dv = np.array([(.006, r * math.cos(t) - .014, r * math.sin(t) - .02) for r in (.001, R) for t in a], np.float32); uv = np.array([(math.cos(t) * r / R, math.sin(t) * r / R, 0) for r in (.001, R) for t in a])
    k = N('fan'); at = k.n('Attribute', attribute_name='m'); sx = k.n('SeparateXYZ'); k.l(at.outputs['Vector'], sx.inputs[0]); ph = k.n('Value'); ST['ph'] = ph
    r_ = k.n('VectorMath', operation='LENGTH'); k.l(at.outputs['Vector'], r_.inputs[0]); an = k.math('ADD', k.math('MULTIPLY', k.math('ARCTAN2', sx.outputs[1], sx.outputs[0]), 5 / 6.28318), k.math('ADD', k.math('MULTIPLY', r_.outputs['Value'], .55), ph.outputs[0]))
    bl_ = k.math('MULTIPLY', k.math('LESS_THAN', k.math('FRACT', an), .52), k.math('GREATER_THAN', r_.outputs['Value'], .26)); hub = k.math('LESS_THAN', r_.outputs['Value'], .24); al = k.math('ADD', k.math('MULTIPLY', k.math('MAXIMUM', bl_, hub), .55), .015)
    cc = k.n('CombineColor'); [k.l(al, cc.inputs[i]) for i in range(3)]; k.l(cc.outputs[0], k.b.inputs['Base Color'])
    grid('Fans', dv, [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], P, s, k.m, 'fan', uv)
    # shelves
    V, F_, o = [], [], 0; y1 = 1 + q.NY * q.PITCH
    def add(*c):
        nonlocal o
        v, f = cube(*c); V.append(v); F_.extend([tuple(o + i for i in q_) for q_ in f]); o += 8
    for r in q.ROWS:
        segs = [(max(.8, k * q.GAP + q.GAP / 2 + .62 - .1), min(y1, (k + 1) * q.GAP + q.GAP / 2 - .62 + .1)) for k in range(-1, 5)]
        for a_, b_ in segs:
            if b_ <= a_: continue
            for l in range(q.LEV + 1): add(r - .46, r + .46, a_, b_, .20 + l * .47 - .02, .20 + l * .47)
            for y in np.arange(a_, b_ + .01, (b_ - a_) / max(1, round((b_ - a_) / 2.0))):
                for x in (-.46, .43): add(r + x, r + x + .035, y - .02, y + .02, 0, 2.66)
    raw('Shelves', np.concatenate(V), np.array(F_), dk, 'shelf', smooth=False)
    # cables: from every machine's top corner into a tray, badly
    C = []
    for i in g.choice(len(P), 2600, replace=False):
        x, y, z = P[i]; sd = s[i]; y2 = y + g.normal(0, .5); drop = g.uniform(.05, .3); z2 = z + .47 if z < 2 else 2.75; t = np.linspace(0, 1, 9)
        C.append((np.stack([x + sd * (.01 + .05 * np.sin(np.pi * t) * g.uniform(.4, 1.6)), y - .09 + (y2 - y) * t, z + .13 + (z2 - z - .13) * t ** 2 - drop * np.sin(np.pi * t)], 1), g.uniform(.004, .008)))
    for r in q.ROWS:
        for j in range(9): t = np.linspace(.8, y1, 60); C.append((np.stack([r + g.normal(0, .16) + .06 * np.sin(t * g.uniform(.5, 1.4) + j), t, 2.74 + .05 * np.sin(t * g.uniform(1, 2.4) + j * 2) + j * .012], 1), g.uniform(.012, .026)))
    tubes('Cables', C, mat('cable', (.05, .05, .05), .5), 'cable', 6)
    # the shed
    fl = mat('fl', (.35, .35, .35), .22, vary=.10, bscale=3); raw('Floor', [(-40, -20, 0), (50, -20, 0), (50, 60, 0), (-40, 60, 0)], [(0, 1, 2, 3)], fl, 'floor', smooth=False)
    for x in (-19, 21): box('Wall', (x, 20, 5), (.3, 70, 10), grey, 'wall')
    for y in np.arange(-6, 52, 5.0): box('Truss', (1, y, 7.6), (42, .22, .35), dk, 'truss'); box('Truss low', (1, y, 6.8), (42, .12, .12), dk, 'truss')
    # lights: red channel = cold from the far door; green = amber through the cross aisles; blue = a little from above
    area((1, 52, 5.0), (1, 0, 1.0), (30, 7), 26000, (1, 0, 0)); area((1, -14, 7), (1, 30, 0), (24, 5), 2400, (1, 0, 0))
    for k_ in range(5): area((-17.5, k_ * q.GAP + q.GAP / 2, 1.9), (10, k_ * q.GAP + q.GAP / 2 + .0, 1.0), (.5, 2.6), 900, (0, 1, 0), 40)
    for y in (4, 16, 28, 40): area((1, y, 9.5), (1, y, 0), (24, 5), 1500, (0, 0, 1))
    ST['cam'] = camera((0, 0, 1), (0, 10, 1), 20); ST['cam'].data.clip_start = .02


def pose(t):
    c = ST['cam']; c.matrix_world = Matrix(); ST['ph'].outputs[0].default_value = t * 2.9; aisle = (q.ROWS[5] + q.ROWS[6]) / 2
    if q.shot(t) == 0:
        k = t / q.CUT1; y = -1.5 + 27 * (k ** 1.7); wob = .02 * math.sin(t * 23)
        c.data.lens = 17 - 2.5 * k; aim(c, (aisle - .30 + .35 * k + wob, y, .16 + 1.05 * q.ease(t, .5, 2.7)), (aisle + .15 - .1 * k, y + 9, 1.15 - .1 * k), roll=-4 + 26 * q.ease(t, .9, 2.7))
    elif q.shot(t) == 1:
        h = q.LED[q.HERO]; u = (t - q.CUT1) / (q.CUT2 - q.CUT1 - .45); e = min(1, u); e = 1 - (1 - e) ** 2.4; z = q.ease(t, 4.30, 4.62); x = q.ROWS[5] + .44
        y = h[1] - 13 * (1 - e); d = 1.02 - .60 * z; c.data.lens = 24 + 16 * z
        aim(c, (x + d, y - .55 + .52 * z, 1.12 + .02 + (h[2] - 1.12) * z - .02), (x, y + .10 - .06 * z, 1.30 + (h[2] - 1.33) * z), roll=9 - 9 * z)
    else:
        h = q.LED[q.LAST]; u = min(1, (t - q.CUT2) / 1.75); e = 1 - (1 - u) ** 3; dr = (t - q.CUT2) * .12
        c.data.lens = 24; aim(c, (h[0] + .55 + .22 * e, h[1] - .7 - 5.2 * e - dr, h[2] + .10 + .95 * e), (h[0] + .02 + .66 * e, h[1] + 3.6 * e, h[2] - .05 - 1.0 * e), roll=-14 + 24 * e)
