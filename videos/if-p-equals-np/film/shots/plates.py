"""The subtraction in light: two sheets of coloured glass, a sum cut into each. The part they share meets and goes out. args: one, two, less, gone, lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.look import blur, ease
from kit.riso import Layer, red


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; self.look = dict(exposure=1.0, vignette=.55, grain_=.024, bloom=.16, halation=.05); y, x = np.mgrid[0:h, 0:w].astype("f4") / h; n = typeset.noise(h, w, 200 * h / 1080, 4)
        self.bg = (np.exp(-((x - .98) ** 2 / .55 + (y - .55) ** 2 / .16)) * (1 + .06 * n))[..., None] * np.array([.115, .050, .070], "f4") + np.array([.004, .003, .006], "f4"); self.streak = typeset.noise(h, w, 60 * h / 1080, 8) * .5 + typeset.noise(h, w, 9 * h / 1080, 9) * .2

    def quad(self, x, y, k):
        """a sheet of glass: tint, bright cut edges, streaks where the light runs through"""
        s = self.h / 1080; p = [(180 + x, 0 + y), (1690 + x, -34 + y), (1730 + x, 300 + y), (150 + x, 330 + y)]; f = Layer(self.w, self.h).poly(p).f(); e = Layer(self.w, self.h).line(p, 4, 255, True).f(); u = Layer(self.w, self.h).line([p[2], p[3]], 13).f()
        return f[..., None] * np.array(k, "f4") * (.13 + .035 * self.streak)[..., None] + (e * .55 + blur(u, 3 * s) * .9 + blur(e, 14 * s) * .5)[..., None] * np.array(k, "f4")

    def cut_(self, items, k):
        L = Layer(self.w, self.h); s = self.h / 1080
        for q in items: L.text(*q)
        m = L.f(); g = cv2.GaussianBlur(m, (0, 0), 2) * .5 + blur(m, 16 * s) * .55 + blur(m, 60 * s) * .5; return m[..., None] * (np.array(k, "f4") * .5 + .75) + g[..., None] * np.array(k, "f4") * .8

    def frame(self, t, dt, spp, n):
        a = self.a; T, R = (.12, .62, .72), (1., .50, .12); x = self.bg.copy(); X = (660, 910, 1330); m = float(ease((t - a["gone"]) / 1.1)); s = .5 * np.sin(t * .5); ya, yb = 270, 545
        gA, gB = float(ease((t - a["one"]) / .9)), float(ease((t - a["two"]) / .9)); W = (1., .95, .88)
        if gA > 0:
            dx = -1900 * (1 - gA) + 10 * s; x += self.quad(dx, 105, T); x += self.cut_([("5", "hand", 230, X[0] + dx, ya, "mm"), ("+", "book", 110, 790 + dx, ya, "mm"), ("=", "book", 110, 1125 + dx, ya, "mm"), ("8", "typed", 190, X[2] + dx, ya, "mm"), ("first", "book", 62, 345 + dx, ya, "mm")] if m <= 0 else [("5", "hand", 230, X[0] + dx, ya, "mm"), ("=", "book", 110, 1125 + dx, ya, "mm"), ("8", "typed", 190, X[2] + dx, ya, "mm"), ("first", "book", 62, 345 + dx, ya, "mm")], T)
        if gB > 0:
            dx = 1900 * (1 - gB) - 10 * s; q = [("1", "hand", 230, X[0] + dx, yb, "mm"), ("=", "book", 110, 1125 + dx, yb, "mm"), ("4", "typed", 190, X[2] + dx, yb, "mm"), ("second", "book", 62, 335 + dx, yb, "mm")]; x += self.quad(dx, 380, R); x += self.cut_(q + ([("+", "book", 110, 790 + dx, yb, "mm")] if m <= 0 else []), R)
        k3 = float(np.clip((t - a["gone"] - 1.1) / .5, 0, 1)); mid = (ya + yb) / 2                                    # the two threes
        if k3 < 1:
            f = (1 - k3) ** 2
            if gA > 0: x += f * self.cut_([("3", "typed", 190, X[1] - 1900 * (1 - gA) + 10 * s * (1 - m), ya + (mid - ya) * m, "mm")], T)
            if gB > 0: x += f * self.cut_([("3", "typed", 190, X[1] + 1900 * (1 - gB) - 10 * s * (1 - m), yb + (mid - yb) * m, "mm")], R)
        fl = np.exp(-((t - a["gone"] - 1.12) / .16) ** 2)
        if fl > .01: x += fl * .9 * blur(Layer(self.w, self.h).disc(X[1], mid, 70).f(), 60 * self.h / 1080)[..., None] * np.array(W, "f4")
        l = float(ease((t - a["less"]) / .6))
        if l > 0: x += l * self.cut_([("\u2212", "book", 150, 545, yb, "mm"), ("4", "typed", 190, X[2], 850, "mm")], W); x += l * .8 * Layer(self.w, self.h).line([(520, 738), (520 + 960 * l, 738)], 4).f()[..., None]
        r = float(ease((t - a["gone"] - 1.5) / .7))
        if r > 0: x += r * self.cut_([("5", "hand", 220, 660, 850, "mm"), ("\u2212", "book", 130, 800, 850, "mm"), ("1", "hand", 220, 915, 850, "mm"), ("=", "book", 110, 1125, 850, "mm")], W)
        red(x, *a.get("lamp", (1790, 960)), self.h / 1080, .9, 5); return x.astype("f4")
