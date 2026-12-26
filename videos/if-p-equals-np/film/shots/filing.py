"""The court's own page: 1:25-cv-05745, document 1, page 2, printed and laid by a window. The whole page is there, so that every line in frame is a whole line.
args: view ((t, x, y, width) in points on the page), light ((t, x, y, half width, half height, how dark the rest is), the same way), soft (how far out it stays sharp), dur, lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.look import blur, keys
from kit.riso import red

DPT = 8


def page():
    """Page 2 as ink, eight pixels to the point; paragraphs 5 to 7 from the finer scan of the same page."""
    p = cv2.resize(cv2.imread("data/filing-p2-02.png", 0), (612 * DPT, 792 * DPT), interpolation=cv2.INTER_CUBIC); q = cv2.resize(cv2.imread("data/filing-02.png", 0), (504 * DPT, 280 * DPT), interpolation=cv2.INTER_AREA); p[348 * DPT:628 * DPT, 60 * DPT:564 * DPT] = q; return 1 - p.astype("f4") / 255


def pool(x, y, t, ks):
    """Light that falls on some lines and leaves the others readable. x, y: every pixel's place on the page."""
    X, Y, rx, ry, dim = keys(t, *[(k[0], k[1:]) for k in ks]); d = (np.abs(x - X) / rx) ** 4 + (np.abs(y - Y) / ry) ** 4; return dim + (1 - dim) / (1 + d)


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; s = self.s = h / 1080; self.look = dict(exposure=1.0, vignette=.26, grain_=.018, bloom=.05, halation=.01); self.p = [page()]; [self.p.append(cv2.resize(self.p[-1], None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)) for _ in range(2)]; n = typeset.noise; self.tx = (1 + .022 * n(1400, 2400, 2.2, 1) + .018 * n(1400, 2400, 9, 2) + .02 * n(1400, 2400, 160, 3)).astype("f4"); y, x = np.mgrid[0:h, 0:w].astype("f4") / s; self.xy = x, y

    def frame(self, t, dt, spp, n):
        w, h, s = self.w, self.h, self.s; x, y = self.xy; acc = 0
        for u in (0, .1, .2, .3, .4, .5):
            cx, cy, W = keys(t + u * dt, *[(k[0], k[1:]) for k in self.a["view"]]); l = int(np.clip(np.ceil(np.log2(W * DPT / w / 1.5)), 0, 2)); src, d = self.p[l], DPT / 2 ** l; H = W * 9 / 16; k = self.a.get("tilt", .3); q = np.float32([[cx - W / 2 - .03 * k * W, cy - H / 2], [cx + W / 2 + .03 * k * W, cy - H / 2 - .02 * k * W], [cx + W / 2 - .02 * k * W, cy + H / 2 - .02 * k * W], [cx - W / 2 + .02 * k * W, cy + H / 2]]); M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), q.astype("f4") * d); m = cv2.warpPerspective(src, M, (w, h), flags=cv2.INTER_AREA | cv2.WARP_INVERSE_MAP, borderValue=0); T = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), ((q - [60, 348]) * 3.4 + [300, 300]).astype("f4")); tx = cv2.warpPerspective(self.tx, T, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT); acc = acc + np.stack([m, tx], 2) / 6
        m, tx = acc[..., 0], acc[..., 1]; f = np.clip(np.abs(y - 560 + .12 * (x - 960)) / 620 - self.a.get("soft", .28), 0, 1); m = m * (1 - f) + f * cv2.GaussianBlur(m, (0, 0), 3.2 * s); q = x * .8 + y * .55 + 16 * t; sh = blur(.5 + .5 * np.tanh(4 * np.sin(q / 330 + .8 * np.sin(y / 400))), 26 * s); L = (.50 + .42 * sh)[..., None] * np.array([1.02, 1., .95], "f4") + np.array([.0, .012, .035], "f4") * (1 - sh)[..., None]
        if "light" in self.a: L = L * pool(cx + (x / 1920 - .5) * W, cy + (y / 1080 - .5) * H, t, self.a["light"])[..., None]
        X = np.array([.86, .855, .83], "f4") * tx[..., None] * (1 - .95 * m[..., None]) * L; red(X, *self.a["lamp"], s, .9, 5); return X.astype("f4")
