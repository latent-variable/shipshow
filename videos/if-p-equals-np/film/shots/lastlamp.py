"""The mining hall. The camera comes to rest, the power goes, bank by bank from the far end, and one lamp is left. args: file, in, rest (where the clip comes to rest), slow (how long that takes), off [t, ...], lamp [x, y], dur"""
import numpy as np
from kit.look import grain
from kit.riso import red
from shots import glide


class Shot(glide.Shot):
    def __init__(self, w, h, a):
        super().__init__(w, h, dict(a, speed=.99)); yy, xx = np.mgrid[0:h, 0:w].astype("f4"); self.d = np.abs(xx / w - .468); self.edge = [0, .045, .10, .17, .27, .40, 9]

    def frame(self, t, dt, spp, n):
        a, w, h = self.a, self.w, self.h; u = min(t / a["slow"], 1.); c = a["in"] + (a["rest"] - a["in"]) * (2 * u - u * u); f = super().at(c)[..., ::-1] / 255
        import cv2
        f = cv2.resize(f.astype("f4"), (w, h), interpolation=cv2.INTER_AREA) if h != 1080 else f; M = np.zeros((h, w), "f4")
        for lo, hi, q in zip(self.edge, self.edge[1:], a["off"]):
            if t > q: k = float(np.clip((t - q) / .10, 0, 1)); m = (np.clip((self.d - lo) / .010 + .5, 0, 1) if lo else 1) * np.clip((hi - self.d) / .010 + .5, 0, 1); M = M + k * m
        x = f * (1 - .992 * np.clip(M, 0, 1))[..., None]; b = .82 + .18 * np.cos(2 * np.pi * t / 2.4); red(x := x.astype("f4"), a["lamp"][0] * 1920, a["lamp"][1] * 1080, h / 1080, 1.0 * b * float(np.clip((t - a["slow"]) / .4, 0, 1)), 9); return (np.clip(x + grain(h, w, .8, n)[..., None] * .012, 0, 1) * 255 + .5).astype("u1")
