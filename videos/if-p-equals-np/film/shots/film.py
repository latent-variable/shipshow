"""A clip made elsewhere: our 3D, a generated shot, or real archive film. args: file, in (seconds), speed, licence,
grade 'ink' (leave it) | 'archive' (one-colour stock, gate weave, uneven light), crop, zoom ((t, centre x, centre y, width share), ...),
lamp (0..1 place in the clip, or none)."""
import os
import cv2
import numpy as np
from kit import gl
from kit.look import blur, grain, keys


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a, self.look = w, h, a, {}
        self.v = cv2.VideoCapture(os.path.expandvars(a["file"]))
        assert self.v.isOpened(), a["file"]
        self.fps = self.v.get(cv2.CAP_PROP_FPS)
        self.i, self.f = -1, None

    def read(self, k):
        k = min(k, int(self.v.get(cv2.CAP_PROP_FRAME_COUNT)) - 1)
        if k < self.i or k > self.i + 40:
            self.v.set(cv2.CAP_PROP_POS_FRAMES, k); self.i = k - 1
        while self.i < k:
            ok, f = self.v.read()
            self.i += 1
            if ok:
                self.f = f[..., ::-1]
        return self.f

    def frame(self, t, dt, spp, n):
        a, w, h = self.a, self.w, self.h
        x = self.read(int(round((a.get("in", 0) + t * a.get("speed", 1)) * self.fps + 1e-3)))
        H, W = x.shape[:2]
        c = a.get("crop", [0, 0, 1, 1])
        x = x[int(c[1] * H):int(c[3] * H), int(c[0] * W):int(c[2] * W)]
        H, W = x.shape[:2]
        s = max(w / W, h / H) * (1.0 + a.get("push", 0) * t)
        z = keys(t, *[(k[0], k[1:]) for k in a["zoom"]]) if a.get("zoom") else (.5, .5, 1.)
        s /= z[2]
        M = np.float32([[s, 0, w / 2 - z[0] * W * s], [0, s, h / 2 - z[1] * H * s]])
        x = cv2.warpAffine(x, M, (w, h), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE).astype("f4") / 255
        if s > 1.3:                                         # drawn small: put the edge back
            x = np.clip(x + .55 * (x - cv2.GaussianBlur(x, (0, 0), s * .8)), 0, 1)
        if a.get("grade", "ink") == "archive":
            r = np.random.default_rng(n)
            g = x @ np.array([.3, .59, .11], "f4")
            g = np.clip((g - .06) * 1.12, 0, 1) ** 1.12 * (1 + .035 * r.normal())
            g = .93 * g + .07 * blur(g[..., None].repeat(3, 2), 14 * h / 1080)[..., 0]
            x = np.stack([g * 1.0, g * .965, g * .88], -1)
            x = cv2.warpAffine(x, np.float32([[1, 0, r.normal() * .7 + np.sin(n * .3)], [0, 1, r.normal() * 1.1]]), (w, h), borderMode=cv2.BORDER_REFLECT)
        x = x + grain(h, w, .8 * max(h / 1080, .5), n)[..., None] * a.get("grain", .012)
        if a.get("lamp"):
            y = np.maximum(x, 0) ** 2.2
            cam = dict(pos=(0, 0, 1), at=(0, 0, 0), fov=90, ap=0)
            y = gl.lamp(y.astype("f4"), cam, ((M[0, 0] * a["lamp"][0] * W + M[0, 2] - w / 2) / (h / 2), -(M[1, 1] * a["lamp"][1] * H + M[1, 2] - h / 2) / (h / 2), 0), 1., core=2.4, glow=.5)
            x = np.clip(y, 0, 1) ** (1 / 2.2)
        return (np.clip(x, 0, 1) * 255 + .5).astype("u1")
