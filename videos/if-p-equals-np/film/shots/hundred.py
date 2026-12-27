"""A hundred pages, and they land. Exactly a hundred, one flash of hard light. args: from, to (the last one), dur, lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.look import blur, ease, grain
from kit.riso import red

PW, PH = 560, 760


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a, self.look = w, h, a, {}; s = self.s = h / 1080; r = np.random.default_rng(100); self.pg = []; H, W = int(PH * s), int(PW * s); G = "abcfghkmnpqrstuvwxyzABFGHKPQRST"
        for k in range(8):
            m = np.zeros((H, W), "f4"); y = 70; F = typeset.font("book", int(34 * s)); it = []
            while y < PH - 60:
                q = r.random()
                if q < .30: tx = "".join(r.choice(list(G)) + r.choice([" = ", " + ", " < ", "(n) ", " "]) for _ in range(5)); it.append((tx.strip(), "book", int(44 * s), int(PW / 2 * s), int((y + 10) * s), "mm")); y += 66
                elif q < .38: y += 26
                else:
                    x = 60; e = PW - 60 if r.random() < .8 else r.uniform(200, 420)
                    while x < e: L = r.uniform(18, 84); cv2.line(m, (int(x * s), int(y * s)), (int(min(x + L, PW - 60) * s), int(y * s)), .34, max(1, int(6 * s))); x += L + 12
                    y += 23
            m = np.maximum(cv2.GaussianBlur(m, (0, 0), .8 * s), typeset.mask(W, H, it)); sh = (.95 + .012 * typeset.noise(H, W, 130 * s, k))[..., None] * np.array([.955, .945, .91], "f4"); self.pg.append((sh * (1 - .86 * m[..., None])).astype("f4"))
        self.P = []
        for i in range(100): q = i / 99; self.P.append((960 + r.normal(0, 1) * (150 + 270 * q), 540 + r.normal(0, 1) * (70 + 130 * q), np.radians(r.normal(0, 13 + 16 * q)), int(r.integers(8)), r.uniform(-1, 1), r.uniform(-1, 1)))
        self.P[99] = (965, 545, np.radians(-4), 2, .4, -.6); y, x = np.mgrid[0:h, 0:w].astype("f4") / s; self.bg0 = (np.array([.045, .17, .62], "f4") * (1.12 - .5 * np.hypot((x - 800) / 1300, (y - 400) / 900))[..., None] * (1 + .02 * typeset.noise(h, w, 2 * s, 9))[..., None]).astype("f4"); self.t0 = [a["from"] + (a["to"] - a["from"]) * (i / 99) ** .62 for i in range(100)]; self.done, self.bg = 0, self.bg0.copy()

    def lay(self, x, i, z):
        """z = 1 just let go, 0 on the pile"""
        s, w, h = self.s, self.w, self.h; X, Y, an, k, ox, oy = self.P[i]; q = 1 + .30 * z; an = an + .5 * z * ox; X, Y = X + 120 * z * ox, Y + 90 * z * oy - 40 * z; C, S = np.cos(an) * q, np.sin(an) * q; W, H = self.pg[k].shape[1], self.pg[k].shape[0]; f = lambda dx, dy: np.float32([[C, -S, (X + dx) * s - C * W / 2 + S * H / 2], [S, C, (Y + dy) * s - S * W / 2 - C * H / 2]]); one = np.ones((H, W), "f4")
        o = 9 + 150 * z; sg = (4 + 34 * z) * s; D = 4 if sg > 9 * s else 2; M = f(0, 0); c = M @ np.array([[0, W, 0, W], [0, 0, H, H], [1, 1, 1, 1]], "f4"); e = 3 * sg + o * s + 8; x0, y0, x1, y1 = [int(v) for v in (max(0, c[0].min() - e), max(0, c[1].min() - e), min(w, c[0].max() + e), min(h, c[1].max() + e))]
        if x1 - x0 < 8 or y1 - y0 < 8: return x
        n = (x1 - x0, y1 - y0); at = lambda M, d=1: (M - np.float32([[0, 0, x0], [0, 0, y0]])) / d; sh = blur(cv2.warpAffine(one, at(f(o * .8, o), D), (n[0] // D, n[1] // D), flags=cv2.INTER_LINEAR), sg / D); sh = cv2.resize(sh, n, interpolation=cv2.INTER_LINEAR); m = cv2.warpAffine(one, at(M), n, flags=cv2.INTER_LINEAR)[..., None]; g = 1 + .03 * z * ox; v = x[y0:y1, x0:x1] * (1 - (.22 - .15 * z) * sh[..., None] * np.array([1, .93, .78], "f4")); v = v * (1 - m) + m * cv2.warpAffine(self.pg[k], at(M), n, flags=cv2.INTER_LINEAR) * g; x = x.copy() if z > 0 else x; x[y0:y1, x0:x1] = v; return x

    def frame(self, t, dt, spp, n):
        w, h, s, F = self.w, self.h, self.s, .30; k = sum(1 for q in self.t0 if t >= q + F)
        if k < self.done: self.done, self.bg = 0, self.bg0.copy()
        while self.done < k: self.bg = self.lay(self.bg, self.done, 0.); self.done += 1
        x = self.bg
        for i in range(k, 100):
            if t < self.t0[i]: break
            z = 1 - (t - self.t0[i]) / F; x = self.lay(x, i, float(z * z * .35 + .65 * z))
        u = t - self.t0[99] - F; j = 1 + .012 * np.exp(-max(u, 0) / .08) * (u > 0); Z = (1.10 - .05 * float(ease(t / self.a["dur"]))) * j; x = cv2.warpAffine(x.astype("f4"), cv2.getRotationMatrix2D((w / 2, h / 2), 2.2, Z), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); x = np.clip(x, 0, 1) ** (1 / 1.25); red(x, *self.a["lamp"], s, 1., 6)
        return (np.clip(x + grain(h, w, .8, n)[..., None] * .014, 0, 1) * 255 + .5).astype("u1")
