"""Her head, as planes. cm; she faces -y, +x is her left, eye line z=0. Writes mesh/head.npz and mesh/hair.npz."""
import sys, time
import numpy as np
from sdf import *

# who: what makes each head its own
BASE = dict(jaw=0, chin=1.0, brow=0, nose=(0, 0, 0), nosew=1.0, lip=1.0, lidup=1.0, liddn=1.0, neck=0, hollow=0, wrinkle=1.0, bag=.10, female=True, beard=0, browz=0, seed=0, len=0)
WHO = {
    'her': dict(BASE, lidup=.50, liddn=.8, wrinkle=.8),
    'man': dict(BASE, jaw=.55, chin=1.22, brow=.38, nose=(.22, .10, -.05), nosew=1.18, lip=.62, lidup=.80, liddn=.8, neck=1.3, hollow=.25, wrinkle=1.0, bag=.13, female=False, beard=.75, browz=-.35, seed=5),
    'src': dict(BASE, jaw=.35, chin=1.1, brow=.25, nose=(0, -.05, 0), nosew=1.08, lip=.75, neck=1.0, wrinkle=.7, female=False, beard=.45, browz=-.2, seed=9),
}
K = dict(WHO['her'])

EYE = (3.12, -6.75, 0.0); ER = 1.2


def lids(x):
    """Upper and lower edge of the eye opening, against distance from the middle of the face."""
    t = np.clip((x - 1.72) / (4.72 - 1.72), 0, 1)
    up = -0.16 + 0.10 * t + K['lidup'] * 0.47 * (4 * t * (1 - t)) ** .62 * (1.06 - .22 * t)
    dn = -0.16 + 0.10 * t - K['liddn'] * 0.30 * (4 * t * (1 - t)) ** .75 * (.72 + .5 * t)
    return up, dn


def warp(p):
    """Nobody is symmetrical."""
    q = p.copy()
    q[:, 0] += .10 * gauss(p[:, 2] + 3.5, 2.5) + .08 * gauss(p[:, 2] + 9, 3)
    q[:, 2] += .09 * np.tanh(p[:, 0] / 2) * gauss(p[:, 2] - 2.2, 1.6) - .10 * np.tanh(p[:, 0] / 1.5) * gauss(p[:, 2] + 6.7, 1.2)
    return q


def face(p0):
    p = warp(p0); s = p.copy(); s[:, 0] = np.abs(p[:, 0]); x, y, z = s.T
    # skull
    d = ell(p, (0, 1.4, 3.7), (7.3, 8.9, 7.9))
    d = smin(d, ell(p, (0, -3.6, 4.6), (5.9, 4.9, 4.5)), 1.6)
    # middle of the face and the muzzle
    d = smin(d, ell(p, (0, -2.6, -3.0), (5.75, 6.0, 6.5)), 1.5)
    d = smin(d, ell(p, (0, -5.0, -6.6), (3.5, 4.2, 3.0)), 1.2)
    # jaw: corner, body, chin
    d = smin(d, cap(s, (5.2 + K['jaw'] * .7, 0.2, -2.0), (4.45 + K['jaw'], -0.7, -6.3 - K['jaw'] * .4), 1.2, 1.15), 1.9 - K['jaw'])
    d = smin(d, cap(s, (4.45 + K['jaw'], -0.9, -6.4 - K['jaw'] * .4), (1.3 * K['chin'], -6.7, -9.5), 1.1, .95), 2.0 - K['jaw'])
    d = smin(d, ell(p, (0, -7.2 - (K['chin'] - 1) * 1.2, -9.45), (1.55 * K['chin'], 1.7, 1.2 * K['chin'])), 1.2)
    # under the chin
    d = smin(d, cap(p, (0, -4.6, -9.0), (0, -1.0, -8.6), 2.0, 2.6), 1.6)
    # cheekbone and its arch
    d = smin(d, ell(rot(s, (4.7, -5.2, -2.1), 'z', -38), (4.55, -5.25, -2.15), (2.0, 1.45, 1.25)), 1.4)
    d = smin(d, cap(s, (5.45, -4.0, -1.9), (6.35, -0.4, -1.2), .75, .6), 1.6)
    # brow
    d = smin(d, cap(s, (1.3, -7.75 - K['brow'], 1.9 - K['brow'] * .8), (3.5, -7.2 - K['brow'], 2.35 - K['brow'] * 1.2), .70, .66), 1.2 - K['brow'] * .8)
    d = smin(d, cap(s, (3.5, -7.2, 2.35), (5.3, -5.2, 1.5), .66, .5), 1.2)
    # hollows: socket, temple, under the cheekbone
    d = smax(d, -ell(s, (3.0, -8.55, -.10), (1.75, 1.35, 1.15)), 1.0)
    d = smax(d, -ell(s, (1.75, -8.7, .25), (.75, .9, .9)), .8)
    d = smax(d, -ell(s, (8.0, -4.0, 2.7), (1.6, 2.6, 2.6)), 1.4)
    d = smax(d, -ell(rot(s, (5.7, -5.6, -5.6), 'x', -20), (6.75, -5.0, -5.3), (1.5 + K['hollow'], 2.2, 2.0)), 2.0 - K['hollow'])
    # lids over the eyeball
    lid = sph(s, EYE, ER + .20)
    d = smin(d, lid, .42)
    up, dn = lids(x)
    # the fold of the upper lid, heavy at the outer end
    fold = poly(s, spline([(1.75, -7.65, .28), (2.4, -8.02, .80), (3.3, -8.02, .92), (4.2, -7.45, .72), (4.95, -6.55, .15)], 16), [.14] * 8 + [.24] * 8)
    d = smin(d, fold, .55)
    # bag under the eye
    d = smin(d, poly(s, spline([(1.95, -7.75, -.75), (2.9, -8.0, -1.05), (3.9, -7.55, -.95), (4.6, -6.8, -.5)], 14), K['bag']), .60)
    # nose
    a, b, c = K['nose']; p = p / V(K['nosew'], 1, 1); s = s / V(K['nosew'], 1, 1)
    n = poly(p, spline([(0, -8.05, 1.1), (a * .3, -8.35 - b, 0.1), (a, -9.05 - b * 2.2, -1.2), (a * .7, -9.75 - b, -2.4), (0, -10.25, -3.45 + c)], 14), np.interp(np.linspace(0, 1, 14), [0, .25, .5, .75, 1], [.62, .56, .70, .66, .74]))
    d = smin(d, n, .75)
    d = smin(d, cap(s, (.55, -8.0, -1.2), (.95, -8.9, -3.5), .55, .62), .7)
    d = smin(d, ell(s, (.34, -10.42, -3.62), (.62, .62, .60)), .35)
    d = smin(d, ell(rot(s, (1.38, -8.95, -4.02), 'z', 22), (1.36, -8.95, -4.02), (.52, 1.0, .70)), .28)
    d = smin(d, cap(p, (0, -10.1, -4.05), (0, -8.9, -4.65), .30, .34), .3)
    d = smax(d, -ell(rot(s, (.78, -9.35, -4.6), 'z', 25), (.78, -9.40, -4.62), (.33, .72, .42)), .18)
    d = d + .13 * gauss(length((s - V(1.98, -8.5, -3.75)) * V(1, .5, .8)), .42)
    p = p * V(K['nosew'], 1, 1); s = s * V(K['nosew'], 1, 1)
    # mouth: two lips on the curve of the teeth
    ul = spline([(2.42, -7.75, -6.78), (1.6, -8.75, -6.50), (.75, -9.22, -6.22), (0, -9.28, -6.30), (-.75, -9.22, -6.22), (-1.6, -8.75, -6.50), (-2.42, -7.75, -6.78)], 25)
    ll = spline([(2.35, -7.72, -6.95), (1.5, -8.68, -7.18), (0, -9.08, -7.38), (-1.5, -8.68, -7.18), (-2.35, -7.72, -6.95)], 25)
    w = np.sin(np.linspace(0, np.pi, 25))
    d = smin(d, poly(p, ul, (.16 + .22 * w ** .7) * (.45 + .55 * K['lip'])), .30)
    d = smin(d, poly(p, ll, (.16 + .33 * w ** .8) * (.4 + .6 * K['lip'])), .32)
    seam = spline([(2.62, -7.6, -6.95), (1.6, -8.9, -6.74), (.7, -9.5, -6.66), (0, -9.6, -6.72), (-.7, -9.5, -6.66), (-1.6, -8.9, -6.74), (-2.62, -7.6, -6.95)], 25)
    d = d + .34 * gauss(np.maximum(poly(p, seam, 0.), 0), .17)
    d = d + .16 * gauss(length(s - V(2.75, -7.6, -7.0)), .45)
    d = d + .10 * gauss(length((p - V(0, -9.3, -5.35)) * V(1, .4, .45)), .30)          # philtrum
    d = d + .22 * gauss(length((p - V(0, -8.7, -8.45)) * V(.45, .5, 1.1)), .70)         # under the lower lip
    # what fifty years do
    wr = K['wrinkle']
    d = d + wr * .17 * line(s, [(1.95, -8.6, -4.0), (2.75, -8.0, -5.2), (3.25, -7.2, -6.6)], .30)
    d = d + wr * .13 * line(s, [(2.85, -7.4, -7.3), (3.0, -6.9, -8.4), (2.9, -6.5, -9.2)], .32)
    d = d - .16 * gauss(length((s - V(3.9, -5.7, -8.4)) * V(.8, .8, .9)), .9)              # the start of a jowl
    d = d + .10 * line(s, [(2.1, -8.0, -1.35), (3.1, -8.1, -1.85), (4.1, -7.4, -2.0)], .30)
    for a, b in (((5.05, -6.2, -.1), (6.1, -4.9, .3)), ((5.05, -6.2, -.35), (6.15, -4.9, -.5)), ((4.95, -6.3, -.6), (5.9, -5.2, -1.2))):
        d = d + .045 * line(s, [a, tuple((np.array(a) + b) / 2 + (0, -.1, 0)), b], .11, 6)
    for zz, a in ((3.7, .055), (4.7, .06), (5.6, .045)):
        d = d + wr * a * gauss(z - zz - .22 * np.cos(x * .75) - .08 * vnoise(p[:, :1] * 1.3, int(zz * 9)), .16) * (y < -3) * np.clip(1.25 - x / 4.6, 0, 1)
    d = d + .09 * line(s, [(.42, -8.9, 1.1), (.50, -8.8, 2.4)], .16, 6)
    # neck
    nk = cap(p * V(1, .92, 1), (0, 2.6, -7.5), (0, 4.8, -20), 3.9 + K['neck'], 4.3 + K['neck'] * 1.25)
    nk = smin(nk, cap(s, (5.4, 3.0, -2.6), (1.3, .7 - K['neck'] * .9, -19.5), 1.0 + K['neck'] * .2, .75), 1.8)
    nk = smin(nk, ell(p, (0, -.3 - K['neck'] * 1.25, -13.2), (1.3, 1.1 + K['neck'] * .25, 2.0)), 1.6 - K['neck'] * .5)
    nk = nk + (.05 * gauss(z + 12.9 - .05 * x * x, .16) + .05 * gauss(z + 15.3 - .06 * x * x, .18)) * (y < 1.5)
    d = smin(d, nk, 1.5)
    # ear
    e = rot(s, (7.0, .8, -1.2), 'z', 22); e = rot(e, (7.0, .8, -1.2), 'x', -12)
    ear = ell(e, (7.2, 1.0, -1.2), (.5, 1.55, 2.6))
    ear = smax(ear, -ell(e, (7.8, .75, -1.0), (.55, .95, 1.7)), .3)
    d = smin(d, ear, .4)
    # cut the opening of the eye, then the room for the eyeball
    dy = y + 6.4
    cut = np.maximum(np.maximum(z - up, dn - z) * .9, dy)
    d = smax(d, -cut, .07)
    d = np.maximum(d, -sph(s, EYE, ER + .015))
    return d


# ---------- hair: swept back from the brow to a loose knot low on the neck
AX = V(0, 11.0, -3.6) - V(0, -9.0, 5.0); AX = AX / length(AX); AC = V(0, 1.0, .7)
_u = np.cross(AX, V(1, 0, 0)); _u = _u / length(_u)


def strands(p):
    q = p - AC; t = q @ AX
    a = np.arctan2(q[:, 0], q @ -_u)
    return a, t


def hairline(p):
    """Negative where hair may grow."""
    x, z = np.abs(p[:, 0]), p[:, 2]
    f = np.interp(z, [-9, -4.5, -2.6, -.8, 1.2, 3.0, 4.6, 5.8, 6.7, 7.4, 13], [6.0, 4.6, 1.5, -.9, -2.6, -3.3, -4.6, -6.0, -8.6, -12, -14]).astype(F)
    f = f + .35 * vnoise(p * 1.6, 4) + .25 * np.cos(p[:, 0] * .9 + .6)
    return f - p[:, 1]


def hair(p):
    a, t = strands(p)
    w = a * 9 + .9 * vnoise(np.stack([a * 3, t * .22], 1), 3)
    fine = smooth(t, -9.5, -4.0)
    g = .20 * vnoise(np.stack([w, t * .10], 1), 1) + fine * .12 * vnoise(np.stack([w * 3.1, t * .16], 1), 2) + fine * .05 * vnoise(np.stack([w * 6, t * .2], 1), 6)
    d = ell(p, (.25, 1.9, 4.2), (8.15, 9.55, 8.45))
    d = smin(d, ell(p, (-.9, -1.6, 7.6), (6.0, 5.6, 4.6)), 1.5)                         # lift over the brow
    s = p.copy(); s[:, 0] = np.abs(p[:, 0])
    d = smin(d, ell(s, (6.1, 2.9, -.2), (2.75, 5.0, 4.0)), 1.6)                         # over the tops of the ears
    d = smin(d, ell(p, (0, 7.2, -3.5), (5.6, 4.4, 4.2)), 1.5)
    d = smax(d + g, hairline(p) * .75, .55)
    k = p - V(.4, 12.2, -3.4); r = np.arctan2(k[:, 0], k[:, 2])
    sw = r * 2 + length(k[:, [0, 2]]) * 2.1
    bun = ell(p, (.4, 12.0, -3.4), (3.7, 2.7, 3.3)) + .32 * vnoise(np.stack([np.cos(sw) * 2.2, np.sin(sw) * 2.2], 1), 8) + .10 * np.sin(sw * 5)
    return smin(d, bun, .5)


def tint(v, n):
    """Skin: colour laid on like a painter's first pass."""
    p = warp(v); s = p.copy(); s[:, 0] = np.abs(p[:, 0]); x, y, z = s.T
    c = np.tile(V(.56, .345, .245), (len(v), 1))
    def lay(m, col, a): c[:] = c + (V(*col) - c) * np.clip(m * a, 0, 1)[:, None]
    lay(gauss(length((s - V(4.3, -6.8, -2.9)) * V(.7, .5, .9)), 1.7), (.60, .25, .19), .55)
    lay(gauss(length((p - V(0, -10.6, -3.7)) * V(.7, .5, .8)), 1.1), (.60, .24, .18), .55)
    lay(gauss(length((s - V(3.0, -8.0, -1.1)) * V(.6, .5, 1.1)), .75), (.33, .20, .20), .65)
    lay(gauss(length((s - V(2.0, -8.0, .2)) * V(.8, .5, .8)), .8), (.34, .19, .16), .5)
    lay(gauss(length((s - V(3.2, -8.0, .9)) * V(.55, .4, 1.3)), .7), (.36, .20, .16), .5)
    lay(np.clip(-(z + 9) / 6, 0, 1), (.50, .32, .23), .5)
    ul = [(2.35, -7.8, -6.80), (1.6, -8.95, -6.48), (.6, -9.6, -6.28), (0, -9.65, -6.36), (-.6, -9.6, -6.28), (-1.6, -8.95, -6.48), (-2.35, -7.8, -6.80)]
    ll = [(2.2, -7.9, -6.98), (1.4, -8.95, -7.18), (0, -9.45, -7.34), (-1.4, -8.95, -7.18), (-2.2, -7.9, -6.98)]
    lay(np.clip(1.5 * line(p, ul, .30, 25), 0, 1), (.36, .115, .10) if K['female'] else (.40, .20, .16), .85 if K['female'] else .5)
    lay(np.clip(1.5 * line(p, ll, .38, 25), 0, 1), (.42, .15, .125) if K['female'] else (.42, .21, .17), .8 if K['female'] else .5)
    lay(line(p, [(2.55, -7.65, -6.95), (1.6, -8.9, -6.74), (.7, -9.5, -6.66), (0, -9.6, -6.72), (-.7, -9.5, -6.66), (-1.6, -8.9, -6.74), (-2.55, -7.65, -6.95)], .12, 25), (.10, .025, .025), .9)
    if K['beard']:
        m = smooth(-z, 4.6, 6.4) * smooth(-y, -1.5, 1.5) * smooth(z, -12.5, -10.5) * smooth(x * 1.1 - z * .55 - 3.0, -.6, 1.2)
        m = np.maximum(m, gauss(z + 5.6, .55) * (x < 2.6) * (y < -7)) * (1 - gauss(length((p - V(0, -9.3, -6.8)) * V(.42, .5, 1.3)), .85))
        lay(m * (.75 + .4 * vnoise(v * 7, 31)), (.075, .060, .055), K['beard'])
    # brows: combed streaks, thinner at the tail
    up = np.interp(x, [1.15, 2.2, 3.6, 4.9, 5.7], [1.95, 2.45, 2.90, 2.55, 1.85]) + K['browz']; wd = np.interp(x, [1.1, 1.8, 3.6, 5.7], [.22, .27, .20, .06]) * (1.0 if K['female'] else 1.45)
    m = gauss(z - up, wd) * smooth(x, .95, 1.5) * smooth(-x, -5.9, -5.2) * (y < -4)
    comb = .8 + .35 * vnoise(np.stack([(x * 1.0 - (z - up) * 1.4) * 4.0, z * .8], 1), 5)
    lay(np.clip(m * 1.35, 0, 1) * np.clip(comb, .15, 1), (.045, .030, .024), .95)
    # the dark of the lashes along both edges
    uz, dz = lids(x); inside = (x > 1.7) & (x < 4.95) & (y < -6.6)
    lay(gauss(np.maximum(z - uz, 0), .11) * inside * (z > uz - .1), (.025, .016, .014), .95)
    lay(gauss(np.maximum(dz - z, 0), .06) * inside * (z < dz + .05), (.16, .07, .06), .7)
    c *= (1 + .05 * vnoise(v * 1.3, 11) + .04 * vnoise(v * 4, 12))[:, None]
    return np.clip(c, .004, 1)
def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def crop(p):
    """Short hair, pushed back, thin at the temples."""
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; a, t = strands(p)
    top = smooth(z, 3.5, 8.5); d = ell(p, (0, 1.4, 3.9), (7.55, 9.15, 8.15)) - .15 - .95 * top - .5 * top * smooth(-y, 0, 6)
    w = a * 7 + .8 * vnoise(p * .5, 3)
    d = d + top * (.42 * vnoise(np.stack([w, t * .25], 1), 1) + .22 * vnoise(np.stack([w * 2.7, t * .35], 1), 2)) + .07 * vnoise(p * V(3, 3, 1.4), 5)
    f = np.interp(z, [-9, -4.6, -3.2, -1.6, .5, 2.6, 4.0, 5.4, 6.4, 7.3, 13], [5.5, 4.5, 2.2, .2, -1.6, -2.3, -2.6, -2.9, -5.4, -8.2, -14]).astype(F)
    f = np.where(x < 3.4, f - 1.2 * smooth(z, 5, 6.5), f) + .4 * vnoise(p * 1.9, 4)
    ear = ell(p * V(1, 1, 1), (np.sign(1), .9, -1.0), (99, 2.1, 2.7))
    return smax(smax(d, (f - y) * .75, .4), -np.maximum(ear, 5.5 - x), .3)


def loose():
    """Strands that got away: a lock down each temple, wisps along the hairline and at the nape."""
    g = np.random.default_rng(7); P, R, C = [], [], []
    def add(pts, r, grey):
        c = spline(pts, 22); P.append(c); R.append(r * np.linspace(1, .25, 22) ** .7)
        C.append(V(.030, .020, .016) + grey * V(.13, .12, .115))
    def push(q):
        """Keep a point just outside the skin."""
        for _ in range(4):
            d = face(q[None].astype(F))[0]
            if d > .18: break
            q = q + np.array([np.sign(q[0]) * .5, -.6, 0]) * min(.6, .25 - d)
        return q
    for side, n, dx in ((-1, 15, 0), (1, 11, .3)):
        for i in range(n):
            j = g.normal(0, 1, 3) * (.35, .3, .3); a = g.random()
            pts = [(side * (4.0 + dx), -3.9, 6.9), (side * 6.3, -5.0, 5.0), (side * 7.35, -4.9, 2.2), (side * 7.3, -4.2 - .5 * a, -1.2), (side * 6.9, -3.2 - .8 * a, -4.4), (side * (6.1 - .4 * a), -2.6 - 1.6 * a, -6.6 - 1.6 * a), (side * (5.9 + .5 * a), -3.4 - 2.2 * a, -7.8 - 2.6 * a)]
            add([push(np.array(q) + j * (.15 + .16 * k)) for k, q in enumerate(pts)], g.uniform(.05, .13), g.random() ** 2)
    for i in range(90):
        x = g.uniform(-6.3, 6.3); z = np.interp(abs(x), [0, 3, 5, 6.4], [6.9, 6.4, 5.2, 3.2]) + g.normal(0, .25)
        y = -np.interp(abs(x), [0, 3, 5, 6.4], [6.7, 5.9, 4.3, 2.8]); l = g.uniform(.8, 2.6)
        up = np.array([x * .10 + g.normal(0, .35), .75, .75])
        p0 = np.array([x, y - .5, z - .5]); add([p0, p0 + up * l * .4 + (0, -.15, .35), p0 + up * l + (g.normal(0, .3), .2, .5)], g.uniform(.02, .04), g.random())
    for i in range(40):
        x = g.uniform(-3.5, 3.5); p0 = np.array([x, 9.8, -6.6]); l = g.uniform(1.5, 5)
        add([p0, p0 + (g.normal(0, .4), -.6, -l * .5), p0 + (g.normal(0, .9), -1.0 + g.normal(0, .6), -l)], g.uniform(.02, .05), g.random() * .5)
    np.savez('mesh/loose.npz', p=np.array(P), r=np.array(R), c=np.array(C))


def make(who, h):
    K.clear(); K.update(WHO[who]); t0 = time.time()
    v, f = mesh(face, (-9.5, -13, -20), (9.5, 12, 13), h)
    np.savez(f'mesh/{who}-head.npz', v=v, f=f, c=tint(v, None))
    v, f = mesh(hair if K['female'] else crop, (-10, -12, -12), (10, 16.5, 15), h * 1.1)
    a, t = strands(v); g = .6 if K['female'] else .35
    grey = smooth(vnoise(np.stack([a * 13, t * .1], 1), 21) + .9 * gauss(np.abs(v[:, 0]) - 6.5, 1.6) * smooth(-v[:, 1], -3.5, 1.5), .25, .8)
    c = V(.030, .020, .016) + grey[:, None] * V(.20, .185, .175) * g
    c = c * (1 + .3 * vnoise(np.stack([a * 40, t * .15], 1), 22))[:, None]
    np.savez(f'mesh/{who}-hair.npz', v=v, f=f, c=np.clip(c, .003, 1))
    if K['female']: loose()
    print(who, len(v), round(time.time() - t0, 1))


if __name__ == "__main__":
    h = float(sys.argv[1]) if len(sys.argv) > 1 else .13
    for w in sys.argv[2:] or WHO: make(w, h)
