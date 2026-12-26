"""Two rooms, one frame. args: left, right = {make, args}; the bar between them is a strip of unexposed film."""
import importlib
import numpy as np
from kit.look import finish


class Shot:
    look = {}

    def __init__(self, w, h, a):
        self.w, self.h, g = w, h, max(4, int(h * .013))
        self.pw = (w - g) // 2
        self.p = [importlib.import_module("shots." + a[k]["make"]).Shot(self.pw, h, a[k].get("args", {})) for k in ("left", "right")]

    def frame(self, t, dt, spp, n):
        o = np.zeros((self.h, self.w, 3), "u1") + np.array([3, 3, 4], "u1")
        o[:, :self.pw] = finish(self.p[0].frame(t, dt, spp, n), n, **self.p[0].look)
        o[:, -self.pw:] = finish(self.p[1].frame(t, dt, spp, n + 5000), n + 3, **self.p[1].look)
        return o
