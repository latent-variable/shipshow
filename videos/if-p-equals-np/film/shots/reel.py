"""Real archive film at the size it was shot, projected in the dark, with where and when typed under it. args: file, in, speed, caption, lamp"""
import os
import cv2
import numpy as np
from kit.look import blur, grain
from kit.riso import Layer, red


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a, self.look = w, h, a, {}; self.v = cv2.VideoCapture(os.path.expandvars(a["file"])); self.fps = self.v.get(5); self.i = -1; self.cap = Layer(w, h).text(a["caption"], "typed", 46, 960, 1012, "mm").f()

    def frame(self, t, dt, spp, n):
        k = int((self.a.get("in", 0) + t * self.a.get("speed", 1)) * self.fps + .001); w, h = self.w, self.h
        if k < self.i or self.i < 0: self.v.set(1, k); self.i = k - 1
        while self.i < k:
            ok, f = self.v.read(); self.i += 1
            if ok: self.f = f
        f = self.f[:, 10:-10, ::-1].astype("f4") / 255; r = np.random.default_rng(n); H = int(h * .80); W = int(H * 1.30); f = cv2.resize(f, (W, H), interpolation=cv2.INTER_LANCZOS4); f = np.clip(f + .4 * (f - cv2.GaussianBlur(f, (0, 0), 2.2 * h / 1080)), 0, 1) * (1 + .02 * r.normal())
        m = Layer(W, H).rect(0, 0, 1080 * W / H, 1080, 26).f()[..., None]; x = np.full((h, w, 3), .012, "f4"); y0, x0 = int(h * .075 + r.normal() * .5), (w - W) // 2; x[y0:y0 + H, x0:x0 + W] = x[y0:y0 + H, x0:x0 + W] * (1 - m) + m * f
        x = x + .05 * cv2.resize(blur(cv2.resize(x, (w // 4, h // 4), interpolation=cv2.INTER_AREA), 24 * h / 1080), (w, h)); x = x * (1 - self.cap[..., None] * .9) + self.cap[..., None] * .9 * np.array([.62, .60, .55], "f4"); red(x, *self.a.get("lamp", (1800, 1010)), h / 1080, .8, 4.5)
        return (np.clip(x + grain(h, w, .8, n)[..., None] * .012, 0, 1) * 255 + .5).astype("u1")
