"""Four different questions, sewn with one gold thread; then what the voice says about them, done with the thread itself.
mode 'tie'   four things, one after another; then the thread joins them.                     args at (four starts), join
mode 'turn'  each unpicks, and the same thread is sewn again as rows of one timetable, which goes on growing.   args at (three (start, end)), grow
mode 'fill'  the timetable, close; it fills.                                                  args fill (start, end)
mode 'out'   filled, and filled again, every time; the thread runs out of its last square and sews the others.  args again (times), at (three (start, end)), view
All: view ((t, x, y, enlargement), ...), lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.look import ease, grain, keys
from kit.riso import Layer, breathe, red
from shots.thread import key as key_path, smooth

STEP, DAYS = 5., ("MON", "TUE", "WED", "THU", "FRI")
GOLD = np.array([.98, .73, .27], "f4")
SUDOKU = {(0, 0): 5, (1, 0): 3, (4, 0): 7, (0, 1): 6, (3, 1): 1, (4, 1): 9, (5, 1): 5, (1, 2): 9, (2, 2): 8, (7, 2): 6, (0, 3): 8, (4, 3): 6, (8, 3): 3, (0, 4): 4, (3, 4): 8, (5, 4): 3, (8, 4): 1, (0, 5): 7, (4, 5): 2, (8, 5): 6, (1, 6): 6, (6, 6): 2, (7, 6): 8, (3, 7): 4, (4, 7): 1, (5, 7): 9, (8, 7): 5, (4, 8): 8, (7, 8): 7, (8, 8): 9}


def even(p):
    """Evenly spaced points. None in the list lifts the needle: the thread goes on behind the cloth."""
    if not isinstance(p, np.ndarray) and any(q is None for q in p):
        out, run = [], []
        for q in list(p) + [None]:
            if q is None:
                if len(run) > 1: out += [even(run), np.full((1, 2), np.nan)]
                run = []
            else: run.append(q)
        return np.vstack(out[:-1])
    p = np.asarray(p, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; k = np.r_[True, np.diff(d) > 1e-6]; s = np.arange(0, d[-1], STEP)
    return np.stack([np.interp(s, d[k], p[k, i]) for i in (0, 1)], 1)


def satin(x, y, w, h, gap=8.6):
    return [q for k in range(int(h / gap)) for q in [(x, y + k * gap), (x + w, y + k * gap)][::1 if k % 2 == 0 else -1]]


def lattice(x, y, W, H, nx, ny):
    """Every line of a table, in one go: across and back, then up and down."""
    p = []
    for j in range(ny + 1): p += [(x, y + j * H), (x + nx * W, y + j * H)][::1 if j % 2 == 0 else -1]
    e = p[-1][0] > x
    for i in range(nx + 1): c = x + ((nx - i) if e else i) * W; p += [(c, y + ny * H), (c, y)][::1 if i % 2 == 0 else -1]
    return p


def truck(x, y, k=1.):
    """A lorry seen through its side, and the boxes that have to go in it."""
    N = None; B = lambda a, b, w, h: [(a, b), (a + w, b), (a + w, b + h), (a, b + h), (a, b)]
    W = lambda a, b, r: [(a + r * np.cos(q), b + r * np.sin(q)) for q in np.linspace(-np.pi / 2, 1.5 * np.pi, 30)] + [(a + .35 * r * np.cos(q), b + .35 * r * np.sin(q)) for q in np.linspace(-np.pi / 2, 1.5 * np.pi, 16)]
    p = B(0, 0, 300, 180) + [N] + satin(16, 104, 80, 62) + [N] + satin(108, 66, 62, 100) + [N] + satin(182, 116, 100, 50) + [N] + satin(28, 50, 56, 44) + [N, (300, 180), (300, 60), (372, 60), (420, 120), (420, 180), (300, 180), (318, 112), (318, 78), (364, 78), (392, 112), (318, 112), N] + W(366, 194, 30) + [N] + W(90, 194, 30)
    return [q and (x + q[0] * k, y + q[1] * k) for q in p]


def sudoku(x, y, c):
    """The fine lines, and the nine heavy boxes."""
    return even(lattice(x, y, c, c, 9, 9)), even(lattice(x, y, 3 * c, 3 * c, 3, 3))


def key(x, y, k):
    p = np.array(key_path(0, 0)); return [(x + (a - 0) * k, y + (b - 76) * k) for a, b in p]          # 432 by 150, before k


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a, self.look = w, h, a, {}; self.u = h / 1080; n = typeset.noise; self.nz = (n(h, w, 3, 5) * .06 + n(h, w, 160, 6) * .05).astype("f4"); self.yx = np.mgrid[0:h, 0:w].astype("f4") / self.u; self.lit = 1.12 - .62 * ((self.yx[1] / 1920 - .44) ** 2 + (self.yx[0] / 1080 - .36) ** 2)
        self.hatch = .5 + .5 * np.sin((self.yx[1] + self.yx[0] * .9) * 2 * np.pi / 7.5); getattr(self, "set_" + a["mode"])()

    # ---- the things. each is (path, words)
    def set_tie(self):
        g = lattice(170, 150, 128, 66, 5, 4); D = [(d, 48, 234 + 128 * i, 112) for i, d in enumerate(DAYS)] + [(c, 46, 122, 184 + 66 * j) for j, c in enumerate(("9", "10", "11", "12"))]
        self.I = [(g + [None] + satin(184, 160, 100, 48) + [None] + satin(440, 226, 100, 48) + [None] + satin(696, 292, 100, 48) + [None] + satin(312, 358, 100, 48), D, ("the timetable", 74, 480, 478)), (truck(1150, 150, 1.22), [], ("packing the truck", 74, 1410, 478)), (sudoku(318, 576, 36), [(str(v), 36, 318 + 36 * i + 18, 576 + 36 * j + 19) for (i, j), v in SUDOKU.items()], ("a giant sudoku", 74, 480, 948)), (key(1085, 690, 1.45), [], ("the bitcoin key", 74, 1410, 948))]
        self.P = [i[0] if isinstance(i[0], tuple) else (even(i[0]),) for i in self.I]; f = lambda *q: even(smooth(q)); self.J = [f((810, 280), (920, 200), (1020, 330), (1150, 300)), f((1150, 340), (1010, 430), (880, 640), (642, 660)), f((642, 780), (780, 860), (930, 800), (1085, 760))]

    def grid(self, x, y, W, H, ny, z, hours=("9", "10", "11", "12", "1", "2", "3", "4")):
        return [(d, z, x + W * (i + .5), y - z * .72) for i, d in enumerate(DAYS)] + [(c, z, x - z * .85, y + H * (j + .5)) for j, c in enumerate(hours[:ny])]

    def set_turn(self):
        x, y, W, H = 190, 140, 200, 92; self.base = even(lattice(x, y, W, H, 5, 2)); self.words = self.grid(x, y, W, H, 8, 66)
        self.src = [(even(truck(1330, 70, 1.08)), ("packing the truck", 58, 1560, 356), []), (np.vstack(sudoku(1455, 415, 23)), ("a giant sudoku", 58, 1560, 666), []), (even(key(1345, 722, 1.0)), ("the bitcoin key", 58, 1560, 905), [])]
        self.fine = len(sudoku(1455, 415, 23)[0]); self.dst = [even([(x + 5 * W, y + (2 + 2 * k) * H)] + lattice(x, y + (2 + 2 * k) * H, W, H, 5, 2) + [None] + satin(x + W * c1 + 12, y + (2 + 2 * k) * H + 12, W - 24, H - 22) + [None] + satin(x + W * c2 + 12, y + (3 + 2 * k) * H + 12, W - 24, H - 22)) for k, (c1, c2) in enumerate(((3, 1), (0, 4), (2, 3)))]
        r = np.random.default_rng(4); self.blocks = [(i, j, r.random()) for i in range(-7, 14) for j in range(-5, 17) if not (0 <= i < 5 and 0 <= j < 8) and r.random() < .22]; self.g = x, y, W, H

    def set_fill(self):
        x, y, W, H = 250, 170, 310, 138; self.base = even(lattice(x, y, W, H, 5, 5)); self.words = self.grid(x, y, W, H, 5, 96); self.F = [even(satin(x + W * i + 16, y + H * j + 15, W - 32, H - 26)) for i, j in ((0, 0), (1, 2), (2, 1), (3, 3), (4, 0), (0, 3), (1, 1), (2, 4), (3, 0), (4, 2), (0, 4), (2, 3), (1, 4), (3, 1), (4, 4))]

    def set_out(self):
        x, y, W, H = 170, 180, 136, 100; self.base = even(lattice(x, y, W, H, 5, 5)); self.words = self.grid(x, y, W, H, 5, 50); f = lambda c: [even(satin(x + W * i + 10, y + H * j + 11, W - 20, H - 20)) for i, j in c]
        self.F = [f(c) for c in (((0, 1), (1, 3), (2, 0), (3, 2), (4, 1), (0, 4), (2, 3), (3, 4), (1, 0)), ((1, 1), (0, 2), (2, 4), (3, 0), (4, 3), (0, 0), (2, 2), (1, 4), (3, 3)), ((0, 3), (2, 1), (1, 2), (3, 1), (0, 0), (2, 3), (3, 4), (1, 4), (4, 4)))]
        t, s, k = truck(1040, 70, .95), sudoku(1560, 60, 25), key(1020, 560, 1.6); f = lambda *q: even(smooth(q))
        self.O = [[(f((836, 640), (930, 560), (960, 300), (1040, 70)), .95), (even(t), .75)], [(f((1439, 184), (1500, 225), (1560, 180)), .95), (s[0], .28), (s[1], .75)], [(f((1785, 200), (1880, 300), (1830, 415), (1400, 420), (1040, 450), k[0]), 1.05), (even(k), 1.05)]]
        self.N = [("packing the truck", 54, 1240, 335), ("a giant sudoku", 54, 1672, 335), ("the number", 108, 1510, 805)]

    # ---- thread, words, cloth
    def view(self, t):
        x, y, z = keys(t, *[(k[0], k[1:]) for k in self.a.get("view", [[0, 960, 540, 1.]])]); return np.array([x, y]), float(z)

    def strand(self, X, P, Z, loose=False):
        if len(P) and np.isnan(P[:, 0]).any():
            c = np.flatnonzero(np.isnan(P[:, 0]))
            for a, b in zip(np.r_[0, c + 1], np.r_[c, len(P)]): X = self.strand(X, P[a:b], Z, loose)
            return X
        if len(P) < 3: return X
        V, z = self.V; P = (P - V) * z + [960, 540]; k = (P[:, 0] > -60) & (P[:, 0] < 1980) & (P[:, 1] > -60) & (P[:, 1] < 1140)
        if not k.any(): return X
        w, h, u = self.w, self.h, self.u; Z = Z * z; G = np.gradient(P, axis=0); G /= np.linalg.norm(G, axis=1)[:, None] + 1e-6; N = np.stack([-G[:, 1], G[:, 0]], 1); D = cv2.GaussianBlur(Layer(w, h).line(P + [5 * Z, 8 * Z], 11 * Z).a, (0, 0), max(.6, 4 * u * Z)).astype("f4") / 255; X = X * (1 - (.75 if loose else .62) * D)[..., None]; M = Layer(w, h).line(P, max(2., 10 * Z)).f(); S = Layer(w, h).line(P + [-1.6 * Z, -2.2 * Z], 3 * Z).f(); T = np.zeros_like(M)
        if Z > .38:
            L = Layer(w, h)
            for i in range(0, len(P) - 1, 2):
                if k[i]: L.line([P[i] - N[i] * 5 * Z - G[i] * 3.5 * Z, P[i] + N[i] * 5 * Z + G[i] * 3.5 * Z], 2.4 * Z)
            T = L.f()
        return X * (1 - M[..., None]) + GOLD * ((.74 + .42 * S - .46 * T) * np.clip(self.lit, .45, 1.2) * M)[..., None]

    def word(self, X, s, size, x, y, k=1., v=1.):
        """k of it is sewn, from the left; v fades it as it is unpicked."""
        if k <= 0 or v <= 0: return X
        V, z = self.V; p = (np.array([x, y]) - V) * z + [960, 540]; m = Layer(self.w, self.h).text(s, "print", size * z, p[0], p[1], "mm").a
        if k < 1:
            c = np.nonzero(m.any(0))[0]
            if len(c): m[:, int(c[0] + (c[-1] - c[0] + 2) * k):] = 0
        m = m.astype("f4") / 255 * v; e = cv2.GaussianBlur(m, (0, 0), 1.6 * self.u); o = max(1, int(2 * self.u)); b = np.clip(e - np.roll(e, (o, o), (0, 1)), -.5, .5); D = cv2.GaussianBlur(np.roll(m, (int(6 * self.u), int(4 * self.u)), (0, 1)), (0, 0), 4 * self.u); X = X * (1 - .7 * D)[..., None]
        return X * (1 - m[..., None]) + np.array([1., .84, .50], "f4") * ((.80 - .20 * self.hatch + .5 * b) * np.clip(self.lit, .6, 1.15) * m)[..., None]

    def part(self, X, P, k, Z):
        return self.strand(X, P[:max(0, int(len(P) * float(np.clip(k, 0, 1))))], Z)

    def needle(self, X, p, t):
        if np.isnan(p[0]): return X
        q = np.array([.78, -.62]); q = q / np.hypot(*q); f = p + q * np.linspace(0, 1, 30)[:, None] * 150 + np.array([0, 1.]) * (np.sin(np.pi * np.linspace(0, 1, 30)) * 12 * np.sin(t * 23))[:, None]; X = self.strand(X, f, .9, True); V, z = self.V; e = (f[-1] - V) * z + [960, 540]; o = np.array([-q[1], q[0]]) * 5 * z; m = Layer(self.w, self.h).poly([e - q * 6 + o, e + q * 160 * z, e - q * 6 - o]).f()[..., None]; return X * (1 - m) + m * np.array([.80, .82, .84], "f4")

    def frame(self, t, dt, spp, n):
        self.V = V, z = self.view(t); y, x = (self.yx[0] - 540) / z + V[1], (self.yx[1] - 960) / z + V[0]; f = min(1., z / .8); k = np.clip(.68 + f * .26 * np.sin((x + y) * 2 * np.pi / 7.) * .5 + f * .06 * np.sin((x - y) * 2 * np.pi / 3.5) + self.nz, .2, 1.4); X = (np.array([.085, .115, .125], "f4") * 1.5 * (k * self.lit)[..., None]).astype("f4"); X = getattr(self, "do_" + self.a["mode"])(X, t)
        X = np.clip(X, 0, 1).astype("f4").copy(); red(X, *self.a["lamp"], self.u, breathe(t)); return (np.clip(X + grain(self.h, self.w, .8, n)[..., None] * .016, 0, 1) * 255 + .5).astype("u1")

    def do_tie(self, X, t):
        A = self.a; tip = None
        for i, (p, (_, D, L)) in enumerate(zip(self.P, self.I)):
            q = (t - A["at"][i]) / 1.05; X = self.part(X, p[0], q * (1.6 if i == 2 else 1), .30 if i == 2 else .8); X = self.part(X, p[-1], q * 1.6 - .6, .8) if i == 2 else X; X = self.word(X, *L, np.clip((q - .45) / .6, 0, 1))
            for d in D: X = self.word(X, *d, np.clip((q - .3) / .5, 0, 1))
            if 0 < q < 1: tip = p[-1][int(len(p[-1]) * q)]
        for i, p in enumerate(self.J):
            q = (t - A["join"] - .36 * i) / .36; X = self.part(X, p, q, 1.05)
            if 0 < q < 1: tip = p[int(len(p) * q)]
        return X if tip is None else self.needle(X, tip, t)

    def do_turn(self, X, t):
        g = np.clip((t - self.a["grow"]) / 1.9, 0, 1)
        if g > 0:                                               # and it goes on, in every direction
            e = float(ease(g)); x, y, W, H = self.g; x0, x1, y0, y1 = x - 7 * W * e, x + (5 + 9 * e) * W, y - 5 * H * e, y + (8 + 9 * e) * H
            for i in range(-7, 15):
                if x0 - 1 <= x + i * W <= x1 + 1: X = self.strand(X, even([(x + i * W, y0), (x + i * W, y1)]), .62)
            for j in range(-5, 18):
                if y0 - 1 <= y + j * H <= y1 + 1: X = self.strand(X, even([(x0, y + j * H), (x1, y + j * H)]), .62)
            for i, j, r in self.blocks:
                if x0 <= x + i * W and x + (i + 1) * W <= x1 and y0 <= y + j * H and y + (j + 1) * H <= y1: X = self.strand(X, even(satin(x + W * i + 14, y + H * j + 14, W - 28, H - 24, 11)), .9)
        X = self.strand(X, self.base, .95)
        for k, ((p, L, _), q, (a, b)) in enumerate(zip(self.src, self.dst, self.a["at"])):
            u = float(np.clip((t - a) / (b - a), 0, 1)); u = u * u * (3 - 2 * u); i, j = int(u * len(p)), int(u * len(q))
            if i < len(p) - 3:
                X = self.strand(X, p[i:], .75) if k != 1 else self.strand(self.strand(X, p[i:self.fine], .24), p[max(i, self.fine):], .7)
            if k == 1 and u < .5:
                for (c, r), v in SUDOKU.items(): X = self.word(X, str(v), 24, 1455 + 23 * c + 11.5, 415 + 23 * r + 12, 1., 1 - 2 * u)
            X = self.word(X, *L, 1., 1 - float(np.clip(u * 2.4, 0, 1))); X = self.strand(X, q[:j], .95)
            if 0 < u < 1 and 3 < i < len(p) - 3: s = np.linspace(0, 1, 90)[:, None]; A, B = p[i], q[max(0, j - 1)]; A = p[i + 1] if np.isnan(A[0]) else A; B = q[max(0, j - 2)] if np.isnan(B[0]) else B; X = self.strand(X, A * (1 - s) + B * s + np.array([0, 1.]) * np.sin(np.pi * s) * (36 + 16 * np.sin(t * 21 + 5 * s)), 1., True)
        o = 1 - float(np.clip((t - self.a["grow"] + .1) / .45, 0, 1)); m = lambda j: 1. if j < 2 else float(np.clip((t - self.a["at"][(j - 2) // 2][0] - .5) / .5, 0, 1))
        for c, d in enumerate(self.words): X = self.word(X, *d, 1. if c < 5 else m(c - 5), o)
        return X

    def do_fill(self, X, t):
        a, b = self.a["fill"]; X = self.strand(X, self.base, 1.25)
        for d in self.words: X = self.word(X, *d)
        n = len(self.F); q = (t - a) / (b - a) * n; tip = None
        for i, p in enumerate(self.F):
            X = self.part(X, p, q - i, 1.05)
            if 0 < q - i < 1: tip = p[int(len(p) * (q - i))]
        return X if tip is None else self.needle(X, tip, t)

    def do_out(self, X, t):
        X = self.strand(X, self.base, .85); G = self.a["again"]; c = sum(t >= g for g in G); tip = None
        for d in self.words: X = self.word(X, *d)
        if c == 0: F, q = self.F[0], 99.
        else: F, q = self.F[(c - 1) % 3] if c > 1 else self.F[0], (t - G[c - 1]) / .55 * 9
        if c: F = self.F[c % 3]
        for i, p in enumerate(F):
            X = self.part(X, p, q - i, .85)
            if 0 < q - i < 1: tip = p[int(len(p) * (q - i))]
        for i, (p, L, (a, b)) in enumerate(zip(self.O, self.N, self.a["at"])):
            q = (t - a) / (b - a); m = [len(c) for c, _ in p]; g = q * sum(m)
            for (c, Z), o in zip(p, np.r_[0, np.cumsum(m)[:-1]]):
                X = self.part(X, c, (g - o) / len(c), Z)
                if 0 < q < 1 and 0 < g - o < len(c): tip = c[int(g - o)]
            X = self.word(X, *L, np.clip((q - .55) / .45, 0, 1))
            if i == 1 and q > .6:
                for (cc, r), v in SUDOKU.items(): X = self.word(X, str(v), 26, 1560 + 25 * cc + 12.5, 60 + 25 * r + 13, 1., np.clip((q - .6) / .4, 0, 1))
        return X if tip is None else self.needle(X, tip, t)
