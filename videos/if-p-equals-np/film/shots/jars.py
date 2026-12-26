"""The harvest, put up for the winter: jars of digits, each with the year it was picked. Three inks. args: dur, lamp"""
import cv2
import numpy as np
from kit.riso import Layer, Press, breathe, halftone


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a, self.look = w, h, a, {}; self.p = Press(w, h, "cream", 88, (.62, .25), 1.3); W, H = self.W, self.H = int(w * 1.0), h; r = np.random.default_rng(8); B, O, T = Layer(w, h), Layer(w, h), Layer(w, h)
        for j in range(2):
            y = 505 + j * 505; O.rect(-200, y, 2400, 34); B.line([(-200, y), (2200, y)], 5).line([(-200, y + 34), (2200, y + 34)], 5)
            for i in range(6):
                x = 185 + i * 318 + (j * 90 - 45); yr = 2013 + i + j * 6; g = [(x - 116, y - 285), (x + 116, y - 285), (x + 128, y - 250), (x + 128, y - 20), (x + 112, y - 2), (x - 112, y - 2), (x - 128, y - 20), (x - 128, y - 250)]; m = Layer(w, h).poly(g).a; D = Layer(w, h)
                for _ in range(105): D.text(str(r.integers(10)), "typed", r.uniform(46, 62), x + r.uniform(-118, 118), y - 14 - abs(r.normal(0, 1)) * 0 - r.uniform(0, 225), "mm", r.uniform(-70, 70))
                B.a[:] = np.maximum(B.a, np.minimum(D.a, m)); T.a[:] = np.maximum(T.a, (np.minimum(Layer(w, h).rect(x - 130, y - 240, 260, 240).a, m) * .40).astype("u1")); T.rect(x + 84, y - 240, 34, 220, 14, 190); B.line(g, 6, 255, True)
                cp = [(x - 128, y - 285), (x - 118, y - 350), (x + 118, y - 350), (x + 128, y - 285)]; O.poly(cp); B.line(cp, 5, 255, True); [B.line([(x + u, y - 346), (x + u * 1.07, y - 289)], 3) for u in range(-100, 101, 25)]
                lb = (x - 78, y - 168, 156, 84); [q.rect(*lb, 6, 0) for q in (B, T)]; B.line([(lb[0], lb[1]), (lb[0] + 156, lb[1]), (lb[0] + 156, lb[1] + 84), (lb[0], lb[1] + 84)], 4, 255, True).text(str(yr), "print", 66, x, y - 126, "mm")
        self.L = (O.f(), T.f(), B.f())

    def frame(self, t, dt, spp, n):
        k = t / self.a["dur"]; w, h = self.w, self.h; Z = 1.22 - .07 * k; M = cv2.getRotationMatrix2D((w * (.60 - .08 * k), h * .5), 1.4, Z); W = lambda m: cv2.warpAffine(m, M, (w, h), flags=cv2.INTER_LINEAR); O, T, B = map(W, self.L)
        return self.p.pull([("ochre", O), ("blue", halftone(T * .9, 8, 22)), ("night", B)], n, self.a["lamp"], breathe(t))
