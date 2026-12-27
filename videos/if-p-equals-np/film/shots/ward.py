"""A hospital wall at night in March, and what the window throws on it: snow, and the edge of a curtain. args: dur, dim (the light starts to go), lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.gl import lamp_at
from kit.look import blur, ease
from kit.riso import Layer


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; s = self.s = h / 1080; self.look = dict(exposure=1.1, vignette=.42, grain_=.028, bloom=.10, halation=.03); n = typeset.noise; y, x = np.mgrid[0:h, 0:w].astype("f4") / s; r = np.random.default_rng(3); X, Y = x + .02 * y, y - .012 * x
        low = np.clip((Y - 742) / 2, 0, 1); gx, gy = (X % 118) - 59, ((Y - 742) % 118) - 59; tile = np.clip((np.maximum(np.abs(gx), np.abs(gy)) - 55.5) / 2, 0, 1); tone = r.uniform(.90, 1.08, 97).astype("f4")[(np.floor(X / 118) * 7 + np.floor((Y - 742) / 118) * 31).astype(int) % 97]
        up = np.array([.34, .47, .42], "f4") * (1 + .035 * n(h, w, 260 * s, 1) + .03 * n(h, w, 26 * s, 2) + .018 * n(h, w, 2 * s, 4))[..., None]; dn = np.array([.20, .36, .33], "f4") * (tone * (1 - .55 * tile) * (1 + .25 * np.clip((-gy - 46) / 10, 0, 1)))[..., None]; self.wall = up * (1 - low[..., None]) + dn * low[..., None]; b = np.clip(1 - np.abs(Y - 736) / 9, 0, 1)[..., None]; self.wall = self.wall * (1 - b) + b * np.array([.05, .10, .10], "f4")
        c = Layer(w, h); Q = np.array([(560, 60), (1480, 150), (1420, 1010), (500, 900)], float); at = self.at = lambda u, v: (Q[0] * (1 - u) + Q[1] * u) * (1 - v) + (Q[3] * (1 - u) + Q[2] * u) * v          # the light, thrown a little askew
        for i in range(3):
            for j in range(4): g = [(i + .035) / 3, (i + .965) / 3, (j + .03) / 4, (j + .97) / 4]; c.poly([at(g[0], g[2]), at(g[1], g[2]), at(g[1], g[3]), at(g[0], g[3])])
        self.win = cv2.GaussianBlur(c.f(), (0, 0), 5 * s); self.glow = blur(c.f(), 90 * s); self.fl = [(r.uniform(0, 1), r.uniform(0, 1), r.uniform(.10, .20), r.uniform(4, 13), r.uniform(0, 6), r.uniform(.008, .022)) for _ in range(120)]
        q = Layer(w, h)
        for i in range(9): u = 455 + i * 26; o = 12 * np.sin(i * 2.); q.poly([(u, -40), (u + 21, -40), (u - 40 + o, 1120), (u - 70 + o, 1120)], 210 if i % 2 else 255)
        self.cur = blur(q.f(), 9 * s)

    def frame(self, t, dt, spp, n):
        w, h, s, a = self.w, self.h, self.s, self.a; k = t / a["dur"]; F = Layer(w, h)
        for u, v, sp, r, p, am in self.fl: F.disc(*self.at(u + am * np.sin(t * .9 + p), (v + t * sp * .55) % 1.1 - .05), r, 205)
        sn = cv2.GaussianBlur(F.f(), (0, 0), 3.2 * s)
        cur = cv2.warpAffine(self.cur, np.float32([[1, .012 * np.sin(t * .8), 7 * np.sin(t * .8 + 1) * s], [0, 1, 0]]), (w, h), borderMode=cv2.BORDER_REPLICATE); go = 1 - .72 * float(ease((t - a["dim"]) / 3.)); lt = self.win * (1 - .5 * sn) * (1 - .72 * cur)
        x = self.wall * (np.array([.030, .040, .062], "f4") + (lt * .82 * go)[..., None] * np.array([1.0, .98, .84], "f4") + (self.glow * .055 * go)[..., None] * np.array([.8, 1., 1.05], "f4")); Z = 1.12 - .08 * float(ease(k)); x = cv2.warpAffine(x.astype("f4"), cv2.getRotationMatrix2D((w * .58, h * .45), -1.2, Z), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        return lamp_at(x, dict(pos=(0, 0, 0), at=(0, 0, -1), fov=40, focus=12), *a["lamp"], 0, 1.).astype("f4")
