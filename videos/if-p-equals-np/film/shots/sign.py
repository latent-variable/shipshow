"""The note's first line, as sent. Then the same line again, and again: a typed name is only as good as the key that signed it. args: at, one (one sheet, in the middle)"""
import numpy as np
from kit.riso import Layer, Press, breathe, spring

POS = [(420, 70, -1.5), (600, 330, 1.1), (330, 590, -.7)]


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a, self.p, self.look = w, h, a, Press(w, h, "cream", 91, (.4, .3), 1.4), {}

    def frame(self, t, dt, spp, n):
        w, h, a = self.w, self.h, self.a; G, Y, U, B = Layer(w, h).rect(0, 0, 1920, 1080), Layer(w, h), Layer(w, h), Layer(w, h)
        for i, t0 in enumerate(a["at"]):
            if t < t0: continue
            z = 1 + .35 * (1 - spring(t - t0, .05, 2.)); X, V, g = (270, 330, -1.4) if a.get("one") else POS[i]; W, H = (1380, 360) if a.get("one") else (1080, 240)
            c, s = np.cos(np.radians(g)), np.sin(np.radians(g)); m = np.array([X + W / 2, V + H / 2])
            q = lambda x, y: m + z * np.array([c * (x - W / 2) - s * (y - H / 2), s * (x - W / 2) + c * (y - H / 2)])
            box = [q(0, 0), q(W, 0), q(W, H), q(0, H)]; sh = [p + [13, 17] for p in box]
            G.poly(sh, 255); B.poly(sh, 120) if i else B.poly(sh, 120)
            for L in (G, Y, U, B): L.poly(box, 0)
            if i == 1: U.poly(box, 90)
            if i == 2: U.poly(box, 45); Y.poly(box, 60)
            B.line(box, 4, closed=True)
            B.text("MSG from LB.", "typed", (160 if a.get("one") else 124) * z, *q(W / 2, H / 2), "mm", g)
        return self.p.pull([("yellow", G), ("teal", U), ("ochre", Y), ("black", B)], n, (1790, 150), breathe(t))
