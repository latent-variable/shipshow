"""A cursor, waiting, and the lamp behind it. The lamp goes out. args: out, end"""
import numpy as np
from kit.riso import Layer, Press


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a, self.p, self.look = w, h, a, Press(w, h, "buff", 97, (.5, .5), .6), {}

    def frame(self, t, dt, spp, n):
        w, h, a = self.w, self.h, self.a; B = Layer(w, h).rect(0, 0, 1920, 1080)
        if t < a["end"]:
            if t % 1.06 < .56: B.rect(420, 470, 74, 138, 0, 0)
            B.rect(420, 640, 74, 12, 0, 0)
        on = float(np.clip((a["out"] + .10 - t) / .10, 0, 1)); m = B.f()
        x = self.p.pull([("black", m), ("night", m * .95)], n, (1440, 430) if on > 0 else None, on)
        return x if t < a["end"] else (x * 0)
