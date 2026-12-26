"""The archive at night, held on the frame where it is darkest. One more light comes on. args: file, in, light [x, y], on, dur"""
import os
import cv2
import numpy as np
from kit.look import grain
from kit.riso import red


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a, self.look = w, h, a, {}; v = cv2.VideoCapture(os.path.expandvars(a["file"])); v.set(0, a["in"] * 1000); acc = [v.read()[1].astype("f4") for _ in range(3)]; self.x = cv2.resize(np.mean(acc, 0), (w, h), interpolation=cv2.INTER_AREA)[..., ::-1] / 255

    def frame(self, t, dt, spp, n):
        w, h, a = self.w, self.h, self.a; z = 1.06 + .03 * t / a["dur"]; M = cv2.getRotationMatrix2D((a["light"][0] * w, a["light"][1] * h), 0, z); X = cv2.warpAffine(self.x.astype("f4"), M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT) * 1.25; u = t - a["on"]
        if u > 0:
            on = float(np.clip(u / .09, 0, 1)); yy, xx = np.mgrid[0:h, 0:w].astype("f4") / h; cx, cy = a["light"][0] * 16 / 9, a["light"][1]; g = np.exp(-np.hypot(xx - cx, (yy - cy) * 1.1) / .05) * .20 + np.exp(-np.hypot(xx - cx, yy - cy) / .16) * .05; X = X + on * g[..., None] * np.array([1., .07, .04], "f4"); red(X, a["light"][0] * 1920, a["light"][1] * 1080, h / 1080, on, 6.5)
        return (np.clip(X + grain(h, w, .8, n)[..., None] * .013, 0, 1) * 255 + .5).astype("u1")
