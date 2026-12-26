"""A card from a drawer, on slate. Two lines were printed on it; what was filled in is filled in as he says it. args: rows ((printed, typed, t), ...), dur, lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.look import blur, keys
from kit.riso import Layer, red


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; s = self.s = h / 1080; self.look = dict(exposure=1.05, vignette=.42, grain_=.022, bloom=.05, halation=.02); n = typeset.noise; y, x = np.mgrid[0:h, 0:w].astype("f4") / s; self.L = (.22 + .95 * np.exp(-((x - 700) / 900) ** 2 - ((y - 330) / 620) ** 2))[..., None].astype("f4"); self.bg = np.array([.040, .052, .066], "f4") * (1 + .16 * n(h, w, 1.8 * s, 1) + .09 * n(h, w, 90 * s, 2) + .10 * n(h, w, 9 * s, 3))[..., None]
        self.card = np.array([.72, .42, .38], "f4") * (1 + .05 * n(h, w, 1.5 * s, 4) + .05 * n(h, w, 220 * s, 5) + .03 * n(h, w, 20 * s, 6))[..., None]; self.R = Layer(w, h).rect(180, 120, 1560, 690, 16).f(); P = Layer(w, h)
        for i, r in enumerate(a["rows"]): Y = 330 + 280 * i; P.text(r[0], "print", 78, 260, Y, "ls").line([(900, Y + 14), (1660, Y + 14)], 3)
        self.P = P.f() * np.clip(.92 + .08 * n(h, w, 3 * s, 8), 0, 1); self.T = [r[1] for r in a["rows"]]; self.a_t = [r[2] for r in a["rows"]]

    def frame(self, t, dt, spp, n):
        w, h, s = self.w, self.h, self.s; L = Layer(w, h)
        for i, (c, t0) in enumerate(zip(self.T, self.a_t)):
            k = int(np.clip((t - t0) * 13 + 1, 0, len(c))) if t >= t0 else 0
            for j in range(k): L.text(c[j], "typed", 104, 960 + 74 * j, 330 + 280 * i + (-1) ** j * 1.6, "ms")
        ty = L.f(); ty = np.clip(np.maximum(ty, 1.6 * cv2.GaussianBlur(ty, (0, 0), 1.6 * s)) * (.86 + .10 * typeset.noise(h, w, 2.2 * s, 9)), 0, 1); c = self.card * (1 - .97 * self.P[..., None] * np.array([1., .97, .90], "f4")); c = c * (1 - .93 * ty[..., None]); z, an, dx = keys(t, (0, (1.0, -3.2, 0)), (self.a["dur"], (1.055, -2.5, -12))); M = cv2.getRotationMatrix2D((960 * s, 470 * s), -an, z); M[0, 2] += dx * s; f = lambda q: cv2.warpAffine(q.astype("f4"), M, (w, h), flags=cv2.INTER_LINEAR); m = f(self.R)[..., None]; sh = blur(np.roll(np.roll(m[..., 0], int(20 * s), 0), int(12 * s), 1), 16 * s)
        x = self.bg * (1 - .8 * sh[..., None]); x = (x * (1 - m) + f(c) * m) * self.L; red(x, *self.a["lamp"], s, .9, 5); return x.astype("f4")
