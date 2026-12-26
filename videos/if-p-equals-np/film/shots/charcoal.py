"""Drawn by hand. mode 'locks': seven locks in charcoal; some really are hard. yours is only drawn. mode 'tally': one mark a year, forty-seven.
mode 'chalk': a clip, redrawn in white chalk on slate. args: mode, dur, hard, yours / from, to, count / file, in, speed; lamp"""
import os
import cv2
import numpy as np
from kit import typeset
from kit.look import blur, ease, grain
from kit.riso import Layer, red


def rough(m, s, seed, bite=.55):
    h, w = m.shape; g = .6 * typeset.noise(h, w, 1.7 * s + .4, seed) + .4 * typeset.noise(h, w, 4.5 * s, seed + 1); return np.clip(cv2.GaussianBlur(m, (0, 0), .9 * s + .2) * 1.35 - bite * np.clip(g + .55, 0, 1.6), 0, 1)


def marks(u):
    """How many are up: twenty at a walking pace, and then the years run together."""
    return np.where(u < .5, 40 * u, 20 + 27 * (1 - (1 - np.clip((u - .5) / .32, 0, 1)) ** 1.0))


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; s = self.s = h / 1080; self.look = {}; r = self.r = np.random.default_rng(12); m = a["mode"]
        if m == "locks":
            self.pg = typeset.paper(h, w, 31, (.80, .78, .73), .3)[0]; self.L = []; self.S = []
            for i in range(7):
                X, Y, k = 175 + i * 262, 600 + 22 * np.sin(i * 1.9), 1.; L, S = Layer(w, h), Layer(w, h)
                for q in range(3):
                    j = lambda: r.normal(0, 3.4); b = [(X - 88 + j(), Y + j()), (X + 88 + j(), Y + j()), (X + 88 + j(), Y + 170 + j()), (X - 88 + j(), Y + 170 + j())]; L.line(b, 5, 230, True); z = np.linspace(np.pi, 0, 20); L.line([(X - 56 + j(), Y)] + [(X + (56 + q) * np.cos(v) + r.normal(0, 1.2), Y - 62 - 58 * np.sin(v) + r.normal(0, 1.2)) for v in z] + [(X + 56 + j(), Y)], 6, 230)
                L.disc(X, Y + 72, 15, 240).line([(X, Y + 80), (X + 2, Y + 124)], 13, 240)
                for q in range(64): u = r.uniform(-84, 84); v = r.uniform(4, 150); l = r.uniform(30, 95); S.line([(X + u, Y + v), (np.clip(X + u + l * .55, X - 86, X + 88), min(Y + 170, Y + v + l))], r.uniform(6, 13), int(r.uniform(120, 220)))
                self.L.append(rough(L.f(), s, 40 + i)); self.S.append(rough(S.f(), s, 60 + i, .4))
            self.lab = rough(Layer(w, h).text("yours", "hand", 128, 175 + 5 * 262, 925, "mm").line([(175 + 5 * 262 + 4, 865), (175 + 5 * 262 - 2, 800)], 6).f(), s, 90, .3); self.sm = blur(np.maximum.reduce(self.S), 26 * s)
        elif m == "tally":
            n = typeset.noise; self.pg = (np.array([.255, .245, .225], "f4") * (1 + .10 * n(h, w, 320 * s, 1) + .05 * n(h, w, 40 * s, 2) + .07 * n(h, w, 2.4 * s, 3))[..., None]).astype("f4"); self.M = []
            for i in range(47):
                g, q = divmod(i, 5); row, c = divmod(g, 5); X, Y = 250 + c * 312, 330 + row * 350; L = Layer(w, h)
                p = [(X + q * 46 + r.normal(0, 5), Y - 100 + r.normal(0, 9)), (X + q * 46 + r.normal(0, 6), Y + 100 + r.normal(0, 9))] if q < 4 else [(X - 42, Y + 66 + r.normal(0, 7)), (X + 182, Y - 62 + r.normal(0, 7))]; p = np.array(p); d = np.linspace(0, 1, 9)[:, None]; self.M.append(p[0] * (1 - d) + p[1] * d + r.normal(0, 1.6, (9, 2)))
            self.done, self.acc = 0, np.zeros((h, w), "f4")
        else:
            from shots.glide import Shot as G; self.g = G(1920, 1080, dict(file=a["file"], speed=a.get("speed", 1), zoom=a.get("zoom"), grain=0, **{"in": a.get("in", 0), "hold": a.get("hold", 1e9)})); self.sl = [typeset.noise(1080, 1920, 1.8, 5), typeset.noise(1080, 1920, 260, 6), typeset.noise(1080, 1920, 26, 7)]; y, x = np.mgrid[0:1080, 0:1920].astype("f4"); f = lambda c, z, p: np.sin((x * c + y * z) / p + .9 * self.sl[2]); self.h1, self.h2 = f(.72, .70, 2.6), f(.70, -.72, 2.9)

    def frame(self, t, dt, spp, n):
        a, s, w, h, m = self.a, self.s, self.w, self.h, self.a["mode"]; k = t / a["dur"]
        if m == "chalk":
            g = cv2.cvtColor(self.g.frame(t, dt, spp, 0), cv2.COLOR_RGB2GRAY).astype("f4") / 255; g = cv2.bilateralFilter(g, 9, .09, 7); e = np.clip((np.abs(cv2.GaussianBlur(g, (0, 0), 1.2) - cv2.GaussianBlur(g, (0, 0), 3.6)) - .008) * 36, 0, 1); l = cv2.GaussianBlur(g, (0, 0), 3); T = np.clip(self.h1 * 1.6 + 1 - (1 - np.clip((l - .30) / .28, 0, 1)) * 2.6, 0, 1) * .40 + np.clip(self.h2 * 1.6 + 1 - (1 - np.clip((l - .56) / .2, 0, 1)) * 2.6, 0, 1) * .30; q = int(n // 4) % 3; c = np.clip(np.maximum(e, T) - .34 * np.clip(np.roll(self.sl[0], q * 37, 1) + .5, 0, 1.4), 0, 1)
            x = np.array([.050, .064, .070], "f4") * (1 + .16 * self.sl[1] + .06 * self.sl[0])[..., None]; x = x * (1 - c[..., None]) + c[..., None] * np.array([.80, .80, .76], "f4"); yy, xx = np.mgrid[0:1080, 0:1920].astype("f4"); x = x * (1.05 - .5 * (((xx - 900) / 1200) ** 2 + ((yy - 560) / 800) ** 2))[..., None]; x = cv2.resize(x.astype("f4"), (w, h), interpolation=cv2.INTER_AREA)
        elif m == "locks":
            x = self.pg.copy(); ink = np.zeros((h, w), "f4"); f = Layer(w, h).rect(0, 0, 1920 * np.clip(t / 1.3, 0, 1), 1080).f() if t < 1.3 else 1.
            for i in range(7):
                ink = np.maximum(ink, self.L[i] * f * .92); j = {0: 0, 2: 1, 3: 2, 6: 3}.get(i)
                if j is not None: u = np.clip((t - a["hard"] - j * .32) / .5, 0, 1); ink = np.maximum(ink, self.S[i] * u)
            u = float(np.clip((t - a["yours"]) / .4, 0, 1)); ink = np.maximum(ink, self.lab * u); ink = np.clip(ink + .16 * self.sm * np.clip((t - a["hard"]) / 1.5, 0, 1), 0, 1); x = x * (1 - .93 * ink[..., None]) + ink[..., None] * .02; Z = 1.02 + .13 * float(ease(k)); M = np.float32([[Z, -.03, w * (.5 - Z * (.5 + .05 * k)) + .015 * h], [.03, Z, h * (.52 - Z * .55) - .015 * w]]); x = cv2.warpAffine(x.astype("f4"), M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        else:
            q = marks(np.clip((t - a["from"]) / (a["to"] - a["from"]), 0, 1))
            while self.done < int(q): self.acc = np.maximum(self.acc, Layer(w, h).line(self.M[self.done], 11).f()); self.done += 1
            c = self.acc
            if self.done < 47 and q % 1 > 0: p = self.M[self.done]; c = np.maximum(c, Layer(w, h).line(p[:max(2, int(1 + 8 * min(1, (q % 1) * 1.6)))], 11).f())
            c = cv2.GaussianBlur(c, (0, 0), 1.3 * s + .2) * (1 + .22 * typeset.noise(h, w, 5 * s, 9)); o = max(1, int(3 * s)); ed = c - np.roll(np.roll(c, o, 0), o, 1); y, xx = np.mgrid[0:h, 0:w].astype("f4") / s; lit = .13 + .95 * np.exp(-((xx - 250) / 1300) ** 2 - ((y - 250) / 900) ** 2); x = self.pg * lit[..., None] * (1 - .80 * np.clip(c, 0, 1))[..., None] + np.clip(-ed, 0, 1)[..., None] * .16 * lit[..., None]; x = np.clip(x, 0, 1) ** (1 / 1.75); Z = 1.03 - .03 * k; x = cv2.warpAffine(x.astype("f4"), cv2.getRotationMatrix2D((w / 2, h / 2), -1.6, Z + .03), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        if a.get("out"): x = x * float(np.clip((a["out"] + 1.2 - t) / 1.2, 0, 1)) ** 1.5
        red(x, *a["lamp"], s, .9, 5); return (np.clip(x + grain(h, w, .8, n)[..., None] * .014, 0, 1) * 255 + .5).astype("u1")
