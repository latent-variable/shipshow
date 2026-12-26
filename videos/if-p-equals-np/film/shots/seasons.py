"""One window, one tree, one desk, from summer to snow without a cut. args: dur, lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.look import blur
from kit.riso import Layer, red


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; s = h / 1080; self.look = dict(exposure=1.0, vignette=.45, grain_=.026, bloom=.10, halation=.03); r = np.random.default_rng(19); self.y, self.x = np.mgrid[0:h, 0:w].astype("f4") / h; self.lf = []; T = Layer(w, h)
        def twig(x, y, an, l, z):
            if l < 26 or z < 1.4:
                for _ in range(13): self.lf.append((x + r.normal(0, 40), y + r.normal(0, 30), r.uniform(3, 8.5), r.uniform(0, 180), r.uniform(0, 1), r.uniform(0, 1)))
                return
            x1, y1 = x + l * np.cos(an), y + l * np.sin(an); T.line([(x, y), ((x + x1) / 2 + r.normal(0, l * .05), (y + y1) / 2), (x1, y1)], z)
            for d in (-.42, .38, -.05)[:3 if l < 150 else 2]: twig(x1, y1, an + d + r.normal(0, .16), l * r.uniform(.68, .82), z * .66)
        twig(1180, 980, -1.62, 250, 40); self.tree = blur(T.f(), 1.6 * s); self.n = typeset.noise(h, w, 90 * s, 3); self.n2 = typeset.noise(h, w, 7 * s, 5); self.sn = r.uniform(0, 1, (260, 4)); self.r = r
        F = Layer(w, h).rect(0, 0, 1920, 1080)
        for i in range(3):
            for j in range(2): F.rect(330 + i * 440, 60 + j * 400, 410, 370, 0, 0)
        self.F = F.f(); self.edge = np.clip(self.F - cv2.warpAffine(self.F, np.float32([[1, 0, 5 * s], [0, 1, 6 * s]]), (w, h), borderMode=cv2.BORDER_REPLICATE), 0, 1)

    def frame(self, t, dt, spp, n):
        k = np.clip(t / self.a["dur"], 0, 1); g = lambda a, b: float(np.clip((k - a) / (b - a), 0, 1)); au, fall, wi = g(.22, .42), g(.40, .64), g(.62, .82); s = self.h / 1080; y = self.y[..., None]; c = lambda *q: np.array(q, "f4"); mix = lambda a, b, u: a * (1 - u) + b * u
        top = mix(mix(c(.16, .38, .62), c(.50, .34, .20), au), c(.30, .36, .44), wi); bot = mix(mix(c(.62, .72, .66), c(.95, .58, .22), au), c(.55, .60, .68), wi); x = top * (1 - y) + bot * y + .02 * self.n[..., None]
        hill = np.clip((self.y - .70 - .05 * np.sin(self.x * 2.1 + .5) - .006 * self.n2) * 90, 0, 1)[..., None]; x = x * (1 - hill) + hill * mix(mix(c(.10, .24, .05), c(.28, .15, .04), au), c(.62, .68, .78), wi) * (1 + .10 * self.n2[..., None] + .10 * self.n[..., None])
        x = x * (1 - self.tree[..., None]) + self.tree[..., None] * mix(c(.050, .034, .022), c(.10, .10, .115), wi)
        sh = np.clip(.62 + .34 * self.n + .16 * self.n2 + .5 * (.45 - self.y), .22, 1.5)[..., None]
        for q in range(3):
            L = Layer(self.w, self.h)
            for i, (X, Y, z, an, p, v) in enumerate(self.lf):
                if i % 3 != q: continue
                d = np.clip((fall * 1.25 - p) * 3, 0, 1); Y1 = Y + d * d * (840 + 60 * v - Y); a_ = 1 - wi
                if a_ <= 0: continue
                L.disc(X + 4 * np.sin(1.7 * t + 6 * p) + 60 * d * np.sin(5 * d + 6 * v), Y1, z * a_, 255, z * .55, an + 200 * d)
            m = blur(L.f(), 2.6 * s)[..., None] * (.70, .62, .85)[q]; x = x * (1 - m) + m * mix((c(.10, .26, .035), c(.17, .36, .06), c(.055, .15, .03))[q], (c(.72, .22, .025), c(.85, .42, .05), c(.42, .09, .02))[q] * .55, au) * sh
        if wi > 0:
            L = Layer(self.w, self.h)
            for X, Y, z, p in self.sn: L.disc(((X + .03 * np.sin(t + 6 * p)) % 1) * 1920, ((Y + t * (.13 + .15 * z)) % 1) * 1080, 2.5 + 5 * z)
            x += blur(L.f(), 1.6 * s)[..., None] * wi * .55; cap = np.clip(self.tree - cv2.warpAffine(self.tree, np.float32([[1, 0, 0], [0, 1, 7 * s]]), (self.w, self.h)), 0, 1)[..., None] * wi; x = x * (1 - cap) + cap * .85
        x = blur(x, 2.2 * s) * (.80 + .10 * self.n[..., None]); lit = blur(x, 60 * s); R = c(.030, .022, .017); f = self.F[..., None]; x = x * (1 - f) + f * (R + .035 * lit) + self.edge[..., None] * lit * .30
        L = Layer(self.w, self.h).rect(0, 905, 1920, 300)                                                                 # the desk, and what is done, which grows
        for i in range(3 + int(22 * k)): L.rect(520 + 9 * np.sin(i * 7.3), 896 - i * 9.5, 360, 8.6)
        L.poly([(1330, 905), (1352, 890), (1452, 890), (1474, 905)]).line([(1400, 892), (1372, 760), (1440, 640)], 11).poly([(1392, 668), (1428, 604), (1492, 640), (1510, 742)]); d = L.f()[..., None]; de = np.clip(L.f() - cv2.warpAffine(L.f(), np.float32([[1, 0, 0], [0, 1, 4 * s]]), (self.w, self.h), borderMode=cv2.BORDER_REPLICATE), 0, 1)[..., None]
        x = x * (1 - d) + d * c(.020, .016, .014) + de * lit * .7; gl = np.exp(-(((self.x - 1.22) / .33) ** 2 + ((self.y - .86) / .075) ** 2))[..., None] * (.25 + .75 * wi); x += gl * c(.42, .22, .07) * .8
        red(x, *self.a.get("lamp", (165, 470)), s, .9, 5); return x.astype("f4")
