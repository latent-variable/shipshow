"""One ticket. Flip a coin and there are two: the number ends in 0, or it ends in 1. Flip again and the whole sheet is
printed twice. args: steps (when each flip lands), coin (how long the first is in the air)"""
import numpy as np
from kit.riso import BITS, Layer, Press, breathe, coin, ease, halftone


def grid(n):
    return 2 ** ((n + 1) // 2), 2 ** (n // 2)                       # across, down


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a, self.look = w, h, a, {}
        self.p = Press(w, h, "cream", 15, (.5, .4), 1.2)
        self.yy, self.xx = np.mgrid[0:h, 0:w].astype("f4"); self.xx *= 1080 / h; self.yy *= 1080 / h
        r = np.random.default_rng(8); self.bits = BITS + "".join(r.choice(["0", "1"], 40))

    def view(self, n):
        """cell width in page units, and the middle of the sheet, so n flips' worth fits above the count"""
        c, r = grid(min(n, 11)); return min(1500 / c, 690 / (r * .5625)) * .80 ** max(0, n - 11), 492.      # then it outgrows the page

    def frame(self, t, dt, spp, n):
        w, h, a = self.w, self.h, self.a; st = a["steps"]; k = sum(t >= x for x in st)
        e = float(ease((t - st[k - 1]) / min(.42, (st[k] - st[k - 1]) * .9 if k < len(st) else .42))) if k else 1.
        z1, cy = self.view(k); z0, _ = self.view(max(k - 1, 0)); z = z0 * (z1 / z0) ** e
        c, r = grid(k); c0, r0 = grid(max(k - 1, 0)); side = c > c0                # this flip prints to the right, or below
        ox = 960 - z * (c0 + (c - c0) * e) / 2; ch = z * .5625; oy = cy - ch * (r0 + (r - r0) * e) / 2
        U, Y, B = Layer(w, h), Layer(w, h), Layer(w, h)
        X, V = (self.xx - ox) / z, (self.yy - oy) / ch
        def sheet(X, V, c, r):
            ins = (X > 0) & (X < c) & (V > 0) & (V < r)
            if z * self.h / 1080 < 5:
                return ins * .64
            g = .5 * min(1, max(.35, (z - 6) / 40)); qx, qy = np.abs(X % 1 - .5) * z - z * .44, np.abs(V % 1 - .5) * ch - ch * .40
            rad = min(ch * .40, 16.); d = np.hypot(np.maximum(qx + rad, 0), np.maximum(qy + rad, 0)) + np.minimum(np.maximum(qx, qy) + rad, 0) - rad
            return ins * np.clip(.5 - d * h / 1080, 0, 1)
        if k == 0:
            m = sheet(X, V, 1, 1); new = m * 0
        else:                                                       # the copy slides out from under the sheet it was made from
            old = sheet(X, V, c0, r0)
            sl = (c0 * e if side else 0, 0 if side else r0 * e)
            new = sheet(X - sl[0], V - sl[1], c0, r0) * (((X >= c0) if side else (V >= r0)))
            m = np.maximum(old, new)
        ye = new * (1 - ease((t - (st[k - 1] if k else 0) - .28) / .25)) if k else m * 0
        blue = np.clip(m - ye * .92, 0, 1)
        if 1 <= k <= 5:                                             # small enough to read: the numbers themselves
            sz = min(z * 1.25 / k, ch * .62, 300)
            N = Layer(w, h)
            for j in range(r):
                for i in range(c):
                    isnew = i >= c0 if side else j >= r0
                    s, bi, bj = "", i, j
                    for q in range(k, 0, -1):                       # which half of each earlier printing this ticket sits in
                        cc, rr = grid(q - 1)
                        if q % 2: s = str(int(bi >= cc)) + s; bi %= cc
                        else: s = str(int(bj >= rr)) + s; bj %= rr
                    if isnew and e < .6 or (i < c0 and j < r0 and e < .25):
                        s = s[:-1] + (" " if len(s) > 1 else "")
                    px = ox + (i + .5) * z - (0 if not isnew or not side else (1 - e) * c0 * z); py = oy + (j + .5) * ch - (0 if not isnew or side else (1 - e) * r0 * ch)
                    (N if isnew else B).text(s, "wheel", sz, px, py, "mm")
            np.maximum(B.a, (N.a * ((X >= c0) if side else (V >= r0))).astype("u1"), out=B.a); K = B.f(); blue = blue * (1 - K); B.a[:] = (K * (ye > .4) * 255).astype("u1")
        Y.a[:] = (np.clip(ye, 0, 1) * 255).astype("u1")
        # the count
        cnt = 2 ** k; over = k > 10
        if over:
            q = Layer(w, h).rect(520, 858, 880, 206).f(); blue = blue * (1 - q); Y.a[q > .5] = 0
        pop = 1 + .10 * (1 - ease((t - st[k - 1]) / .18)) if k else 1
        B.text(f"{cnt:,}", "wheel", 128 * (pop if k < 11 else 1), 960, 936, "mm")
        B.text("possibility" if k == 0 else f"possibilities from {k} flips" if over else "possibilities", "print", 42, 960, 1032, "mm")
        if k:
            if not over:
                for i in range(min(k, 10)):
                    x = 150 + i * 42
                    B.text(self.bits[i], "wheel", 64, x, 940, "mm")
                B.text("1 flip" if k == 1 else f"{k} flips", "print", 42, 132, 1032, "lm")
        if k == 0 or t < st[0] + .5:                                # the first flip, seen
            q = t / st[0]; F, T, L = Layer(w, h), Layer(w, h), Layer(w, h)
            y = 492 - 860 * q * (1 - q) - 560 * max(0, q - 1) * 4 if q > 0 else 492
            if q <= 1:
                coin(F, T, L, 960, y, 190, 2 * np.pi * (1 + 2.5 * min(q, 1)) + 0)
                hole = 1 - np.maximum(F.f(), L.f()); blue = blue * hole
                Y.a[:] = np.maximum(Y.a, F.a); blue = np.maximum(blue, halftone(T.f() * .8, 9, 18)); B.a[:] = np.maximum((B.a * hole).astype("u1"), L.a)
        return self.p.pull([("yellow", Y), ("blue", blue), ("black", B)], n, (1790, 948), breathe(t))
