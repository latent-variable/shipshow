"""The memory of an early computer was dots on the face of a tube. Rewritten all the time, or they fade. args: dur, out (nobody rewrites them), last (the one left goes too), lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.gl import lamp_at
from kit.look import blur, ease


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; s = self.s = h / 1080; self.look = dict(exposure=1.15, vignette=.4, grain_=.030, bloom=.30, halation=.0, lift=(.002, .0025, .004)); y, x = np.mgrid[0:h, 0:w].astype("f4") / s; n = typeset.noise; br = n(h, w, 3 * s, 2) * .5 + cv2.resize(np.random.default_rng(1).standard_normal((h, 24)).astype("f4"), (w, h)) * .5
        base = np.array([.030, .031, .034], "f4") * ((1 + .10 * br) * (1.4 - y / 1000))[..., None]; self.C = [(-190, 540), (960, 540), (2110, 540)]; ref = np.zeros((h, w), "f4")
        for cx, cy in self.C:
            d = np.hypot(x - cx, y - cy); an = np.arctan2(y - cy, x - cx); ring = np.clip(1 - np.abs(d - 522) / 40, 0, 1) ** .5; lit = .5 + .5 * np.cos(an + 2.1); m = np.clip((562 - d) / 2, 0, 1)[..., None]; base = base * (1 - m) + m * (np.array([.10, .105, .115], "f4") * (ring * (.10 + 1.4 * lit ** 5 + .35 * (.5 + .5 * np.cos(an - .9)) ** 9))[..., None]); g = np.clip((486 - d) / 2, 0, 1)[..., None]; base = base * (1 - g) + g * np.array([.0035, .0045, .0075], "f4")
            for q in range(4): z = q * np.pi / 2 + .785; sx, sy = cx + 610 * np.cos(z), cy + 610 * np.sin(z); e = np.hypot(x - sx, y - sy); c = np.clip((21 - e) / 2, 0, 1)[..., None]; base = base * (1 - c) + c * np.array([.13, .13, .14], "f4") * np.maximum(.4 + .6 * np.clip((sy - y + 14) / 28, 0, 1) - .5 * (np.abs((x - sx) * .6 + (y - sy) * .8) < 2.6), .05)[..., None]
            u, v = (x - cx) / 480, (y - cy) / 480; ref += np.exp(-((np.hypot(u, v) - .86) / .035) ** 2) * np.clip(-(u * .5 + v * .85), 0, 1) ** 5 * .10 + np.exp(-((u + .38) / .13) ** 4 - ((v + .55) / .10) ** 4) * .022 * (np.abs(u + .38) > .008)
        self.base = (base + blur(ref, 2 * s)[..., None] * np.array([.7, .85, 1.], "f4")).astype("f4"); r = np.random.default_rng(12); self.b = r.integers(0, 2, (3, 32, 32)); self.per = r.uniform(1.4, 6, (3, 32, 32)); self.ph = r.uniform(0, 6, (3, 32, 32)); self.dd = r.uniform(0, 1, (3, 32, 32))

    def frame(self, t, dt, spp, n):
        w, h, s, a = self.w, self.h, self.s, self.a; A = np.zeros((h, w), "f4"); W = np.zeros((h, w), "f4"); g = (np.arange(32) - 15.5) / 15.5
        for k, (cx, cy) in enumerate(self.C):
            sweep = (t * .55 + k * .3) % 1 * 32
            for j in range(32):
                for i in range(32):
                    u, v = g[i], g[j]; f = 1 + .045 * (u * u + v * v); X, Y = cx + 318 * u * f, cy + 318 * v * f
                    if not -20 < X < 1940: continue
                    mid = k == 1 and i == 17 and j == 14; B = .52 + .5 * np.exp(-((sweep - j) % 32) / 5.)
                    if mid: B = 1.1 * (max(0, 1 - (t - a["last"]) / .9) ** 2 if t > a["last"] else 1.)
                    else: q = a["out"] + (0 if k == 1 else -.4) + 2.6 * (.72 * (1 - np.hypot(u, v) / 1.42) + .28 * self.dd[k, j, i]); B *= float(np.exp(-max(0, t - q) / .28))
                    if B < .004: continue
                    one = 1 if mid else self.b[k, j, i] ^ (int((t + self.ph[k, j, i]) / self.per[k, j, i]) & 1); c = (int(X * s * 16), int(Y * s * 16)); cv2.circle(A, c, int(3.6 * s * 16), float(B), -1, cv2.LINE_AA, 4)
                    if one: cv2.line(W, (int((X + 1) * s * 16), c[1]), (int((X + 10) * s * 16), c[1]), float(B * .85), max(1, int(round(6 * s))), cv2.LINE_AA, 4)
        A = cv2.GaussianBlur(np.maximum(A, W), (0, 0), 1.2 * s); x = self.base + A[..., None] * np.array([1.25, 2.2, 3.9], "f4") + blur(A, 9 * s)[..., None] * np.array([.18, .63, 1.7], "f4") + blur(A, 70 * s)[..., None] * np.array([.03, .13, .45], "f4")
        k = t / a["dur"]; Z = 1.42 - .40 * float(ease(k)); x = cv2.warpAffine(x.astype("f4"), cv2.getRotationMatrix2D((w * .53, h * .46), 3.0 - 2 * k, Z), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        return lamp_at(x, dict(pos=(0, 0, 0), at=(0, 0, -1), fov=40, focus=12), *a["lamp"], 0, 1.).astype("f4")
