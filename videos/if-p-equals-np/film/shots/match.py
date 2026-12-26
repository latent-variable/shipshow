"""Two black sheets, each with twenty-five holes, and a window behind. When one lies on the other, all the holes are the same holes. args: fit, dur, lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.look import blur, ease
from kit.riso import Layer, red


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; s = self.s = h / 1080; self.look = dict(exposure=1.1, vignette=.34, grain_=.026, bloom=.16, halation=.03); r = np.random.default_rng(25); C = [(300 + 330 * (i % 5) + r.uniform(-110, 110), 150 + 195 * (i // 5) + r.uniform(-58, 58)) for i in range(25)]; R = [r.uniform(15, 36) for _ in C]; A = Layer(w, h); [A.disc(*c, q) for c, q in zip(C, R)]; self.A = A.f(); n = typeset.noise; self.t1 = (1 + .12 * n(h, w, 1.5 * s + .3, 1) + .045 * n(h, w, 90 * s, 2)); self.t2 = np.roll(self.t1[::-1, ::-1], 40, 1); self.sky = np.clip(.85 + .16 * n(h, w, 260 * s, 5), .4, 1.2)[..., None] * np.array([1.0, 1.08, 1.12], "f4")

    def frame(self, t, dt, spp, n):
        s, w, h, a = self.s, self.w, self.h, self.a; k = float(ease(t / a["fit"])) ** 1.0; g = 1 - k; M = cv2.getRotationMatrix2D((w * .5, h * .5), 7.5 * g, 1.); M[:, 2] += (620 * g * s, -210 * g * s); B = cv2.warpAffine(self.A, M, (w, h)); sheet = cv2.warpAffine(Layer(w, h).rect(-900, -900, 2800, 2000).f() if False else np.ones((h, w), "f4"), M, (w, h)); lit = np.exp(-max(0., t - a["fit"]) / 9.); under = self.A[..., None]; S = sheet[..., None]
        base = np.array([.030, .034, .040], "f4") * self.t1[..., None]; X = base * (1 - under) + under * self.sky * 1.15                                        # the first sheet and the sky in its holes
        top = np.array([.052, .055, .060], "f4") * self.t2[..., None]; edge = np.clip(blur(sheet, 9 * s) - sheet, 0, 1)[..., None]; X = X * (1 - .8 * edge); Y = top * (1 - B[..., None]) + B[..., None] * X; X = X * (1 - S) + S * Y; rim = np.clip(cv2.GaussianBlur(B, (0, 0), 1.4 * s) - np.roll(B, (int(-2 * s) or -1, int(-2 * s) or -1), (0, 1)), 0, 1)[..., None]; X = X + rim * .10 * S
        X = X + .5 * blur(np.clip(X[..., 1] - .35, 0, 2), 34 * s)[..., None] * np.array([.8, 1., 1.1], "f4"); Z = 1.02 + .03 * t / a["dur"]; X = cv2.warpAffine(X.astype("f4"), cv2.getRotationMatrix2D((w / 2, h / 2), -1.5, Z + .03), (w, h), borderMode=cv2.BORDER_REFLECT); red(X, *a["lamp"], s, .9, 5); return X
