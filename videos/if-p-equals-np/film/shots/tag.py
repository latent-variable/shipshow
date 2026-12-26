"""A board of hooks by a window, all of them empty but one. args: text, sub, dur, lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.look import blur
from kit.riso import Layer, red


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; s = self.s = h / 1080; self.look = dict(exposure=1.05, vignette=.36, grain_=.022, bloom=.07, halation=.02); n = typeset.noise; y, x = np.mgrid[0:h, 0:w].astype("f4") / s; self.xy = x, y; g = n(h, w, 3 * s, 2) * .3 + .7 * cv2.resize(n(h // 40 + 2, w, 5 * s, 3), (w, h))
        self.bd = (np.array([.56, .37, .12], "f4") * (1 + .06 * g + .08 * n(h, w, 200 * s, 4) + .03 * n(h, w, 1.5 * s, 5))[..., None]).astype("f4"); self.hk = [(150 + 270 * i, 120 + 760 * j) for j in range(2) for i in range(7)]; H = Layer(w, h)
        for q, r in self.hk: H.disc(q, r, 13).line([(q, r), (q, r + 34)], 9).line([(q, r + 34), (q + 14, r + 46), (q + 26, r + 30)], 9)
        self.H = H.f(); T = Layer(w, h); X, Y = 960, 300; T.poly([(X - 90, Y - 50), (X + 90, Y - 50), (X + 420, Y + 60), (X + 420, Y + 440), (X - 420, Y + 440), (X - 420, Y + 60)]); T.disc(X, Y, 20, 0); self.T = T.f(); I = Layer(w, h).text(a["text"], "print", 168, X, Y + 205, "mm").text(a["sub"], "print", 74, X, Y + 350, "mm"); I.disc(X, Y, 34, w=9); self.I = I.f(); self.tx = n(h, w, 1.8 * s, 8) * .03 + n(h, w, 30 * s, 9) * .03
        K = Layer(w, h).disc(X, 834, 58, w=24)                             # the key, under the tag
        K.rect(X - 15, 895, 30, 150).rect(X + 10, 985, 52, 22).rect(X + 10, 1020, 38, 22).rect(X - 5, 730, 10, 60); self.K = K.f(); self.S = Layer(w, h).line([(X, 135), (X - 15, 300)], 5).line([(X + 5, 135), (X + 13, 300)], 5).f()

    def frame(self, t, dt, spp, n):
        s, w, h = self.s, self.w, self.h; x, y = self.xy; an = 1.5 * np.sin(2 * np.pi * t / 3.1) * np.exp(-t / 5); M = cv2.getRotationMatrix2D((960 * s, 130 * s), an, 1); W = lambda m, dx=0, dy=0: cv2.warpAffine(m, M + np.array([[0, 0, dx * s], [0, 0, dy * s]]), (w, h)); q = x + .42 * y + 9 * t; win = np.clip(np.sin((q + 100) / 118) * 5 + 2.2, 0, 1) * np.clip((np.abs(((y - .10 * x + 60) % 520) - 260) - 24) / 10, 0, 1); win = blur(win, 5 * s); L = (.17 + .95 * win)[..., None] * np.array([1.08, 1., .86], "f4") + np.array([.0, .02, .06], "f4"); sh = blur(np.clip(W(self.T, 46, 34) + W(self.K, 40, 30) + W(self.S, 20, 14) + np.roll(self.H, (int(9 * s), int(12 * s)), (0, 1)), 0, 1), 7 * s)[..., None]
        X = self.bd * L * (1 - .72 * sh); m = self.H[..., None]; X = X * (1 - m) + m * np.array([.30, .29, .27], "f4") * L; k = W(self.K); e = np.clip(cv2.GaussianBlur(k, (0, 0), 3 * s) - np.roll(cv2.GaussianBlur(k, (0, 0), 3 * s), (int(4 * s), int(4 * s)), (0, 1)), -.5, .5); k = k[..., None]; X = X * (1 - k) + k * np.array([.46, .47, .48], "f4") * (.75 + 1.6 * e[..., None]) * L
        T, I = W(self.T)[..., None], W(self.I)[..., None]; pap = np.array([.80, .77, .68], "f4") * (1 + W(self.tx))[..., None] * (1 - .93 * I * np.array([1, .97, .90], "f4")); X = X * (1 - T) + T * pap * L; S = W(self.S)[..., None]; X = X * (1 - S) + S * np.array([.62, .58, .48], "f4") * L
        Z = 1.03 + .035 * t / self.a["dur"]; X = cv2.warpAffine(X.astype("f4"), cv2.getRotationMatrix2D((w * .5, h * .46), 1.2, Z), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); red(X, *self.a["lamp"], s, .9, 5); return X
