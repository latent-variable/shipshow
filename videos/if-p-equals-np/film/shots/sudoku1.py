"""A sudoku out of a newspaper, with exactly one answer: empty; filled in, and checked row by row in a second; then rubbed out, and to be found again.
Last, a low light shows that the answer was pressed into the paper all along. args: fill (from, to), check, find, seen, dur, lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.look import blur, ease
from kit.riso import Layer, red

C, X0, Y0 = 104, 492, 72
CLUES = "000003045250008760036200108005001400400050000618007000500809000360070809092000000"          # 32 of them, and a solver that counts every answer finds one
ANSWER = "189763245254198763736245198925681437473952681618437952547829316361574829892316574"


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; s = self.s = h / 1080; self.look = dict(exposure=1.05, vignette=.36, grain_=.022, bloom=.05, halation=.02); r = np.random.default_rng(81); n = typeset.noise
        g, given = (np.array([int(c) for c in x]).reshape(9, 9) for x in (ANSWER, CLUES)); given = given > 0; self.grid = g
        L = Layer(w, h)
        for i in range(10): k = 9 if i % 3 == 0 else 3; L.line([(X0 - 3, Y0 + C * i), (X0 + 9 * C + 3, Y0 + C * i)], k).line([(X0 + C * i, Y0 - 3), (X0 + C * i, Y0 + 9 * C + 3)], k)
        self.rows, every = [], Layer(w, h)
        for i in range(9):
            R = Layer(w, h)
            for j in range(9):
                x, y = X0 + C * (j + .5), Y0 + C * (i + .5); every.text(str(g[i, j]), "hand", 92, x, y, "mm")
                L.text(str(g[i, j]), "print", 74, x, y, "mm") if given[i, j] else R.text(str(g[i, j]), "hand", 92, x + r.normal(0, 3), y + r.normal(0, 3), "mm", r.normal(0, 3))
            y = Y0 + C * (i + .5); T = Layer(w, h).line([(X0 + 9 * C + 42, y + 4), (X0 + 9 * C + 62, y + 28), (X0 + 9 * C + 108, y - 34)], 9); self.rows.append((R.f()[..., None], T.f()[..., None]))
        self.L = L.f()[..., None]; self.g1 = (1 + .30 * n(h, w, 1.5 * s, 4))[..., None]; self.pap = np.array([.60, .58, .50], "f4") * (1 + .04 * n(h, w, 1.8 * s, 1) + .03 * n(h, w, 90 * s, 2))[..., None]
        m = cv2.GaussianBlur(every.f(), (0, 0), 2.4 * s); gx, gy = cv2.Sobel(m, 5, 1, 0) / 8, cv2.Sobel(m, 5, 0, 1) / 8; free = np.repeat(np.repeat(~given, 1, 0), 1, 1); F = Layer(w, h); [F.rect(X0 + C * j + 6, Y0 + C * i + 6, C - 12, C - 12) for i in range(9) for j in range(9) if free[i, j]]
        self.rel = (np.clip((gx * .95 + gy * .35) * 5.5 * s, -1, 1) * F.f() * (h / 1080) ** 0)[..., None]; y, x = np.mgrid[0:h, 0:w].astype("f4") / s; self.x = x; self.warm = (.62 + .55 * np.exp(-((x - 760) / 900) ** 2 - ((y - 400) / 700) ** 2))[..., None]; self.rake = np.exp(-x / 1500)[..., None]

    def frame(self, t, dt, spp, n):
        a, s, w, h = self.a, self.s, self.w, self.h; e = float(ease((t - a["seen"]) / .8)); lead = 0; u = float(np.clip((t - a["fill"][0]) / (a["fill"][1] - a["fill"][0]), 0, 1)) * 1.01
        for i, (R, T) in enumerate(self.rows):
            out = 1 - .95 * float(ease((t - a["find"] - .07 * i) / .5)); lead = lead + R * out * .80 * np.clip((X0 + 9 * C * (u * 9 - i) - self.x[..., None]) / 14, 0, 1) + T * out * float(np.clip((t - a["check"] - .10 * i) / .10, 0, 1)) * .9
        X = self.pap * (self.warm * (1 - .62 * e) + e * .95 * self.rake) * (1 + 1.5 * e * self.rel); X = X * (1 - .93 * self.L); X = X * (1 - np.clip(lead, 0, 1) * .86 * np.clip(self.g1, .5, 1)) + np.clip(lead, 0, 1) * np.array([.02, .022, .03], "f4")
        k = t / a["dur"]; M = cv2.getRotationMatrix2D((w / 2, h / 2), 5.5 - 1.5 * k, .98 + .05 * k); X = cv2.warpAffine(X.astype("f4"), M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); red(X, *a["lamp"], s, .9, 5); return X
