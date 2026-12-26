"""Air, stars and film for the archive. post1.py IN OUT WxH [frames...]"""
import sys, glob, os; from ink import *
def air(o, d, z, src, sig):
    """Light scattered on the way to the eye from a lamp in even haze: worked out exactly."""
    q = src - o; b = d @ q; h = np.sqrt(np.maximum(q @ q - b * b, 1e-2)); return sig / h * (np.arctan((np.minimum(z, 9000) - b) / h) - np.arctan(-b / h))
def rays(cam, lens, w, h):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); u = (x + .5 - w / 2) * 36 / lens / w; v = -(y + .5 - h / 2) * 36 / lens / w; d = np.stack([u, v, -np.ones_like(u)], -1); L = np.linalg.norm(d, axis=-1, keepdims=True); return (d / L) @ cam[:3, :3].T.astype(np.float32), L[..., 0]
def project(p, cam, lens, w, h):
    q = (p - cam[:3, 3]) @ cam[:3, :3]; k = lens / 36 * w / np.maximum(-q[:, 2], 1e-3); return q[:, 0] * k + w / 2, h / 2 - q[:, 1] * k, -q[:, 2]
def film(c):
    a = np.maximum(c, 0) * .9; return np.clip((a * (2.51 * a + .03)) / (a * (2.43 * a + .59) + .14), 0, 1) ** (1 / 2.2)
_g = np.random.default_rng(9); SD = _g.normal(size=(5200, 3)); SD[:, 2] = np.abs(SD[:, 2]); SD /= np.linalg.norm(SD, axis=1, keepdims=True); SM = _g.pareto(1.5, 5200) + .25; SC = np.stack([.9 + .2 * _g.random(5200), np.ones(5200), .95 + .35 * _g.random(5200)], 1)
def run(src, info, t, seed, still=False, dawn=False):
    import s1num as s1
    d = np.load(src); c = d['rgb'].astype(np.float32); h, w = c.shape[:2]; z = d['z'].copy(); cam = d['cam'].astype(np.float64); lens = float(d['lens']); ray, L = rays(cam, lens, w, h); o = cam[:3, 3]; dist = np.minimum(z, 1e5)
    dist[z > 1e8] = 1e5; sky = dist > 2.5e4; k = w / 1920
    lamp, fl = s1.lamp(t), s1.flash(t)
    if not dawn:
        x, y, q = project(o + SD * 1e5, cam, lens, w, h); ok = (q > 0) & (x > 1) & (x < w - 2) & (y > 1) & (y < h - 2); st = np.zeros((h, w, 3), np.float32)
        for i in np.flatnonzero(ok):
            xi, yi = int(x[i]), int(y[i])
            if sky[yi, xi]: st[yi, xi] += SC[i] * min(SM[i], 14) * .030 * sm(-.02, .22, SD[i, 2]) * (.8 + .2 * np.sin(t * 9 + i))
        lum_ = lum(c); c += (blur(st, .75 * k) * 2.4 * k * k + blur(st, 2.2 * k) * 1.0 * k * k) * np.exp(-lum_ * 60)[..., None] * 1.6
    # the ground breathes: haze thicker low down, drifting
    n = noise((h, w), 210 * k, 3, 0, 3.4) * .6 + noise((h, w), 80 * k, 4, 0, 3) * .4; 
    xx = np.arange(w)[None] + t * 9 * k; low = np.exp(-np.maximum(ray[..., 2], 0) * 34)
    haze = np.float32([.0040, .0062, .0072]) * (1 + fl * 22) if not dawn else np.float32([.42, .20, .12])
    f = (1 - np.exp(-np.minimum(dist, 14000) / (5200 if not dawn else 7000))) * low * (.55 + .9 * n); c = mix(c, np.broadcast_to(haze, c.shape), np.clip(f, 0, 1) * (1 if not dawn else .8))
    s_ = air(o, ray, dist, info['lamp'], 1.0); red = np.float32([1, .040, .018]); c += (s_ * lamp * (2.6 if not dawn else .5) * (.75 + .5 * n))[..., None] * red
    # steam off the towers, carried left, lit by the lamp and by the lightning
    pl = np.zeros((h, w), np.float32); b = info['lamp']
    for i in range(9):
        for j in range(26):
            a = ((j + (t * .55 + i * .37) % 1) / 26); p = np.array([[90 - 90 + i * 52 - 330 * a ** 1.3 + 26 * np.sin(i * 3 + a * 6 + t * .12), 1260, 158 + 175 * a ** .75 + 12 * np.sin(j * 1.9 + i)]]); x, y, q = project(p, cam, lens, w, h); r = (9 + 62 * a) * lens / 36 * w / q[0]
            X, Y, R = int(x[0] * 8), int(y[0] * 8), int(r * 8); m = np.zeros((h, w), np.float32); x0, x1, y0, y1 = [int(v) for v in (x[0] - r - 2, x[0] + r + 2, y[0] - r - 2, y[0] + r + 2)]
            x0, y0, x1, y1 = max(0, x0), max(0, y0), min(w, x1), min(h, y1)
            if x1 <= x0 or y1 <= y0: continue
            yy, xq = np.mgrid[y0:y1, x0:x1]; pl[y0:y1, x0:x1] += np.clip(1 - ((xq - x[0]) ** 2 + (yy - y[0]) ** 2) / (r * r), 0, 1) ** 1.5 * (1 - a) ** 1.4 * .17 * min(1, a * 9)
    tex = noise((h, w), 15 * k, 12, 20, 2) * .6 + noise((h, w), 6 * k, 13) * .4; M = np.float32([[1, 0, -t * 5 * k], [0, 1, -t * 2.5 * k]]); tex = cv2.warpAffine(tex, M, (w, h), borderMode=cv2.BORDER_REFLECT)
    pl = np.clip(blur(pl, 1.2 * k) * (.35 + 1.2 * tex), 0, .85) * ((dist > 1150) | sky); lx, ly, _ = project(b[None], cam, lens, w, h); yy, xx = np.mgrid[0:h, 0:w]; near = 1 / (1 + ((xx - lx[0]) ** 2 + (yy - ly[0]) ** 2) / (95 * k) ** 2)
    col = red * (near * lamp * .55)[..., None] + np.float32([.6, .8, 1]) * (.0035 + fl * .075) if not dawn else np.float32([.75, .42, .30]) + red * (near * .3)[..., None]
    c = mix(c, col, pl)
    if t > 2.6 and not dawn:                                   # headlights in the dust
        hx = np.array([560 - 700 * (t - 2.6) / 9.0 - 2.5, 1350 - 165 - 62, 1.5]); s2 = air(o, ray, dist, hx, 1.0); x, y, _ = project(hx[None], cam, lens, w, h); side = sm(14 * k, -34 * k, xx - x[0]); c += (s2 * .75 * (.25 + .9 * side) * np.exp(-((yy - y[0]) / (13 * k + np.abs(xx - x[0]) * .12)) ** 2))[..., None] * np.float32([1, .82, .58])
    hot = np.minimum(np.maximum(c - .5, 0), 12); c = c + blur(hot, 3 * k) * .30 + blur(hot, 12 * k) * .22 + blur(hot, 46 * k) * np.float32([.20, .12, .10]) + blur(hot, 150 * k) * np.float32([.07, .03, .025])
    yy = (yy / h - .5) * 2; xx = (xx / w - .5) * 2; c *= (1 - .34 * sm(.5, 1.9, xx * xx + yy * yy))[..., None]
    img = film(c * (1.55 if not dawn else 1.0)); g = np.random.default_rng(seed).normal(0, 1, (h, w)).astype(np.float32); g = blur(g, .7 * max(1, k)) * 1.4; return img + (g * .011 * (1.15 - img.mean(2)))[..., None]
def run_one(a):
    f, out, w, h, src = a; n = int(os.path.basename(f)[:4]); im = run(f, np.load(src + '/info.npz'), n / 30, n, dawn=bool(os.environ.get('DAWN'))); im = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA) if im.shape[1] != w else im
    cv2.imwrite(f'{out}/{n:04d}.png', (np.clip(im, 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8))
if __name__ == '__main__':
    src, out, size = sys.argv[1:4]; w, h = (int(v) for v in size.split('x')); os.makedirs(out, exist_ok=True)
    fs = [f for f in sorted(glob.glob(src + '/[0-9]*.npz')) if len(sys.argv) < 5 or os.path.basename(f)[:4] in sys.argv[4:]]
    from multiprocessing import get_context
    with get_context('fork').Pool(8) as p: p.map(run_one, [(f, out, w, h, src) for f in fs], chunksize=1)
