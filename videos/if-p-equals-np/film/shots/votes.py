"""A hundred and twenty-four lamps over black water, one for each person who answered. 109 go one way, 15 the other. Then nobody can prove it, and they all go out. args: on, split, out, dur, lamp"""
import cv2
import numpy as np
from kit.gl import lamp_at
from kit.look import blur, drift, ease
from kit.riso import spring

YES, NO = 109, 15


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; self.s = h / 1080; self.look = dict(exposure=1.1, vignette=.35, grain_=.028, bloom=.22, halation=.07, lift=(.0035, .0025, .0045)); r = np.random.default_rng(124); n = YES + NO; assert n == 124; q = []
        for i in range(n): j = i % 4; q.append([130 + (i // 4) * 55.4 + 14 * j - 20 + r.uniform(-6, 6), 190 + j * 118 + 26 * np.sin((i // 4) * .7 + j) + r.uniform(-9, 9)])
        self.a0 = np.array(q); pick = r.permutation(n); self.no = np.zeros(n, bool); self.no[pick[:NO]] = True; self.a1 = self.a0.copy(); I = [i for i in np.argsort(self.a0[:, 0]) if self.no[i]]; J = [i for i in np.argsort(self.a0[:, 0]) if not self.no[i]]
        for k, i in enumerate(I): self.a1[i] = [130 + (k // 5) * 78 + 18 * (k % 5) * .5, 205 + (k % 5) * 92 + r.uniform(-8, 8)]
        for k, i in enumerate(J): self.a1[i] = [640 + (k // 5) * 54.5 + 9 * (k % 5) + r.uniform(-4, 4), 170 + (k % 5) * 100 + 22 * np.sin((k // 5) * .6) + r.uniform(-7, 7)]
        self.d = r.uniform(0, 1, n); self.o = r.permutation(n) / n; self.ph = r.uniform(0, 6.28, n)

    def frame(self, t, dt, spp, n):
        w, h, s, a = self.w, self.h, self.s, self.a; A = {c: np.zeros((h, w), "f4") for c in (0, 1)}; F = {c: np.zeros((h, w), "f4") for c in (0, 1)}; W = np.zeros((h, w), "f4"); GL = np.zeros((h, w), "f4"); col = {0: np.array([.62, .86, 1.15], "f4"), 1: np.array([1.35, .58, .10], "f4")}; WY = 742
        Z = 1.05 - .05 * float(ease(t / a["dur"])); T = lambda p: (np.array(p) - [960, 430]) * Z + [960, 430]; turn = float(ease((t - a["split"]) / .9))
        for i in range(124):
            k = spring(t - a["split"] - .55 * self.d[i], .34, .85); p = self.a0[i] + (self.a1[i] - self.a0[i]) * k; sw = 7 * np.sin(t * 1.3 + self.ph[i]) + 26 * (1 - k) * np.sin(6 * (t - a["split"])) * (0 < k < 1); p = T(p + [sw, 0]); top = T([p[0] - sw * 1.0, -400]); up = float(np.clip((t - a["on"] - .9 * self.o[i]) / .35, 0, 1)); q = t - a["out"] - 1.5 * self.d[(i * 7) % 124]; b = up * (1 if q < 0 else float(np.exp(-q / .13))); em = float(np.exp(-max(q, 0) / .8)) * up if q > 0 else 0
            c = tuple(int(v * s * 16) for v in p); cv2.line(W, (int(top[0] * s * 16), -100), (c[0], int(c[1] - 17 * s * 16)), .16 + .5 * b, 1, cv2.LINE_AA, 4); cv2.rectangle(W, (int((p[0] - 5) * s), int((p[1] - 27) * s)), (int((p[0] + 5) * s), int((p[1] - 13) * s)), .55, -1); cv2.circle(GL, c, int(15 * s * 16), .5, max(1, int(1.2 * s)), cv2.LINE_AA, 4); g = int(self.no[i])
            if b > .003: cv2.circle(A[g], c, int(13.5 * s * 16), float(b), -1, cv2.LINE_AA, 4)
            v = b + .10 * em
            if v > .003: cv2.ellipse(F[g], (int((p[0] - 5) * s), int(p[1] * s)), (max(1, int(4 * s)), max(1, int(6 * s))), 0, 200, 520, float(v), max(1, int(2 * s)), cv2.LINE_AA)
        x = np.zeros((h, w, 3), "f4") + np.array([.0035, .0025, .0065], "f4"); x += (W * .05)[..., None] * np.array([1., .8, .7], "f4") + (GL * .045)[..., None] * np.array([.8, .8, 1.], "f4")
        for g in (0, 1): C = col[g] if g == 0 else col[0] * (1 - turn) + col[1] * turn; x += (A[g] * 1.0)[..., None] * C + (F[g] * 6)[..., None] * (C * .5 + .5) + blur(A[g], 13 * s)[..., None] * C * .85 + blur(A[g], 80 * s)[..., None] * C * .42
        y0 = int(WY * s); src = x[max(0, 2 * y0 - h):y0][::-1]; H = h - y0; src = src[:H]; yy = np.arange(len(src), dtype="f4")[:, None]; xx = np.arange(w, dtype="f4")[None] / s; d = yy / s; rp = (np.sin(d * .42 / (1 + d * .006) - t * 1.7 + .9 * np.sin(xx * .006 + t * .4)) + .6 * np.sin(d * .23 + xx * .011 + t * 1.1)) * (3 + d * .055) * s
        refl = cv2.remap(src, (np.tile(xx * s, (len(src), 1)) + rp).astype("f4"), (np.tile(yy, (1, w)) + rp * 1.4).astype("f4"), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); refl = cv2.GaussianBlur(refl, (0, 0), 1 + 1.2 * s, sigmaY=1 + 5 * s); x[y0:y0 + len(src)] = refl * (1.0 - .45 * (yy / H))[..., None] + np.array([.0018, .002, .005], "f4"); x[max(0, y0 - 1):y0 + 1] *= .6
        return lamp_at(x.astype("f4"), dict(pos=(0, 0, 0), at=(0, 0, -1), fov=40, focus=12), *a["lamp"], 0, 1.3).astype("f4")
