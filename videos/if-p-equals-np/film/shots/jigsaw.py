"""What was ever read: a jigsaw of figures with most of it missing. args: off (when the light goes), dur, lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.look import blur
from kit.riso import Layer, red

G = 174
HAVE = [(1, 1), (2, 1), (2, 2), (3, 2), (6, 0), (7, 0), (8, 3), (8, 4), (7, 4), (9, 3), (4, 4), (0, 4), (10, 1), (5, 2)]


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; s = self.s = h / 1080; self.look = dict(exposure=1.1, vignette=.5, grain_=.026, bloom=.08, halation=.03); r = np.random.default_rng(80); n = typeset.noise; V = r.choice([-1, 1], (12, 7)); U = r.choice([-1, 1], (12, 7)); y, x = np.mgrid[0:h, 0:w].astype("f4") / s; tab = np.array([.105, .020, .040], "f4") * (1 + .12 * n(h, w, 2 * s, 1) + .22 * n(h, w, 260 * s, 2))[..., None]; T = Layer(w, h)
        for j in range(12):
            for i in range(9): T.text("".join(map(str, r.integers(0, 10, 5))), "typed", 58, 100 + i * 225, 60 + j * 92, "mm")
        ink = T.f()[..., None]; pap = np.array([.70, .64, .48], "f4") * (1 + .05 * n(h, w, 2.2 * s, 3) + .05 * n(h, w, 90 * s, 4))[..., None] * (1 - .88 * ink); X = tab
        knob = lambda p, q, sg: [(p[0] + (q[0] - p[0]) * u + sg * v * (q[1] - p[1]), p[1] + (q[1] - p[1]) * u - sg * v * (q[0] - p[0])) for u, v in ((0, 0), (.36, .0), (.41, .035), (.37, .11), (.40, .20), (.5, .235), (.60, .20), (.63, .11), (.59, .035), (.64, .0))]
        for i, j in HAVE:
            x0, y0 = 5 + i * G, 105 + j * G; c = [(x0, y0), (x0 + G, y0), (x0 + G, y0 + G), (x0, y0 + G)]; P = knob(c[0], c[1], U[i, j]) + knob(c[1], c[2], V[i + 1 if i < 11 else i, j]) + knob(c[2], c[3], -U[i, j + 1]) + knob(c[3], c[0], -V[i, j]); m = Layer(w, h).poly(P).f(); m = cv2.GaussianBlur(m, (0, 0), .8 * s); e = cv2.GaussianBlur(m, (0, 0), 2.2 * s); b = np.clip(e - np.roll(e, (int(3 * s) or 1, int(3 * s) or 1), (0, 1)), -.5, .5)[..., None]; sh = blur(np.roll(m, (int(10 * s), int(8 * s)), (0, 1)), 7 * s)[..., None]; M = m[..., None]; X = X * (1 - .65 * sh * (1 - M)); X = X * (1 - M) + M * pap * (1 + 1.1 * b)
        self.x = (X * (.16 + 1.05 * np.exp(-((x - 880) / 800) ** 2 - ((y - 500) / 480) ** 2))[..., None] * np.array([1.05, 1., .90], "f4")).astype("f4")

    def frame(self, t, dt, spp, n):
        a, s = self.a, self.s; on = 1 - float(np.clip((t - a["off"]) / .10, 0, 1)); k = t / a["dur"]; X = cv2.warpAffine(self.x * (on * .985 + .015), cv2.getRotationMatrix2D((self.w * .5, self.h * .5), 4 - 1.2 * k, 1.16 - .06 * k), (self.w, self.h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); red(X, *a["lamp"], s, .9, 5); return X
