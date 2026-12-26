"""The bank's front door the same evening. args: dur, lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.look import blur
from kit.riso import Layer, red


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; s = h / 1080; self.look = dict(exposure=1.05, vignette=.45, grain_=.026, bloom=.10, halation=.04); y, x = np.mgrid[0:h, 0:w].astype("f4") / s; r = np.random.default_rng(3); b = np.zeros((h, w, 3), "f4") + np.array([.030, .046, .040], "f4")
        for _ in range(34):                                             # the street in the glass, far out of focus
            X, Y, R = r.uniform(0, 1920), r.uniform(120, 760), r.uniform(26, 74); c = np.array([(1., .62, .25), (.95, .85, .6), (.35, .75, .8)][r.integers(3)], "f4") * r.uniform(.04, .30); d = Layer(w, h).disc(X, Y, R).f(); b += cv2.GaussianBlur(d, (0, 0), 3 * s)[..., None] * c
        self.bg = b * (1 + .05 * typeset.noise(h, w, 500 * s, 2))[..., None]; g = Layer(w, h).text("BANK", "print", 330, 960, 215, "mm").f(); e = cv2.GaussianBlur(g, (0, 0), 2 * s); o = max(1, int(3 * s)); ed = np.clip(e - np.roll(e, o, 0), -1, 1); self.bg = self.bg * (1 - np.roll(np.roll(g, int(12 * s), 0), int(10 * s), 1)[..., None] * .6); self.bg = self.bg * (1 - g[..., None]) + g[..., None] * np.array([.60, .40, .12], "f4") * (.45 + .5 * np.exp(-((x - 700) / 420) ** 2) + .04 * typeset.noise(h, w, 40 * s, 4))[..., None] + np.clip(ed, 0, 1)[..., None] * .35
        L = Layer(w, h).rect(0, 0, 1240, 400, 34); m = L.f()[:int(400 * s), :int(1240 * s)]; t = Layer(w, h).text("OPEN AS USUAL", "print", 118, 620, 200, "mm").rect(26, 26, 1188, 348, 22).f()[:int(400 * s), :int(1240 * s)]; i = Layer(w, h).rect(34, 34, 1172, 332, 18).f()[:int(400 * s), :int(1240 * s)]; tx = Layer(w, h).text("OPEN AS USUAL", "print", 118, 620, 200, "mm").f()[:int(400 * s), :int(1240 * s)]
        ring = np.clip(t - i, 0, 1); hh, ww = m.shape; col = np.array([.78, .75, .66], "f4") * (1 - .10 * np.clip(typeset.noise(hh, ww, 60 * s, 6), 0, 2))[..., None]; k = np.maximum(tx, ring)[..., None]; col = col * (1 - k) + k * np.array([.012, .10, .085], "f4"); ch = np.clip(typeset.noise(hh, ww, 26 * s, 8) - 2.3, 0, 1)[..., None]; self.sign = col * (1 - ch) + ch * .03; self.sm = m

    def frame(self, t, dt, spp, n):
        s, w, h = self.h / 1080, self.w, self.h; an = .055 * np.exp(-t / 5) * np.sin(2.6 * t + 1.2); c, z = np.cos(an), np.sin(an); P = np.array([960, 420]); M = np.float32([[c, -z, (P[0] - 620 * c + z * -130) * s], [z, c, (P[1] - 620 * z + c * 130) * s]]); W = lambda q: cv2.warpAffine(q.astype("f4"), M, (w, h), flags=cv2.INTER_LINEAR); m = W(self.sm); sh = blur(np.roll(np.roll(m, int(30 * s), 0), int(22 * s), 1), 16 * s); x = self.bg * (1 - .7 * sh[..., None]); q = lambda u, v: P + np.array([c * u - z * v, z * u + c * v]); ch = Layer(w, h).line([P + (0, -20), q(-470, 150)], 7).line([P + (0, -20), q(470, 150)], 7).f()[..., None]; x = x * (1 - ch) + ch * np.array([.30, .22, .10], "f4"); x = x * (1 - m[..., None]) + W(self.sign) * .95 * (1 + 2.5 * an); x += np.exp(-(((np.mgrid[0:h, 0:w][1] / s + .6 * np.mgrid[0:h, 0:w][0] / s) - 1500 + 40 * t) / 110) ** 2)[..., None].astype("f4") * .018
        k = 1.04 + .03 * t / self.a["dur"]; A = np.float32([[k, .07, (1 - k) * w / 2 - .035 * h], [-.05, k, (1 - k) * h / 2 + .025 * w]]); x = cv2.warpAffine(x.astype("f4"), A, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); red(x, *self.a["lamp"], s, .9, 5); return x
