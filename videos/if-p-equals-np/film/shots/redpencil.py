"""One page of it, and everybody's pencil at once. args: from, to, dur, lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.look import blur, ease, grain
from kit.riso import red

G = "abcfghkmnpqrstuvwxyzABFGHKPQRST"


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a, self.look = w, h, a, {}; s = self.s = h / 1080; r = np.random.default_rng(8); al, ht = typeset.paper(h, w, 12, (.93, .91, .85), .3); it = []; T = ["Lemma 4.2", "Then, for every", "so that", "It follows that", "by Lemma 3.7,", "and therefore", "for large", "we obtain", "where", "Hence", "Suppose that", "is bounded by"]; self.y = [70 + i * 97 for i in range(11)]
        for i, y in enumerate(self.y):
            x = 130 if i % 4 else 220; m = i % 4 == 2
            if m: it.append((" ".join(r.choice(list(G)) + r.choice(["(n) =", " <", " +", "(x) =", "² +", "² ="]) for _ in range(5)) + " " + r.choice(list(G)), "book", int(64 * s), int(960 * s), int(y * s), "mm")); continue
            while x < 1640: q = r.choice(T) + " " + r.choice(list(G)) + r.choice([",", " =", " <", ""]) + " " + r.choice(list(G)) + "."; it.append((q, "book", int(54 * s), int(x * s), int(y * s), "lm")); x += typeset.font("book", int(54 * s)).getlength(q) / s + 26
        self.ink = cv2.GaussianBlur(typeset.mask(w, h, it), (0, 0), .7 * s); self.al = al * (1 + .012 * np.clip(ht, -3, 3))[..., None]; self.tooth = np.clip(.55 + .5 * typeset.noise(h, w, 1.5 * s + .3, 3) + .25 * typeset.noise(h, w, 4 * s, 4), 0, 1.3); M = []
        for i in range(150):
            X, Y = r.uniform(80, 1840), self.y[r.integers(11)] + r.normal(0, 10); k = r.choice(7, p=[.27, .20, .16, .10, .10, .10, .07]); j = lambda n, v: r.normal(0, v, (n, 2)); z = r.uniform(.8, 1.5) * (1 + .7 * (r.random() < .12))
            if k == 0: an = np.linspace(r.uniform(-1, 0), 2 * np.pi * r.uniform(1.05, 1.9), 40); W, H = r.uniform(60, 190) * z, r.uniform(38, 60) * z; S = [np.stack([X + W * np.cos(an) * (1 + .05 * an / 6), Y + H * np.sin(an) * (1 + .05 * an / 6)], 1) + j(40, .8)]
            elif k == 1: L = r.uniform(120, 420); S = [np.stack([np.linspace(X, X + L, 14), Y + np.linspace(r.normal(0, 8), r.normal(0, 8), 14)], 1) + j(14, 2) for _ in range(r.integers(1, 3))]
            elif k == 2: q = 44 * z; S = [np.array([(X - q, Y - q), (X + q, Y + q)]) + j(2, 5), np.array([(X + q, Y - q), (X - q, Y + q)]) + j(2, 5)]
            elif k == 3: an = np.linspace(-2.9, 1.5, 16); q = 30 * z; S = [np.concatenate([np.stack([X + q * np.cos(an), Y - 52 * z + q * np.sin(an)], 1), [(X, Y + 14 * z)]]), np.array([(X, Y + 36 * z), (X + 3, Y + 40 * z)])]
            elif k == 4: L = r.uniform(110, 330); n = int(L / 9); S = [np.stack([np.linspace(X, X + L, n), Y + 28 * z * np.where(np.arange(n) % 2, 1, -1) + r.normal(0, 5, n)], 1)]
            elif k == 5: e = np.array([r.uniform(-260, 260), r.choice([-1, 1]) * r.uniform(80, 200)]); u = np.linspace(0, 1, 14)[:, None]; p = np.array([X, Y]) + e * u + np.array([-e[1], e[0]]) * .25 * (u - u * u); d = p[-1] - p[-4]; d /= np.hypot(*d); f = np.array([-d[1], d[0]]); S = [p, np.array([p[-1] - d * 34 + f * 20, p[-1], p[-1] - d * 34 - f * 20])]
            else: L = r.uniform(140, 300); S = [np.stack([np.linspace(X, X + L, 26), Y + 36 + 7 * np.sin(np.arange(26) * 1.5)], 1)]
            M.append((S, r.uniform(4.5, 8.5), r.uniform(.75, 1.)))
        big = np.linspace(-.6, 2 * np.pi * 1.35, 70); M.append(([np.stack([980 + 690 * np.cos(big), 560 + 300 * np.sin(big)], 1)], 13, 1.)); M.append(([np.array([(420, 910), (1540, 190)])], 15, 1.)); self.M = M; self.t0 = [a["from"] + (a["to"] - a["from"]) * (i / 151) ** .55 for i in range(152)]; self.done, self.acc = 0, np.zeros((h, w), "f4")

    def mark(self, x, i, k):
        S, W, v = self.M[i]; N = sum(len(q) for q in S); c = max(2, int(np.ceil(N * k))); s = self.s; m = np.zeros_like(x)
        for q in S:
            if c < 2: break
            cv2.polylines(m, [np.round(q[:c] * s * 16).astype("i4")], False, v, max(1, int(round(W * s))), cv2.LINE_AA, 4); c -= len(q)
        return 1 - (1 - x) * (1 - .82 * m)

    def frame(self, t, dt, spp, n):
        w, h, s, F = self.w, self.h, self.s, .16; k = sum(1 for q in self.t0 if t >= q + F)
        if k < self.done: self.done, self.acc = 0, self.acc * 0
        while self.done < k: self.acc = self.mark(self.acc, self.done, 1); self.done += 1
        m = self.acc
        for i in range(k, 152):
            if t < self.t0[i]: break
            m = self.mark(m, i, (t - self.t0[i]) / F)
        m = np.clip(m * (.35 + .95 * self.tooth), 0, 1)[..., None]; x = self.al * (1 - .90 * self.ink[..., None]); x = x * (1 - m * np.array([.16, .88, .86], "f4")); y, xx = np.mgrid[0:h, 0:w].astype("f4") / s; x = x * (1.04 - .30 * np.hypot((xx - 860) / 1300, (y - 420) / 900))[..., None]; Z = 1.10 + .07 * float(ease(t / self.a["dur"])); x = cv2.warpAffine(x.astype("f4"), cv2.getRotationMatrix2D((w * .5, h * .5), 4.2 - 1.2 * t / self.a["dur"], Z), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); red(x, *self.a["lamp"], s, 1., 6)
        return (np.clip(x + grain(h, w, .8, n)[..., None] * .012, 0, 1) * 255 + .5).astype("u1")
