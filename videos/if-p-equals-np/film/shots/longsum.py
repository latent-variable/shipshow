"""Two numbers to be multiplied, too long for the frame; then too long for the town, the planet and the galaxy. args: go (starts to pull back), dur, lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.gl import lamp_at
from kit.look import blur, ease

N = 260                                                          # digits in the strip, over and over


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; s = self.s = h / 1080; self.look = dict(exposure=1.05, vignette=.40, grain_=.024, bloom=.16, halation=.02); r = np.random.default_rng(33); self.mip = []; c = 256
        for k in range(2):
            F = typeset.font("wheel", 300); M = np.zeros((c, N * 128), "f4"); G = [typeset.mask(128, c, [(str(d), "wheel", 300, 64, 236, "ms")]) for d in range(10)]
            for i, d in enumerate(r.integers(0, 10, N)): M[:, i * 128:i * 128 + 128] = G[d]
            q = [M]
            while q[-1].shape[0] > 4: q.append(cv2.resize(q[-1], None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
            self.mip.append(q)
        S = 1400; y, x = np.mgrid[0:S, 0:S].astype("f4") / S * 2 - 1; x, y = x * 1.07, y * 1.07; d = np.hypot(x, y); n = typeset.noise; A = np.zeros((S, S, 3), "f4")          # a town at night, from straight above
        st = np.zeros((S, S), "f4")
        for an in np.linspace(0, np.pi, 9)[:-1]: e = np.array([np.cos(an + .2), np.sin(an + .2)]); cv2.line(st, tuple(int(v) for v in S / 2 - e * S * .5), tuple(int(v) for v in S / 2 + e * S * .5), .9, 2, cv2.LINE_AA)
        for q in (.10, .2, .33, .5, .7): cv2.ellipse(st, (S // 2, S // 2), (int(q * S / 2), int(q * S / 2 * .92)), 12, 0, 360, .75, 2, cv2.LINE_AA)
        dens = np.exp(-(d / .46) ** 2) * (1 + .5 * n(S, S, 60, 2)); pts = (r.random((S, S)) < np.clip(dens, 0, 1) * .085).astype("f4") * r.uniform(.3, 1.6, (S, S)); pts = cv2.GaussianBlur(pts.astype("f4"), (0, 0), .75) * 4; small = st * np.exp(-(d / .5) ** 2) * .30 * np.clip(1 + .8 * n(S, S, 7, 15), 0, 2) + pts
        self.city = small[..., None] * np.array([1.0, .56, .20], "f4") * 1.1 + cv2.GaussianBlur(small, (0, 0), 14)[..., None] * np.array([1., .45, .14], "f4") * .9
        z = np.sqrt(np.clip(1 - d * d, 0, 1)); lon, lat = np.arcsin(np.clip(x / np.sqrt(np.clip(1 - y * y, 1e-3, 1)), -1, 1)), np.arcsin(np.clip(y, -1, 1)); U, V = (lon * .32 + .5) * S, (lat * .32 + .5) * S; g = lambda sc, sd: cv2.remap(n(S, S, sc, sd), U.astype("f4"), V.astype("f4"), cv2.INTER_LINEAR); land = np.clip((g(190, 5) + .45 * g(50, 6) + .3 * g(16, 7) + .16 * g(6, 16) - .35) * 5, 0, 1); cl = np.clip((g(110, 8) + .8 * g(30, 9) + .55 * g(9, 10) + .3 * g(4, 14)) * .42 - .22, 0, 1)
        col = np.array([.008, .034, .085], "f4") * (1 - land[..., None]) + land[..., None] * np.array([.085, .072, .040], "f4") * (1 + .3 * g(12, 11))[..., None]; col = col * (1 - .85 * cl[..., None]) + .42 * cl[..., None]; sun = np.clip(-.62 * x - .42 * y + .62 * z + .06, 0, 1); rim = np.exp(-((d - .985) / .035) ** 2) * np.clip(-.7 * x - .5 * y + .35, 0, 1); self.earth = (col * sun[..., None] * 1.15 * (d < .995)[..., None] + (rim[..., None] * np.array([.10, .32, .75], "f4"))).astype("f4"); self.em = np.clip((1 - d) * S / 4, 0, 1).astype("f4")
        an, lr = np.arctan2(y, x), np.log(d + .02); arm = (.5 + .5 * np.cos(2 * (an - 3.4 * lr))) ** 2.2; dust = np.clip(n(S, S, 34, 12) * .35 + n(S, S, 9, 13) * .25 + .8, .1, 2); disk = np.exp(-d / .26) * (1 - np.clip((d - .8) / .2, 0, 1)); gal = disk * (.22 + 1.5 * arm * dust); core = np.exp(-(d / .075) ** 1.3); sp = cv2.GaussianBlur((r.random((S, S)) < .02 * np.clip(gal * 3, 0, 1)).astype("f4"), (0, 0), .8) * 3
        self.gal = gal[..., None] * np.array([.42, .55, 1.0], "f4") * 1.7 + core[..., None] * np.array([2.2, 1.6, .95], "f4") + sp[..., None] * np.array([1., .75, .8], "f4"); m = np.zeros((h, w, 3), "f4")
        for i in range(700): X, Y, b = r.integers(0, w), r.integers(0, h), r.pareto(1.6) * .05; m[Y, X] += np.array([(1., .8, .6), (.8, .9, 1.2), (1, 1, 1)][r.integers(3)], "f4") * min(b, 1.) * 6
        self.stars = cv2.GaussianBlur(m, (0, 0), .75 * max(s, .6)); y0, x0 = np.mgrid[0:h, 0:w].astype("f4") / s; self.desk = np.array([.02, .075, .21], "f4") * (1.2 - .55 * np.hypot((x0 - 760) / 1300, (y0 - 430) / 850))[..., None] * (1 + .02 * n(h, w, 2 * s, 3))[..., None]; self.r = r

    def sprite(self, x, im, R, c, an, k, sq=1., mask=None):
        """im drawn R pixels in radius round c."""
        w, h, s = self.w, self.h, self.s; S = im.shape[0]; q = R * s * 2 / S; C, Z = np.cos(an) * q, np.sin(an) * q; M = np.float32([[C, -Z * sq, c[0] * s - (C - Z * sq) * S / 2], [Z, C * sq, c[1] * s - (Z + C * sq) * S / 2]]); fl = cv2.INTER_LINEAR; b = im
        while q < .5 and b.shape[0] > 40: b = cv2.resize(b, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); mask = cv2.resize(mask, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA) if mask is not None else None; q *= 2; M[:, :2] *= 2
        z = cv2.warpAffine(b, M, (w, h), flags=fl); x = x * (1 - k * cv2.warpAffine(mask, M, (w, h), flags=fl)[..., None]) if mask is not None else x; return x + z * k

    def frame(self, t, dt, spp, n):
        w, h, s, a = self.w, self.h, self.s, self.a; u = np.clip((t - a["go"]) / (a["dur"] - a["go"]), 0, 1); e = (u * u * 1.35) / (.35 + u) if u < 1 else 1.; D = 470 * 10 ** (-5.0 * e) * (1 + .02 * t); lz = np.log10(D); fade = lambda lo, hi, v: float(np.clip((v - lo) / (hi - lo), 0, 1)); x = self.desk * fade(1.25, 2.1, lz); x = x + self.stars * (1 - fade(-.9, .3, lz)); an = -.055 - .10 * float(ease(e)); c = np.array([900., 560.])
        Rc = D * 190
        if 6 < Rc < 9000: x = self.sprite(x, self.city, Rc, c + [40, -30], .3, fade(3600, 1300, Rc) * fade(6, 40, Rc))
        Re = D * 4200
        if 1.5 < Re < 14000: x = self.sprite(x, self.earth, Re, c + np.array([-.10, .34]) * min(Re, 1500) * np.clip(Re / 1500, .4, 1.6), .1, fade(14000, 3000, Re) * fade(1.5, 8, Re), mask=self.em)
        Rg = D * 130000
        if Rg < 40000: x = self.sprite(x, self.gal, min(Rg, 30000), c + [30, 10], .5, fade(4200, 1100, Rg) ** 1.5, .52)
        L = np.zeros((h, w), "f4"); glow = 0; C, S = np.cos(an), np.sin(an); gap = max(D * .56, 8. + 19 * float(ease((e - .5) * 2)))
        for j, sg in ((0, -1), (1, 1)):
            q = self.mip[j]; lv = 0; f = D * s / 256 * 1.18
            while f * 2 ** lv < .5 and lv + 1 < len(q): lv += 1
            f *= 2 ** lv; m = q[lv]; oy = sg * gap * s; o = np.array([c[0] * s - S * oy, c[1] * s + C * oy])
            if D * s > 3.2:
                W = m.shape[1] * f; H = m.shape[0]; off = (.37 + .21 * j) * W
                for z in range(-2, 3) if W < 3 * w else (0,):
                    X = np.array([o[0] + C * (z * W - off), o[1] + S * (z * W - off)]); M = np.float32([[C * f, -S * f, X[0] + S * f * H / 2], [S * f, C * f, X[1] - C * f * H / 2]]); L = np.maximum(L, cv2.warpAffine(m, M, (w, h), flags=cv2.INTER_LINEAR))
            th = fade(7.5, 3.2, D * s)
            if th > 0: v = np.zeros((h, w), "f4"); cv2.line(v, tuple(int((o[i] - (C, S)[i] * 3000 * s) * 16) for i in (0, 1)), tuple(int((o[i] + (C, S)[i] * 3000 * s) * 16) for i in (0, 1)), 1., max(1, int(round(3 * s))), cv2.LINE_AA, 4); L = np.maximum(L, v * th * .95)
        x = x * (1 - np.clip(L, 0, 1)[..., None]) + L[..., None] * np.array([1.0, .93, .74], "f4") * 1.0; x = x + blur(L, 10 * s)[..., None] * np.array([.30, .22, .10], "f4") * (1 - fade(3, 60, D))
        return lamp_at(x.astype("f4"), dict(pos=(0, 0, 0), at=(0, 0, -1), fov=40, focus=12), *a["lamp"], 0, 1.).astype("f4")
