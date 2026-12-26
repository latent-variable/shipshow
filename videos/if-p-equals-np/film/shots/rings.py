"""Sixty-four flips, at the same billion a second: 2^64 / 10^9 seconds is 584 years. One ring a year. args: grow (seconds to draw them)"""
import numpy as np
from kit.riso import Layer, Press, breathe, ease

YEARS = 584


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a, self.look = w, h, a, {}
        self.p = Press(w, h, "buff", 31, (.4, .5), .8)
        y, x = np.mgrid[0:h, 0:w].astype("f4") * 1080 / h; x -= 430; y -= 600
        self.r, th = np.hypot(x, y), np.arctan2(y, x)
        r = np.random.default_rng(6); self.wob = sum(A * np.cos(k * th + p) for k, A, p in zip((1, 2, 3, 5, 8, 13), (.030, .030, .014, .010, .005, .003), r.uniform(0, 6, 6)))
        self.fine = .004 * np.sin(self.r * .05 + 9 * np.sin(th * 2)) 
        g = np.clip(r.normal(1, .38, YEARS), .3, 2.2); g *= np.interp(np.arange(YEARS), [0, 60, YEARS], [1.9, 1.3, .8]); self.edge = np.concatenate([[0], np.cumsum(g)]); self.edge /= self.edge[-1]
        self.dark = np.clip(r.normal(.62, .22, YEARS + 1), .25, 1)

    def frame(self, t, dt, spp, n):
        w, h = self.w, self.h; q = float(np.clip(t / self.a["grow"], 0, 1)); yr = YEARS * (q ** 1.7 * .55 + .45 * ease(q))
        R0 = np.interp(yr, np.arange(YEARS + 1), self.edge)
        z = np.interp(R0, [0, .06, .3, 1], [9000, 5200, 2600, 1390])                     # the lens backs off as it grows
        R = self.r / z * (1 + self.wob * np.clip(self.r / z * 8, 0, 1) + self.fine)
        y = np.interp(R.ravel()[::1], self.edge, np.arange(YEARS + 1), right=YEARS + 5).reshape(R.shape).astype("f4")
        i = np.clip(y.astype(int), 0, YEARS); f = y - np.floor(y)
        px = np.maximum(1e-3, np.gradient(y, axis=1) ** 2 + np.gradient(y, axis=0) ** 2) ** .5   # rings per pixel
        line = np.clip((f - .52) / .40, 0, 1) ** 1.5 * (f < .985) * self.dark[i]
        a = np.clip((px - .35) / .5, 0, 1); line = line * (1 - a) + a * .30
        ins = np.clip((R0 - R) * z * h / 1080 + .5, 0, 1); bark = np.clip(1 - np.abs(R - R0) * z / 11, 0, 1) * (R0 > .01)
        B, W = Layer(w, h), Layer(w, h)
        B.text(f"{int(round(yr))}", "wheel", 250, 1826, 736, "rs").text("years", "book", 62, 1826, 836, "rs")
        G = Layer(w, h).rect(1330, 510, 540, 370, 14).f(); ins, line, bark = ins * (1 - G), line * (1 - G), bark * (1 - G)
        B.line([(1330, 510), (1870, 510), (1870, 880), (1330, 880)], 6, closed=True)
        return self.p.pull([("sand", ins), ("ochre", ins * .55), ("brown", np.maximum(line * ins, bark * .9)), ("black", B.f())], n, (430, 600), breathe(t))
