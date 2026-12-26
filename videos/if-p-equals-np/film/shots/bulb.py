"""A bare bulb on a flex, seen from underneath, in a room painted green to the shoulder. args: text, dur, lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.look import blur
from kit.riso import Layer, red


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; s = h / 1080; self.look = dict(exposure=1.0, vignette=.45, grain_=.028, bloom=.16, halation=.05); self.y, self.x = np.mgrid[0:h, 0:w].astype("f4") / s; n = typeset.noise(h, w, 240 * s, 1) * .10 + typeset.noise(h, w, 30 * s, 2) * .05; g = Layer(w, h)
        for j in range(10):
            g.line([(0, j * 120 + 20), (1920, j * 120 + 20)], 5)
            for i in range(9): g.line([(i * 250 + (j % 2) * 125, j * 120 + 20), (i * 250 + (j % 2) * 125, j * 120 + 140)], 5)
        g = g.f(); g = cv2.GaussianBlur(g, (0, 0), 1.6 * s); up = np.clip((640 - self.y) / 3, 0, 1)[..., None]; self.al = (np.array([.52, .47, .33], "f4") * up + np.array([.035, .115, .070], "f4") * (1 - up)) * (1 + n)[..., None] * (1 - .45 * g)[..., None]; self.rel = np.clip(g - np.roll(g, int(3 * s), 0), -1, 1); self.al *= 1 - .7 * np.exp(-((self.y - 640) / 5) ** 2)[..., None]
        t = typeset.ink(Layer(w, h).text(a["text"], "print", 118, 1250, 830, "mm").f(), 4, .6, 1.2, 1.5) * (1 - .6 * g); self.al = self.al * (1 - t[..., None]) + t[..., None] * np.array([.74, .72, .60], "f4")

    def frame(self, t, dt, spp, n):
        s = self.h / 1080; an = .16 * np.exp(-t / 14) * np.sin(1.9 * t + .4); P = np.array([560, -620]); q = lambda u, v: P + np.array([np.sin(an) * v + np.cos(an) * u, np.cos(an) * v - np.sin(an) * u]); c = q(0, 1010); d2 = (self.x - c[0]) ** 2 + (self.y - c[1]) ** 2
        x = self.al * (1.5 / (1 + d2 / 420 ** 2) + .035)[..., None] * np.array([1., .80, .50], "f4"); x *= 1 + .35 * self.rel[..., None]
        L = Layer(self.w, self.h).line([q(0, 0), q(0, 820)], 9).poly([q(-46, 800), q(46, 800), q(50, 870), q(-50, 870)]); C = Layer(self.w, self.h).poly([q(-44, 866), q(44, 866), q(38, 930), q(-38, 930)]); b = L.f()[..., None]; x = x * (1 - b) + b * .012; b = C.f()[..., None]; x = x * (1 - b) + b * np.array([.42, .29, .12], "f4") * (.4 + .6 * np.sin(self.y * .42)[..., None] ** 2)
        G = Layer(self.w, self.h).poly([q(-40, 925), q(40, 925), q(78, 985), q(-78, 985)]).disc(*q(0, 1040), 104); g = G.f(); rim = np.clip(g - blur(g, 16 * s), 0, 1); x = x * (1 - .10 * g[..., None]) + g[..., None] * np.array([.55, .33, .11], "f4") * .9 + rim[..., None] * np.array([1., .7, .35], "f4") * .5
        f = Layer(self.w, self.h).line([q(-13, 930), q(-34, 1015)], 3).line([q(13, 930), q(34, 1015)], 3).f(); z = Layer(self.w, self.h).line([q(-34 + 68 * i / 16, 1015 + (9 if i % 2 else -9)) for i in range(17)], 5).f(); x = x * (1 - f[..., None] * .6); x += (z * 5 + blur(z, 8 * s) * 6 + blur(z, 46 * s) * 5)[..., None] * np.array([1., .66, .28], "f4")
        red(x, *self.a.get("lamp", (1800, 470)), s, .9, 5); return x.astype("f4")
