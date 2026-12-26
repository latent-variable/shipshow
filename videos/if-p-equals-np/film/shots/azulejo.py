"""The two companies' sentence, painted across a wall of tiles, and a crack through the glaze. The words are the published ones. args: crack, fall, dur, lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.look import blur, ease
from kit.riso import Layer, red

T = 160


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; s = self.s = h / 1080; self.look = dict(exposure=1.0, vignette=.36, grain_=.020, bloom=.08, halation=.02); n = typeset.noise; r = np.random.default_rng(6); y, x = np.mgrid[0:h, 0:w].astype("f4") / s; L = Layer(w, h)
        for i, l in enumerate(("weaknesses in some", "of the cryptography", "that protects the internet")): L.text(l, "print", (170, 170, 140)[i], 960, (300, 490, 670)[i], "mm")
        L.text("Researchers at OpenAI and Anthropic, December 5, 2026", "print", 58, 930, 880, "mm")
        for yy in (90, 985): L.line([(0, yy), (1920, yy)], 9); [L.disc(q, yy, 17, w=6) for q in range(40, 1920, 80)]
        m = cv2.GaussianBlur(L.f(), (0, 0), 1.6 * s); brush = np.clip(.86 + .14 * n(h, w, 9 * s, 7) + .10 * n(h, w, 40 * s, 8), .45, 1); m = (m * brush)[..., None]; self.i, self.j = np.floor((x) / T).astype(int), np.floor((y + 40) / T).astype(int); id = self.j * 13 + self.i; tone = r.normal(1, .035, 200)[id][..., None]; al = np.array([.80, .81, .78], "f4") * tone * (1 + .02 * n(h, w, 30 * s, 3))[..., None]; al = al * (1 - m) + m * np.array([.018, .070, .34], "f4") * (1 + .25 * n(h, w, 14 * s, 9)[..., None])
        u, v = (x / T) % 1 - .5, ((y + 40) / T) % 1 - .5; e = .5 - np.maximum(abs(u), abs(v)); g = np.clip((e - .010) / .008, 0, 1)[..., None]; bev = np.clip(1 - (e - .012) / .035, 0, 1); al = al * g + (1 - g) * np.array([.26, .25, .23], "f4"); nx, ny = r.normal(0, .05, 200)[id] + bev * np.sign(u) * .5 * (abs(u) > abs(v)) + .012 * n(h, w, 60 * s, 4), r.normal(0, .05, 200)[id] + bev * np.sign(v) * .5 * (abs(v) >= abs(u)) + .012 * n(h, w, 60 * s, 5)
        self.al, self.n, self.g, self.xy = al.astype("f4"), (nx.astype("f4"), ny.astype("f4")), g, (x, y); P = [np.array([1130., -20.])]
        while P[-1][1] < 1100: P.append(P[-1] + np.array([r.normal(-17, 20), r.uniform(16, 44)]))
        self.P = P; self.B = []
        for q in (9, 17, 24): b = [P[q]]; [b.append(b[-1] + np.array([r.uniform(12, 40) * (1 if q % 2 else -1), r.normal(9, 15)])) for _ in range(9)]; self.B.append((q / len(P), b))

    def frame(self, t, dt, spp, n):
        a, s, w, h = self.a, self.s, self.w, self.h; x, y = self.xy; k = t / a["dur"]; lx, ly = 250 + 420 * k, 40; sp = np.exp(-(((x - lx) / 900 + self.n[0] * 3.2) ** 2 + ((y - ly) / 620 + self.n[1] * 3.2) ** 2) * 9); dif = .40 + .55 * np.exp(-((x - 500) / 1300) ** 2 - ((y - 200) / 1000) ** 2) + .30 * (self.n[0] * -.6 + self.n[1] * -.8); X = self.al * dif[..., None] * np.array([1., .98, .93], "f4") + (sp[..., None] * self.g) * np.array([.55, .55, .52], "f4") * .55; u = float(np.clip((t - a["crack"]) / .55, 0, 1))
        if u > 0:
            C = Layer(w, h).line(self.P[:max(2, int(len(self.P) * u))], 3.4); [C.line(b[:max(2, int(10 * min(1, (u - q) * 3)))], 2.2) for q, b in self.B if u > q]; c = cv2.GaussianBlur(C.f(), (0, 0), .6 * s)[..., None]; X = X * (1 - .9 * c) + np.roll(np.roll(c, int(2 * s) + 1, 0), int(2 * s) + 1, 1) * .10
        f = t - a["fall"]
        if f > 0:                                                       # the tiles with "some" on them let go
            for q, (ti, tj) in enumerate(((8, 1), (7, 1), (9, 1), (8, 2))):
                z = f - q * .13
                if z <= 0: continue
                x0, y0 = int(ti * T * s), int((tj * T - 40) * s); d = int(T * s); x1, y1 = min(w, x0 + d), min(h, y0 + d); tile = X[y0:y1, x0:x1].copy() if q == 0 or True else None; hole = np.array([.17, .15, .125], "f4") * (1 + .10 * typeset.noise(y1 - y0, x1 - x0, 8 * s, 30 + q) + .10 * np.sin((x[y0:y1, x0:x1] + y[y0:y1, x0:x1] * .15) * .42))[..., None]; e = np.clip(1 - (y[y0:y1, x0:x1] - y0 / s) / 16, 0, 1)[..., None]; self.keep = getattr(self, "keep", {}); self.keep.setdefault(q, self.al[y0:y1, x0:x1] * .75); X[y0:y1, x0:x1] = hole * (1 - .7 * e)
                D = (40 * z + 1500 * z * z) * s; an = (18, -14, 25, -20)[q] * z * 2.2; M = cv2.getRotationMatrix2D((d / 2, d / 2), an, 1 + .12 * z); M[:, 2] += (x0, y0 + D); lay = cv2.warpAffine(self.keep[q].astype("f4"), M, (w, h)); mk = cv2.warpAffine(np.ones(self.keep[q].shape[:2], "f4"), M, (w, h))[..., None]; X = X * (1 - mk) + lay
        Z = 1.05 + .04 * k; X = cv2.warpAffine(X.astype("f4"), np.float32([[Z, .045, w / 2 * (1 - Z) - .0225 * h], [-.02, Z, h / 2 * (1 - Z) + .01 * w]]), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); red(X, *a["lamp"], s, .9, 5); return X
