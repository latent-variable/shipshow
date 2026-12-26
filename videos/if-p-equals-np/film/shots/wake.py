"""Coins under fifteen years of dust. One of them moves. args: go [t, ...], dur, lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.look import blur, ease
from kit.riso import Layer, red


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; s = self.s = h / 1080; self.look = dict(exposure=1.1, vignette=.5, grain_=.026, bloom=.10, halation=.04); n = typeset.noise; r = np.random.default_rng(21); y, x = np.mgrid[0:h, 0:w].astype("f4") / s; self.xy = x, y; self.felt = np.array([.020, .050, .062], "f4") * (1 + .16 * n(h, w, 1.6 * s + .4, 1) + .08 * n(h, w, 60 * s, 2))[..., None]
        self.R = 122;  self.C = [(230 + i * 292 + (j % 2) * 146 + r.normal(0, 9), 170 + j * 262 + r.normal(0, 8)) for j in range(4) for i in range(-1, 7)]; self.A = r.uniform(-40, 40, len(self.C)); d = int(2 * self.R * s) + 4; c = d / 2; yy, xx = np.mgrid[0:d, 0:d].astype("f4"); rr = np.hypot(xx - c, yy - c) / (self.R * s); th = np.arctan2(yy - c, xx - c); L = Layer(d, d); L.u = s
        L.text("50", "print", 116, self.R, self.R - 8, "mm").text("2010", "print", 44, self.R, self.R + 66, "mm"); m = L.f(); hgt = 5 * s * (cv2.GaussianBlur(m, (0, 0), 1.3 * s) + np.exp(-((rr - .93) / .035) ** 2) * 1.2 + .25 * (np.cos(th * 90) > 0) * (rr > .95)); gx, gy = np.gradient(hgt)[::-1]; self.rel = (-gx * .75 - gy * .65).astype("f4"); self.con = (.30 + .55 * np.abs(np.cos(th + 2.4)) ** 6).astype("f4"); self.al = np.clip((1 - rr) * self.R * s, 0, 1).astype("f4"); self.d = d
        self.dust = np.clip(.80 + .10 * n(h, w, 2.4 * s, 5) + .10 * n(h, w, 150 * s, 6) + .05 * n(h, w, 14 * s, 7), .3, .95).astype("f4"); self.dc = np.array([.215, .205, .190], "f4") * (1 + .10 * n(h, w, 2 * s, 8) + .06 * n(h, w, 30 * s, 9))[..., None]; self.lit = (.10 + 1.25 * np.exp(-((x - 620) / 900) ** 2 - ((y - 330) / 600) ** 2))[..., None].astype("f4"); ang = np.degrees(np.arctan2(150, 520)); q0 = self.C[11]; ux, uy = np.cos(np.radians(ang)), np.sin(np.radians(ang)); I = Layer(w, h).text("from", "print", 58, q0[0] + 56 * ux + 36 * uy, q0[1] + 56 * uy - 36 * ux, "mm", ang).text("December 2", "print", 60, q0[0] + 56 * ux - 36 * uy, q0[1] + 56 * uy + 36 * ux, "mm", ang).f()[..., None]; self.felt = self.felt * (1 - .85 * I) + .85 * I * np.array([.62, .58, .46], "f4")          # printed on the cloth, under the dust
        self.mv = [(11, (520, 150)), (19, (-430, 190)), (13, (380, -260)), (20, (330, 260)), (10, (-330, -190))]

    def frame(self, t, dt, spp, n):
        s, w, h = self.s, self.w, self.h; P = {i: 0. for i in range(len(self.C))}; V = {}
        for (i, v), q in zip(self.mv, self.a["go"]): u = max(0., t - q); P[i] = float(ease(u / 3.4)) if u < 3.4 else 1.; V[i] = v
        x = self.felt.copy(); clean = Layer(w, h); shade = Layer(w, h); order = sorted(P, key=lambda i: i in V); pos = {i: (self.C[i][0] + V.get(i, (0, 0))[0] * P[i], self.C[i][1] + V.get(i, (0, 0))[1] * P[i]) for i in P}
        for i in V:
            if P[i] > 0: clean.line([self.C[i], pos[i]], 2 * self.R - 6).disc(*self.C[i], self.R - 3).disc(*pos[i], self.R - 3)
        shape = Layer(w, h)
        for i in P: shape.disc(*pos[i], self.R); shade.disc(pos[i][0] + 9, pos[i][1] + 13, self.R + 2)
        x = x * (1 - .75 * blur(shade.f(), 7 * s)[..., None]); relief = np.zeros((h, w), "f4")
        for i in order:
            rot = self.A[i] + 260 * P[i] * (1 if i % 2 else -1); M = cv2.getRotationMatrix2D((self.d / 2, self.d / 2), rot, 1.); g = cv2.warpAffine(self.rel, M, (self.d, self.d)); X, Y = int(pos[i][0] * s - self.d / 2), int(pos[i][1] * s - self.d / 2); a0, b0, a1, b1 = max(0, Y), max(0, X), min(h, Y + self.d), min(w, X + self.d)
            if a1 <= a0 or b1 <= b0: continue
            q = (slice(a0 - Y, a1 - Y), slice(b0 - X, b1 - X)); al = self.al[q][..., None]; col = np.array([.74, .36, .15], "f4") * (self.con[q] + .75 * g[q])[..., None]; z = x[a0:a1, b0:b1]; x[a0:a1, b0:b1] = z * (1 - al) + al * np.clip(col, .01, 2); relief[a0:a1, b0:b1] = relief[a0:a1, b0:b1] * (1 - al[..., 0]) + al[..., 0] * g[q]
        c = cv2.GaussianBlur(clean.f(), (0, 0), 2 * s); sf = shape.f(); edge = cv2.GaussianBlur(sf, (0, 0), 6 * s); e = edge - np.roll(np.roll(edge, int(5 * s), 0), int(4 * s), 1); D = self.dust * (1 - c) * (1 - .10 * sf); x = x * (1 - D[..., None]) + D[..., None] * self.dc * (1 + 1.0 * np.clip(e, -.6, .6) + .20 * relief)[..., None]; bank = np.clip(blur(clean.f(), 5 * s) - c, 0, 1)[..., None]; x += bank * self.dc * .9
        Z = 1.10 - .06 * t / self.a["dur"]; x = cv2.warpAffine((x * self.lit * np.array([1.06, 1., .90], "f4")).astype("f4"), cv2.getRotationMatrix2D((w * .5, h * .5), 6.5, Z + .06), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); red(x, *self.a["lamp"], s, .9, 5); return x
