"""A search as a picture: every line of argument from one starting point, nearly all of them dead ends, and one that arrives. args: grow, find, dur, lamp"""
import cv2
import numpy as np
from kit.look import blur, ease
from kit.riso import Layer, red


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; s = self.s = h / 1080; self.look = dict(exposure=1.1, vignette=.35, grain_=.022, bloom=.20, halation=.06); r = np.random.default_rng(17); D = 11; self.c = (960, 1190); self.R = np.array([0, 170, 300, 410, 510, 600, 685, 765, 840, 910, 975, 1040]); ang = [np.array([np.pi / 2])]
        for d in range(1, D + 1): sp = np.pi * 1.02 / 2 ** d; q = np.repeat(ang[-1], 2) + np.tile([-.5, .5], 2 ** (d - 1)) * sp; ang.append(q + r.normal(0, sp * .13, len(q)))
        self.ang = ang; self.acc = np.zeros((h, w, 3), "f4"); self.rad = np.hypot(np.mgrid[0:h, 0:w][1] / s - self.c[0], np.mgrid[0:h, 0:w][0] / s - self.c[1]).astype("f4")
        for d in range(1, D + 1):
            L = np.zeros((h, w), "u1"); live = r.random(2 ** d) < (1 if d < 7 else 1.02 - .07 * (d - 6))
            for i in range(2 ** d):
                if live[i]: cv2.polylines(L, [np.round(self.seg(d, i) * s * 16).astype("i4")], False, 255, max(1, int(round((5.5 - .42 * d) * s))), cv2.LINE_AA, 4)
            u = d / D; col = np.array([.10, .16, .62]) * (1 - u) + np.array([.62, .16, .50]) * u; self.acc += (L / 255.)[..., None].astype("f4") * col.astype("f4") * (.75 - .035 * d)
        self.acc += blur(self.acc, 14 * s) * .8; j = 1290; self.path = []
        for d in range(D, 0, -1): self.path.append(self.seg(d, j)); j //= 2
        self.path = np.concatenate(self.path[::-1]); y, x = np.mgrid[0:h, 0:w].astype("f4") / h; self.bg = np.array([.010, .006, .034], "f4") + np.exp(-((x - .9) ** 2 / .5 + (y - 1.05) ** 2 / .35))[..., None] * np.array([.040, .012, .075], "f4")

    def pt(self, d, i, k=0.): return np.array([self.c[0] - self.R[d] * np.cos(np.pi - self.ang[d][i]) * -1.0, self.c[1] - self.R[d] * np.sin(self.ang[d][i])])

    def seg(self, d, i):
        p, q = self.pt(d - 1, i // 2), self.pt(d, i); a = self.ang[d - 1][i // 2]; m = p + (np.array([np.cos(a), -np.sin(a)])) * (self.R[d] - self.R[d - 1]) * .55; u = np.linspace(0, 1, 9)[:, None]; return (1 - u) ** 2 * p + 2 * u * (1 - u) * m + u ** 2 * q

    def frame(self, t, dt, spp, n):
        a, s, w, h = self.a, self.s, self.w, self.h; g = 560 + float(ease((t + .5) / (a["grow"] + .5))) * 560; f = np.clip((g - self.rad) / 40, 0, 1)[..., None]; edge = np.exp(-((self.rad - g) / 22) ** 2)[..., None] * (g < 1090); k = float(ease((t - a["find"]) / 1.1)); x = self.bg + self.acc * f * (1 + 2.2 * edge) * (1 - .55 * k)
        if k > 0:
            P = self.path[:max(2, int(len(self.path) * k))]; L = Layer(w, h).line(P, 8).f(); G = np.array([1., .74, .30], "f4"); x = x + (L * 1.7 + blur(L, 10 * s) * 1.6 + blur(L, 50 * s) * 1.5)[..., None] * G
            if k > .97: u = min(1., (t - a["find"] - 1.05) / .5); e = P[-1]; S = Layer(w, h).disc(*e, 13).f(); r2 = ((np.mgrid[0:h, 0:w][1] / s - e[0]) ** 2 + (np.mgrid[0:h, 0:w][0] / s - e[1]) ** 2).astype("f4"); x = x + (S * 5 + u * (.9 / (1 + r2 / 26 ** 2) + .16 / (1 + r2 / 220 ** 2)))[..., None] * np.array([1., .86, .58], "f4")
        Z = 1.13 - .10 * t / a["dur"]; M = cv2.getRotationMatrix2D((w * .5, h * .62), 4 - 3 * t / a["dur"], Z); x = cv2.warpAffine(x.astype("f4"), M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); red(x, *a["lamp"], s, .9, 5); return x
