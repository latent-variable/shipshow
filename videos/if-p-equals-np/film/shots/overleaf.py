"""A letter being written, seen from under the paper with the light behind it: the writing is backwards, and belongs to nobody. args: dur, write [from, to], lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.gl import lamp_at
from kit.look import blur, drift, ease


def scrawl(r, x, y, L):
    """One word of joined-up writing that says nothing: a list of points."""
    n = max(2, int(L / 19)); m = n * 14; u = np.linspace(0, n, m); up = np.repeat(r.choice([.8, 1., 2.5, -1.9], n, p=[.6, .18, .13, .09]), 14); up = np.convolve(np.pad(up, 5, "edge"), np.ones(11) / 11, "valid"); wd = np.repeat(r.uniform(.15, 1.5, n), 14)
    s, c = np.sin(2 * np.pi * u), np.cos(2 * np.pi * u); tall = np.where(up > 0, np.where(s > 0, s * up, s * .8), np.where(s < 0, -s * up, s * .8)); return np.stack([x + u * 19 + 7.5 * wd * c + tall * 5, y - 15 * tall], 1)


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; s = self.s = h / 1080; self.look = dict(exposure=1.05, vignette=.5, grain_=.028, bloom=.12, halation=.06); r = np.random.default_rng(56); W, H = self.W, self.H = int(2300 * s), int(1500 * s)
        ink, when = np.zeros((H, W), "u1"), np.zeros((H, W), "f4"); P = []; q = lambda p: np.round(p * s * 16).astype("i4")
        for j in range(10):
            x = 520 + (150 if j in (0, 1) else 0) + r.uniform(-12, 12); y = 190 + j * 122; end = 1100 if j == 0 else 1350 if j == 6 else 1790
            while x < end - 60: L = r.uniform(70, 260); p = scrawl(r, x, y + r.normal(0, 3), min(L, end - x)); P.append(p); x += L + 34
        T = sum(len(p) for p in P); k = 0; self.tip = np.vstack(P)
        for p in P:
            v = np.abs(np.gradient(p[:, 1]))
            for i in range(0, len(p) - 1, 2): c = p[i:i + 3]; cv2.polylines(ink, [q(c)], False, 255, max(1, int(round((1.5 + .62 * min(v[i], 4)) * s))), cv2.LINE_AA, 4); cv2.polylines(when, [q(c)], False, (k + i + 1) / T, max(2, int(round(13 * s))), cv2.LINE_8, 4)
            k += len(p)
        self.ink, self.when = cv2.GaussianBlur(ink.astype("f4") / 255, (0, 0), 1.1 * s), when
        n = typeset.noise; y, x = np.mgrid[0:H, 0:W].astype("f4") / s; f = 1 + .05 * n(H, W, 2.2 * s, 1) + .05 * n(H, W, 9 * s, 2) + .05 * n(H, W, 120 * s, 3); fb = np.zeros((H, W), "u1")
        for _ in range(1700): X, Y = r.integers(0, W), r.integers(0, H); cv2.ellipse(fb, (int(X), int(Y)), (int(r.uniform(8, 44) * s) + 1, int(r.uniform(3, 14) * s) + 1), r.uniform(0, 360), 0, 90, 255, 1, cv2.LINE_AA)
        f = f * (1 - .16 * cv2.GaussianBlur(fb.astype("f4") / 255, (0, 0), .8)) + np.exp(-((x % 58 - 29) / 1.8) ** 2) * .045
        for c, z in ((505, 1), (1010, -1)): d = y - c - 5 * np.sin(x / 400); f = f * (1 - .34 * np.exp(-(d / 5) ** 2)) + z * .11 * np.exp(-np.abs(d) / 60) * np.sign(d)
        self.pg = f.astype("f4"); yy, xx = np.mgrid[0:h, 0:w].astype("f4") / s; self.sky = np.exp(-((xx - 1080) / 760) ** 2 - ((yy - 360) / 470) ** 2).astype("f4"); W_ = np.ones((h, w), "f4")
        for X in (370, 1110, 1790): W_ *= 1 - .42 * np.exp(-((xx - X + .10 * yy) / 46) ** 4)                    # the bars of the window, a long way behind the sheet
        for Y in (120, 830): W_ *= 1 - .42 * np.exp(-((yy - Y - .05 * xx) / 40) ** 4)
        self.win = blur(W_, 15 * s); self.one = np.ones((H, W), "f4")

    def frame(self, t, dt, spp, n):
        w, h, s, a = self.w, self.h, self.s, self.a; k = t / a["dur"]; wr = a["write"]; g = float(np.clip((t - wr[0]) / (wr[1] - wr[0]), 0, 1)) * .42 + .24; i = int(g * (len(self.tip) - 1)); p = self.tip[i]
        c, e = 1150, 680; Z = 1.42 - .22 * float(ease(k)); an = .07 - .03 * k; C, S = np.cos(an) * Z, np.sin(an) * Z; d = drift(t, 5, 3); tx, ty = 960 + 60 * (1 - k) + d[0], 560 + d[1] + 60 * k          # x runs the wrong way: we are behind the page
        M = np.float32([[-C, -S, (tx + C * c + S * e) * s], [-S, C, (ty + S * c - C * e) * s]]); f = lambda m: cv2.warpAffine(m.astype("f4"), M, (w, h), flags=cv2.INTER_LINEAR)
        pg, on, ink = f(self.pg), f(self.one), f(self.ink * np.clip((g - self.when) * 900 + .5, 0, 1)); q = np.array([-C * (p[0] - c) - S * (p[1] - e) + tx, -S * (p[0] - c) + C * (p[1] - e) + ty]); j = np.array([3 * np.sin(t * 5.1), 2 * np.sin(t * 4.3)])

        def B(pts, b, wd=0):
            z, u = np.zeros((h, w), "f4"), [np.round((np.array(pts, float) + q) * s * 16).astype("i4")]
            if wd: cv2.polylines(z, u, False, 1., max(1, int(wd * s)), cv2.LINE_AA, 4)
            else: cv2.fillPoly(z, u, 1., cv2.LINE_AA, 4)
            return blur(z, b * s)
        A = lambda *z: [(u + j[0], v + j[1]) for u, v in z]; pen = B([(0, 0), (-26, 20)], 1.6, 7) + B([(-20, 16), (-120, 92)], 5, 23) + B(A((-110, 84), (-330, 150), (-560, 205)), 12, 34); hand = B(A((-92, 96), (-140, 84), (-215, 128), (-330, 215), (-480, 300), (-820, 420), (-1700, 900), (-1300, 1500), (-560, 640), (-330, 480), (-190, 400), (-120, 300), (-150, 230), (-70, 160)), 26); fg = B(A((-84, 82), (-160, 74), (-290, 190)), 15, 62) + B(A((-70, 96), (-150, 180), (-260, 250)), 17, 66)
        sh = 1 - np.clip(np.maximum(np.clip(pen, 0, 1) * .85, np.clip(hand * .93 + fg * .8, 0, .95)), 0, .95); v = (.035 + .62 * self.sky * (.93 + .07 * np.sin(t * .7))) * self.win * (.12 + .88 * sh) * pg; v = np.maximum(v, 0)
        x = np.stack([v * 1.08, v ** 1.22 * .74, v ** 1.55 * .40], 2) * (1 - .90 * np.clip(ink * 1.25, 0, 1) * (.75 + .25 * sh))[..., None]; b = (1 - on)[..., None]; x = x * (1 - b) + b * np.array([.012, .014, .02], "f4")
        return lamp_at(x.astype("f4"), dict(pos=(0, 0, 0), at=(0, 0, -1), fov=40, focus=12), *a["lamp"], 0, 1.).astype("f4")
