"""A desk calculator's green glass display: the year, counted up. args: a, b (years), go, stop, lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.look import blur
from kit.riso import Layer, red

ON = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg"}
Z = dict(a=(0, -1, 1, -1), b=(1, -1, 1, 0), c=(1, 0, 1, 1), d=(0, 1, 1, 1), e=(0, 0, 0, 1), f=(0, -1, 0, 0), g=(0, 0, 1, 0))


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; s = h / 1080; self.look = dict(exposure=1.0, vignette=.5, grain_=.022, bloom=.22, halation=.02); y, x = np.mgrid[0:h, 0:w].astype("f4") / s; hx = np.abs(np.sin(x * .29)) * .5 + np.abs(np.sin(y * .29 + .5 * x * .29)) * .5; self.mesh = (.78 + .22 * (hx > .32)).astype("f4")
        self.body = np.array([.0040, .0052, .0056], "f4") * (1 + .1 * typeset.noise(h, w, 3 * s, 2)[..., None]); self.sheen = np.clip(1 - np.abs(y - .22 * x - 40) / 170, 0, 1)[..., None] * np.array([.010, .013, .015], "f4"); self.off = self.seg("8888")

    def seg(self, s):
        L = Layer(self.w, self.h); W, H = 200, 235
        for i, c in enumerate(s):
            X = 300 + i * 350
            for k in ON[c]:
                x0, y0, x1, y1 = Z[k]; p, q = np.array([X + x0 * W - y0 * 34, 540 + y0 * H]), np.array([X + x1 * W - y1 * 34, 540 + y1 * H]); d = (q - p) / np.hypot(*(q - p)); L.line([p + d * 27, q - d * 27], 37)
        return L.f()

    def frame(self, t, dt, spp, n):
        a = self.a; k = np.clip((t - a["go"]) / (a["stop"] - a["go"]), 0, 1); yr = int(a["a"] + (a["b"] - a["a"]) * k + 1e-6); m = self.seg(str(yr)); self.p = m if t < dt / 2 or not hasattr(self, "p") else self.p + (m - self.p) * (1 - np.exp(-dt / a.get("glow", .09))); m = self.p; s = self.h / 1080; G = np.array([.10, .95, .62], "f4"); z = 1 + .05 * t / a["dur"]
        x = self.body + self.off[..., None] * .012 * G + (m * self.mesh)[..., None] * (G * .85 + .10) + (blur(m, 18 * s) * .30 + blur(m, 90 * s) * .30)[..., None] * G + self.sheen; M = cv2.getRotationMatrix2D((self.w / 2, self.h / 2), -3.5, .93 * z); x = cv2.warpAffine(x.astype("f4"), M, (self.w, self.h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); red(x, *a.get("lamp", (960, 985)), s, .9, 5); return x
