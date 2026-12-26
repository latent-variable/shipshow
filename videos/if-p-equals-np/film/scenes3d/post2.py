"""Thick dabs over the painting: falling snow in the street, sparks above the fire. post2.py SHOT IN OUT W"""
import sys, os, math, glob, numpy as np, cv2
from multiprocessing import Pool
S, IN, OUT, W = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]); os.makedirs(OUT, exist_ok=True); g = np.random.default_rng(6); H0, W0 = 1080, 1920
def look(at, to, roll):
    z = at - to; z = z / np.linalg.norm(z); x = np.cross([0, 0, 1], z); x /= np.linalg.norm(x); y = np.cross(z, x); r = math.radians(roll); return np.array([x * math.cos(r) + y * math.sin(r), y * math.cos(r) - x * math.sin(r), z])
def cam(t):
    if S == 'snow': e = max(0, t / 2.3) ** 1.9; return np.array([-7.5 + 9 * e, -27 + 23 * e, 1.5 + 2.2 * e]), np.array([-.5 + 2 * e, 1, 7.6 - 3.9 * e]), -5 + 5 * e, 28
    e = max(0, t / 2.4); return np.array([.10 - .07 * e, -.86 + .27 * e ** 1.4, .10 - .03 * e]), np.array([.012, .05, .005 + .01 * e]), -4 + 6 * e, 45
N = 2600 if S == 'snow' else 70; B = g.random((N, 3)); K = g.random((N, 4)); BOX = np.array([26, 25, 13.0])
def pts(t):
    if S == 'snow':
        a = cam(t)[0]; p = B * BOX + np.array([5.5, -.6, -3.4]) * t * (.8 + .4 * K[:, :1]) + .25 * np.sin(t * 3 + K[:, 1:4] * 6.3); o = a + np.array([-13, .3, -5]); return (p - o) % BOX + o
    a = (t * (.9 + K[:, 0]) + B[:, 0]) % 1.0; s = B[:, 1]; return np.c_[(s - .5) * .168 - .012 + .03 * np.sin(a * 9 + K[:, 1] * 6) * a, .07 - .10 * K[:, 2] * a, -.085 + a * (.05 + .13 * K[:, 3])]
def proj(p, t):
    a, to, r, l = cam(t); q = (p - a) @ look(a, to, r).T; z = np.maximum(-q[:, 2], 1e-3); k = l / 36 * W0; return np.c_[W0 / 2 + q[:, 0] / z * k, H0 / 2 - q[:, 1] / z * k], -q[:, 2]
def one(p):
    f = int(os.path.basename(p)[:4]); t = f / 30; im = cv2.imread(p).astype(np.float32) / 255; P = pts(t); xy, z = proj(P, t); x2, _ = proj(P + np.array([5.5, -.6, -3.4]) * .018 if S == 'snow' else P + [0, 0, .006], t + (.018 if S == 'snow' else 0)); o = np.argsort(-z)
    for i in o:
        if z[i] < (.9 if S == 'snow' else .1) or not (-60 < xy[i, 0] < W0 + 60 and -60 < xy[i, 1] < H0 + 60): continue
        d = x2[i] - xy[i]; n = np.linalg.norm(d) + 1e-6; an = math.degrees(math.atan2(d[1], d[0]))
        if S == 'snow': w = min(15, 30 * (.5 + K[i, 0]) / z[i] + 1.0); L = min(60, w * 1.1 + n * .35); c = np.array([.86, .77, .66]) * (.50 + .42 * K[i, 2]) * (1 if z[i] > 4 else .9); al = .92 if z[i] > 3 else .72
        else: a = (t * (.9 + K[i, 0]) + B[i, 0]) % 1.0; w = 2.6 * (1 - a) + 1; L = w * 2.4; c = np.array([.04, .38 * (1 - a) + .1, 1.0]); al = 1 - a ** 2
        R = int(L + w + 4); X, Y = int(xy[i, 0]), int(xy[i, 1]); x0, x1, y0, y1 = max(0, X - R), min(W0, X + R), max(0, Y - R), min(H0, Y + R)
        if x1 - x0 < 2 or y1 - y0 < 2: continue
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32); ca, sa = math.cos(math.radians(an)), math.sin(math.radians(an)); u = (xx - xy[i, 0]) * ca + (yy - xy[i, 1]) * sa; v = -(xx - xy[i, 0]) * sa + (yy - xy[i, 1]) * ca; r = np.hypot(u / L, v / (w * (1 + .18 * np.sin(u / w * 1.7 + K[i, 1] * 9)))); m = np.clip((1 - r) * min(L, w) * .8, 0, 1) * al
        br = .90 + .16 * np.sin(v / max(w, 2) * 7 + K[i, 3] * 6); lit = 1 + (.24 * np.clip(-v / w, -1, 1) if w > 2.5 else 0); sh = np.clip((1 - np.hypot((u - 1.5) / L, (v - w * .5) / w)) * w * .5, 0, 1) * (.30 if S == 'snow' and w > 3 else 0); b = im[y0:y1, x0:x1]; b *= (1 - sh * (1 - m))[..., None]; b[:] = b * (1 - m[..., None]) + np.clip(c * (br * lit)[..., None], 0, 1) * m[..., None]
    im = (np.clip(im, 0, 1) * 255).astype(np.uint8); cv2.imwrite(f'{OUT}/{f:04d}.png', im if W == W0 else cv2.resize(im, (W, W * 9 // 16), interpolation=cv2.INTER_AREA))
if __name__ == '__main__':
    with Pool(4) as p: p.map(one, sorted(glob.glob(IN + '/*.png')))
