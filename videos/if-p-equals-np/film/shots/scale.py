"""An iron balance against a wall. What is said against a man, and what he says; and it comes to rest level. args: left (word, t), right (word, t), dur, lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.look import blur, ease
from kit.riso import Layer, red


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; s = self.s = h / 1080; self.look = dict(exposure=1.0, vignette=.40, grain_=.022, bloom=.06, halation=.02); n = typeset.noise; y, x = np.mgrid[0:h, 0:w].astype("f4") / s; self.bg = np.array([.56, .33, .105], "f4") * ((.30 + .95 * np.exp(-((x - 1080) / 820) ** 2 - ((y - 380) / 520) ** 2)) * (1 + .04 * n(h, w, 2 * s, 1) + .045 * n(h, w, 180 * s, 2) + .04 * n(h, w, 24 * s, 3)))[..., None]; self.gr = n(h, w, 1.6 * s, 7); self.x, self.y = x, y

    def tilt(self, t):
        f = lambda t0: 0. if t < t0 else 1 - np.exp(-(t - t0) * 2.6) * np.cos((t - t0) * 5.2); return -.115 * (f(self.a["left"][1]) - f(self.a["right"][1]))

    def frame(self, t, dt, spp, n):
        w, h, s = self.w, self.h, self.s; an = self.tilt(t); C = np.array([960., 236.]); c, q = np.cos(an), np.sin(an); I = Layer(w, h); I.poly([(944, 236), (976, 236), (984, 800), (936, 800)]).rect(780, 800, 360, 34, 12).disc(960, 236, 26).disc(960, 178, 14); E = []; cards = Layer(w, h); words = Layer(w, h)
        I.poly([C + (-560 * c, -560 * q), C + (0, -26), C + (560 * c, 560 * q), C + (0, 20)])
        for i, (sd, (word, t0)) in enumerate(((-1, self.a["left"]), (1, self.a["right"]))):
            e = C + sd * 560 * np.array([c, q]); sw = sd * 7 * np.sin((t - .3) * 2.1) * np.exp(-max(0, t - t0) * .5); p = e + (sw, 380); I.disc(*e, 12).line([e, p + (-170, 0)], 5).line([e, p + (170, 0)], 5); I.poly([p + (-196, 0), p + (196, 0), p + (120, 40), p + (-120, 40)]); u = float(np.clip((t - t0 + .28) / .28, 0, 1))
            if u > 0: y = p[1] - 2 - 420 * (1 - u * u); cards.rect(p[0] - 180, y - 132, 360, 132, 5); words.text(word, "line", 78, p[0], y - 66, "mm")
        m, k, wd = I.f(), cards.f(), words.f(); a = np.maximum(m, k); sh = blur(np.roll(np.roll(a, int(34 * s), 0), int(-46 * s), 1), 20 * s); X = self.bg * (1 - .55 * sh[..., None]); e = cv2.GaussianBlur(m, (0, 0), 2 * s); o = max(1, int(3 * s)); ed = np.clip(e - np.roll(np.roll(e, o, 0), -o, 1), 0, 1); X = X * (1 - m[..., None]) + m[..., None] * (np.array([.020, .018, .020], "f4") * (1 + .2 * self.gr)[..., None] + ed[..., None] * np.array([.40, .26, .12], "f4")); X = X * (1 - k[..., None]) + k[..., None] * np.array([.84, .80, .70], "f4") * (1 + .03 * self.gr)[..., None] * (1 - .98 * wd[..., None] * np.clip(.93 + .07 * self.gr, 0, 1)[..., None]); red(X, *self.a["lamp"], s, .9, 5); return X.astype("f4")
