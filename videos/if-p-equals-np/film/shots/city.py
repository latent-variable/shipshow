"""A city at night, from one still. Its lights are pulled out of the picture and put on switches, a district at a time,
so the dark can arrive on the word. The red lamp is the one thing not on the grid."""
import os
import cv2
import numpy as np
from kit import gl
from kit.look import blur, drift, ease, keys


class Shot:
    """args: still, lamp (pixel place in the still), out=(start, end) of the blackout, zoom=((t, centre x, centre y, width share), ...)"""

    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a
        im = cv2.imread(os.path.expandvars(a["still"]))[..., ::-1].astype("f4") / 255
        H, W = im.shape[:2]
        x = np.clip(im, 0, 1) ** 2.2
        lx, ly = a["lamp"]
        yy, xx = np.mgrid[0:H, 0:W].astype("f4")
        d = np.hypot(xx - lx, yy - ly)
        red = np.clip((x[..., 0] - 1.6 * np.maximum(x[..., 1], x[..., 2])) * 6, 0, 1) * np.clip(1 - (d - 60) / 60, 0, 1)
        red = cv2.dilate(red, np.ones((5, 5)))
        x = x * (1 - red[..., None]) + cv2.medianBlur((im * 255).astype("u1"), 31).astype("f4")[..., :] / 255 * .12 * red[..., None]
        l = x.max(2)
        base = cv2.erode(l, np.ones((9, 9))); base = cv2.GaussianBlur(base, (0, 0), 3)
        light = np.clip((l - base * 1.2 - .018) / .05, 0, 1)
        light = cv2.GaussianBlur(cv2.dilate(light, np.ones((3, 3))), (0, 0), .8)
        self.lit = x * light[..., None]                                    # windows and streets
        self.amb = x * (1 - light[..., None])                              # what they were lighting
        g = self.amb @ np.array([.3, .5, .2], "f4")
        self.dark = (g ** .8)[..., None] * np.array([.10, .15, .26], "f4") * .9  # the same walls under no moon
        r = np.random.default_rng(a.get("seed", 3))
        n = 420
        py = r.random(n) ** 1.0 * H; px = r.random(n) * W
        sq = 1.0 + 3.0 * (1 - py / H)                                      # districts get flatter with distance
        lab = np.zeros((H // 4, W // 4), "f4"); best = np.full_like(lab, 1e9)
        Y, X = np.mgrid[0:H // 4, 0:W // 4] * 4
        far = np.hypot((px - lx) / W, (py - ly) / H * 1.4)
        order = np.clip(1 - far / far.max() + r.normal(0, .13, n), 0, 1)      # it closes in on the lamp
        order = np.argsort(np.argsort(order)) / (n - 1)
        for i in range(n):
            q = np.abs(X - px[i]) * .8 + np.abs(Y - py[i]) * sq[i]
            m = q < best
            best[m] = q[m]; lab[m] = order[i]
        self.when = cv2.resize(lab, (W, H), interpolation=cv2.INTER_NEAREST)
        self.tw = cv2.resize(r.random((H // 5, W // 5)).astype("f4"), (W, H), interpolation=cv2.INTER_NEAREST)
        self.look = dict(exposure=1.0, bloom=.10, halation=.04, vignette=.4, grain_=.024, lift=(.0005, .0006, .0010))

    def frame(self, t, dt, spp, n):
        o, H, W = self.a.get("out"), *self.when.shape
        if o:
            u = (t - o[0]) / (o[1] - o[0])
            # slow, then all at once
            on = np.clip((self.when - np.clip(u, 0, 1.2) ** 1.25) / .012, 0, 1) if u > 0 else np.ones_like(self.when)
            flick = (np.abs(self.when - np.clip(u, 0, 1) ** 1.25) < .03) & (np.random.default_rng(n).random() < .35)
            on = np.where(flick, on * .35, on)
        else:
            on = np.ones_like(self.when)
        on = on.astype("f4")
        glow = cv2.resize(cv2.GaussianBlur(cv2.resize(on, (W // 16, H // 16), interpolation=cv2.INTER_AREA), (0, 0), 4), (W, H))
        tw = 1 - .22 * (np.sin(t * (2 + 9 * self.tw) + 60 * self.tw) > .75)
        x = self.lit * (on * tw)[..., None] * 1.35 + self.amb * (glow ** 1.5)[..., None] + self.dark * (1 - .55 * (1 - glow.mean())) * (float(np.clip(1 - (t - o[1] - .1) / .9, 0, 1)) if o else 1.)
        z = keys(t, *[(k[0], k[1:]) for k in self.a["zoom"]])
        s = self.w / (z[2] * W)
        dr = drift(t, 1.2, 71)
        M = np.float32([[s, 0, self.w / 2 - z[0] * W * s + dr[0]], [0, s, self.h / 2 - z[1] * H * s + dr[1]]])
        y = cv2.warpAffine(x, M, (self.w, self.h), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        lx, ly = self.a["lamp"]
        p = M @ np.array([lx, ly, 1.])
        cam = dict(pos=(0, 0, 1), at=(0, 0, 0), fov=90, focus=1, ap=0)
        q = ((p[0] - self.w / 2) / (self.h / 2), -(p[1] - self.h / 2) / (self.h / 2), 0)
        return gl.lamp(np.maximum(y, 0).astype("f4"), cam, q, 1.0, core=self.a.get("core", 2.4))
