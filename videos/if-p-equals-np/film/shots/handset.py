"""A phone's screen, close enough to see how it is made. The maker, the bank and the names are invented.
mode 'update': bar (from, to), check, done. mode 'balance': falls [[t, amount]...]. args also: lamp, dur"""
import cv2
import numpy as np
from kit.look import blur, drift, ease
from kit.riso import Layer, red


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; s = h / 1080; self.look = dict(exposure=1., vignette=.45, grain_=.024, bloom=.12, halation=.03); y, x = np.mgrid[0:h, 0:w].astype("f4") / s; self.y, self.x = y, x; self.mesh = (.88 + .12 * (np.maximum(np.abs(np.sin(x * .62)), np.abs(np.sin(y * .62))) > .55)).astype("f4")

    def ui(self, t):
        a = self.a; w, h = self.w, self.h; L, D, G = Layer(w, h), Layer(w, h), Layer(w, h)
        if a["mode"] == "update":
            k = float(np.clip((t - a["bar"][0]) / (a["bar"][1] - a["bar"][0]), 0, 1)); k = k * .8 + .2 * k ** 4; L.text("Installing update 9.4", "wheel", 118, 190, 250, "lm"); D.rect(190, 360, 1540, 34, 17); G.rect(190, 360, max(34, 1540 * k), 34, 17)
            c = float(np.clip((t - a["check"]) * 6, 0, 1)); D.text("Signed by", "wheel", 66, 190, 470, "lm", v=c); L.text("Orrel Handsets", "wheel", 96, 190, 555, "lm", v=c); D.text("Signature", "wheel", 66, 190, 665, "lm", v=c)
            c = float(np.clip((t - a["done"]) * 6, 0, 1)); G.text("Valid", "wheel", 130, 190, 765, "lm", v=c)
            if c > .5: G.line([(545, 762), (585, 804), (662, 712)], 19)
            bg, F, S, A = (.74, .60, .40), (.05, .03, .02), (.36, .25, .14), (.02, .26, .16)
        else:
            f = a["falls"]; i = max([j for j, q in enumerate(f) if t >= q[0]] or [0]); v = f[i][1]
            if i: u = float(np.clip((t - f[i][0]) / .22, 0, 1)); v = f[i - 1][1] * (1 - u) + v * u
            D.text("Current account", "wheel", 96, 960, 260, "mm"); L.text(f"${v:,.2f}", "wheel", 330 if v >= 1e5 else 400, 960, 545, "mm"); D.rect(300, 780, 1320, 5); D.text("Available now", "wheel", 84, 960, 890, "mm"); bg, F, S, A = (.86, .90, .92), (.012, .02, .05), (.13, .17, .22), (0, .3, .1)
        x = np.ones((h, w, 3), "f4") * np.array(bg, "f4")
        for m, c in ((D, S), (L, F), (G, A)): m = m.f()[..., None]; x = x * (1 - m) + m * np.array(c, "f4")
        return x * self.mesh[..., None]

    def frame(self, t, dt, spp, n):
        a = self.a; s = self.h / 1080; k = t / a["dur"]; j = drift(t, 7, 3); b = a["mode"] == "balance"
        q = [(330 + 20 * k, 40), (1720, 190 - 10 * k), (1610, 990), (170, 880 + 20 * k)] if b else [(-130 + 50 * k, 235), (1610 + 30 * k, -90), (2060, 830), (200 + 30 * k, 1290)]; q = np.float32([(u + j[0], v + j[1]) for u, v in q]) * s
        M = cv2.getPerspectiveTransform(np.float32([[0, 0], [self.w, 0], [self.w, self.h], [0, self.h]]), q); W = lambda z: cv2.warpPerspective(z, M, (self.w, self.h), flags=cv2.INTER_LINEAR); x = W(self.ui(t)); m = W(np.ones((self.h, self.w), "f4"))
        out = np.array([.035, .014, .006] if b else [.004, .005, .008], "f4") * (1 + .6 * np.exp(-((self.x - 300) / 500) ** 2))[..., None]
        fr = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(70 * s) | 1,) * 2)); rim = np.clip(fr - cv2.erode(fr, np.ones((3, 3), "u1"), iterations=max(1, int(3 * s))), 0, 1); rim = cv2.GaussianBlur(rim, (0, 0), 1.4 * s + .3); x0 = out * (1 - fr[..., None]) + fr[..., None] * .003 + rim[..., None] * (.25 if b else .10) * np.array([1., .8, .55] if b else [.5, .7, 1.], "f4"); x = x0 * (1 - m[..., None]) + x * m[..., None]
        sheen = np.clip(1 - np.abs(self.y + .5 * self.x - 1050 - 90 * k) / 170, 0, 1) * fr; x += sheen[..., None] * .016; f = np.clip(np.abs((self.y - 560 + (0 if b else .16) * (self.x - 960))) / 540 - .55, 0, 1)[..., None]; x = x * (1 - f) + blur(x, 9 * s) * f; red(x, *a["lamp"], s, .9, 5); return x.astype("f4")
