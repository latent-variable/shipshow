"""INTERMISSION, on a plain card. args: style ("desert": sand and one headlamp; "gala": a stiff cream card on red cloth), dur, lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.look import blur
from kit.riso import Layer, red


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; s = self.s = h / 1080; self.look = dict(exposure=1.0, vignette=.4, grain_=.026, bloom=.10, halation=.04); n = typeset.noise; y, x = np.mgrid[0:h, 0:w].astype("f4") / s; L = Layer(w, h); W = []; F = 124 if a["style"] == "gala" else 150
        for c in "INTERMISSION": k = np.flatnonzero(Layer(960, 540).text(c, "print", F, 500, 535, "mm").f().max(0) > .3) * 2; W.append((k[0] - 500, k[-1] + 2 - 500))   # each letter's own ink, so the gaps between them are equal
        gap = .29 * F; X = 960 - (sum(b - a for a, b in W) + 11 * gap) / 2
        for c, (a0, a1) in zip("INTERMISSION", W): L.text(c, "print", F, X - a0, 535, "mm"); X += a1 - a0 + gap
        m = L.f()[..., None]
        if a["style"] == "desert":
            beam = np.exp(-((y - 540 - (1980 - x) * .03) / (70 + (1980 - x) * .20)) ** 2) * np.exp(-(1980 - x) / 1500); g = 1 + .22 * n(h, w, 1.7 * s, 1) + .10 * n(h, w, 60 * s, 2); self.x = (np.array([.012, .010, .008], "f4") + beam[..., None] * np.array([.10, .072, .030], "f4")) * g[..., None] * (1 - m) + m * np.array([.95, .66, .24], "f4") * (.42 + .75 * beam[..., None]) * (1 + .5 * (g[..., None] - 1))
        else:
            cloth = np.array([.13, .010, .014], "f4") * (1 + .30 * n(h, w, 1.6 * s, 1) + .5 * np.sin(x / 95 + .5 * np.sin(y / 300)))[..., None]; C = Layer(w, h).rect(170, 300, 1580, 470, 10).f(); R = Layer(w, h)
            for d, t in ((26, 5), (40, 2)):
                q = [(170 + d, 300 + d), (1750 - d, 300 + d), (1750 - d, 770 - d), (170 + d, 770 - d)]; R.line(q + [q[0]], t)
            r = R.f()[..., None]; sh = blur(np.roll(C, (int(16 * s), int(12 * s)), (0, 1)), 16 * s)[..., None]; pap = np.array([.52, .48, .38], "f4") * (1 + .03 * n(h, w, 2 * s, 4))[..., None]; pap = pap * (1 - r) + r * np.array([.46, .30, .09], "f4"); pap = pap * (1 - .95 * m) + .95 * m * np.array([.012, .006, .006], "f4"); C = C[..., None]; self.x = (cloth * (1 - .8 * sh) * (1 - C) + C * pap) * (.55 + .5 * np.exp(-((x - 900) / 1000) ** 2 - ((y - 420) / 700) ** 2))[..., None]
        self.x = self.x.astype("f4")

    def frame(self, t, dt, spp, n):
        e = float(np.clip(t / .15, 0, 1)); Z = 1.0 + .012 * t; X = cv2.warpAffine(self.x * e, cv2.getRotationMatrix2D((self.w / 2, self.h / 2), 0, Z), (self.w, self.h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); red(X, *self.a["lamp"], self.s, .9, 5); return X
