"""The court's own page: 1:25-cv-05745, document 1, page 2, printed and laid by a window. Only the lines about the bitcoin are ever in frame.
args: view ((t, x, y, width) in points on the page), dur, lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.look import blur, keys
from kit.riso import red

DPT, X0, Y0 = 12.5, 60, 348


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; s = self.s = h / 1080; self.look = dict(exposure=1.0, vignette=.26, grain_=.018, bloom=.05, halation=.01); p = 1 - cv2.imread("data/filing-02.png", 0).astype("f4") / 255; self.p = cv2.copyMakeBorder(p, 0, 0, 0, 1400, cv2.BORDER_CONSTANT, value=0); self.half = cv2.resize(self.p, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); n = typeset.noise; self.tx = (1 + .022 * n(1400, 2400, 2.2, 1) + .018 * n(1400, 2400, 9, 2) + .02 * n(1400, 2400, 160, 3)).astype("f4"); y, x = np.mgrid[0:h, 0:w].astype("f4") / s; self.xy = x, y

    def frame(self, t, dt, spp, n):
        w, h, s = self.w, self.h, self.s; x, y = self.xy; acc = 0
        for u in (0, .1, .2, .3, .4, .5):
            cx, cy, W = keys(t + u * dt, *[(k[0], k[1:]) for k in self.a["view"]]); half = W * DPT > w * 1.4; src, d = (self.half, DPT / 2) if half else (self.p, DPT); H = W * 9 / 16; q = np.float32([[cx - W / 2 - .03 * W, cy - H / 2], [cx + W / 2 + .03 * W, cy - H / 2 - .02 * W], [cx + W / 2 - .02 * W, cy + H / 2 - .02 * W], [cx - W / 2 + .02 * W, cy + H / 2]]); M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), (q - [X0, Y0]).astype("f4") * d); m = cv2.warpPerspective(src, M, (w, h), flags=cv2.INTER_AREA | cv2.WARP_INVERSE_MAP, borderValue=0); T = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), ((q - [X0, Y0]) * 3.4 + [300, 300]).astype("f4")); tx = cv2.warpPerspective(self.tx, T, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT); acc = acc + np.stack([m, tx], 2) / 6
        m, tx = acc[..., 0], acc[..., 1]; f = np.clip(np.abs(y - 560 + .12 * (x - 960)) / 620 - .28, 0, 1); m = m * (1 - f) + f * cv2.GaussianBlur(m, (0, 0), 3.2 * s); q = x * .8 + y * .55 + 16 * t; sh = blur(.5 + .5 * np.tanh(4 * np.sin(q / 330 + .8 * np.sin(y / 400))), 26 * s); L = (.50 + .42 * sh)[..., None] * np.array([1.02, 1., .95], "f4") + np.array([.0, .012, .035], "f4") * (1 - sh)[..., None]
        X = np.array([.86, .855, .83], "f4") * tx[..., None] * (1 - .95 * m[..., None]) * L; red(X, *self.a["lamp"], s, .9, 5); return X.astype("f4")
