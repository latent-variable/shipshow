"""Archive film, printed: each frame through a halftone in two inks, so 1950s stock can fill the screen and look meant.
args: file, in, speed, crop, paper, inks (dark, light), cell, gamma, lamp, strip (a band of digits: [y, speed]), words [[text, x, y, size, from]]"""
import os
import cv2
import numpy as np
from kit import typeset
from kit.riso import Layer, Press, breathe, halftone


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a, self.look = w, h, a, {}
        self.p = Press(w, h, a.get("paper", "cream"), 12, slip=1.6)
        self.v = cv2.VideoCapture(os.path.expandvars(a["file"])); self.fps = self.v.get(5); self.i = -1
        self.dig = "".join(np.random.default_rng(5).choice(list("0123456789"), 90))
        lo = []
        for k in np.linspace(a.get("in", 0), a.get("in", 0) + 2, 5):
            self.v.set(1, int(k * self.fps)); ok, f = self.v.read()
            lo.append(np.percentile(cv2.cvtColor(f, 6), (3, 97)))
        self.lo, self.hi = np.mean(lo, 0); self.v.set(1, 0)

    def read(self, k):
        if k < self.i or k > self.i + 30 or self.i < 0:
            self.v.set(1, k); self.i = k - 1
        while self.i < k:
            ok, f = self.v.read(); self.i += 1
            if ok:
                self.f = f
        return self.f

    def frame(self, t, dt, spp, n):
        a, w, h = self.a, self.w, self.h
        g = cv2.cvtColor(self.read(int((a.get("in", 0) + t * a.get("speed", 1)) * self.fps + 1e-3)), 6).astype("f4")
        H, W = g.shape; c = a.get("crop", [.03, .14, .97, .86]); z = 1 - a.get("push", .012) * t
        cx, cy, cw = (c[0] + c[2]) / 2 * W, (c[1] + c[3]) / 2 * H, (c[2] - c[0]) * W * z
        s = w / cw
        g = cv2.warpAffine(g, np.float32([[s, 0, w / 2 - cx * s], [0, s, h / 2 - cy * s]]), (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        g = np.clip((g - self.lo) / (self.hi - self.lo), 0, 1) ** a.get("gamma", .9)
        g = np.clip(g + .5 * (g - cv2.GaussianBlur(g, (0, 0), 6 * h / 1080)), 0, 1)
        dark, light = a.get("inks", ["black", "teal"]); u = h / 1080
        D, L = np.clip(1.06 - g * 1.45, 0, 1), np.clip(1.12 - g, 0, 1) * a.get("wash", .8)
        if a.get("flood"):
            L = np.full_like(D, 1.)
        T, K = Layer(w, h), None
        if a.get("strip"):
            y, v = a["strip"]; K = Layer(w, h).rect(0, y - 62, 1920, 124).f(); D, L = D * (1 - K), L * (1 - K)
            P = typeset.font("typed", int(np.ceil(84 * u))).getlength(self.dig) / u; q = (v * t) % P
            for k in (-1, 0, 1): T.text(self.dig, "typed", 84, q + k * P, y + 4, "lm")
            T.line([(0, y - 62), (1920, y - 62)], 5).line([(0, y + 62), (1920, y + 62)], 5)
        B = np.maximum(halftone(D, a.get("cell", 9), 45), T.f())
        lay = [(light, L if a.get("flood") else halftone(L, a.get("cell", 9), 15)), (dark, B)]
        return self.p.pull(lay, n, a.get("lamp", (1770, 130)), breathe(t))
