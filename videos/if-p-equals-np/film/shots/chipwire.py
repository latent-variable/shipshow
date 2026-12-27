"""A chip under the microscope. Every part is wired to its neighbours, but the parts are in the wrong places; they find the right ones. args: go, dur, over, lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.gl import lamp_at
from kit.look import blur, ease
from kit.riso import spring

NX, NY = 13, 7


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; s = self.s = h / 1080; self.look = dict(exposure=1.12, vignette=.38, grain_=.020, bloom=.16, halation=.03, sat=1.1); r = np.random.default_rng(9); n = NX * NY; self.home = np.array([[960 + (i - (NX - 1) / 2) * 152, 540 + (j - (NY - 1) / 2) * 152] for j in range(NY) for i in range(NX)], float); self.from_ = self.home[r.permutation(n)]; self.t0 = r.permutation(n) / n * a["over"] * .75
        y, x = np.mgrid[0:h, 0:w].astype("f4") / s; f = typeset.noise(h, w, 420 * s, 3); ph = x / 900 + y / 1300 + .35 * f; irid = np.stack([.5 + .5 * np.cos(6.28 * (ph + c)) for c in (.02, .36, .68)], 2); fine = np.maximum((np.abs(x % 19 - 9.5) > 8.4), (np.abs(y % 19 - 9.5) > 8.4)).astype("f4"); self.bg = (np.array([.030, .012, .055], "f4") + irid * np.array([.060, .036, .085], "f4")) * (1 + .5 * fine)[..., None]; self.irid = irid.astype("f4"); self.kind = r.integers(0, 5, n); self.sz = [(int(r.uniform(74, 112)), int(r.uniform(74, 112))) for _ in range(n)]; self.spr = []
        for k, (W, H) in zip(self.kind, self.sz):
            m = np.zeros((int(H * s), int(W * s)), "f4"); yy, xx = np.mgrid[0:m.shape[0], 0:m.shape[1]] / s; m += .30
            if k == 0: m += .5 * ((yy % 11) < 5)
            elif k == 1: m += .5 * ((xx % 9) < 4) * ((yy % 26) < 21)
            elif k == 2: m += .55 * (((xx // 9 + yy // 9) % 2) < 1)
            elif k == 3: m += .45 * (r.random((m.shape[0] // max(1, int(8 * s)) + 1, m.shape[1] // max(1, int(8 * s)) + 1)).repeat(max(1, int(8 * s)), 0).repeat(max(1, int(8 * s)), 1)[:m.shape[0], :m.shape[1]] > .45)
            else: m += .35 * ((xx % 22) < 17) * ((yy % 22) < 17)
            b = max(1, int(3.5 * s)); m[:b] = m[-b:] = 1.; m[:, :b] = m[:, -b:] = 1.; self.spr.append(m)
        self.col = np.array([(1.0, .62, .18), (.16, .80, .72), (.95, .30, .52), (.55, .62, 1.0), (.92, .84, .52)], "f4"); self.nets = [(j * NX + i, j * NX + i + 1, q) for j in range(NY) for i in range(NX - 1) for q in range(2)] + [(j * NX + i, j * NX + i + NX, q) for j in range(NY - 1) for i in range(NX) for q in range(2)]

    def frame(self, t, dt, spp, n):
        w, h, s, a = self.w, self.h, self.s, self.a; k = np.array([spring(t - a["go"] - q, .12, 1.6) for q in self.t0]); p = self.from_ + (self.home - self.from_) * k[:, None]; A, D = np.zeros((h, w), "f4"), np.zeros((h, w), "f4"); q = lambda z: np.round(np.array(z) * s * 16).astype("i4")
        for i, j, o in self.nets:
            u, v = p[i], p[j]; g = (o - .5) * 26; ver = j - i == NX; e = np.array([g, 0]) if ver else np.array([0, g]); u, v = u + e, v + e; mid = []
            L = np.abs(u - v).sum(); cv2.polylines(A, [q([u] + mid + [v])], False, float(.50 + .22 * np.clip((L - 160) / 900, 0, 1)), max(1, int(round(3.4 * s))), cv2.LINE_AA, 4)
        x = self.bg + A[..., None] * np.array([1.25, .62, .13], "f4") * (.75 + .5 * self.irid); sh = np.zeros((h, w), "f4")
        for (X, Y), m in zip(p, self.spr): H, W = m.shape; o = 9 * s; cv2.rectangle(sh, (int(X * s - W / 2 + o), int(Y * s - H / 2 + o)), (int(X * s + W / 2 + o), int(Y * s + H / 2 + o)), 1., -1)
        x = x * (1 - .7 * cv2.GaussianBlur(sh, (0, 0), 6 * s)[..., None])
        for i, m in enumerate(self.spr):
            H, W = m.shape; X, Y = int(round(p[i][0] * s - W / 2)), int(round(p[i][1] * s - H / 2)); x0, y0, x1, y1 = max(0, X), max(0, Y), min(w, X + W), min(h, Y + H)
            if x1 <= x0 or y1 <= y0: continue
            lit = 1 + 1.5 * np.exp(-max(0, t - a["go"] - self.t0[i] - .1) / .25) * (t > a["go"] + self.t0[i] + .1); x[y0:y1, x0:x1] = (m[y0 - Y:y1 - Y, x0 - X:x1 - X, None] ** 1.6) * self.col[self.kind[i]] * (.28 + .62 * self.irid[y0:y1, x0:x1]) * .85 * lit
        z = t / a["dur"]; Z = 1.16 - .11 * float(ease(z)); x = cv2.warpAffine(x.astype("f4"), cv2.getRotationMatrix2D((w * .5, h * .5), 5.5 - 2.5 * z, Z), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); y0, x0 = np.mgrid[0:h, 0:w].astype("f4") / s; x = x * (.72 + .55 * np.exp(-((x0 - 960 - 500 * (z - .5)) / 760) ** 2 - ((y0 - 500) / 560) ** 2))[..., None]
        return lamp_at(x, dict(pos=(0, 0, 0), at=(0, 0, -1), fov=40, focus=12), *a["lamp"], 0, 1.2).astype("f4")
