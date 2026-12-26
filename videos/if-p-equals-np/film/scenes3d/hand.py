"""Her left hand. cm; wrist at 0, fingers along +x, back of the hand +z, thumb towards -y. Poses go to mesh/hand-NAME.npz."""
import sys, json
from sdf import *
D = np.radians
#        mcp position          lengths           fan
FING = [((8.5, -2.75, .25), (4.3, 2.5, 2.0), -.09), ((8.9, -.85, .45), (4.8, 2.9, 2.1), -.02), ((8.4, 1.0, .30), (4.4, 2.7, 2.1), .05), ((7.6, 2.65, -.10), (3.4, 2.0, 1.8), .13)]
POSES = {  # flexion of the three joints of each finger, and of the thumb (in, down)
    'enter': dict(f=[(20, 26, 10), (10, 30, 18), (7, 34, 20), (0, 32, 20)], th=(.55, .55), fan=1.0),
    'rest': dict(f=[(12, 24, 12), (14, 28, 14), (18, 30, 16), (20, 30, 16)], th=(.35, .35), fan=1.3),
    'grip': dict(f=[(38, 42, 22), (40, 44, 22), (42, 46, 24), (44, 46, 24)], th=(.9, .8), fan=.6),
}


def bones(pose):
    out = []
    for (b, L, fan), fl in zip(FING, pose['f']):
        p = np.array(b); a = 0; js = [p.copy()]; ds = []
        for l, x in zip(L, fl):
            a += D(x); f = fan * pose['fan']; d = np.array([np.cos(a), f * np.cos(a), -np.sin(a)]); d /= np.linalg.norm(d)
            ds.append(d); p = p + d * l; js.append(p.copy())
        out.append((js, ds))
    i, dn = pose['th']
    p = np.array([1.9, -1.9, -.7]); t = [p]
    for l, d in ((4.0, (.72, -.72 + .25 * i, -.10 - .35 * dn)), (3.2, (.90, -.42 + .45 * i, -.12 - .40 * dn)), (2.6, (.96, -.22 + .55 * i, -.05 - .30 * dn))):
        d = np.array(d); p = p + d / np.linalg.norm(d) * l; t.append(p)
    return out, t


def side(p, a, b):
    """Along (0..1), and a frame: across and up, for a bone."""
    a, b = V(*a), V(*b); d = (b - a) / np.linalg.norm(b - a); up = V(-d[2], 0, d[0]); up = up / np.linalg.norm(up); ac = np.cross(d, up)
    q = p - a; return q @ d, q @ ac, q @ up


def make(pose):
    B, T = bones(pose); R = [.80, .82, .77, .66]
    def f(p):
        # palm: four rays, filled between
        w = V(0, 0, 0); d = np.full(len(p), 1e3, F)
        for k, (js, _) in enumerate(B):
            d = smin(d, cap(p, (.4, (-1.35, -.45, .45, 1.3)[k], -.1), js[0] - V(.2, 0, .55), 1.35, 1.05), .9)
        d = smin(d, ell(p, (3.9, -1.9, -1.0), (3.2, 1.6, 1.45)), 1.2)                # ball of the thumb
        d = smin(d, ell(p, (3.8, 2.0, -1.0), (3.4, 1.35, 1.3)), 1.2)
        # tendons and knuckles stand out: these are not young hands
        for k, (js, _) in enumerate(B):
            d = smin(d, cap(p, (1.6, (-.7, -.2, .3, .8)[k], 1.02), js[0] + V(-.9, 0, .38), .16, .22), .42)
            d = smin(d, sph(p, js[0] + V(-.05, 0, -.10), .92 * R[k] / .8), .45)
        d = smin(d, cap(p * V(1, .78, 1.12), (.8, 0, 0), (-5, 0, .05), 2.05, 2.1), 1.2)
        d = smin(d, cap(p * V(1, .80, 1.05), (-5, 0, .05), (-24, 0, .3), 2.1, 3.3), 1.0)
        d = smin(d, sph(p, (-1.0, 2.15, .75), .62), .8)                              # wrist bone
        for k, (js, ds) in enumerate(B):
            r = R[k]
            g = poly(p, [js[0], (js[0] + js[1]) / 2, js[1], (js[1] + js[2]) / 2, js[2], js[2] * .45 + js[3] * .55, js[3] - ds[2] * r * .72], [r * 1.02, r * .90, r * .98, r * .83, r * .86, r * .80, r * .66])
            for j in (1, 2):                                                          # joint and its wrinkles
                u, a, h = side(p, js[j - 1], js[j]); L = np.linalg.norm(js[j] - js[j - 1]); e = u - L
                on = smooth(h, .1, .6) * (np.abs(a) < 1.2) * (h < 1.4)
                g = g + on * gauss(e, .55) * (.035 * np.cos(e * 17 + 1.2 * vnoise(a * 2.5, k)) + .0)
                g = smin(g, ell(p, js[j] + (js[j] - js[j - 1]) / L * -.05 + V(0, 0, .12), (r * .72,) * 3), .4)
            u, a, h = side(p, js[2], js[3]); L = np.linalg.norm(js[3] - js[2])
            n = nailmask(u - L, a, h, r)
            g = g + .045 * np.clip(n[1], 0, 1) - .02 * n[0]
            d = smin(d, g, .34)
        d = smin(d, poly(p, [T[0], T[1], (T[1] + T[2]) / 2, T[2], T[2] * .5 + T[3] * .5, T[3] - (T[3] - T[2]) * .22], [1.45, 1.02, .88, .95, .86, .66]), .75)
        # web between the fingers
        for k in range(3):
            a, b = B[k][0], B[k + 1][0]; d = smin(d, cap(p, a[0] * .55 + a[1] * .0 + b[0] * .45 + V(.35, 0, -.45), (a[0] + b[0]) / 2 + V(-1.5, 0, -.3), .5, .8), .7)
        # veins
        for v in ([(1.2, .9, 1.2), (3.4, 1.4, 1.35), (5.6, .5, 1.45), (7.4, .15, 1.25)], [(3.4, 1.4, 1.35), (5.4, 2.0, 1.15), (6.9, 1.9, .95)], [(2.2, -.9, 1.25), (4.6, -1.2, 1.4), (7.0, -1.8, 1.25)], [(-9, .6, 2.1), (-4, .9, 1.9), (1.2, .9, 1.25)]):
            d = d - .085 * line(p, v, .26, 12)
        return d + .015 * vnoise(p * 3, 3)
    return f, B, T


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def nailmask(e, a, h, r):
    """Inside the nail, and the groove round it. e: distance past the last bone's end."""
    w = r * .60; m = np.maximum(np.abs(a) - w, np.maximum(-e - 1.12 + (a / w) ** 2 * -.12, e + .02 + (a / w) ** 2 * .10))
    up = smooth(h, .05, .3)
    return smooth(-m, -.02, .06) * up, gauss(m, .07) * up


def build(name, h=.09):
    pose = POSES[name]; f, B, T = make(pose)
    v, t = mesh(f, (-24, -8, -11), (19, 7, 5), h)
    c = np.tile(V(.54, .325, .235), (len(v), 1))
    def lay(m, col, a): c[:] = c + (V(*col) - c) * np.clip(m * a, 0, 1)[:, None]
    for k, (js, ds) in enumerate(B):
        for j in (0, 1, 2): lay(gauss(length(v - V(*js[j]) - V(0, 0, .5)), .75), (.52, .22, .165), .5)
        lay(gauss(length(v - V(*js[3])), .9), (.58, .24, .19), .55)
        u, a, h2 = side(v, js[2], js[3]); n = nailmask(u - np.linalg.norm(js[3] - js[2]), a, h2, (.80, .82, .77, .66)[k])
        near = length(v - V(*js[3])) < 1.8
        lay(n[0] * near, (.62, .40, .34), .9); lay(n[1] * near, (.30, .12, .09), .7)
    for q in ([(1.2, .9, 1.2), (3.4, 1.4, 1.35), (5.6, .5, 1.45), (7.4, .15, 1.25)], [(2.2, -.9, 1.25), (4.6, -1.2, 1.4), (7.0, -1.8, 1.25)]): lay(line(v, q, .3, 12), (.36, .28, .26), .5)
    sp = vnoise(v * 2.6, 40); lay(smooth(sp, .55, .75) * (v[:, 2] > .3), (.36, .19, .12), .45)
    c *= (1 + .06 * vnoise(v * 1.7, 41))[:, None]
    np.savez(f'mesh/hand-{name}.npz', v=v, f=t, c=np.clip(c, .004, 1))
    js = B[2][0]; at = js[0] * .52 + js[1] * .48; d = js[1] - js[0]
    json.dump(dict(ring=[list(map(float, at)), list(map(float, d / np.linalg.norm(d)))], tips=[list(map(float, b[0][3])) for b in B], thumb=list(map(float, T[3]))), open(f'mesh/hand-{name}.json', 'w'))
    print(name, len(v))


if __name__ == '__main__':
    for n in sys.argv[1:] or POSES: build(n)
