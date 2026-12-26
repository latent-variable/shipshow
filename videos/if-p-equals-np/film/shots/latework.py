"""A brick wall in December, at night, and one window with somebody still at work behind it. Nobody is shown. args: dur, lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.look import blur
from kit.riso import Layer, red


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; s = self.s = h / 1080; self.look = dict(exposure=1.1, vignette=.5, grain_=.028, bloom=.12, halation=.06); n = typeset.noise; r = np.random.default_rng(46); y, x = np.mgrid[0:h, 0:w].astype("f4") / s; X0, X1, Y0, Y1 = 1010, 1450, 170, 830; BW, BH = 118, 41
        j = np.floor(y / BH).astype(int); u = x / BW + .5 * (j % 2); i = np.floor(u).astype(int); tone = r.normal(1, .16, 4000)[(j * 37 + i) % 4000]; e = np.minimum(np.minimum(u % 1, 1 - u % 1) * BW, np.minimum(y / BH % 1, 1 - y / BH % 1) * BH); m = np.clip((e - 2.6) / 2.2, 0, 1); rough = 1 + .14 * n(h, w, 2.4 * s, 1) + .12 * n(h, w, 24 * s, 2); top = np.clip(1 - (y / BH % 1) * BH / 7, 0, 1) * m; al = (np.array([.25, .105, .075], "f4") * (tone * rough * m)[..., None] + np.array([.13, .125, .12], "f4") * ((1 - m) * rough)[..., None]) * (1 + .5 * top[..., None])
        dx, dy = np.maximum(np.maximum(X0 - x, x - X1), 0), np.maximum(np.maximum(Y0 - y, y - Y1), 0); d = np.hypot(dx, dy); glow = np.exp(-d / 95) * (.45 + .55 * np.clip((y - Y0) / 500, 0, 1)); W = al * (np.array([.26, .34, .50], "f4") * (.55 + .3 * np.clip(1 - y / 1500, 0, 1))[..., None] + glow[..., None] * np.array([1.0, .56, .22], "f4") * 1.1)
        S = Layer(w, h).rect(X0 - 60, Y1 + 34, X1 - X0 + 120, 40).rect(X0 - 40, Y0 - 78, X1 - X0 + 80, 74).f()[..., None]; W = W * (1 - S) + S * np.array([.20, .20, .19], "f4") * (.4 + .9 * glow[..., None]) * rough[..., None]
        room = np.array([.90, .52, .20], "f4") * (.20 + .50 * np.exp(-(((x - 1290) / 330) ** 2 + ((y - 420) / 300) ** 2)))[..., None]; P = Layer(w, h); I = Layer(w, h)                   # his wall: slips pinned up, five figures at a time
        for q in range(5):
            for p in range(3):
                X, Y = 1062 + 132 * p + r.normal(0, 5), 285 + 82 * q + r.normal(0, 4); g = r.normal(0, 1.6); P.rect(X - 54, Y - 27, 108, 54); I.text("".join(map(str, r.integers(0, 10, 5))), "typed", 33, X, Y, "mm", g)
        P, I = P.f()[..., None], I.f()[..., None]; room = room * (1 - P * .0) * (1 + .75 * P) * (1 - .92 * I); L = Layer(w, h).poly([(1275, 170), (1281, 170), (1281, 440), (1275, 440)]).poly([(1210, 520), (1346, 520), (1312, 440), (1244, 440)]); room = room * (1 - L.f()[..., None] * .93); lamp = np.exp(-(((x - 1278) / 70) ** 2 + ((y - 528) / 11) ** 2))[..., None]; room = room + lamp * np.array([3.2, 2.3, 1.2], "f4"); D = Layer(w, h).rect(X0, 742, 500, 100).f()[..., None]; room = room * (1 - .85 * D); room = cv2.GaussianBlur(room.astype("f4"), (0, 0), 1.7 * s)
        G = Layer(w, h).rect(X0, Y0, X1 - X0, Y1 - Y0).f()[..., None]; B = Layer(w, h).rect(X0, Y0, 18, 660).rect(X1 - 18, Y0, 18, 660).rect(X0, Y0, 440, 18).rect(X0, Y1 - 24, 440, 24).rect(X0, 486, 440, 24).rect(1222, Y0, 13, 660).f()[..., None]; fro = np.clip(1 - np.minimum(np.minimum(x - X0, X1 - x), np.minimum(y - Y0, Y1 - y)) / 70 + .35 * n(h, w, 16 * s, 7), 0, 1)[..., None] * .45; room = room * (1 - fro) + fro * np.array([.52, .40, .26], "f4"); W = W * (1 - G) + G * room; W = W * (1 - B * G) + B * G * np.array([.05, .045, .04], "f4")
        k = Layer(w, h).poly([(X0 - 64, Y1 + 38)] + [(X0 - 60 + 40 * q, Y1 + 4 + r.normal(0, 4) + 12 * (abs(q - 7) / 7) ** 3) for q in range(15)] + [(X1 + 64, Y1 + 38)]).f(); k = cv2.GaussianBlur(k, (0, 0), 1.5 * s)[..., None]; W = W * (1 - k) + k * (np.array([.30, .37, .50], "f4") + np.array([.85, .48, .20], "f4") * np.clip(glow * 1.0, 0, 1)[..., None]); self.x = W.astype("f4"); self.glow = glow; self.f = [(r.uniform(0, 1920), r.uniform(0, 1300), z, r.uniform(0, 6)) for z in r.uniform(.4, 2.2, 190) ** 1.3]

    def frame(self, t, dt, spp, n):
        s, w, h = self.s, self.w, self.h; k = t / self.a["dur"]; Z = 1.02 + .10 * k; X = cv2.warpAffine(self.x, cv2.getRotationMatrix2D((1230 * s, 520 * s), 0, Z), (w, h), borderMode=cv2.BORDER_REFLECT); near, far = Layer(w, h), Layer(w, h)
        for x, y, z, p in self.f: Y = (y + 95 * z * t) % 1300 - 100; q = x + 22 * z * np.sin(t * .8 + p) - 30 * z * t; q = q % 2000 - 40; L = near if z > 1.5 else far; L.line([(q, Y), (q - .9 * z, Y + 3.4 * z)], 2.2 * z)
        f = far.f()[..., None] * .55 + cv2.GaussianBlur(near.f(), (0, 0), 3.4 * s)[..., None] * .5; X = X * (1 - f) + f * (np.array([.40, .48, .62], "f4") + np.array([.8, .45, .18], "f4") * self.glow[..., None]); red(X, *self.a["lamp"], s, .9, 5); return X.astype("f4")
