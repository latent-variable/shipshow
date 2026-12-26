"""An intercepted line on paper tape, a strip across ochre felt. One number is cut out of it and taken. args: stop, take, lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.look import blur, ease
from kit.riso import Layer, red

CODE = ("-----", ".----", "..---", "...--", "....-", ".....", "-....", "--...", "---..", "----.")


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; s = h / 1080; self.look = dict(exposure=1.15, vignette=.75, grain_=.028, bloom=.05, halation=.05)
        c = typeset.noise(h, w, 2.4, 3) * .16 + typeset.noise(h, w, 300 * s, 4) * .10; y, x = np.mgrid[0:h, 0:w].astype("f4"); v = np.sin(x * 2.2) * np.sin(y * 2.2) * .10
        self.cloth = np.array([.105, .062, .012], "f4") * np.clip(1 + c + v, .2, 2)[..., None]; self.li = (1.25 * np.exp(-(((x / w - .42) / .42) ** 2 + ((y / h - .45) / .5) ** 2)) + .06)[..., None]
        self.H = int(400 * s); W = self.W = int(5200 * s); P = typeset.paper(self.H, W, 9, (.72, .64, .47), .5)[0]; L = Layer(W, self.H); u = 1080 / 400; x0 = 260
        for d in "7362850":
            for i, k in enumerate(CODE[int(d)]): L.rect((x0 - 262 + i * 110) * u, 62 * u, (88 if k == "-" else 26) * u, 30 * u, 12 * u)
            L.text(d, "typed", 230 * u, x0 * u, 232 * u, "mm"); x0 += 700
        for i in range(0, 5200, 40): L.disc(i * u, 372 * u, 5 * u, 130)
        self.t = P * (1 - np.clip(typeset.ink(L.f(), 3, .15, 1.2, 2.6), 0, 1)[..., None] * np.array([.95, .93, .88], "f4")); self.cx = 260 + 700 * 4

    def put(self, x, x0, x1, dx, dy, ang, lift):
        """a piece of the strip, between two places along it"""
        s = self.h / 1080; a, b = int(x0 * s), int(x1 * s); p = self.t[:, max(a, 0):b]; m = np.ones(p.shape[:2], "f4"); M = cv2.getRotationMatrix2D((p.shape[1] / 2, p.shape[0] / 2), ang, 1); M[:, 2] += (max(x0, 0) * s + dx * s, dy * s)
        g = lambda i, ox, oy: cv2.warpAffine(i, M + np.float32([[0, 0, ox], [0, 0, oy]]), (self.w, self.h), flags=cv2.INTER_LINEAR); sh = blur(g(m, (10 + 60 * lift) * s, (14 + 90 * lift) * s), (7 + 26 * lift) * s)[..., None]
        k = g(m, 0, 0)[..., None]; return x * (1 - .75 * sh) * (1 - k) + g(p, 0, 0) * (1 + .25 * lift)

    def frame(self, t, dt, spp, n):
        a = self.a; e = 1 - (1 - np.clip(t / a["stop"], 0, 1)) ** 2.4; off = 960 - self.cx + 1500 * (1 - e) - 6 * t; k = float(ease((t - a["take"]) / 1.0)); x = self.cloth.copy(); c = self.cx
        y = 330
        if k <= 0: x = self.put(x, 0, 5190, off, y, 3 * 0 + 0, 0)
        else: x = self.put(x, 0, c - 345, off - 8 * min(1, k * 6), y, 0, 0); x = self.put(x, c + 345, 5190, off + 8 * min(1, k * 6), y, 0, 0); x = self.put(x, c - 345, c + 345, off + 40 * k, y - 40 * k - 250 * k * k, 8 * k, k)
        x = x * self.li; M = cv2.getRotationMatrix2D((self.w / 2, self.h / 2), 5, 1.06); x = cv2.warpAffine(x, M, (self.w, self.h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); red(x, *a.get("lamp", (150, 170)), self.h / 1080, .9, 5); return x.astype("f4")
