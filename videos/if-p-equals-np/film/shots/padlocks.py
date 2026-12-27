"""Two locks, open, and the slip that opened each. Three inks on buff. args: at [t, t], plain (no slips), lamp"""
import numpy as np
from kit.riso import Layer, Press, breathe, halftone, spring


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a, self.look = w, h, a, {}; self.p = Press(w, h, "buff", 61, (.5, .3), 1.3)

    def frame(self, t, dt, spp, n):
        w, h = self.w, self.h; B, Y, T, U = (Layer(w, h) for _ in range(4)); Y.rect(0, 830, 1920, 250); B.line([(0, 830), (1920, 830)], 5)
        for i, (X, s) in enumerate(((560, "too few coins, probably"), (1370, "one page, twice"))):
            u = spring(t - self.a["at"][i], .14, 2.6); lift = 92 * u; an = -.42 * u; y = 470
            q = [(-105, 190), (-105, 0)] + [(-105 * np.cos(z), -105 * np.sin(z)) for z in np.linspace(0, np.pi, 24)] + [(105, 0), (105, 60)]; c, z = np.cos(an), np.sin(an)
            q = [(X + (c * (a + 105) - z * (b - 190)) - 105, y - lift + z * (a + 105) + c * (b - 190) + 60) for a, b in q]; B.line(q, 62); T.line(q, 50, 0); W = Layer(w, h).line(q, 46); B.a[:] = np.where(W.a > 0, np.minimum(B.a, 255 - W.a), B.a); T.a[:] = np.maximum(T.a, (W.a * .35).astype("u1"))
            B.rect(X - 206, y - 6, 412, 366, 40); T.rect(X - 196, y + 4, 392, 346, 32); B.rect(X - 196, y + 4, 392, 346, 32, 0); G = Layer(w, h).rect(X + 40, y + 4, 156, 346, 32); T.a[:] = np.where(G.a > 0, np.maximum(T.a, 255), (T.a * 1.).astype("u1")); T.rect(X - 196, y + 4, 240, 346, 32, 150)
            B.disc(X, y + 150, 34).poly([(X - 16, y + 160), (X + 16, y + 160), (X + 28, y + 250), (X - 28, y + 250)])
            if not self.a.get("plain"): B.text(s, "print", 82, X, 945, "mm", v=float(np.clip((t - self.a["at"][i]) * 3, 0, 1)))
        return self.p.pull([("yellow", Y), ("teal", halftone(T.f() * .92, 8, 22)), ("black", B)], n, self.a["lamp"], breathe(t))
