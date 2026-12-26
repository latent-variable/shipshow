"""The real telegram: page 1 of NSA's own scan of the declassified translation, 701 by 904 pixels, enlarged by plain interpolation and nothing else. It is worn: those are its letters.
It lies under a black card with a window cut in it, and the window ends above the line that goes on to two men in Germany. Every line in it is a whole line. args: view ((t, x, y, width) in the scan's pixels), light (as in filing), dur, lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.look import blur, keys
from kit.riso import red
from shots.filing import pool

WIN = 92, 232, 1828, 840


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; self.look = dict(exposure=1.08, vignette=.30, grain_=.016, bloom=.05, halation=.02); g = cv2.imread("data/nsa-1699.jpg", 0).astype("f4") / 255; self.g = cv2.resize(np.clip(g / .965, 0, 1), None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC); n = typeset.noise; self.tx = (1 + .03 * n(904 * 2, 701 * 2, 1.8, 1) + .035 * n(904 * 2, 701 * 2, 40, 2)).astype("f4"); y, x = np.mgrid[0:h, 0:w].astype("f4") / h; self.sh = (.40 + .74 * np.exp(-((x - .80) / .80) ** 2 - ((y - .62) / .36) ** 2))[..., None].astype("f4"); s = h / 1080; m = np.zeros((h, w), "f4"); m[int(WIN[1] * s):int(WIN[3] * s), int(WIN[0] * s):int(WIN[2] * s)] = 1; self.m = cv2.GaussianBlur(m, (0, 0), .8 * s + .2)[..., None]; sh = cv2.GaussianBlur(np.roll(np.roll(1 - m, int(11 * s), 0), int(-7 * s), 1), (0, 0), 9 * s); self.cut = (1 - .72 * sh)[..., None]; bev = np.clip(cv2.dilate(m, np.ones((int(9 * s) | 1,) * 2)) - m, 0, 1); bev = cv2.GaussianBlur(bev, (0, 0), .7 * s + .2); self.bev = (bev * (.35 + .65 * (y > .5)))[..., None]; self.mat = (np.array([.017, .018, .021], "f4") * (1 + .14 * n(h, w, 1.5 * s, 7) + .10 * n(h, w, 120 * s, 8))[..., None])

    def frame(self, t, dt, spp, n):
        w, h = self.w, self.h; cx, cy, W = keys(t, *[(k[0], k[1:]) for k in self.a["view"]]); z = W / w; f = lambda im, k: cv2.warpAffine(im, np.float32([[z * k, 0, (cx - W / 2) * k], [0, z * k, (cy - W * h / w / 2) * k]]), (w, h), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE); m = np.clip(f(self.g, 4), 0, 1); X = np.array([.80, .70, .50], "f4") * (.05 + .95 * m[..., None]) * f(self.tx, 2)[..., None] * self.sh * self.cut * (pool(*[(q - c / 2) * z + p for q, c, p in zip(np.mgrid[0:h, 0:w].astype("f4")[::-1], (w, h), (cx, cy))], t, self.a["light"])[..., None] if "light" in self.a else 1); X = X * self.m + self.mat * (1 - self.m); X = X + self.bev * np.array([.20, .18, .15], "f4"); red(X, *self.a["lamp"], h / 1080, .9, 5); return X.astype("f4")
