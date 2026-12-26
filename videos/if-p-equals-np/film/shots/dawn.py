"""Our still of the archive at first light, given time: the cloud goes over, slower near the horizon, and the day comes up. args: file, zoom, dur, up"""
import os
import cv2
import numpy as np
from kit.look import grain, keys


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a, self.look = w, h, a, {}; x = cv2.imread(os.path.expandvars(a["file"]))[..., ::-1]; self.x = cv2.resize(x, (2560, 1440), interpolation=cv2.INTER_AREA if x.shape[1] >= 2560 else cv2.INTER_CUBIC).astype("f4") / 255; H, W = 1440, 2560; self.yx = np.mgrid[0:H, 0:W].astype("f4")[::-1]; y = self.yx[1] / H; self.d = np.clip((.425 - y) / .425, 0, 1) ** 1.1; self.sky = np.clip((.425 - y) / .05, 0, 1)[..., None]; self.low = np.exp(-((y - .56) / .16) ** 2)[..., None]; q = self.yx[0] / W; self.lm = np.exp(-(((q - .340) * 16 / 9) ** 2 + (y - .441) ** 2) / (2 * .02 ** 2))[..., None]

    def frame(self, t, dt, spp, n):
        x, (X, Y), a = self.x, self.yx, self.a; C, acc = 14., 0
        for o in (0., .5):                                              # two copies of the sky, each drifting from its own start, one always fading behind the other
            p = (t / C + o + .25) % 1; q = (p - .5) * C; wt = 1 - abs(2 * p - 1); acc = acc + wt * cv2.remap(x, X - self.d * 15 * q, Y - self.d * 2.2 * q, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        f = x * (1 - self.sky) + acc * self.sky; k = t / a["dur"]; red = np.clip(f[..., :1] - f[..., 1:2] - .12, 0, 1); f = f * (1 - self.lm * np.clip(red * 3, 0, 1) * .6 * (.5 - .5 * np.cos(2 * np.pi * t / 2.4))); f = f * (a.get("up", .70) + (1.04 - a.get("up", .70)) * k) + self.low * np.array([.05, .026, .008], "f4") * k
        cx, cy, z = keys(t, *[(k[0], k[1:]) for k in a["zoom"]]); w, h = self.w, self.h; s = z * 2560 / w; f = cv2.warpAffine(f.astype("f4"), np.float32([[s, 0, cx * 2560 - w * s / 2], [0, s, cy * 1440 - h * s / 2]]), (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT); return (np.clip(f + grain(h, w, .8, n)[..., None] * .014, 0, 1) * 255 + .5).astype("u1")
