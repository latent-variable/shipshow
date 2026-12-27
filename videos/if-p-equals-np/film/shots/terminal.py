"""Nine in the morning, four inks: a card, a coffee, and the till is satisfied. args: tap, ok, dur, lamp"""
import cv2
import numpy as np
from kit.look import ease
from kit.riso import INK, Layer, Press, breathe, halftone, spring

INK.setdefault("coral", (240, 98, 72)); INK.setdefault("mint", (120, 206, 178)); INK.setdefault("cocoa", (74, 40, 36))


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a, self.look = w, h, a, {}; self.p = Press(w, h, "cream", 61, (.40, .25), 1.6); y, x = np.mgrid[0:h, 0:w].astype("f4") * 1080 / h; self.x, self.y = x, y

    def frame(self, t, dt, spp, n):
        w, h, a = self.w, self.h, self.a; N = lambda: Layer(w, h); C, M, B, K = N().rect(0, 0, 1920, 1080), N(), N(), N(); C.rect(0, 860, 1920, 220, 0, 150); B.line([(0, 860), (1920, 860)], 6)

        def both(pts, *Ls, v=255):
            for L in (C, M, K): L.poly(pts, 0)
            for L in Ls: L.poly(pts, v)
        j = 7 * np.exp(-max(0, t - a["ok"]) / .12) * np.sin(60 * (t - a["ok"])) if t > a["ok"] else 0
        for L, v in ((C, 0), (M, 0)): L.disc(1560, 905, 250, v, ry=36)            # the cup and its saucer
        K.disc(1560, 912, 250, 90, ry=38); M.disc(1560, 905, 250, 60, ry=36); B.disc(1560, 905, 250, ry=36, w=6); cup = [(1395, 620), (1725, 620), (1690, 850), (1650, 895), (1470, 895), (1430, 850)]; both(cup, M, v=60); B.poly(cup, 0); B.line(cup[1:] + cup[:1], 7); C.disc(1560, 620, 165, 0, ry=34); M.disc(1560, 620, 165, 0, ry=34); K.disc(1560, 624, 150, 255, ry=27); B.disc(1560, 620, 165, ry=34, w=7); B.disc(1752, 735, 62, ry=74, w=26); M.disc(1752, 735, 62, 0, ry=74, w=13); C.disc(1752, 735, 62, 0, ry=74, w=13); K.poly([(1640, 640), (1712, 640), (1684, 846), (1646, 890)], 70)
        for i in range(3): z = np.linspace(0, 1, 30); X = 1480 + i * 80 + 26 * np.sin(z * 6 - t * 3.2 + i); Y = 560 - z * 300; q = [(u, v) for u, v in zip(X, Y)]; C.line(q, 20 - 4 * i, 0)
        T = np.array([700, 560 + j]); R = lambda u, v, W, H, r, *Ls, k=255: [L.rect(T[0] + u, T[1] + v, W, H, r, 0) for L in (C, M, K)] and [L.rect(T[0] + u, T[1] + v, W, H, r, k) for L in Ls]
        up = float(ease((t - a["ok"] - .15) / .9)); C.rect(T[0] - 150, T[1] - 500 - 230 * up, 300, 260 + 230 * up, 0, 0)          # the receipt
        B.rect(T[0] - 150, T[1] - 500 - 230 * up, 300, 260 + 230 * up); 
        cv2.rectangle(B.a, tuple(int(v * h / 1080) for v in (T[0] - 145, T[1] - 495 - 230 * up)), tuple(int(v * h / 1080) for v in (T[0] + 145, T[1] - 200)), 0, -1)
        for i in range(5): y = T[1] - 460 - 230 * up + i * 46; B.line([(T[0] - 110, y), (T[0] + (20 + 30 * ((i * 7) % 3)), y)], 12, 200); B.line([(T[0] + 75, y), (T[0] + 112, y)], 12, 200)
        R(-300, -330, 600, 760, 70, M); K.rect(T[0] + 190, T[1] - 300, 100, 700, 40, 95); B.rect(T[0] - 300, T[1] - 330, 600, 760, 70); q = Layer(w, h).rect(T[0] - 292, T[1] - 322, 584, 744, 63); B.a[q.a > 128] = 0
        R(-245, -275, 490, 290, 26, K); yes = t >= a["ok"]; g = spring(t - a["ok"], .08, 2.4)
        if yes: R(-245, -275, 490, 290, 26, M); M.rect(T[0] - 245, T[1] - 275, 490, 290, 26, 255); B.text("APPROVED", "wheel", 104 * (.6 + .4 * g), T[0], T[1] - 72, "mm"); c = T + [0, -186]; z = 46 * g; B.line([c + [-z, 0], c + [-z * .25, z * .7], c + [z * 1.1, -z * .75]], 20)
        else:
            for i in range(3): on = (t * 2.2 % 1.5) > i * .35; cv2.ellipse(K.a, tuple(int(v * h / 1080) for v in (T[0] - 40, T[1] - 130)), (int((40 + i * 42) * h / 1080),) * 2, 0, -42, 42, 0 if on else 170, max(1, int(17 * h / 1080)), cv2.LINE_AA)
        for r in range(4):
            for c in range(3): X, Y = -205 + c * 145, 62 + r * 84; R(X, Y, 120, 60, 16, C if (r, c) == (3, 0) else K if (r, c) != (3, 2) else M, k=255 if (r, c) != (3, 2) else 120); B.rect(T[0] + X, T[1] + Y + 52, 120, 10, 4)
        e = float(ease(t / max(a["tap"], .2))); b = float(ease((t - a["tap"] - .45) / .7)); cx, cy = 2100 - 1040 * e + 330 * b, 60 + 300 * e - 150 * b; an = np.radians(-24 + 10 * e); cs, sn = np.cos(an), np.sin(an); P = lambda u, v: (cx + cs * u - sn * v, cy + sn * u + cs * v); box = lambda u, v, W, H: [P(u, v), P(u + W, v), P(u + W, v + H), P(u, v + H)]; B.poly(box(-262, -167, 524, 334), 0)
        both([(X - 26, Y + 40) for X, Y in box(-260, -165, 520, 330)], K, v=120); C.poly([(X - 26, Y + 40) for X, Y in box(-260, -165, 520, 330)], 255) if 0 else None; both(box(-260, -165, 520, 330), C, K, v=235); C.poly(box(-260, -165, 520, 330), 0); K.poly(box(-260, -165, 520, 330), 235); M.poly(box(-260, -165, 520, 74), 255); K.poly(box(-260, -165, 520, 74), 0); B.line(box(-260, -165, 520, 330), 7, closed=True); K.poly(box(-215, -50, 88, 68), 0); C.poly(box(-215, -50, 88, 68), 110); B.line(box(-215, -50, 88, 68), 5, closed=True); B.line([P(-215, -16), P(-127, -16)], 4)
        for i in range(4): K.line([P(-212 + i * 112, 88), P(-134 + i * 112, 88)], 20, 0)
        ht = halftone(np.clip(.16 + .30 * (self.y / 1080) - .0 * self.x, 0, 1) * (C.f() > .8), 13, 22); return self.p.pull([("mint", M), ("coral", np.clip(C.f(), 0, 1)), ("coral", ht * .8), ("cocoa", K), ("black", B)], n, a["lamp"], breathe(t))
