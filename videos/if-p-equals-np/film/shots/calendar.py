"""How long an ordinary computer needs, and how long there was. args: days (when each is crossed off), months (when we step back)"""
import numpy as np
from kit.riso import Layer, Press, breathe, ease


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a, self.p, self.look = w, h, a, Press(w, h, "white", 81, (.45, .35), 1.2), {}

    def frame(self, t, dt, spp, n):
        w, h, a = self.w, self.h, self.a; U, Y, B = Layer(w, h).rect(0, 0, 1920, 1080), Layer(w, h), Layer(w, h)
        e = float(ease((t - a["months"]) / 1.1)); z = .86 * (.27 / .86) ** e; W, H = 1500, 1130
        for i, j in [(i, j) for j in range(-2, 3) for i in range(-3, 4)]:
            m = i + 7 * j; x0, y0 = 960 - 660 * z + i * W * z, 540 - 480 * z - 85 * (1 - e) + j * H * z
            if x0 > 1920 or x0 + 1320 * z < 0 or y0 > 1080 or y0 + 1000 * z < 0 or (m and e == 0): continue
            U.rect(x0, y0, 1320 * z, 1000 * z, 0, 0); B.rect(x0 + 12 * z, y0 + 16 * z, 1320 * z, 1000 * z, 0, 0)
            Y.rect(x0, y0, 1320 * z, 120 * z)
            for q in range(9): B.disc(x0 + (90 + q * 142) * z, y0 + 60 * z, 17 * z)
            first = (m * 3 + 2) % 7; L = 30 + (m % 2)
            for d in range(L):
                c, r = (d + first) % 7, (d + first) // 7; x, y = x0 + (72 + c * 170 + 78) * z, y0 + (168 + r * 160 + 66) * z
                if r > 4: r = 4; continue
                B.line([(x - 76 * z, y - 66 * z), (x + 76 * z, y - 66 * z), (x + 76 * z, y + 66 * z), (x - 76 * z, y + 66 * z)], 3 * z, closed=True)
                B.text(str(d + 1), "wheel", 74 * z, x, y, "mm")
                if m == 0 and d < len(a["days"]):
                    k = np.clip((t - a["days"][d]) / .16, 0, 2); U.rect(x - 74 * z, y - 64 * z, 148 * z * min(k, 1), 128 * z, 0, 130)
                    if k > 0: B.line([(x - 54 * z, y - 46 * z), (x + (-54 + 108 * min(k, 1)) * z, y + (-46 + 92 * min(k, 1)) * z)], 11 * z)
                    if k > 1: B.line([(x + 54 * z, y - 46 * z), (x + (54 - 108 * (k - 1)) * z, y + (-46 + 92 * (k - 1)) * z)], 11 * z)
        return self.p.pull([("blue", U), ("yellow", Y), ("black", B)], n, (1846, 74), breathe(t))
