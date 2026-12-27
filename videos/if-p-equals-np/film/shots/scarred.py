"""A steel door. From in front it is only a door; then the light comes round to the side, and everything that was ever tried on it stands up. args: rake [from, to], dur, lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.gl import lamp_at
from kit.look import blur, ease


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; s = self.s = h / 1080; self.look = dict(exposure=1.12, vignette=.45, grain_=.028, bloom=.10, halation=.04, tint=(1., .99, .97)); r = np.random.default_rng(40); y, x = np.mgrid[0:h, 0:w].astype("f4") / s; n = typeset.noise; H = np.zeros((h, w), "f4")
        q = lambda p: tuple(int(v * s * 16) for v in p); br = cv2.resize(r.standard_normal((h, 40)).astype("f4"), (w, h), interpolation=cv2.INTER_LINEAR); H += .10 * br + .7 * n(h, w, 130 * s, 1) + .10 * n(h, w, 5 * s, 2)
        fr = np.zeros((h, w), "f4"); e = lambda X, Y, W, D, v, b: v * np.clip((np.minimum(np.minimum(x - X, X + W - x), np.minimum(y - Y, Y + D - y))) / b, 0, 1); H += e(150, -300, 1560, 2000, 26, 16); H -= e(330, 110, 1200, 860, 7, 9); self.seam = np.clip(1 - np.abs(np.minimum(x - 144, 1716 - x)) / 7, 0, 1)
        B = [(236, 60 + i * 160) for i in range(7)] + [(1624, 60 + i * 160) for i in range(7)]
        for X, Y in B: d = np.hypot(x - X, y - Y); H += 15 * np.sqrt(np.clip(1 - (d / 27) ** 2, 0, 1)) - 3 * np.exp(-((d - 31) / 4) ** 2)
        L = np.array([1130., 540.]); d = np.hypot(x - L[0], y - L[1]); H += 24 * np.clip((168 - d) / 10, 0, 1) - 9 * np.clip((128 - d) / 6, 0, 1) + 16 * np.clip((66 - d) / 8, 0, 1); kh = np.maximum(np.clip((15 - np.hypot(x - L[0], y - L[1] + 14)) / 2, 0, 1), np.clip((7 + (y - L[1]) * .10 - np.abs(x - L[0])) / 2, 0, 1) * (y > L[1] - 12) * (y < L[1] + 36)); self.kh = kh; self.flat = H.copy(); D = np.zeros((h, w), "f4"); bare = np.zeros((h, w), "f4")

        def scr(p, W, v):
            m = np.zeros((h, w), "f4"); cv2.polylines(m, [np.round(np.array(p) * s * 16).astype("i4")], False, 1., max(1, int(round(W * s))), cv2.LINE_AA, 4); return m * v
        for i in range(430):                                       # scratches: thickest round the lock and along the edge that opens
            z = r.random()
            if z < .55: an = r.uniform(0, 6.28); c = L + np.array([np.cos(an), np.sin(an)]) * abs(r.normal(0, 260)); th = r.normal(-.5, .5)
            elif z < .8: c = np.array([1640 + r.normal(0, 50), r.uniform(20, 1060)]); th = r.normal(0, .35)
            else: c = np.array([r.uniform(180, 1680), r.uniform(0, 1080)]); th = r.uniform(0, 3.14)
            l = r.gamma(2., 45); u = np.linspace(-1, 1, 7)[:, None]; f = np.array([np.cos(th), np.sin(th)]); p = c + f * l * u + np.array([-f[1], f[0]]) * r.normal(0, 7) * u * u; k = scr(p, r.choice([1.6, 2.4, 3.6, 6], p=[.45, .3, .18, .07]), r.uniform(2, 7)); D = np.maximum(D, k); bare = np.maximum(bare, k / 7)
        dr = [(L + np.array([np.cos(q_), np.sin(q_)]) * r.uniform(188, 250)) for q_ in np.linspace(0, 6.28, 14)[:-1] + r.normal(0, .12, 13)] + [np.array([r.normal(L[0], 250), r.normal(L[1], 210)]) for _ in range(17)] + [np.array([1660 + r.normal(0, 18), r.uniform(80, 1000)]) for _ in range(8)]
        for c in dr: z = np.hypot(x - c[0], y - c[1]); R = r.uniform(9, 19); D = np.maximum(D, 20 * np.clip((R - z) / R, 0, 1) ** .7 * r.uniform(.5, 1)); D -= 4.5 * np.exp(-((z - R - 3) / 3.5) ** 2); bare = np.maximum(bare, .9 * np.exp(-((z - R) / 6) ** 2)); D += .8 * np.sin(z * 1.4) * (z < R * 1.9) * (z > R)
        for Y in (210, 380, 465, 640, 700, 880): X = 1690 + r.normal(0, 6); z = ((x - X) / r.uniform(34, 60)) ** 2 + ((y - Y) / r.uniform(12, 22)) ** 2; D = np.maximum(D, 19 * np.exp(-z)); bare = np.maximum(bare, .8 * np.exp(-z))
        for c, R in (((770, 700), 120), ((560, 330), 80), ((1400, 830), 95)): z = np.hypot(x - c[0] - 9 * n(h, w, 26 * s, 9), y - c[1] - 9 * n(h, w, 26 * s, 10)); D += 11 * np.exp(-(z / R) ** 2 * 2); 
        z = np.hypot(x - 830 - 12 * n(h, w, 30 * s, 11), y - 400 - 12 * n(h, w, 30 * s, 12)); self.burn = np.exp(-(z / 170) ** 2); an = np.arctan2(y - 400, x - 830); D += 5 * np.clip((52 - z) / 22, 0, 1) - 3 * np.exp(-((z - 58) / 9) ** 2) + .8 * n(h, w, 7 * s, 13) * np.exp(-(z / 100) ** 2)
        D = .35 * D + .65 * cv2.GaussianBlur(D, (0, 0), 1.5 * s); bare = cv2.GaussianBlur(bare, (0, 0), 1.0 * s); self.H = H - D; self.gy, self.gx = [cv2.GaussianBlur(g.astype("f4"), (0, 0), .6 * s) / 1. for g in np.gradient(self.H * s)]; self.bare = np.clip(bare, 0, 1); self.x, self.y = x, y; pt = np.clip(n(h, w, 44 * s, 20) * .5 + n(h, w, 8 * s, 21) * .3 - 1.0, 0, 1); base = np.array([.105, .125, .13], "f4") * (1 + .10 * n(h, w, 220 * s, 22) + .05 * br)[..., None]; base = base * (1 - .75 * self.burn[..., None]); base = base * (1 - pt[..., None] * .7) + pt[..., None] * .7 * np.array([.13, .065, .03], "f4"); k = (self.bare * .30)[..., None]; self.al = base * (1 - k) + k * np.array([.34, .34, .33], "f4"); self.al *= (1 - .93 * np.maximum(kh, self.seam))[..., None]; self.gl = np.clip(.45 + .55 * self.bare, 0, 1)

    def frame(self, t, dt, spp, n):
        a, x, y, w, h, s = self.a, self.x, self.y, self.w, self.h, self.s; k = float(ease((t - a["rake"][0]) / (a["rake"][1] - a["rake"][0]))); late = max(0., t - a["rake"][1]); lx, ly, lz = 960 - 1300 * k + 40 * np.sin(late * .3), 420 - 230 * k + 85 * late, 900 - 735 * k; dx, dy = lx - x, ly - y; d2 = dx * dx + dy * dy + lz * lz; d = np.sqrt(d2); nz = 1 / np.sqrt(self.gx ** 2 + self.gy ** 2 + 1); nx, ny = -self.gx * nz, -self.gy * nz; nl = np.clip((nx * dx + ny * dy + nz * lz) / d, 0, 1); hx, hy, hz = dx / d + (960 - x) / 2600, dy / d + (540 - y) / 2600, lz / d + 1; hn = np.sqrt(hx * hx + hy * hy + hz * hz); sp = np.clip((nx * hx + ny * hy + nz * hz) / hn, 0, 1) ** 46; P = (1.05e6 * (1 - k) + 8.4e6 * k) / (d2 + 1.1e6 * k)
        nl = nl * (1 - .55 * k) + .55 * k * np.clip((nl - .10) * 1.7, 0, 1); I = np.clip(nl * P, 0, 6); x_ = self.al * (I * 1.0)[..., None] * np.array([1., .95, .86], "f4") + (sp * P * .16 * self.gl)[..., None] * np.array([1., .95, .86], "f4") + self.al * np.array([.035, .05, .07], "f4"); Z = 1.02 + .16 * float(ease(t / a["dur"])); x_ = cv2.warpAffine(x_.astype("f4"), np.float32([[Z, 0, w * .60 * (1 - Z)], [0, Z, h * .5 * (1 - Z)]]), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        return lamp_at(x_, dict(pos=(0, 0, 0), at=(0, 0, -1), fov=40, focus=12), *a["lamp"], 0, 1.).astype("f4")
