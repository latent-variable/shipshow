"""A timetable, a circuit, a protein and a key, embroidered with one thread. Pull it at the timetable and they all come
out, the key last. args: sew (start, end), pull (start, key, end),
view (centre x, y, enlargement)"""
import cv2
import numpy as np
from kit import typeset
from kit.look import ease, grain
from kit.riso import BITS, Layer, breathe, red


def smooth(p, k=14):
    p = np.array(p, float); out = []
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    for i in range(1, len(q) - 2):
        t = np.linspace(0, 1, k, endpoint=False)[:, None]; a, b, c, d = q[i - 1:i + 3]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(out + [p[-1:]])


def timetable(x, y):
    p = []; W, H = 62, 56; pat = ["10000", "00101", "10010", "01000", "00101"]
    for j in range(6): p += [(x, y + j * H), (x + 5 * W, y + j * H)][::1 if j % 2 == 0 else -1]
    for i in range(6): p += [(x + (5 - i) * W, y + 5 * H), (x + (5 - i) * W, y)][::1 if i % 2 == 0 else -1]
    for i in range(5):
        for j in range(5):
            if pat[i][j] == "1":
                for k in range(6): p += [(x + i * W + 9, y + j * H + 9 + k * 7.6), (x + i * W + 53, y + j * H + 9 + k * 7.6)][::1 if k % 2 == 0 else -1]
    return p


def circuit(x, y):
    p = [(x, y + 160)]
    for j in range(4): p += [(x + 40, y + 160 - 40 * j), (x + 90, y + 160 - 40 * j), (x + 90, y + 20 - 40 * j + 100), (x + 60, y + 120 - 40 * j)]
    p += [(x + 110, y + 40), (x + 110, y + 250), (x + 270, y + 250), (x + 270, y + 40), (x + 110, y + 40)]
    for k in range(12): p += [(x + 126, y + 58 + 16 * k), (x + 254, y + 58 + 16 * k)][::1 if k % 2 == 0 else -1]
    for j in range(6): p += [(x + 270, y + 234 - 36 * j), (x + 330 + 18 * (j % 3), y + 234 - 36 * j), (x + 330 + 18 * (j % 3), y + 222 - 36 * j), (x + 270, y + 222 - 36 * j)]
    return p


def protein(x, y):
    t = np.linspace(0, 1, 420); s = np.stack([x + 330 * t + 26 * np.sin(5 * t * np.pi), y + 150 + 95 * np.sin(3.1 * np.pi * t) * (1 - .3 * t)], 1)
    d = np.gradient(s, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; m = np.stack([-d[:, 1], d[:, 0]], 1); f = 2 * np.pi * 21 * t
    A = 46 * np.clip(np.sin(np.pi * t) * 3, 0, 1); return (s + m * (A * np.sin(f))[:, None] + d * (A * .55 * np.cos(f))[:, None]).tolist()


def key(x, y):
    p = [(x + 74 + 74 * np.cos(a), y + 150 + 74 * np.sin(a)) for a in np.linspace(np.pi, 3 * np.pi, 40)]
    p += [(x + 74 + 26 * np.cos(a) - 26, y + 150 + 26 * np.sin(a)) for a in np.linspace(np.pi, 3 * np.pi, 20)]
    p += [(x + 74 + 74 * np.cos(a), y + 150 + 74 * np.sin(a)) for a in np.linspace(np.pi, 2 * np.pi - .35, 24)]
    p += [(x + 146, y + 125)]
    for i, b in enumerate(BITS):
        q = x + 172 + i * 24; hh = 40 if b == "1" else 12; p += [(q, y + 125 - hh), (q + 15, y + 125 - hh), (q + 20, y + 125)]
    p += [(x + 432, y + 150), (x + 412, y + 178), (x + 146, y + 178)]
    for k in range(4): p += [(x + 160, y + 138 + 10 * k), (x + 408, y + 138 + 10 * k)][::1 if k % 2 == 0 else -1]
    return p


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a, self.look = w, h, a, {}
        parts = [timetable(150, 190), smooth([(460, 470), (560, 560), (690, 520), (800, 400)]).tolist(), circuit(800, 200), smooth([(1140, 250), (1230, 330), (1190, 520), (1020, 610), (700, 600), (420, 640), (260, 720)]).tolist(), protein(260, 640), smooth([(590, 790), (700, 900), (850, 890), (960, 800)]).tolist(), key(1010, 640)]
        parts[3][0] = parts[2][-1]
        # evenly spaced points along the whole thread
        P = np.vstack([np.array(p, float) for p in parts]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        self.S = np.arange(0, d[-1], 5.); self.P = np.stack([np.interp(self.S, d, P[:, i]) for i in (0, 1)], 1); self.L = d[-1]
        n = np.cumsum([len(p) for p in parts]); self.key0 = d[n[5]]; self.first = d[n[0]]
        vx, vy, z = a.get("view", [960, 540, 1.]); self.z = z; self.P = (self.P - [vx, vy]) * z + [960, 540]
        g = np.gradient(self.P, axis=0); g /= np.linalg.norm(g, axis=1)[:, None] + 1e-6; self.N = np.stack([-g[:, 1], g[:, 0]], 1); self.G = g
        y, x = np.mgrid[0:h, 0:w].astype("f4") * 1080 / h / z                       # a dark twill
        we = .5 + .5 * np.sin((x + y) * 2 * np.pi / 7.) ; wf = .5 + .5 * np.sin((x - y) * 2 * np.pi / 3.5)
        no = typeset.noise(h, w, 3, 5) * .06 + typeset.noise(h, w, 160, 6) * .05
        k = np.clip(.62 + .26 * we + .12 * wf + no, .2, 1.4)
        lit = 1.12 - .75 * ((x * z / 1920 - .40) ** 2 + (y * z / 1080 - .30) ** 2)
        self.bg = (np.array([.085, .115, .125], "f4") * 1.5 * (k * lit)[..., None]).astype("f4"); self.lit = lit

    def frame(self, t, dt, spp, n):
        w, h, a = self.w, self.h, self.a; u = h / 1080; x = self.bg.copy()
        s1 = self.L * float(np.clip((t - a["sew"][0]) / (a["sew"][1] - a["sew"][0]), 0, 1))
        pu = a["pull"]; s0 = float(np.interp(t, pu, [0, self.key0, self.L + 60])) if t > pu[0] else 0.
        if t > pu[0]: s0 = float(np.interp(ease((t - pu[0]) / (pu[1] - pu[0])) if t < pu[1] else 1, [0, 1], [0, self.key0])) if t < pu[1] else float(np.interp(t, [pu[1], pu[2]], [self.key0, self.L + 60]))
        i0, i1 = int(np.searchsorted(self.S, s0)), int(np.searchsorted(self.S, s1))
        H = Layer(w, h)                                             # needle holes, where thread has been
        for q in self.P[:min(i0, i1):4]: H.disc(q[0], q[1], 1.7 * self.z)
        x *= (1 - .7 * H.f())[..., None]
        P = self.P[i0:i1]
        free = None
        if i0 and i0 < i1 and t > pu[0]:                            # the loose end, going up and out to whoever is pulling
            e = np.array([-60., 60 + 10 * np.sin(t * 9)]); q = self.P[i0]; k = np.linspace(0, 1, 60)[:, None]
            free = q * (1 - k) + e * k + np.array([0, 1.]) * (np.sin(np.pi * k) * (10 * np.sin(t * 31 + 5 * k) + 6))
        if s1 < self.L and i1 > 2:                                  # and the needle end, while it is being sewn
            q = self.P[i1 - 1]; free = np.linspace(0, 1, 40)[:, None] * np.array([210, -170.]) * self.z + q
        def strand(P, N, G, ph):
            nonlocal x; Z = self.z
            if len(P) < 3: return
            D = Layer(w, h).line(P + [5 * Z, 8 * Z], 11 * Z).a; D = cv2.GaussianBlur(D, (0, 0), 4 * u * Z).astype("f4") / 255; x *= (1 - .68 * D)[..., None]
            M, T, S = Layer(w, h).line(P, 10 * Z), Layer(w, h), Layer(w, h).line(P + [-1.6 * Z, -2.2 * Z], 3 * Z)
            for i in range(0, len(P) - 1, 2):                       # two plies, twisted
                T.line([P[i] - N[i] * 5 * Z - G[i] * 3.5 * Z, P[i] + N[i] * 5 * Z + G[i] * 3.5 * Z], 2.4 * Z)
            m, tw, sp = M.f(), T.f(), S.f()
            c = np.array([.98, .73, .27], "f4") * (.74 + .42 * sp - .46 * tw)[..., None] * np.clip(self.lit, .4, 1.2)[..., None]
            x = x * (1 - m[..., None]) + c * m[..., None]
        strand(P, self.N[i0:i1], self.G[i0:i1], 0)
        if free is not None:
            g = np.gradient(free, axis=0); g /= np.linalg.norm(g, axis=1)[:, None] + 1e-6; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(free, axis=0), axis=1))]
            s = np.arange(0, d[-1], 5. * self.z); F = np.stack([np.interp(s, d, free[:, i]) for i in (0, 1)], 1); g = np.gradient(F, axis=0); g /= np.linalg.norm(g, axis=1)[:, None] + 1e-6
            strand(F, np.stack([-g[:, 1], g[:, 0]], 1), g, 0)
            if s1 < self.L:
                e = F[-1]; q = g[-1]; Z = Layer(w, h).poly([e - q * 6 + [q[1] * 5 * self.z, -q[0] * 5 * self.z], e + q * 190 * self.z, e - q * 6 - [q[1] * 5 * self.z, -q[0] * 5 * self.z]]).f(); x = x * (1 - Z[..., None]) + Z[..., None] * np.array([.80, .82, .84], "f4")
        z = 1.0 + .010 * t; x = cv2.warpAffine(x.astype("f4"), np.float32([[z, 0, w * (1 - z) / 2], [0, z, h * (1 - z) / 2]]), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        x = np.clip(x, 0, 1).copy(); red(x, *a.get("lamp", (1690, 250)), u, breathe(t)); x = x + grain(h, w, .8, n)[..., None] * .016
        return (np.clip(x, 0, 1) * 255 + .5).astype("u1")
