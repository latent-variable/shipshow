"""Morning over a white model of a town. Eighteen stops, one thread in knots, pulled into the shortest loop there is, and the vans that drive it.
The loop is the true shortest for these stops (exact, Held and Karp), and every snap on the way is a real untangling. args: go, dur, over (the last knot is out), lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.look import blur, ease, grain
from kit.riso import Layer, red, spring

P = np.array([[639, 511], [408, 557], [827, 223], [374, 900], [1243, 502], [1417, 174], [913, 627], [1035, 269], [1667, 385], [288, 351], [1560, 828], [1006, 460], [623, 772], [1085, 716], [533, 304], [806, 846], [1636, 649], [1356, 815]], float)
START = [5, 9, 0, 14, 13, 2, 11, 8, 16, 3, 6, 7, 4, 1, 17, 12, 10, 15]
MOVES = [(8, 14), (0, 9), (10, 15), (13, 17), (0, 3), (3, 15), (12, 14), (2, 4), (6, 8), (13, 15), (4, 6), (4, 15), (5, 15), (11, 13), (15, 17), (14, 16)]


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a, self.look = w, h, a, {}; s = self.s = h / 1080; r = np.random.default_rng(5); H = np.zeros((h, w), "f4"); C = np.cos(.16), np.sin(.16)
        rot = lambda u, v: (960 + C[0] * (u - 960) - C[1] * (v - 540), 540 + C[1] * (u - 960) + C[0] * (v - 540)); y0 = -260
        while y0 < 1360:                                         # blocks of houses round their yards, streets between them
            bh = r.uniform(92, 150); x0 = -260
            while x0 < 2200:
                bw = r.uniform(110, 230); m = 26; near = min(np.hypot(*(np.array(rot(x0 + bw / 2, y0 + bh / 2)) - p)) for p in P)
                if near > 60 and r.random() > .07:
                    x, d = x0, r.uniform(30, 42)
                    while x < x0 + bw - m - 12: q = min(r.uniform(24, 58), x0 + bw - m - x); [cv2.fillPoly(H, [np.round(np.array([rot(x, v), rot(x + q - 1.5, v), rot(x + q - 1.5, v + d), rot(x, v + d)]) * s * 16).astype("i4")], float(r.uniform(9, 26) * (2.2 if r.random() < .05 else 1)), cv2.LINE_8, 4) for v in (y0, y0 + bh - m - d)]; x += q
                x0 += bw
            y0 += bh
        sh = np.zeros((h, w), "f4")                               # the sun is low and to the right
        for i in range(1, 64): d = i * 1.6; sh = np.maximum(sh, np.clip((cv2.warpAffine(H, np.float32([[1, 0, -d * .92 * s], [0, 1, d * .42 * s]]), (w, h), flags=cv2.INTER_NEAREST) - d * .52 - H) / 1.5, 0, 1))
        self.sh = cv2.GaussianBlur(sh, (0, 0), 1.1 * s); ao = np.clip((blur(H, 9 * s) - H) / 22, 0, .5); e = np.clip((H - np.roll(np.roll(H, -max(1, int(1.6 * s)), 1), max(1, int(s)), 0)) / 14, -1, 1); e = cv2.GaussianBlur(e, (0, 0), .7 * s); y, x = np.mgrid[0:h, 0:w].astype("f4") / s
        sun = (1.10 - .00020 * np.hypot(x - 1750, y - 60)) * (1 - .66 * self.sh) * (1 + .16 * e) + 0; al = np.array([.93, .885, .81], "f4") * (1 + .012 * typeset.noise(h, w, 2 * s, 4) + .02 * typeset.noise(h, w, 200 * s, 5))[..., None]; self.bg = (al * (sun[..., None] * np.array([1.0, .93, .80], "f4") * .98 + ((1 - .9 * ao) * .21)[..., None] * np.array([.80, .92, 1.25], "f4"))).astype("f4")
        self.t0 = [a["go"] + (a["over"] - a["go"]) * (i / len(MOVES)) ** .78 for i in range(len(MOVES))]; end = list(START)
        for i, j in MOVES: end[i + 1:j + 1] = end[i + 1:j + 1][::-1]
        q = P[end + end[:1]]; self.loop = q; self.cum = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]

    def segs(self, t):
        T, out, live = list(START), [], []
        for (i, j), t0 in zip(MOVES, self.t0):
            k = spring(t - t0, .07, 3.4)
            if k == 0: break
            n = len(T); a, b, c, d = T[i], T[i + 1], T[j], T[(j + 1) % n]; T[i + 1:j + 1] = T[i + 1:j + 1][::-1]
            if t - t0 < .5: live.append(({frozenset((a, c)), frozenset((b, d))}, [(P[a], P[b] + (P[c] - P[b]) * k), (P[d], P[c] + (P[b] - P[c]) * k)]))
        skip = set().union(*[x[0] for x in live]) if live else set()
        return [(P[T[i]], P[T[(i + 1) % len(T)]]) for i in range(len(T)) if frozenset((T[i], T[(i + 1) % len(T)])) not in skip] + [g for fs, gs in live for g in gs]

    def frame(self, t, dt, spp, n):
        w, h, s, a = self.w, self.h, self.s, self.a; L, S = Layer(w, h), Layer(w, h); G = self.segs(t)
        for u, v in G: L.line([u, v], 8); S.line([u + [-15, 8], v + [-15, 8]], 9)
        N, NS = Layer(w, h), Layer(w, h)
        for p in P: N.disc(*p, 15); NS.line([p, p + [-40, 19]], 13).disc(*(p + [-40, 19]), 13)
        go = t - self.t0[-1] - .25; V, VS, VW = Layer(w, h), Layer(w, h), Layer(w, h); tot = self.cum[-1]
        if go > 0:
            for i in range(4):
                z = (i / 4 * tot + 420 * go * min(1, go / .5) + 60) % tot; k = int(np.searchsorted(self.cum, z, "right") - 1); e = self.loop[k + 1] - self.loop[k]; e = e / np.hypot(*e); f = np.array([-e[1], e[0]]); c = self.loop[k] + e * (z - self.cum[k]); g = min(1, go / .25); q = lambda x0, x1, y0, y1, o=(0, 0): [c + e * u * g + f * v * g + np.array(o) for u, v in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
                V.poly(q(-34, 30, -15, 15)); VS.poly(q(-34, 30, -15, 15, (-17, 9))); VW.poly(q(12, 21, -12, 12))
        x = self.bg.copy(); shd = np.clip(cv2.GaussianBlur(np.maximum(np.maximum(S.f(), NS.f()), VS.f()), (0, 0), 2.2 * s), 0, 1)[..., None]; x = x * (1 - shd * .62 * (1 - self.sh[..., None]) * np.array([1., .92, .78], "f4")); l = L.f(); hi = np.clip(l - np.roll(np.roll(l, max(1, int(2 * s)), 0), -max(1, int(2 * s)), 1), 0, 1)
        for m, c in ((l, (.90, .24, .13)), (hi * .6, (1., .62, .42)), (N.f(), (.78, .50, .12)), (V.f(), (.10, .30, .36)), (VW.f(), (.72, .90, .92))): x = x * (1 - m[..., None]) + m[..., None] * np.array(c, "f4")
        hl = Layer(w, h); [hl.disc(p[0] + 5, p[1] - 5, 4.5) for p in P]; x = x * (1 - .8 * hl.f()[..., None]) + .8 * hl.f()[..., None] * np.array([1, .92, .66], "f4")
        k = t / a["dur"]; Z = 1.10 - .06 * float(ease(k)); x = cv2.warpAffine(x.astype("f4"), cv2.getRotationMatrix2D((w * .5, h * .5), -2.2 + 1.6 * k, Z), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        red(x, *a["lamp"], s, 1., 6); return (np.clip(x + grain(h, w, .8, n)[..., None] * .012, 0, 1) * 255 + .5).astype("u1")
