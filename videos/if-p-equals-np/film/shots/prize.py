"""The prize is the same whichever way it comes out. args: yes, no (when each prize lands)"""
import numpy as np
from kit.riso import Layer, Press, breathe, halftone, spring


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a, self.p, self.look = w, h, a, Press(w, h, "cream", 71, (.5, .3), 1.5), {}

    def frame(self, t, dt, spp, n):
        w, h, a = self.w, self.h, self.a; Y, U, B = Layer(w, h), Layer(w, h), Layer(w, h)
        Y.rect(0, 0, 960, 1080); U.rect(960, 0, 960, 1080); lamp = (960, 540)
        for cx, t0, neq in ((480, a["yes"], 0), (1440, a["no"], 1)):
            z = 1 + .5 * (1 - spring(t - t0, .05, 2.)); c, L = (255, B) if not neq else (0, U)
            T = Layer(w, h); T.text("P", "print", 270, cx - 250, 430, "mm").text("NP", "print", 270, cx + 200, 430, "mm")
            for y in (-26, 26): T.rect(cx - 146, 430 + y - 9, 116, 18)
            if neq: T.line([(cx - 118, 430 + 72), (cx - 58, 430 - 72)], 18)
            if t >= t0: T.text("$1,000,000", "wheel", 150 * z, cx, 800, "mm").line([(cx - 330, 690), (cx + 330, 690)], 6).line([(cx - 330, 906), (cx + 330, 906)], 6)
            L.a[:] = np.maximum(L.a, T.a) if not neq else (L.a * (1 - T.f())).astype("u1")
        return self.p.pull([("yellow", Y), ("blue", U), ("black", B)], n, lamp, breathe(t))
