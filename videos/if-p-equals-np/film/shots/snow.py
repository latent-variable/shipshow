"""A field of snow from above, with the month trodden into it. On the word, the ground under it gives. args: crack, dur, lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.look import blur, ease
from kit.riso import Layer, red


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; s = self.s = h / 1080; self.look = dict(exposure=1.05, vignette=.32, grain_=.020, bloom=.08, halation=.02); n = typeset.noise
        m = Layer(w, h).text("DECEMBER", "print", 236, 960, 490, "mm").text("PART FOUR", "print", 98, 956, 698, "mm").text("PART FOUR", "print", 98, 960, 698, "mm").text("PART FOUR", "print", 98, 964, 698, "mm").f(); r = n(h, w, 7 * s, 4) * .5 + n(h, w, 3 * s, 5) * .3; edge = cv2.GaussianBlur(np.clip((cv2.GaussianBlur(m, (0, 0), 3 * s) - .5 + .10 * r) * 6 + .5, 0, 1), (0, 0), 2.0 * s)
        H = -15 * s * edge + 2.2 * s * r * edge + 15 * s * n(h, w, 520 * s, 1) + 2.0 * s * n(h, w, 90 * s, 2) + .30 * s * n(h, w, 5 * s, 3) + .30 * s * n(h, w, 1.6 * s + .5, 6); gx, gy = cv2.Sobel(H.astype("f4"), 5, 1, 0) / 8, cv2.Sobel(H.astype("f4"), 5, 0, 1) / 8; N = np.stack([-gx, -gy, np.ones_like(gx)], 2); N /= np.linalg.norm(N, axis=2, keepdims=True); L = np.array([-.86, -.38, .34]); L /= np.linalg.norm(L); d = np.clip(N @ L, 0, 1)
        sh = np.zeros_like(H)
        for k in range(1, 12): q = 3 * s * k; sh = np.maximum(sh, np.roll(np.roll(H, int(q * .91), 1), int(q * .40), 0) - H - q * .40)
        lit = d * np.exp(-np.clip(cv2.GaussianBlur(sh, (0, 0), 1.2 * s), 0, 9) / (1.4 * s)); self.x = (lit[..., None] * np.array([1.55, 1.22, .92]) + np.array([.115, .20, .40]) * (.55 + .45 * N[..., 2:])) * .80; self.x = self.x.astype("f4")
        r = np.random.default_rng(9); P = [(-60, 470)]                      # the crack
        while P[-1][0] < 2000: P.append((P[-1][0] + r.uniform(9, 44), 470 + (P[-1][0] + 60) * .22 + 45 * np.sin(P[-1][0] / 300.) + r.normal(0, 15)))
        self.P = np.array(P); self.side = Layer(w, h).poly(list(P) + [(2100, 1200), (-100, 1200)]).f()

    def frame(self, t, dt, spp, n):
        s, w, h = self.s, self.w, self.h; u = t - self.a["crack"]; x = self.x
        if u > 0:
            k = 1 - np.exp(-u / .10); g = 9 * float(np.clip(u / .35, 0, 1)) + 26 * float(ease((u - .12) / 1.3)); run = int(len(self.P) * np.clip(u / .30, .02, 1)); M = np.float32([[1, 0, -g * .30 * s], [0, 1, g * s]]); low = cv2.warpAffine(x, M, (w, h), borderMode=cv2.BORDER_REPLICATE); S = cv2.warpAffine(self.side, M, (w, h), borderMode=cv2.BORDER_REPLICATE)[..., None]; top = (1 - self.side)[..., None]; v = Layer(w, h).rect(0, 0, self.P[run - 1][0] if run > 1 else 0, 1080).f()[..., None]; gap = np.array([.006, .020, .055], "f4"); y = gap * (1 - np.clip(S + top, 0, 1)) + low * S + x * top * (1 - S); x = y * v + x * (1 - v); x = x * (1 - .10 * np.exp(-u / .08))
            j = 5 * np.exp(-u / .16) * np.sin(u * 60) * s; x = cv2.warpAffine(x.astype("f4"), np.float32([[1, 0, j], [0, 1, j * .6]]), (w, h), borderMode=cv2.BORDER_REFLECT)
        Z = 1.03 + .05 * t / self.a["dur"]; x = cv2.warpAffine(x.astype("f4"), cv2.getRotationMatrix2D((w * .5, h * .5), -3.2, Z + .04), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); red(x, *self.a["lamp"], s, .9, 5); return x
