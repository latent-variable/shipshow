"""P and NP again, on a stage: two lights on a pale cloth. Everything in the small light is in the large one. Then the large one closes in. args: close, stop, enter (from, to: the small light comes in from the side), same (from, to: the large one closes until they are one), dur, lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.look import blur, ease
from kit.riso import Layer, red

CX, CY = 960, 560


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; s = self.s = h / 1080; self.look = dict(exposure=1.0, vignette=.25, grain_=.024, bloom=.10, halation=.04); n = typeset.noise; self.yx = np.mgrid[0:h, 0:w].astype("f4")[::-1] / s; x, y = self.yx; self.cl = (1 + .05 * n(h, w, 1.6 * s, 1) + .05 * n(h, w, 200 * s, 2) + .06 * np.sin(x / 260 + .7 * np.sin(y / 180)) + .025 * np.sin(y * 1.9) * np.sin(x * 1.9))[..., None]
        A, B = Layer(w, h), Layer(w, h); A.text("P", "print", 150, CX, CY - 150, "mm"); [A.text(l, "print", 56, CX, CY - 32 + 76 * i, "mm") for i, l in enumerate(("add two numbers", "sort a list", "the shortest way home"))]
        for l, q, r in (("the timetable", -615, -95), ("packing the truck", -612, 95), ("the bitcoin key", 612, -95), ("a giant sudoku", 612, 95)): B.text(l, "print", 54, CX + q, CY + r, "mm")
        self.A, self.B = A.f()[..., None], B.f()[..., None]; self.N = Layer(w, h).text("NP", "print", 128, CX, 0 + 540, "mm").f(); self.E = Layer(w, h).text("P = NP?", "print", 144, CX, CY, "mm").f()[..., None]; self.Q = Layer(w, h).text("?", "print", 150, CX + 470, CY, "mm").f()[..., None]

    def frame(self, t, dt, spp, n):
        a, s, w, h = self.a, self.s, self.w, self.h; x, y = self.yx; k = float(ease((t - a["close"]) / (a["stop"] - a["close"]))); rx, ry = 900 - 330 * k, 500 - 110 * k; px, py = 372, 262; e = a.get("enter"); go = 0. if not e else -1350 * (1 - float(ease((t - e[0]) / (e[1] - e[0])))); q = a.get("same"); j = 0. if not q else float(ease((t - q[0]) / (q[1] - q[0]))); rx, ry = rx + (px + 7 - rx) * j, ry + (py + 6 - ry) * j; wob = 3 * np.sin(t * 1.1); d1 = np.hypot((x - CX - go - wob * (1 - j)) / px, (y - CY) / py); d2 = np.hypot((x - CX + wob * (1 - j)) / rx, (y - CY) / ry); f = lambda d, e: np.clip((1 - d) / e + .5, 0, 1); e1, e2 = f(d1, .030)[..., None], f(d2, .026)[..., None]; rim1, rim2 = np.exp(-((d1 - .985) / .012) ** 2)[..., None], np.exp(-((d2 - .985) / .010) ** 2)[..., None]
        L = np.array([.012, .012, .018], "f4") + e2 * np.array([.13, .22, .37], "f4") * (1.10 - .25 * np.clip(d2, 0, 1))[..., None] + e1 * np.array([.40, .25, .06], "f4") + rim1 * np.array([.20, .10, .02], "f4") + rim2 * np.array([.03, .06, .12], "f4")
        M = np.float32([[1, 0, 0], [0, 1, (CY - (ry + py) / 2 - 540 + 4) * s]]); g = 1 - .42 * k; M = cv2.getRotationMatrix2D((CX * s, 540 * s), 0, g); M[1, 2] += (CY - (ry + py) / 2 - 540 + 4) * s; N = cv2.warpAffine(self.N, M, (w, h))[..., None]; A = cv2.warpAffine(self.A, np.float32([[1, 0, go * s], [0, 1, 0]]), (w, h))[..., None] if go else self.A; w0 = float(np.clip(1 - 2.2 * j, 0, 1)); ink = np.clip(A * w0 + N * w0 + self.E * float(np.clip(2.2 * j - 1.2, 0, 1)) + self.B * (float(np.clip((t - e[1] + .5) / .5, 0, 1)) if e else 1.) * (1 - float(np.clip((t - a["close"]) / .6, 0, 1))) + self.Q * (0. if q else float(np.clip((t - a["stop"] - .2) / .4, 0, 1))), 0, 1)
        X = L * self.cl * (1 - .95 * ink); red(X, *a["lamp"], s, .9, 5); return X.astype("f4")
