"""Four of the holes, and what went into them in one month: 5,000, 5,000, 5,000 and 9,999. Every grain is one bitcoin and they are all here.
args: pour [t, t] (the first two; the other two), stop (the last grain), dur, lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.look import blur
from kit.riso import red

LOT = [(-2.9, 1.6, 5000, 0), (.35, 3.2, 5000, 0), (-.95, -.35, 5000, 1), (2.35, .55, 9999, 1)]


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; s = self.s = h / 1080; self.look = dict(exposure=1.2, vignette=.42, grain_=.024, bloom=.14, halation=.05); r = np.random.default_rng(24999)
        y, x = np.mgrid[0:h, 0:w].astype("f4"); self.F = 1.55 * h; self.cy, self.cz, self.pit = 1.45, -6.6, .115; dy, dx = (y - h / 2) / self.F, (x - w / 2) / self.F; c, q = np.cos(self.pit), np.sin(self.pit); ry, rz = -dy * c - q, c - dy * q; T = np.where(ry < -1e-3, -self.cy / np.minimum(ry, -1e-3), 1e4); X, Z = dx * T, self.cz + rz * T
        fp = T / self.F * np.maximum(1, rz / np.maximum(-ry, .02)); u, v = X * 9, Z * 9; i, j = np.floor(u), np.floor(v); jit = np.sin(i * 12.9898 + j * 78.233) * 43758.5453; jit -= np.floor(jit); d = np.hypot(u - i - .5, v - j - .5) / 9; hole = np.clip((.0165 + .006 * jit - d) / np.maximum(T / self.F * 1.6, 1e-4) + .5, 0, 1); k = np.clip((fp * 9 - .20) / .6, 0, 1); f = (hole * (1 - k) + k * .07) * (.45 + 1.1 * jit * (1 - k) + .5 * k)
        fog = np.exp(-np.maximum(T - 4, 0) / 9.); self.fl = (ry < -1e-3); self.bg = (np.where(self.fl, f * fog, 0)[..., None] * np.array([.50, .70, 1.0], "f4") * .80 + np.where(self.fl, .010 * fog, 0.)[..., None] * np.array([.7, .85, 1.1], "f4") * (1 + .2 * typeset.noise(h, w, 2 * s, 2))[..., None]).astype("f4")
        self.pool = [np.where(self.fl, 1 / (1 + ((X - px) ** 2 + (Z - pz) ** 2) / .10) ** 1.25, 0).astype("f4") for px, pz, *_ in LOT]; self.mouth = [np.where(self.fl, np.clip((.125 - np.hypot(X - px, Z - pz)) / np.maximum(fp * .7, 1e-4) + .5, 0, 1), 0).astype("f4") for px, pz, *_ in LOT]
        self.g = []
        for (px, pz, n, w_) in LOT:
            u = (np.arange(n) + r.uniform(0, 1, n)) / n; self.g.append(dict(u=u, th=r.uniform(0, 6.283, n), r=np.sqrt(r.uniform(0, 1, n)) * (.21 if n < 9000 else .30), ph=r.uniform(0, 6.283, n), sp=r.uniform(8, 26, n), b=r.lognormal(0, .55, n), h=r.uniform(-.25, .25, n)))

    def proj(self, X, Y, Z):
        c, q = np.cos(self.pit), np.sin(self.pit); y, z = Y - self.cy, Z - self.cz; zc = z * c - y * q; yc = y * c + z * q; return self.w / 2 + self.F * X / zc, self.h / 2 - self.F * yc / zc, zc

    def frame(self, t, dt, spp, n):
        a, w, h, s = self.a, self.w, self.h, self.s; acc = np.zeros(h * w, "f4"); x = self.bg.copy(); H, FALL = 5.2, 1.02; M = 7
        for (px, pz, N, wave), g, pool, mouth in zip(LOT, self.g, self.pool, self.mouth):
            t0 = a["pour"][wave]; T0 = t0 + g["u"] * (a["stop"] - FALL - t0); lvl = float(np.clip((t - t0 - FALL * .92) / .10, 0, 1)); done = float(np.clip((t - a["stop"]) / .5, 0, 1)); on = lvl * (1 - .72 * done)
            for m in range(M):
                p = (t + dt * .55 * m / M - T0) / FALL; k = (p > 0) & (p < 1); q = p[k]; y = (H + g["h"][k]) * (1 - (.22 * q + .78 * q * q)); near = np.clip(y / 1.15, 0, 1); rr = g["r"][k] * (.20 + .80 * near ** .7) * (1 + .15 * np.sin(3 * y + g["ph"][k])); th = g["th"][k] + 2.6 * (1 - near) ** 1.6 + .5 * t
                X, Y, z = self.proj(px + rr * np.cos(th), y, pz + rr * np.sin(th)); b = g["b"][k] * (.25 + 1.6 * np.maximum(0, np.sin(g["ph"][k] + g["sp"][k] * t)) ** 5) * (6.6 / z) ** 1.2; xi, yi = X.astype(int), Y.astype(int); fx, fy = X - xi, Y - yi
                for i, j, ww in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)): ok = (xi + i >= 0) & (xi + i < w) & (yi + j >= 0) & (yi + j < h); acc += np.bincount((yi + j)[ok] * w + (xi + i)[ok], (b * ww)[ok], h * w).astype("f4")
            big = 1.35 if N > 9000 else 1.; x += (pool * on * .55 * big)[..., None] * np.array([1., .52, .12], "f4") * (.6 + 6 * self.bg.max(2, keepdims=True)); x = x * (1 - mouth[..., None]) + mouth[..., None] * np.array([1., .60, .17], "f4") * (.012 + 2.6 * on + .35 * lvl)
        A = acc.reshape(h, w); z = max(.75, 1.15 * s); P = cv2.GaussianBlur(A, (0, 0), z) * z * z * 6.3; x += (P * 2.4 / M)[..., None] * np.array([1., .60, .17], "f4") + (blur(A, 22 * s) * 9 / M * s)[..., None] * np.array([1., .48, .10], "f4"); hot = np.clip(P / M - 1.2, 0, 3)[..., None]; x += hot * np.array([.5, .5, .35], "f4")
        k = t / a["dur"]; x = cv2.warpAffine(x.astype("f4"), cv2.getRotationMatrix2D((w * .56, h * .62), 0, 1.0 + .07 * k), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); red(x, *a["lamp"], s, .9, 5); return x.astype("f4")
