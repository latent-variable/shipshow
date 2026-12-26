"""A fogged window at night, snow going by outside, and a sum done on it with a fingertip. args: letters, nums, page, sum (when each line is written), lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.look import blur
from kit.riso import Layer, red
from shots.desk import PAGE, digits, plus


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; self.look = dict(exposure=1.0, vignette=.5, grain_=.026, bloom=.10, halation=.03, tint=(.96, 1., 1.05))
        r = np.random.default_rng(42); y, x = np.mgrid[0:h, 0:w].astype("f4") / h; s = h / 1080
        b = np.array([.010, .022, .060], "f4") * (1.6 - y[..., None]); L = Layer(w, h)
        for i in range(5): L.rect(120 + i * 390 + r.uniform(-30, 30), 380 + r.uniform(-80, 60), 270, 900, 0, 60)
        b = b * (1 - .8 * blur(L.f(), 22 * s)[..., None])
        for _ in range(26): X, Y, R, k = r.uniform(0, w / h), r.uniform(.35, .95), r.uniform(.018, .042), r.uniform(.04, .22); d = np.hypot(x - X, y - Y); b += (np.clip((R - d) * 260, 0, 1) * k)[..., None] * np.array([.62, .30, .085], "f4")
        self.out = b; self.fl = r.uniform(0, 1, (90, 4)); n = typeset.noise(h, w, 260 * s, 5) * .10 + typeset.noise(h, w, 34 * s, 6) * .035 + typeset.noise(h, w, 2.2 * s, 7) * .045
        self.fog = np.clip(.80 + n - .30 * np.clip(np.hypot(x - .9, (y - .5) * 1.7) - .72, 0, 1), 0, .95); self.frame_ = Layer(w, h).rect(0, 0, 60, 1080).rect(1868, 0, 60, 1080).rect(0, 1040, 1920, 60).rect(0, 0, 1920, 26).f()
        m = "COMEHOME"; d = digits(m); p = PAGE[40:56]; X, D = 480, 86; self.rows = []
        for key, y0, txt, z, step in (("letters", 235, m, 150, 2), ("nums", 420, d, 118, 1), ("page", 585, p, 118, 1), ("sum", 800, plus(d, p), 118, 1)):
            L = Layer(w, h)
            for i, c in enumerate(txt): L.text(c, "hand", z, X + (step * i + (step - 1) * .5) * D, y0, "mm", r.normal(0, 2))
            if key != "letters": L.text({"nums": "message", "page": "page", "sum": "send"}[key], "hand", 74, 400, y0, "rm")
            if key == "sum": L.line([(230, 693), (1820, 700)], 8)
            self.rows.append((a[key], self.fat(L.f(), 5.5 * s if key != "letters" else 7 * s), X - 330 if key != "letters" else X - 60, 1.1))
        L = Layer(w, h).text("3 + 7 is 10: keep the 0", "hand", 70, 540, 950, "lm").line([(600, 905), (578, 862)], 5); self.rows.append((a["sum"] + 1.3, self.fat(L.f(), 3 * s), 500, .8))
        self.drip = [(X + r.uniform(0, 1300), y0, r.uniform(.6, 3), r.uniform(50, 170)) for y0 in (290, 470, 850, 850, 640) for _ in range(2)]

    def fat(self, m, r):
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * int(r) + 1,) * 2); return cv2.GaussianBlur(cv2.dilate(m, k), (0, 0), max(.6, r * .28))

    def frame(self, t, dt, spp, n):
        w, h, s = self.w, self.h, self.h / 1080; b = self.out.copy(); L = Layer(w, h)
        for x, y, z, p in self.fl: L.disc(((x + .03 * np.sin(t + 6 * p) - .02 * t) % 1) * 1920, ((y + t * (.10 + .14 * z)) % 1.1) * 1100, 4 + 9 * z, int(70 + 110 * z))
        b += blur(L.f(), 3.2 * s)[..., None] * np.array([.16, .20, .28], "f4"); xs = np.arange(w, dtype="f4") / s; m = np.zeros((h, w), "f4")
        for t0, k, x0, d in self.rows:
            if t > t0: m = np.maximum(m, k * np.clip((x0 + (1900 - x0) * (t - t0) / d - xs) / 26, 0, 1)[None])
        D = Layer(w, h)
        for x, y, t0, l in self.drip:
            q = np.clip((t - self.a["sum"] * (.3 if y < 700 else 1) - t0) / 2.5, 0, 1)
            if q > 0: D.line([(x, y), (x + 2, y + l * q)], 5).disc(x + 2, y + l * q, 5.5)
        m = np.maximum(m, .8 * D.f()); f = (self.fog * (1 - m))[..., None]; e = np.clip(m - np.roll(m, int(4 * s), 0), 0, 1)[..., None]
        x = b * (1 - .55 * m[..., None]) * (1 - f) + f * (np.array([.27, .34, .43], "f4") * .60 + .9 * blur(b, 40 * s)) + e * .16; x *= 1 - .97 * self.frame_[..., None]
        red(x, *self.a.get("lamp", (90, 990)), s, .9, 5); return x
