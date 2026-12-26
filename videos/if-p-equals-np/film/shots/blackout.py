"""A city losing its power. The clip's first frame, relit: windows that stand together go out together, and the glow on the walls, the streets and the sky sink behind them, with no edge anywhere.
The tower under the red lamp is last. args: file, in, out (start, end), lamp (0..1 place), zoom ((t, cx, cy, width share), ...)"""
import os
import cv2
import numpy as np
from kit import gl
from kit.look import ease, grain, keys

TOWER = [(1040, 716), (1118, 690), (1180, 706), (1180, 925), (1040, 930)]
G = lambda m, s: cv2.GaussianBlur(m, (0, 0), s)


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a, self.look = w, h, a, {}; v = cv2.VideoCapture(os.path.expandvars(a["file"])); v.set(1, int(a.get("in", 0) * v.get(5) + .5)); im = cv2.resize(v.read()[1], (1920, 1080), interpolation=cv2.INTER_LANCZOS4)[..., ::-1]
        X = self.X = (im.astype("f4") / 255) ** 2.2; H, W = 1080, 1920; y, x = np.mgrid[0:H, 0:W].astype("f4"); lx, ly = a["lamp"][0] * W, a["lamp"][1] * H; l = X.max(2); base = G(cv2.erode(l, np.ones((9, 9))), 3); lit = np.clip((l - base * 1.3 - .02) / .05, 0, 1); lit = G(cv2.dilate(lit, np.ones((3, 3))), .8); d = np.hypot(x - lx, y - ly)
        roof = np.clip((X[..., 0] - 1.8 * np.maximum(X[..., 1], X[..., 2])) * 9, 0, 1) * np.clip(1 - (d - 60) / 40, 0, 1) * np.clip((y - ly - 14) / 14, 0, 1); self.red = G(roof, 1.5)[..., None]
        wave = np.hypot((x - lx) / W, (y - ly) / H * 1.5); self.wave = (1 - wave / wave.max()) ** 1.0; self.wave = np.clip((self.wave - .12) / .88, 0, 1) * .92; self.wave += .05 * G(np.random.default_rng(2).standard_normal((H, W)).astype("f4"), 70) * 70 * 3.5 * .5; self.when = self.wave.copy(); r = np.random.default_rng(6); m = (lit > .35).astype("u1"); self.one = np.zeros((H, W), "f4")
        for y0, y1, kx, ky, most in ((225, 340, 2, 3, 30), (340, 460, 5, 7, 60), (460, 620, 7, 11, 95), (620, 1080, 13, 17, 170)):          # a building is the windows that stand together; further off they stand closer
            q = m * 0; q[y0:y1] = cv2.dilate(m[y0:y1], np.ones((ky, kx), "u1")); n, c, st, _ = cv2.connectedComponentsWithStats(q); ok = (st[:, 2] < most) & (st[:, 3] < most * 1.5); ok[0] = False; s = np.bincount(c.ravel(), self.wave.ravel(), n) / np.maximum(st[:, 4], 1) + r.normal(0, .09, n); k = ok[c]; self.when = np.where(k, np.clip(s, .02, .97)[c], self.when); self.one = np.where(k, 1, self.one)
        t = cv2.fillPoly(np.zeros((H, W), "u1"), [np.int32(TOWER)], 1).astype("f4"); self.tower = (G(t, 1.2) * np.clip((935 - y) / 120, 0, 1))[..., None]; self.when = np.where(t > 0, self.wave, self.when).astype("f4"); self.lit = lit[..., None]; self.sky = np.clip((222 - y) / 40, 0, 1)[..., None]
        g = G(cv2.erode(np.minimum(l, .2), np.ones((13, 9))), 2); self.dark = (np.clip(g, 0, .06) ** .6)[..., None] * np.array([.020, .028, .042], "f4") * (1 - self.sky)

    def frame(self, t, dt, spp, n):
        a, w, h = self.a, self.w, self.h; o0, o1 = a["out"]; u = float(np.clip((t - o0) / (o1 - o0), 0, 1)); p = u ** 1.1 * 1.02; f = np.where(self.one > 0, .008, .10); on = np.clip((self.when - p) / f + (0 if u else 9), 0, 1).astype("f4"); on = on * np.where((self.one > 0) & (self.when < p + .02) & (self.when > p) & (n % 5 < 2), .4, 1).astype("f4")
        glow = np.clip((self.wave - p) / .22 + 1, 0, 1) if u else np.ones_like(on); glow = (glow * (1 - self.tower[..., 0]) + 0 * on)[..., None]; tw = self.tower * float(np.clip((o1 - t) / .10, 0, 1)); body = self.X * (1 - self.lit); far = (1 - self.sky) * glow + self.sky * (1 - float(ease(u * 1.1)) * .99)
        x = body * np.maximum(far, tw) + self.lit * self.X * np.maximum(on[..., None] * (1 - self.sky) * (1 - self.tower) + self.sky * glow, tw) + self.dark * (1 - np.maximum(far, tw)); x = np.maximum(x, self.X * self.red * .8 * np.array([1, .25, .25], "f4"))
        z = keys(t, *[(k[0], k[1:]) for k in a["zoom"]]); q = w / 1920 / z[2]; M = np.float32([[q, 0, w / 2 - z[0] * 1920 * q], [0, q, h / 2 - z[1] * 1080 * q]]); x = np.maximum(cv2.warpAffine(x.astype("f4"), M, (w, h), flags=cv2.INTER_AREA if q < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), 0)
        lx, ly = M[0, 0] * a["lamp"][0] * 1920 + M[0, 2], M[1, 1] * a["lamp"][1] * 1080 + M[1, 2]; x = gl.lamp(x.astype("f4"), dict(pos=(0, 0, 1), at=(0, 0, 0), fov=90, ap=0), ((lx - w / 2) / (h / 2), -(ly - h / 2) / (h / 2), 0), 1., core=2.4, glow=.5); x = np.clip(x, 0, 1) ** (1 / 2.2) + grain(h, w, .8 * max(h / 1080, .5), n)[..., None] * .012; return (np.clip(x, 0, 1) * 255 + .5).astype("u1")
