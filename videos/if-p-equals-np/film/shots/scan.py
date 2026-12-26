"""Every number thirty-two flips can make, tried in order at a billion a second, in real time: 4.29 seconds. args: go"""
import numpy as np
from kit.riso import Layer, Press, breathe, halftone

N, RATE, ROWS = 2 ** 32, 1e9, 9


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a, self.look = w, h, a, {}
        self.p = Press(w, h, "grey", 23, (.5, .4))
        self.bg = halftone(np.full((h, w), .46, "f4"), 7.5, 0)

    def frame(self, t, dt, spp, n):
        w, h = self.w, self.h; k = min(N, max(0., t - self.a["go"]) * RATE); u = k / N * ROWS
        k = k if k in (0, N) else k - int(k) % 10 ** 6 + int(np.random.default_rng(n).integers(10 ** 6))      # what it was on, somewhere inside this frame
        Y, B, K = Layer(w, h), Layer(w, h), Layer(w, h)
        H = 1080 / ROWS
        for j in range(ROWS):
            f = np.clip(u - j, 0, 1)
            if f > 0:
                Y.rect(0, j * H, 1920 * f, H + 1)
                if f < 1:
                    B.rect(1920 * f - 7, j * H, 14, H)
        K.rect(330, 352, 1260, 376)
        B.rect(330, 352, 1260, 376, 0, 0).line([(330, 352), (1590, 352), (1590, 728), (330, 728)], 6, closed=True)
        B.text(f"{int(k):,}", "wheel", 190, 960, 500, "mm")
        B.text("tried", "book", 44, 380, 660, "lm").text(f"{k / RATE:.1f} seconds", "wheel", 74, 1540, 660, "rm")
        box = K.f()
        return self.p.pull([("teal", self.bg * (1 - box)), ("yellow", Y.f() * (1 - box)), ("black", B)], n, (1548, 392), breathe(t))
