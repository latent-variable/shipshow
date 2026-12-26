"""Banknote engraving: nothing but lines, cut closer and thicker where it is darker. post4.py IN OUT W"""
import sys, os, glob, numpy as np, cv2, s4num as q
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
IN, OUT, W = sys.argv[1], sys.argv[2], int(sys.argv[3]); os.makedirs(OUT, exist_ok=True)
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def glyph(c):
    i = Image.new('L', (512, 512), 0); f = ImageFont.truetype('/System/Library/Fonts/Supplemental/Bodoni 72.ttc', 470, index=2); b = f.getbbox(c); ImageDraw.Draw(i).text((256 - (b[0] + b[2]) / 2, 256 - (b[1] + b[3]) / 2), c, 255, font=f); a = (np.asarray(i) > 128).astype(np.uint8); return ((cv2.distanceTransform(a, 2, 5) - cv2.distanceTransform(1 - a, 2, 5)) / 256).astype(np.float32)
G = [glyph('0'), glyph('1')]; PAPER = np.array([.86, .89, .78], np.float32); TEAL = np.array([.006, .030, .034], np.float32); BROWN = np.array([.070, .028, .006], np.float32); GOLD = np.array([.90, .66, .26], np.float32); REDC = np.array([.93, .06, .03], np.float32)
def lines(ph, dark, want=7.0, octave=True):
    """ph: a coordinate whose whole numbers are lines at the coarsest cut. Lines halve their spacing to stay `want` pixels apart, or wider."""
    gx = np.abs(np.diff(ph, axis=1, append=ph[:, -1:])); gy = np.abs(np.diff(ph, axis=0, append=ph[-1:])); g = np.hypot(np.minimum(gx, np.roll(gx, 1, 1)), np.minimum(gy, np.roll(gy, 1, 0))) + 1e-7; l = np.log2(1 / (g * want))
    if octave: l = np.clip(l, -14, 14); k = np.floor(l); fr = l - k
    else: k = np.zeros_like(l); fr = k
    def cut(m, d): p = ph * m; e = np.abs(p - np.round(p)) / (g * m); w = d * .5 / (g * m); return np.clip(w - e + .5, 0, 1) * np.clip(1 / (g * m) / 2.2 - .4, 0, 1) + d * (1 - np.clip(1 / (g * m) / 2.2 - .4, 0, 1))
    m = 2.0 ** k; a = cut(m, dark); 
    if octave: odd = np.abs((ph * m * 2) % 2 - 1) < .5; p = ph * m * 2; e = np.abs(p - np.round(p)) / (g * m * 2); on = (np.round(p) % 2 == 1); a = np.maximum(a * 1.0, np.where(on, np.clip(dark * fr * .5 / (g * m * 2) - e + .5, 0, 1), 0) * sm(.0, .25, fr))
    return a
def one(p):
    f = int(os.path.basename(p)[:4]); t = f / 30; d = np.load(p); fl, pos, z = d['flat'], d['pos'], d['z']; h, w = z.shape; S = w / 1920; L = cv2.resize(d['lum'].astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); L = np.clip(L, 0, 4); s = q.shot(t); sky = z > 9e4; coin = (np.abs(fl).max(-1) > .01) & ~sky; gr = ~coin & ~sky
    tone = 1 - np.exp(-L * (1.5 if s else 1.25)); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); X, Y = fl[..., 0], fl[..., 1]; r = np.hypot(X, Y); th = np.arctan2(Y, X); up = fl[..., 2] > 0; face = coin & (r < .954) & (np.abs(d['nz'].astype(np.float32)) > -1)
    side = coin & (r > .985); px = np.where(coin, np.hypot(np.minimum(np.abs(np.gradient(r, axis=1)), .2), np.minimum(np.abs(np.gradient(r, axis=0)), .2)) + 1e-5, 1); fine = sm(.055, .022, px)
    sx = np.where(up, X, X); sy = np.where(up, -Y, Y); u = ((sx / .62 + 1) * 256).astype(np.float32); v = ((sy / .62 + 1) * 256).astype(np.float32); sd = np.where(up, cv2.remap(G[0], u, v, cv2.INTER_LINEAR, borderValue=-1), cv2.remap(G[1], u, v, cv2.INTER_LINEAR, borderValue=-1))
    # the numeral stands up from the face: one flank lit, the other dark
    b = np.exp(-(sd / .035) ** 2); gx, gy = np.gradient(cv2.GaussianBlur(sd, (0, 0), 1.2 * S), axis=1), np.gradient(cv2.GaussianBlur(sd, (0, 0), 1.2 * S), axis=0); n = np.hypot(gx, gy) + 1e-6; rel = (gx * .75 + gy * .66) / n * b * face * fine
    num = sm(-.004, .004, sd) * face; tn = np.where(coin, np.clip(tone * (1 + .75 * rel) + .10 * num * tone, 0, 1), tone); band = np.exp(-((r - .885) / .012) ** 2) + np.exp(-((r - .80) / .006) ** 2); dark = np.clip(1.02 - tn ** .75, .05, .93)
    # cuts: a rosette round the face, straight cuts in the numeral, reeding on the rim, long waves on the ground
    ros = np.where(r < .84, r * 16 + .55 * np.sin(12 * th) * sm(.15, .7, r) + .30 * np.sin(24 * th + 40 * r) * sm(.3, .8, r), th / 6.28318 * 96); pn = (X * .8 + Y * .6) * 18; A = np.zeros((h, w), np.float32)
    A = np.where(coin, np.where(num > .5, lines(pn, dark * .42, 6 * S), lines(ros, dark, 6.5 * S)), A); A = np.where(side, lines(th / 6.28318 * 128, np.clip(dark * 1.05, 0, .92), 5 * S), A); cross = lines(th / 6.28318 * 96, np.clip((dark - .58) * 1.7, 0, .7) * (1 - num), 7 * S); A = np.where(face, np.maximum(A, cross), A); A = np.maximum(A, np.clip(band, 0, 1) * face * fine * .9); A = np.maximum(A, np.clip(1.6 - np.abs(sd) / (px * 1.0) / (1.1 * S), 0, 1) * face * fine * (r < .8))
    if gr.any():
        P, Q = pos[..., 0], pos[..., 1]; far = sm(120, 700, z) if s == 2 else 0; dg = np.clip(1.10 - tone * .62 + .5 * far, .05, .985); wv = (Q + .35 * np.sin(P * .33 + .6 * np.sin(Q * .21))) * .5; a = lines(wv, dg, 8 * S); a = np.maximum(a, lines((P + .35 * np.sin(Q * .33)) * .5, np.clip((dg - .80) * 4.0, 0, .92), 8 * S)); A = np.where(gr, a, A)
    if sky.any():
        c = d['cam']; cy = yy / h - .5; cx = xx / w - .5; rr = np.hypot(cx * 1.78 + .10, cy + .1); ph = (cy * 62 + 1.4 * np.sin(cx * 9 + t * .5) + .8 * np.sin(cx * 23 - cy * 11)) if s else (rr * 60 + 1.0 * np.sin(12 * np.arctan2(cy + .1, cx * 1.78 + .1) + rr * 16 - t * 1.2)); A = np.where(sky, np.maximum(lines(ph, np.full((h, w), .86, np.float32) if s else np.clip(.60 + rr * .50, 0, .95), 7 * S, False), .0), A)
    # outlines, where one thing passes in front of another
    zz = np.log(z); ed = np.maximum(np.abs(np.diff(zz, axis=1, append=zz[:, -1:])), np.abs(np.diff(zz, axis=0, append=zz[-1:]))); part = np.where(sky, 0, np.where(coin, np.where(face, 2, 3), 1)).astype(np.float32); e2 = (np.abs(np.diff(part, axis=1, append=part[:, -1:])) + np.abs(np.diff(part, axis=0, append=part[-1:]))) > 0; near = sm(.06, .02, cv2.dilate(np.where(coin, px, 0).astype(np.float32), np.ones((3, 3)))); o = ((ed > .05) | e2).astype(np.float32) * np.where(coin | (near > 0), 1, .0); o = np.clip(cv2.GaussianBlur(o, (0, 0), .9 * S) * 1.9, 0, 1) * near; A = np.maximum(A, o)
    ink = np.where(coin[..., None], BROWN, TEAL); num = num.astype(np.float32); tint = np.where(coin[..., None], GOLD * (.50 + .62 * tn[..., None]) + (PAPER - GOLD) * np.maximum(sm(.62, .95, tn), .75 * num * fine)[..., None], PAPER * (np.where(gr, .30 + .70 * tone, .40 if s else .50)[..., None])); im = tint * (1 - A[..., None]) + ink * A[..., None]
    if s == 2:                                                            # one of them is lit
        c = d['cam']; v = np.linalg.inv(c) @ np.array([*q.RED, 1]); k = d['lens'] / 36 * w; X0, Y0 = w / 2 - v[0] / v[2] * k, h / 2 + v[1] / v[2] * k; D = np.hypot(xx - X0, yy - Y0) / S; ap = min(1, max(0, (t - q.B0 - .35) / .25)); R = lines(D / 9 + .25 * np.sin(np.arctan2(yy - Y0, xx - X0) * 8), np.clip(.80 * np.exp(-D / 38), 0, 1), 6 * S, False) * np.exp(-(D / 105) ** 2) * ap * 1.0; im = im * (1 - R[..., None]) + REDC * R[..., None]; co = np.clip(6.5 - D, 0, 1)[..., None] * ap; im = im * (1 - co) + np.array([1, .20, .10]) * co
    g = np.random.default_rng(3); n = cv2.GaussianBlur(g.standard_normal((h, w)).astype(np.float32), (0, 0), 1.3 * S); im = im * (1 + .035 * n[..., None]); im = cv2.resize(im.astype(np.float32), (W, W * 9 // 16), interpolation=cv2.INTER_AREA); im = np.clip(im, 0, 1) ** (1 / 1.55); cv2.imwrite(f'{OUT}/{f:04d}.png', (im[..., ::-1] * 255).astype(np.uint8))
if __name__ == '__main__':
    P = sorted(glob.glob(IN + '/[0-9]*.npz'))
    with Pool(min(int(os.environ.get('NP', 4)), len(P))) as p: p.map(one, P, chunksize=1)
