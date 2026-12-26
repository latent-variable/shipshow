"""The rule itself, in print, and somebody's marker. The words are the published ones. args: mark [from, to], dur, lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.look import blur, drift
from kit.riso import Layer, red


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; s = h / 1080; self.look = dict(exposure=1.05, vignette=.40, grain_=.024, bloom=.05, halation=.02); self.al, ht = typeset.paper(h, w, 12, (.74, .72, .70), .2); f = lambda r: typeset.ink(self.L(r), 3, .3, .9 * s + .2, 1.75)
        # printed from the second line on: the spoken line goes above it
        rows = ["may also retain unminimized", "section 702-acquired information", "that reasonably appears to be", "encrypted or to contain secret", "meaning for a sufficient duration", "to permit exploitation."]; m = f([(r, "book", 118, 150, 175 + 150 * i, "ls") for i, r in enumerate(rows) if i]); self.m = m[..., None]; self.ends = [(690, 1700, 775), (150, 1200, 925)]
        import os; F = typeset.font("book", 1180 // 10); self.ends = [(150 + F.getlength("meaning for "), 150 + F.getlength(rows[4]), 775), (150, 150 + F.getlength(rows[5]), 925)]; self.y, self.x = np.mgrid[0:h, 0:w].astype("f4") / s

    def L(self, r):
        L = Layer(self.w, self.h)
        for q in r: L.text(*q)
        return L.f()

    def frame(self, t, dt, spp, n):
        a, w, h = self.a, self.w, self.h; s = h / 1080; k = np.clip((t - a["mark"][0]) / (a["mark"][1] - a["mark"][0]), 0, 1); Y = Layer(w, h); tot = sum(e - b for b, e, _ in self.ends); u = k * tot
        for b, e, y in self.ends:
            d = min(e - b, u); u -= d
            if d > 4: Y.poly([(b - 14, y - 88), (b + d + 6, y - 96), (b + d + 14, y + 26), (b - 8, y + 34)])
        y = cv2.GaussianBlur(Y.f(), (0, 0), 1.5 * s)[..., None]; x = self.al * (1 - y * np.array([.02, .10, .90], "f4") * .92) * (1 - .93 * self.m); q = t / a["dur"]; Z = 1.06 - .05 * q; M = cv2.getRotationMatrix2D((880 * s, 640 * s), 7.5, Z); M[:, 2] += np.array([18, -55]) * s; x = cv2.warpAffine(x.astype("f4"), M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(.5, .49, .47))
        x = x * (.10 + 1.0 * np.exp(-((self.x - 1050) / 900) ** 2 - ((self.y - 560) / 520) ** 2))[..., None] * np.array([1.02, 1., .94], "f4"); f = np.clip((np.abs(self.y - 600) - 300) / 240, 0, 1)[..., None]; x = x * (1 - f) + blur(x, 8 * s) * f; red(x, *a["lamp"], s, .9, 5); return x.astype("f4")
