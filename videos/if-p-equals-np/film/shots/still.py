"""A still of our own, with a slow move on it. args: file, zoom ((t, cx, cy, width share), ...), grain, dip (a lamp in it: [x, y, radius, period])"""
import os
import cv2
import numpy as np
from kit.look import grain, keys


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a, self.look = w, h, a, {}
        self.x = cv2.imread(os.path.expandvars(a["file"]))[..., ::-1].astype("f4") / 255
        H, W = self.x.shape[:2]
        if a.get("dip"):
            x, y, r, _ = a["dip"]; yy, xx = np.mgrid[0:H, 0:W].astype("f4"); self.m = np.exp(-(((xx / W - x) * W / H) ** 2 + (yy / H - y) ** 2) / (2 * r * r))[..., None]
            red = self.x[..., :1] - self.x[..., 1:].max(-1, keepdims=True); self.m = self.m * np.clip(red * 4, 0, 1)

    def frame(self, t, dt, spp, n):
        a, w, h, x = self.a, self.w, self.h, self.x; H, W = x.shape[:2]
        if a.get("dip"):
            x = x * (1 - self.m * .75 * (.5 - .5 * np.cos(2 * np.pi * t / a["dip"][3])))
        z = keys(t, *[(k[0], k[1:]) for k in a["zoom"]]); q = w / W / z[2]
        x = cv2.warpAffine(x, np.float32([[q, 0, w / 2 - z[0] * W * q], [0, q, h / 2 - z[1] * H * q]]), (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        return (np.clip(x + grain(h, w, .8 * max(h / 1080, .5), n)[..., None] * a.get("grain", .014), 0, 1) * 255 + .5).astype("u1")
