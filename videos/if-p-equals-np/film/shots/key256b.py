"""key256, with exactly as many places filled as the counter says, on every frame. Two hundred and fifty-six places. mode 'need': a proper key fills them all, then the number of possibilities itself.
mode 'stop': the software fills thirty-two and stops; every other place is worked out from those. args: marks, full / stop"""
import numpy as np
from kit.riso import Layer, Press, breathe, coin, ease, halftone, spring

BIG = str(2 ** 256)


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a, self.look = w, h, a, {}
        self.dark = a["mode"] == "need"
        self.p = Press(w, h, "cream" if self.dark else "white", 41, (.5, .3), 1.2)
        self.b = np.random.default_rng(256).integers(0, 2, 256)

    def frame(self, t, dt, spp, n):
        w, h, a = self.w, self.h, self.a; B, Y, U = Layer(w, h), Layer(w, h), Layer(w, h)
        if self.dark:
            lamp = (1826, 120)
            if t < a["big"]:
                k = np.interp(t, *zip(*a["marks"]))
                B.rect(0, 0, 1920, 1080)
                for i in range(256):
                    x, y = 130 + (i % 32) * 53.5, 300 + (i // 32) * 66
                    on = float(i < int(k + 1e-6))
                    if on > 0 and self.b[i]: B.disc(x, y, 20 * on, 0); Y.disc(x, y, 20 * on)
                    elif on > 0: B.disc(x, y, 18, 0, w=5)
                    else: B.disc(x, y, 4, 90)
                c = 32 if k < 40 else 64 if k < 70 else 256
                B.text(f"{int(min(k, 256) + 1e-6)}", "wheel", 150, 104, 190, "ls", v=-1.).text("flips", "book", 60, 104 + (90 if k < 10 else 170 if k < 100 else 250), 190, "ls", v=-1.)
                lay = [("yellow", Y), ("night", B)]
            else:                                                   # how many numbers that is, all seventy-eight digits of it
                e = (t - a["big"]) / .9; Y.rect(0, 0, 1920, 1080); m = int(len(BIG) * np.clip(e, 0, 1))
                for j in range(4):
                    B.text(BIG[j * 20:j * 20 + 20][:max(0, m - j * 20)], "wheel", 180, 96, 226 + j * 205, "ls")
                B.text("possibilities", "book", 66, 88, 1000, "ls", v=float(np.clip((e - 1) * 4, 0, 1)))
                lay = [("yellow", Y), ("night", B)]; lamp = (1826, 1010)
        else:
            lamp = (1800, 128); s = a["stop"]; k = min(32., 32 * np.clip((t - a["from"]) / (s - a["from"]), 0, 1))
            for i in range(256):
                x, y = 130 + (i % 32) * 53.5, 470 + (i // 32) * 66
                on = float(i < int(k + 1e-6))
                if on > 0: (B.disc(x, y, 20 * on) if self.b[i] else B.disc(x, y, 18, w=5))
                else: B.disc(x, y, 18, 70, w=2)
            fall = t - s; F, T, L = Layer(w, h), Layer(w, h), Layer(w, h)
            cx = 130 + min(k, 31.) * 53.5
            if fall < 0:
                q = k % 4 / 4; coin(F, T, L, cx, 330 - 520 * q * (1 - q), 78, 2 * np.pi * k * .75 + .3)
            else:                                                   # it lands, rocks, and lies there
                coin(F, T, L, cx, 372, 78, np.pi / 2 - .30 - .5 * np.exp(-fall / .22) * np.cos(fall * 34))
            Y.a[:] = F.a; B.a[:] = np.maximum(B.a, L.a); U.a[:] = T.a
            B.text(f"{int(k + 1e-6)}", "wheel", 150, 104, 190, "ls").text("flips", "book", 60, 104 + (90 if k < 10 else 170), 190, "ls")
            lay = [("yellow", Y), ("teal", halftone(U.f() * .8, 8, 18)), ("black", B)]
        return self.p.pull(lay, n, lamp, breathe(t))
