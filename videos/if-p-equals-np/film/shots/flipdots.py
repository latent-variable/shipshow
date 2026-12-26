"""A departures board of 256 discs, all turning, until every one has stopped. args: out (last one stops), dur, lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.look import blur, ease
from kit.riso import Layer, red


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; s = h / 1080; self.look = dict(exposure=1.05, vignette=.45, grain_=.024, bloom=.08, halation=.03); r = np.random.default_rng(256); self.b = r.integers(0, 2, 256); self.ph = r.uniform(0, 6.28, 256); self.v = r.uniform(17, 27, 256)
        o = np.array([i % 32 for i in range(256)]) / 31 + r.uniform(-.16, .16, 256); self.stop = np.sort(r.uniform(0, 1, 256))[np.argsort(np.argsort(o))] ** .8 * (a["out"] - .5) + .5; self.stop[131] = a["out"] + .35
        self.n = typeset.noise(h, w, 2.5 * s, 3); self.g = (np.mgrid[0:h, 0:w][1] / w).astype("f4")

    def frame(self, t, dt, spp, n):
        w, h, a = self.w, self.h, self.a; s = h / 1080; Y, D, E = Layer(w, h), Layer(w, h), Layer(w, h)
        for i in range(256):
            x, y = 73 + (i % 32) * 57.2, 300 + (i // 32) * 68; D.disc(x, y, 27)
            q = t - self.stop[i]; p = 0 if q > .12 else self.ph[i] + self.v[i] * t if q < 0 else 1.2 * (1 - q / .12); face = self.b[i] if q >= 0 else np.cos(p) > 0; k = abs(np.cos(p)); (Y if face else E).disc(x, y, 24.5, ry=max(24.5 * k, 2)); Y.disc(x + 17, y + 17, 3.4)
        x = np.array([.012, .013, .014], "f4") * (1 + .1 * self.n)[..., None] * np.ones((h, w, 1), "f4"); lit = (.45 + .75 * np.exp(-((self.g - .28 - .10 * t) / .42) ** 2))[..., None]; m = D.f()[..., None]; x = x * (1 - m) + m * .0012; e = E.f()[..., None]; x = x * (1 - e) + e * np.array([.021, .022, .022], "f4") * lit * 1.5; y = Y.f(); sh = np.clip(y - np.roll(y, int(4 * s), 0), 0, 1); x = x * (1 - y[..., None]) + y[..., None] * np.array([.92, .66, .015], "f4") * lit * .95; x += sh[..., None] * .10 * np.array([1, .9, .4], "f4")
        k = t / a["dur"]; q = np.float32([(-250 + 60 * k, 60), (1850, -110 + 30 * k), (2060 - 60 * k, 1030), (-60, 1240)]) * s; M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), q); x = cv2.warpPerspective(x.astype("f4"), M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); red(x, *a["lamp"], s, .9, 5); return x
