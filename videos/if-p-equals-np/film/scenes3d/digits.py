"""5, 3 and 8, painted large: a loaded brush follows each numeral, the paint stands up, one lamp rakes across it.
digits.py OUTDIR W [frames...]   60 frames: 5 for 18, 3 for 18, 8 for 24"""
import numpy as np, cv2, sys
from scipy.spatial import cKDTree
W = 1920; H = 1080; g = np.random.default_rng(8)
def spl(P, n=900):
    P = np.array(P, float); e = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for t in np.linspace(0, len(P) - 1, n):
        i = min(int(t), len(P) - 2); u = t - i; a, b, c, d = e[i:i + 4]; o.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(o)
# strokes of each numeral, in units of the picture's height, centred
NUM = {'5': [([(-.17, -.33), (-.185, -.20), (-.20, -.045)], .064), ([(-.195, -.03), (-.09, -.085), (.05, -.085), (.17, .0), (.195, .13), (.13, .27), (.0, .345), (-.13, .325), (-.225, .245)], .072), ([(-.185, -.335), (-.05, -.325), (.09, -.335), (.235, -.355)], .062)],
       '3': [([(-.205, -.255), (-.12, -.335), (.01, -.355), (.13, -.30), (.155, -.19), (.09, -.08), (-.055, -.025)], .066), ([(-.05, -.03), (.09, -.01), (.19, .075), (.20, .20), (.12, .315), (-.02, .355), (-.15, .325), (-.235, .235)], .072)],
       '8': [([(.13, -.29), (.02, -.355), (-.11, -.33), (-.165, -.235), (-.11, -.125), (.02, -.03), (.145, .065), (.19, .19), (.13, .31), (.0, .355), (-.14, .315), (-.20, .19), (-.15, .07), (-.02, -.03), (.10, -.12), (.16, -.225), (.12, -.30)], .068)]}
LOOK = {'5': dict(ground=((.035, .055, .075), (.075, .095, .105)), a=(.74, .28, .035), b=(.98, .68, .20), side=1), '3': dict(ground=((.085, .040, .022), (.17, .075, .030)), a=(.055, .20, .36), b=(.42, .66, .74), side=-1), '8': dict(ground=((.012, .014, .020), (.040, .042, .050)), a=(.80, .68, .48), b=(.97, .92, .80), side=1)}
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def bristles(seed, n=2048, m=256):
    r = np.random.default_rng(seed); f = np.zeros((m, n), np.float32)
    for sx, sy, k in ((170, 2.6, .8), (60, 4.5, .8), (260, 13, 1.1), (22, 9, .35)):
        q = cv2.GaussianBlur(r.standard_normal((m, n)).astype(np.float32), (0, 0), sigmaX=sx, sigmaY=sy, borderType=cv2.BORDER_REFLECT); f += k * q / q.std()
    return (f - f.min()) / (f.max() - f.min())
def lay(h, col, s, v, on, load, br, ca, cb, wet):
    """One stroke over what is there. s along (0..1), v across (-1..1), both per pixel; load: where the paint ends."""
    U = np.clip(s * 2047, 0, 2047).astype(np.float32); T = np.clip((v * .5 + .5) * 255, 0, 255).astype(np.float32); b = cv2.remap(br, U, T, cv2.INTER_LINEAR)
    tip = load - .075 * b - .02 * v * v; edge = 1 - sm(.86, 1.0, np.abs(v) + .13 * (b - .5)); dry = sm(.62, 1.0, s) * .85
    a = on * edge * sm(0, .012, tip - s) * sm(-.004, .006, s - .030 * (1 - b) * (load < 1.09)) * (b > dry * .62)
    a = cv2.GaussianBlur(a.astype(np.float32), (0, 0), .8); ridge = np.exp(-((np.abs(v) - .86) / .09) ** 2); front = np.exp(-(np.maximum(tip - s, 0) / .012) ** 2) * (load < 1)
    th = .45 + 1.0 * b + .75 * ridge + .5 * front; h[:] = h * (1 - a) + a * (h * .22 + th * wet); mix = np.clip(.15 + 1.0 * b + .3 * v, 0, 1)[..., None] ** 1.5; c = np.array(ca) * (1 - mix) + np.array(cb) * mix; under = col.copy()
    drag = np.clip(sm(.75, 1, np.abs(v)) * .35 + .06, 0, 1)[..., None]; col[:] = col * (1 - a[..., None]) + a[..., None] * (c * (1 - drag) + under * drag)
def ground(k):
    r = np.random.default_rng(ord(k)); h = np.full((H, W), .3, np.float32); a, b = LOOK[k]['ground']; col = np.ones((H, W, 3), np.float32) * np.array(a, np.float32)
    for i in range(46):
        an = r.normal(-.35, .55); cx, cy = r.uniform(0, W), r.uniform(0, H); L = r.uniform(.6, 1.2) * H; w = r.uniform(.05, .15) * H; u = (xx - cx) * np.cos(an) + (yy - cy) * np.sin(an); v = -(xx - cx) * np.sin(an) + (yy - cy) * np.cos(an) + 46 * np.sin(u / 330 + i); q = r.uniform(.4, 1.25)
        lay(h, col, u / L + .5, v / w, (np.abs(v) < w * 1.05) & (np.abs(u) < L * .52), 1.1, BR[i % len(BR)], np.array(a) * q, np.array(b) * q, .42)
    return h, col
BR = [bristles(i) for i in range(6)]; _G = {}
def fields(k):
    """For each stroke of the numeral: how far along and how far across every pixel is. The 8 is cut where it crosses itself."""
    out = []
    for P, w in NUM[k]:
        C = spl(P); cuts = [(0, len(C))] if k != '8' else [(0, 300), (300, 600), (600, 900)]
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; S = L / L[-1]; T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
        for a, b in cuts:
            d, i = cKDTree(C[a:b]).query(np.stack([(xx.ravel() - W / 2) / H, (yy.ravel() - H / 2) / H], 1), distance_upper_bound=w * 1.3); ok = np.isfinite(d); i = np.where(ok, i + a, 0); e = np.stack([(xx.ravel() - W / 2) / H, (yy.ravel() - H / 2) / H], 1) - C[i]; al = (e * T[i]).sum(1); ac = T[i][:, 0] * e[:, 1] - T[i][:, 1] * e[:, 0]
            s = S[i] + al / L[-1]; lo, hi = (S[a] if a else -.03), (S[b - 1] if b < len(C) else 1.03); on = ok & (s >= lo - .010) & (s <= hi + .010); out.append((s.reshape(H, W).astype(np.float32), (ac / w).reshape(H, W).astype(np.float32), on.reshape(H, W), L[-1], lo, hi))
    return out
def frame(k, t, D):
    """t: seconds into this numeral."""
    if k not in _G: _G.clear(); _G[k] = (ground(k), fields(k))
    (h0, c0), F = _G[k]; h, col = h0.copy(), c0.copy(); K = LOOK[k]; seen = []; tot = 0
    for f in F:
        if f[3] not in seen: seen.append(f[3]); tot += f[3]
    p = 1 - (1 - min(1, t / (.42 if k != '8' else .50))) ** 1.6; go = p * tot * 1.04 + .0; done = 0; last = None
    for n, (s, v, on, L, lo, hi) in enumerate(F):
        if last is not None and L != last: done += last
        last = L; load = (go - done) / L * 1.10
        if load <= lo: continue
        sh = np.roll(np.roll(cv2.GaussianBlur(((np.abs(v) < 1) & on & (s < load)).astype(np.float32), (0, 0), 11), 12 * K['side'], 1), 12, 0); col *= (1 - .45 * sh)[..., None]
        lay(h, col, np.clip(s, 0, 1), v, on, min(load, 1.2), BR[n % 6], K['a'], K['b'], 1.55)
    z = 1.0 + .16 * (t / D) ** 1.2 + .05 * np.exp(-t * 9); M = cv2.getRotationMatrix2D((W / 2, H / 2), (-3 + 5 * t / D) * K['side'], z)
    gx, gy = cv2.Sobel(cv2.GaussianBlur(h, (0, 0), 1.0), cv2.CV_32F, 1, 0) * .5, cv2.Sobel(cv2.GaussianBlur(h, (0, 0), 1.0), cv2.CV_32F, 0, 1) * .5; big = cv2.GaussianBlur(h, (0, 0), 5); gx += 1.6 * cv2.Sobel(big, cv2.CV_32F, 1, 0) * .5; gy += 1.6 * cv2.Sobel(big, cv2.CV_32F, 0, 1) * .5
    la = np.radians(205 + 26 * t / D) if K['side'] > 0 else np.radians(-28 - 26 * t / D); l = np.array([np.cos(la) * .80, np.sin(la) * .80, .60]); q = 6.5; nz = 1 / np.sqrt(1 + (q * gx) ** 2 + (q * gy) ** 2); d = np.clip((-q * gx * l[0] - q * gy * l[1] + l[2]) * nz, 0, None); hv = l + [0, 0, 1]; hv /= np.linalg.norm(hv); sp = np.clip((-q * gx * hv[0] - q * gy * hv[1] + hv[2]) * nz, 0, 1) ** 26
    far = np.exp(-(np.hypot(xx - W * (.5 + .38 * l[0]), (yy - H * (.5 + .38 * l[1])) * 1.15) / (W * .50)) ** 2); I = .10 + 1.55 * far; o = col * (d * I * 1.15)[..., None] * np.array([1.06, 1.0, .88]) + (sp * far * .20)[..., None] * np.array([1, .95, .82]) + col * .05 * np.array([.5, .8, 1.4])
    o = 1 - np.exp(-o * 1.25); o = np.clip(o, 0, 1) ** (1 / 1.9); return cv2.warpAffine((np.clip(o, 0, 1)[..., ::-1] * 255).astype(np.uint8), M, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT)
if __name__ == '__main__':
    import os; out = sys.argv[1]; w = int(sys.argv[2]); os.makedirs(out, exist_ok=True); fs = [int(a) for a in sys.argv[3:]] or range(57)
    for f in fs:
        k, a, n = ('5', 0, 18) if f < 18 else ('3', 18, 18) if f < 36 else ('8', 36, 21); i = frame(k, (f - a + 1) / 30, n / 30); cv2.imwrite(f'{out}/{f:04d}.png', i if w == W else cv2.resize(i, (w, w * 9 // 16), interpolation=cv2.INTER_AREA))
