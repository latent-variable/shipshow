"""Charcoal on grey paper: a smudged ground, strokes laid with the side of the stick, a hard black line, and the light rubbed back out. ink6.py IN OUT W"""
import sys, os, glob, numpy as np, cv2, s6num as q
from multiprocessing import Pool
IN, OUT, W = sys.argv[1], sys.argv[2], int(sys.argv[3]); os.makedirs(OUT, exist_ok=True); I = np.load(IN + '/info.npz'); TAG = I['tags']
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
_T = {}
def tex(h, w, v):
    if (h, w, v) not in _T:
        g = np.random.default_rng(v); S = w / 1920; o = []
        for an in (-58, 38, 82):
            D = int(np.hypot(h, w)) + 8; n = g.standard_normal((D, D)).astype(np.float32); a = cv2.GaussianBlur(n, (0, 0), sigmaX=15 * S, sigmaY=1.5 * S); b = cv2.GaussianBlur(g.standard_normal((D, D)).astype(np.float32), (0, 0), sigmaX=48 * S, sigmaY=6 * S); a = a / a.std() + .9 * b / b.std(); M = cv2.getRotationMatrix2D((D / 2, D / 2), an, 1); M[:, 2] += [(w - D) / 2, (h - D) / 2]; a = cv2.warpAffine(a, M, (w, h)); o.append(a / a.std())
        _T[(h, w, v)] = o
    return _T[(h, w, v)]
def tooth(h, w):
    if 'p' not in _T: g = np.random.default_rng(77); S = w / 1920; n = g.standard_normal((h, w)).astype(np.float32); a = cv2.GaussianBlur(n, (0, 0), 1.25 * S); b = cv2.GaussianBlur(n, (0, 0), 3.4 * S); a = a / a.std() + .6 * b / b.std(); y = np.mgrid[0:h, 0:w][0]; a = a + .35 * np.sin(y / S * .9); _T['p'] = a / a.std()
    return _T['p']
def tone(p):
    d = np.load(p); L = d['rgb'].astype(np.float32).mean(-1); return d, 1 - np.exp(-L * 1.45)
def one(p):
    f = int(os.path.basename(p)[:4]); t = f / 30; s = q.shot(t); d, L = tone(p); h, w = L.shape; S = w / 1920; i = d['id']; n = d['nrm'].astype(np.float32) / 127; z = d['z']; tg = TAG[i]; v = (f // 3) % 4; T = tex(h, w, v); P = tooth(h, w)
    # what was drawn there a moment ago never quite rubs out
    gh = np.zeros_like(L); m = 0
    for k, a in ((4, .5), (8, .42), (13, .34), (19, .26), (27, .18)):
        r = os.path.join(IN, f'{f - k:04d}.npz')
        if os.path.exists(r) and q.shot((f - k) / 30) == s and s: gh = np.maximum(gh, a * np.clip(tone(r)[1] * -1 + L, 0, 1))
    tn = L ** .80; dk = np.clip(1.05 - tn * 1.10, 0, 1); dk = np.clip(dk + .55 * cv2.GaussianBlur(gh, (0, 0), 3 * S) * (1 - dk), 0, 1)
    up, sd = np.abs(n[..., 2]) > .7, np.abs(n[..., 0]) > .6; st = np.where(up, T[2], np.where(sd, T[1], T[0])); st = .8 * st + .45 * T[(v + 1) % 3]; soft = cv2.GaussianBlur(dk, (0, 0), 7 * S)
    base = np.clip(.62 * soft + .38 * dk, 0, 1); a = sm(-.55, .55, (dk - .52) * 3.1 + .34 * st + .46 * P); b = sm(-.4, .4, (dk - .80) * 5.0 + .15 * st + .22 * P); A = np.clip(.56 * base ** 1.15 + .30 * a * sm(.10, .35, dk) + .45 * b, 0, .985)
    # line
    lz = np.log(np.maximum(z, .01)); ed = np.zeros_like(L)
    for ax in (0, 1):
        for r in (1, 2): R = max(1, int(round(r * S))); ed = np.maximum(ed, ((np.roll(i, R, ax) != i) & (np.abs(np.roll(lz, R, ax) - lz) > .012)).astype(np.float32)); ed = np.maximum(ed, .75 * sm(.75, 1.2, np.abs(np.roll(n, R, ax) - n).sum(-1)))
    ed[:3] = ed[-3:] = 0; ed[:, :3] = ed[:, -3:] = 0; e = cv2.GaussianBlur(ed, (0, 0), 1.2 * S); jt = cv2.resize(np.random.default_rng(v).standard_normal((h // 60 + 2, w // 60 + 2, 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * 1.6 * S; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); e = np.maximum(e, .7 * cv2.remap(e, xx + jt[..., 0] + 1.5 * S, yy + jt[..., 1], cv2.INTER_LINEAR)); ln = sm(.22, .62, e + .13 * T[0] * e + .10 * P * e); A = np.maximum(A, .93 * ln)
    # light rubbed out; a pale line on the shadow side so black still sits in front of black
    hi = sm(.74, .97, L) * (1 - ln); A = A * (1 - .93 * hi * np.clip(.86 + .12 * P, 0, 1)); pale = sm(.35, .7, e) * sm(.80, .97, soft) * .50 * np.clip(.6 + .5 * T[1], 0, 1); A = A * (1 - pale)
    A = np.where(np.isin(tg, ['glow']), .0, A); W0 = np.array([.90, .875, .82]); K = np.array([.050, .046, .046]); y, x = yy / h - .5, xx / w - .5; vg = 1 - .10 * sm(.35, .75, np.hypot(x * 1.2, y)); A = np.clip(A + .05 * (1 - vg) * 5, 0, .985); c = W0 * vg[..., None] * (1 + .018 * P[..., None]) * (1 - A[..., None]) + K * A[..., None]
    if (tg == 'glow').any(): g = cv2.GaussianBlur((tg == 'glow').astype(np.float32), (0, 0), 26 * S); c = c + (W0 - c) * np.clip(g * 2.2, 0, .8)[..., None]
    ys, xs = np.nonzero(tg == 'red')
    if len(ys) > 2:
        Y, X = ys.mean(), xs.mean(); D = np.hypot(xx - X, yy - Y) / S; r = np.clip(.62 * np.exp(-(D / 24) ** 1.3) * (1 + .5 * T[0] + .3 * P), 0, .9) * (.75 + .25 * np.sin(t * 4)); c = c * (1 - r[..., None]) + np.array([.78, .05, .03]) * r[..., None]; r = sm(8.5, 6.5, D + .5 * P)[..., None]; c = c * (1 - r) + np.array([.96, .13, .07]) * r
    c = cv2.resize(np.clip(c, 0, 1).astype(np.float32), (W, W * 9 // 16), interpolation=cv2.INTER_AREA); cv2.imwrite(f'{OUT}/{f:04d}.png', (c[..., ::-1] * 255).astype(np.uint8))
if __name__ == '__main__':
    P_ = sorted(glob.glob(IN + '/[0-9]*.npz'))
    with Pool(min(4, len(P_))) as p: p.map(one, P_, chunksize=1)
