"""Brass and walnut. mode 'work': the cost of a quick method that is no use. 'train': the machine; its last wheel moves one tooth.
'prize': the plate somebody gets. args: mode, dur, n [[t, n]...], age, click, lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.look import blur, ease
from kit.riso import Layer, red

B = np.array([.62, .37, .115], "f4")


def warp(x, q, w, h):
    k = h / 1080; M = cv2.getPerspectiveTransform(np.float32([[0, 0], [1920, 0], [1920, 1080], [0, 1080]]) * k, np.float32(q) * k)
    return cv2.warpPerspective(x, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; s = self.s = h / 1080; self.look = dict(exposure=1.05, vignette=.5, grain_=.024, bloom=.09, halation=.05); self.y, self.x = np.mgrid[0:h, 0:w].astype("f4") / s
        r = np.random.default_rng(4); st = cv2.GaussianBlur(r.standard_normal((h, w)).astype("f4"), (0, 0), sigmaX=70 * s, sigmaY=.7); self.brush = st / st.std(); g = np.sin((self.y + 34 * typeset.noise(h, w, 420 * s, 3) + 6 * self.x * .02) * .085) * .5 + .5; fine = cv2.GaussianBlur(r.standard_normal((h, w)).astype("f4"), (0, 0), sigmaX=40 * s, sigmaY=.9); fine /= fine.std()
        self.wood = np.array([.072, .030, .012], "f4") * (.55 + .7 * g + .13 * fine)[..., None]; self.dust = np.clip(typeset.noise(h, w, 3 * s, 8) - 1.1, 0, 2) * .05 + np.clip(typeset.noise(h, w, 260 * s, 9) + .4, 0, 2) * .012
        if a["mode"] == "train":
            self.G = []
            for x, y, R, N, sp in ((250, 330, 168, 21, 2.6), (585, 700, 330, 42, -1.3), (1230, 250, 560, 72, 0.)):
                v = []; m = 14 if N < 50 else 17
                for i in range(N):
                    for f, q in ((-.27, R - m), (-.17, R + m), (.17, R + m), (.27, R - m)): t = 2 * np.pi * (i + f) / N; v.append((q * np.cos(t), q * np.sin(t)))
                self.G.append((x, y, R, N, sp, np.array(v)))

    def engrave(self, rows, shine, col=B, size=(1920, 1080)):
        """rows: Layer.text arguments. Letters are cut in and filled with black wax."""
        L = Layer(self.w, self.h)
        for r in rows: L.text(*r)
        m = L.f(); e = cv2.GaussianBlur(m, (0, 0), 1.4 * self.s); o = max(1, int(2 * self.s)); ed = np.clip(np.roll(e, -o, 0) - np.roll(e, o, 0), -1, 1); sh = .30 + 1.15 * np.exp(-((self.x + .55 * self.y - shine) / 420) ** 2) + .25 * np.exp(-((self.x + .55 * self.y - shine + 900) / 160) ** 2)
        x = col * (sh * (1 + .085 * self.brush))[..., None]; x = x * (1 - .93 * m[..., None]) + np.clip(-ed, 0, 1)[..., None] * col * .9; return x + self.dust[..., None] * .5

    def frame(self, t, dt, spp, n):
        a, s, w, h = self.a, self.s, self.w, self.h; k = t / a["dur"]; lit = (1.7 * np.exp(-(((self.x - 700 - 300 * k) / 900) ** 2 + ((self.y - 380) / 620) ** 2)) + .10)[..., None]; x = self.wood * lit * 1.3
        if a["mode"] == "work":
            v = [q for q in a["n"] if t >= q[0]]; N = v[-1][1] if v else 1; f = f"{N * N:,}"; i = float(ease((t - a["age"]) / .5))
            T = [("steps", "print", 72, 170, 180, "ls"), (f, "print", 210, 800 - 0, 430, "rs"), ("\u00d7 10", "print", 210, 840, 430, "ls"), ("100", "print", 110, 1392, 318, "ls")]
            if i > 0: T += [("age of the universe, in seconds", "print", 72, 170, 690, "ls", 0, i), ("4 \u00d7 10", "print", 170, 170, 890, "ls", 0, i), ("17", "print", 92, 748, 800, "ls", 0, i)]
            p = self.engrave(T, 700 + 700 * k); q = [(150, 70 + 16 * k), (1800, 190), (1700, 1010), (60, 960)]
        elif a["mode"] == "prize":
            p = self.engrave([("FIRST PRIZE", "print", 128, 960, 300, "mm"), ("$1,000,000", "print", 260, 960, 560, "mm"), ("for a method nobody can use", "print", 88, 960, 810, "mm")], 300 + 1500 * k, np.array([.50, .52, .55], "f4")); q = [(560, 250), (1390, 215), (1420, 760), (575, 800)]
            x = np.array([.010, .020, .062], "f4") * (1 + .5 * typeset.noise(h, w, 2.4 * s, 5)[..., None] * .3 + .35 * np.sin(self.x * .012 + .8 * np.sin(self.y * .004))[..., None]) * lit * 1.5; f = Layer(w, h).rect(430, 90, 1110, 850, 60).f(); x = x * (1 - blur(np.roll(f, int(26 * s), 0), 26 * s)[..., None] * .8); x = x * (1 - f[..., None]) + f[..., None] * self.wood * lit * 2.2
        else:
            x = np.array([.014, .040, .040], "f4") * (1 + .10 * typeset.noise(h, w, 3 * s, 5) + .25 * typeset.noise(h, w, 300 * s, 6))[..., None] * lit * 1.4
            c = float(ease((t - a["click"]) / .16)); c = c if t > a["click"] else 0
            for j, (gx, gy, R, N, sp, v) in enumerate(self.G):
                an = sp * t if j < 2 else .02 + 2 * np.pi / N * c * -1; ca, sa = np.cos(an), np.sin(an); P = v @ np.array([[ca, sa], [-sa, ca]]) + (gx, gy); L = Layer(w, h).poly(P); m0 = L.f(); H = Layer(w, h); ns = 5 if j < 2 else 6
                for i in range(ns):                                     # the spokes: what is cut away between them
                    u0, u1 = an + 2 * np.pi * (i + .09) / ns, an + 2 * np.pi * (i + .91) / ns; aa = np.linspace(u0, u1, 14); H.poly([(gx + R * .80 * np.cos(q), gy + R * .80 * np.sin(q)) for q in aa] + [(gx + R * .27 * np.cos(q), gy + R * .27 * np.sin(q)) for q in aa[::-1]])
                m = np.clip(m0 - H.f(), 0, 1); m = Layer(w, h).disc(gx, gy, R * .045).f() * -1 + m; m = np.clip(m, 0, 1); d = 22 + 10 * j; sh = blur(np.roll(np.roll(m, int(d * s), 0), int(d * .7 * s), 1), 13 * s); x = x * (1 - .82 * sh[..., None])
                th = np.arctan2(self.y - gy, self.x - gx); rr = np.hypot(self.x - gx, self.y - gy); con = .20 + .95 * np.abs(np.cos(th - 2.25 - .12 * k)) ** 9 + .22 * np.abs(np.cos(th - .9)) ** 14; con = con * (1 + .06 * np.sin(rr * 1.35)); e = cv2.GaussianBlur(m, (0, 0), 2.2 * s); o = max(1, int(3 * s)); ed = np.clip(e - np.roll(np.roll(e, o, 0), o, 1), -1, 1)
                col = B * con[..., None] * (lit * .75 + .22) + np.clip(ed, 0, 1)[..., None] * B * 1.1 + self.dust[..., None] * (.4 if j < 2 else 1.6); x = x * (1 - m[..., None]) + m[..., None] * col
            M = cv2.getRotationMatrix2D((w / 2, h / 2), -17, 1.36 - .10 * k); x = cv2.warpAffine(x.astype("f4"), M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            red(x, *a["lamp"], s, .9, 5); return x.astype("f4")
        M = warp(np.ones((h, w), "f4"), q, w, h); sh = blur(np.roll(M, int(16 * s), 0), 14 * s); x = x * (1 - .8 * sh[..., None]); x = x * (1 - M[..., None]) + warp(p.astype("f4"), q, w, h)
        red(x, *a["lamp"], s, .9, 5); return x.astype("f4")
