"""A wallet, opened. There is no money in it, only a number. The number is made up. args: open, rise
guess (start, end): it stays shut, and the number is worked out anyway"""
import numpy as np
from kit.riso import Layer, Press, breathe, ease, halftone, spring

NUM = "48205 71936 60417 25883 09164 73520 91847 36602 58139 40275 68311 92046 17358 80924 63575 012"


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a, self.p, self.look = w, h, a, Press(w, h, "cream", 7, (.6, .35)), {}

    def frame(self, t, dt, spp, n):
        w, h, a = self.w, self.h, self.a
        Y, U, B = (Layer(w, h) for _ in range(3))
        Y.rect(0, 0, 1920, 1080)
        z = 1 + .012 * t; X = lambda x: 960 + (x - 960) * z; V = lambda y: 600 + (y - 600) * z
        P = lambda *q: [(X(x), V(y)) for x, y in q]
        o = float(ease((t - a["open"]) / .55)); r = spring(t - a["rise"], .13, 2.2)
        # the inside, and the slip that comes up out of it
        U.poly(P((390, 985), (1530, 985), (1530, 590), (390, 590))); B.poly(P((390, 985), (1530, 985), (1530, 590), (390, 590)), 150)
        top = 640 - 330 * r
        box = P((480, top), (1440, top), (1440, 900), (480, 900))
        if o < .5:
            U.a[:] = 0; B.a[:] = 0
        else:
          for L in (Y, U, B):
            L.poly(box, 0)
        if o >= .5: U.poly(P((500, top + 24), (1462, top + 24), (1462, 900), (1440, 900), (1440, top), (1440, top + 24)), 70)
        if o >= .5: B.line(P((480, 900), (480, top), (1440, top), (1440, 900)), 4)
        g = NUM.split()
        for j in range(4 if o >= .5 else 0):
            B.text("  ".join(g[j * 4:j * 4 + 4]), "typed", 55, X(528), V(top + 92 + j * 74), "ls")
        # the front pocket covers the bottom of the slip
        f = P((350, 1000), (1570, 1000), (1570, 700), (1010, 700), (985, 736), (935, 736), (910, 700), (350, 700))
        for L in (Y,):
            L.poly(f, 255)
        U.poly(f, 0); B.poly(f)
        B.line(P((372, 978), (372, 722), (900, 722), (930, 757), (990, 757), (1020, 722), (1548, 722), (1548, 978), (372, 978)), 3, 0)
        for x in range(382, 1548, 26):
            B.line(P((x, 978), (x + 12, 978)), 6, 0)
        if o < 1:                                                  # the flap: shut, then over the top and gone
            y1 = 700 + 300 * np.cos(np.pi * o) if o < .5 else 700 + 300 * np.cos(np.pi * o)
            q = P((350, 700), (1570, 700), (1570 + 60 * np.sin(np.pi * o), y1), (350 - 60 * np.sin(np.pi * o), y1))
            Y.poly(q); U.poly(q, 0 if o < .5 else 255); B.poly(q, 255 if o < .5 else 150)
            if o < .5:
                s = np.cos(np.pi * o)
                B.line(P((374, 722), (374, 700 + 276 * s), (1546, 700 + 276 * s), (1546, 722)), 3, 0)
                B.disc(X(960), V(700 + 238 * s), 21, 0, ry=21 * s)
        if a.get("guess"):
            g0, g1 = a["guess"]; k = int((len(NUM) + 13) * np.clip((t - g0) / (g1 - g0), 0, 1)); c = 0
            for j in range(4):
                s = "  ".join(g[j * 4:j * 4 + 4]); B.text(s[:max(0, k - c)], "typed", 84, 285, 210 + j * 112, "ls"); c += len(s) + 1
        return self.p.pull([(a.get("ink", "yellow"), Y), ("blue", halftone(U.f() * .82, 8, 40)), ("black", B)], n, (X(960), V(700 + 238 * np.cos(np.pi * o))) if o < .5 else (1500, 330), breathe(t))
