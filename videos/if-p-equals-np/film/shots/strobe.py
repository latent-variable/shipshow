"""Forty-one positions, scattered: then one line through all of them, and it is a ball, bouncing. The line knows where the ball goes next. args: dots [from, to], tries [t, t] (lines that miss), find, on (the line runs on past the last of them), land (then the ball itself comes down the line, and meets the floor where the line said, at this time), dur, lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.look import blur, ease, grain
from kit.riso import Layer, red

G, E, R = 2300., .84, 21                                         # gravity, what each bounce keeps, radius
F0 = 905


def path(T):
    """Where it is, T seconds in. Falls from rest-ish, loses a sixth of its speed a bounce."""
    T = np.atleast_1d(np.asarray(T, float)); x = 70 + 372 * T; y = np.zeros_like(T)
    for i, u in enumerate(T):
        v, H = 0., 690.; t1 = np.sqrt(2 * H / G)
        if u < t1: y[i] = H - G * u * u / 2; continue
        u -= t1; v = G * t1 * E
        while u > 2 * v / G: u -= 2 * v / G; v *= E
        y[i] = v * u - G * u * u / 2
    return np.stack([x, F0 - R - y], 1)


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a, self.look = w, h, a, {}; s = self.s = h / 1080; r = np.random.default_rng(17); y, x = np.mgrid[0:h, 0:w].astype("f4") / s; self.T = np.linspace(.06, 3.72, 41); self.p = path(self.T); o = r.permutation(41); self.when = np.empty(41); self.when[o] = np.linspace(0, 1, 41) ** .8
        g = np.exp(-((x - 620) / 1150) ** 2 - ((y - 300) / 760) ** 2)[..., None]; wall = np.array([.88, .40, .12], "f4") * (1 - g) + np.array([1.0, .70, .30], "f4") * g; fl = np.array([.62, .24, .09], "f4") * (.75 + .55 * g); m = np.clip((y - F0 + 2) / 26, 0, 1)[..., None]; m = m * m * (3 - 2 * m); self.bg = ((wall * (1 - m) + fl * m) * (1 + .004 * typeset.noise(h, w, 2.4 * s, 3) + .012 * typeset.noise(h, w, 160 * s, 4))[..., None]).astype("f4")
        q = r.permutation(41)[:7]; q = np.sort(q); X = np.linspace(60, 1500, 160); self.tries = []
        for sd in (0, 1): z = np.sort(np.random.default_rng(sd + 4).permutation(41)[:6]); c = np.polyfit((self.p[z, 0] - 780) / 700, self.p[z, 1], 4 - sd); self.tries.append(np.stack([X, np.polyval(c, (X - 780) / 700)], 1))
        b = int(64 * s); yy, xx = np.mgrid[-b:b + 1, -b:b + 1].astype("f4") / s; d = np.hypot(xx, yy); nz = np.sqrt(np.clip(1 - (d / R) ** 2, 0, 1)); lam = np.clip((-.5 * xx / R - .6 * yy / R) + .62 * nz, 0, 1); self.ball = np.clip((R + .5 - d) * s, 0, 1), np.stack([.24 + .80 * lam, .17 + .82 * lam, .13 + .76 * lam], 2) + (np.clip(-.45 * xx / R - .55 * yy / R + .70 * nz, 0, 1) ** 40)[..., None] * .5; self.b = b

    def put(self, x, p, k=1.):
        s, b = self.s, self.b; X, Y = int(round(p[0] * s)), int(round(p[1] * s)); x0, x1, y0, y1 = max(0, X - b), min(self.w, X + b + 1), max(0, Y - b), min(self.h, Y + b + 1)
        if x1 <= x0 or y1 <= y0: return
        m = self.ball[0][y0 - Y + b:y1 - Y + b, x0 - X + b:x1 - X + b, None] * k; x[y0:y1, x0:x1] = x[y0:y1, x0:x1] * (1 - m) + m * self.ball[1][y0 - Y + b:y1 - Y + b, x0 - X + b:x1 - X + b]

    def frame(self, t, dt, spp, n):
        w, h, s, a = self.w, self.h, self.s, self.a; d0, d1 = a["dots"]; S = Layer(w, h); B = [(p, min(1, (t - d0 - (d1 - d0) * u) / .05)) for p, u in zip(self.p, self.when) if t > d0 + (d1 - d0) * u]; live = None; f = float(ease((t - a["find"]) / 1.5)); e = 3.72 * f
        if t > a["on"] and f >= 1: e = 3.72 + 2.0 * float(ease((t - max(a["on"], a["find"] + 1.5)) / 1.3))
        TB, tl = 4.0872, a["land"]; q = TB + t - tl
        if q > 0: live = path(q)[0]
        dim = 1 - .62 * float(ease((q + .1) / .5))
        for p, k in B + ([(live, 1)] if live is not None else []): g = 1 - np.clip((F0 - R - p[1]) / 800, 0, .8); S.disc(p[0] + 10, F0 + 12, 30 - 6 * g, int(190 * g), ry=7)
        x = self.bg * (1 - .55 * cv2.GaussianBlur(S.f(), (0, 0), 7 * s))[..., None]
        for c, t0 in zip(self.tries, a["tries"]):
            u = float(np.clip((t - t0) / .45, 0, 1)); v = float(np.clip((t0 + 1.0 - t) / .3, 0, 1))
            if u > 0 and v > 0: m = Layer(w, h).line(c[:max(2, int(160 * u))], 5).f()[..., None] * v * .55; x = x * (1 - m) + m * np.array([.42, .13, .06], "f4")
        if f > 0: c = path(np.linspace(0, e, max(3, int(110 * e)))); m = Layer(w, h).line(c, 7).f(); g = np.clip(cv2.GaussianBlur(m, (0, 0), 7 * s) * 1.6, 0, 1)[..., None]; x = x + g * np.array([.20, .20, .16], "f4"); x = x * (1 - m[..., None]) + m[..., None] * np.array([1.0, .97, .88], "f4")
        for p, k in B: self.put(x, p, k * dim)
        if live is not None:
            for j in range(9, 0, -1):
                if q - j * .011 > 0: self.put(x, path(q - j * .011)[0], .16)
            self.put(x, live)
        if t > a["on"]:                                          # where the line says it will land, and the knock when it does
            c = path(TB)[0]; g = float(ease((e - 4.0) / .5)); u = t - tl; m = np.zeros((h, w), "f4"); C = (int(c[0] * s * 16), int((F0 + 14) * s * 16)); ax = 46 + (0 if u < 0 else 90 * (1 - np.exp(-u / .22))); cv2.ellipse(m, C, (int(ax * s * 16), int(ax * .24 * s * 16)), 0, 0, 360, 1., max(1, int(5 * s)), cv2.LINE_AA, 4); m = m[..., None] * g * (.9 if u < 0 else .9 * float(np.exp(-u / .5))); x = x * (1 - m) + m * np.array([1., .95, .82], "f4")
        z = t / a["dur"]; Z = 1.10 - .06 * float(ease(z)); x = cv2.warpAffine(x.astype("f4"), np.float32([[Z, 0, w * .47 * (1 - Z)], [0, Z, h * .7 * (1 - Z)]]), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); red(x, *a["lamp"], s, 1., 6); return (np.clip(x + grain(h, w, .8, n)[..., None] * .016, 0, 1) * 255 + .5).astype("u1")
