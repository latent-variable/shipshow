"""Part one prints itself: yellow, blue, black, one pass each. Then the coin leaves the page. args: at (the three passes), up
or air (seconds a turn): the coin alone, turning"""
import numpy as np
from kit.riso import Layer, Press, breathe, coin, ease, halftone


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a, self.p, self.look = w, h, a, Press(w, h, "cream", 4), {}

    def frame(self, t, dt, spp, n):
        w, h, a = self.w, self.h, self.a
        if a.get("air"):
            F, T, B, G = (Layer(w, h) for _ in range(4))
            coin(F, T, B, 960, 566 - 90 * np.sin(np.pi * min(1, t / 2.6)), 370, 2 * np.pi * (t / a["air"] + .06))
            G.rect(0, 0, 1920, 1080); hole = 1 - np.maximum(F.f(), B.f())
            return self.p.pull([("yellow", F), ("blue", np.maximum(halftone(T.f(), 11, 18), G.f() * hole)), ("black", B)], n, (1712, 176), breathe(t))
        F, T, B, S = (Layer(w, h) for _ in range(4))
        q = max(0., t - a["up"]); y = 560 - 1150 * q + 560 * q * q
        coin(F, T, B, 1290, y, 330, 2 * np.pi * 1.45 * q)
        if q > 0:                                                  # what it leaves behind
            T.a[:] = np.maximum(T.a, S.disc(1290, 900 - 0 * q, 330 * (1 - .3 * min(q, 1)), int(120 * max(0, 1 - q * .7)), ry=34).a)
        else:
            T.a[:] = np.maximum(T.a, S.disc(1318, 596, 330, 100).disc(1290, 560, 332, 0).a)
        F.rect(0, 0, 120, 1080)
        B.text("PART", "print", 176, 236, 470, "ls").text("ONE", "print", 176, 236, 640, "ls")
        B.line([(240, 706), (760, 706)], 4).text("THE NUMBER", "book", 47, 240, 772, "ls")
        for x, yy in ((60, 60), (1860, 60), (60, 1020), (1860, 1020)):      # register marks: every pass must hit them
            for L in (F, T, B):
                L.disc(x, yy, 15, w=2).line([(x - 27, yy), (x + 27, yy)], 2).line([(x, yy - 27), (x, yy + 27)], 2)
        for L, k in ((F, 0), (T, 1), (B, 2)):
            e = (t - a["at"][k]) / .42; r = np.clip((np.arange(h)[:, None] / h * 1.0 - (e * 1.1 - .05)) * -40, 0, 1)
            L.a[:] = (L.a * r).astype("u1")
        for k in range(3):                                         # the roller going down the sheet
            e = (t - a["at"][k]) / .42
            if 0 < e < 1:
                B.rect(0, (e * 1.1 - .05) * 1080, 1920, 13)
        return self.p.pull([("yellow", F), ("blue", halftone(T.f(), 11, 18)), ("black", B)], n, (1720, 214), breathe(t))
