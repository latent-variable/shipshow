"""The sentence, cut in a steel sheet, with the low sun coming through it on to concrete. The words are the published ones. args: dur, lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.look import blur
from kit.riso import Layer, red

SAY = ["Adversaries are already", "collecting encrypted information", "to decrypt once the capabilities", "become available."]


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; s = self.s = h / 1080; self.look = dict(exposure=1.1, vignette=.45, grain_=.028, bloom=.10, halation=.05); n = typeset.noise; y, x = np.mgrid[0:h, 0:w].astype("f4") / s; self.y, self.x = y, x
        al = .30 * (1 + .10 * n(h, w, 260 * s, 1) + .07 * n(h, w, 40 * s, 2) + .05 * n(h, w, 2.2 * s, 3)); r = np.random.default_rng(2); H = Layer(w, h)
        for _ in range(170): H.disc(r.uniform(0, 1920), r.uniform(0, 1080), abs(r.normal(0, 3.2)) + 1.2, 200)
        for q in (642,): H.line([(q - 26, 0), (q + 12, 1080)], 5, 150)
        for q in ((320, 170), (320, 900), (1250, 150), (1280, 915)): H.disc(*q, 17, 230)
        p = cv2.GaussianBlur(H.f(), (0, 0), 1. * s); self.al = (al * (1 - .75 * p))[..., None] * np.array([1., .97, .92], "f4"); L = Layer(w, h)
        for i, l in enumerate(SAY): L.text(l, "print", 116, 150, 290 + i * 146, "ls")
        L.text("NSA press release, December 2, 2026", "print", 58, 150, 880, "ls"); self.m = L.f()

    def frame(self, t, dt, spp, n):
        s, w, h = self.s, self.w, self.h; k = t / self.a["dur"]; M = cv2.getPerspectiveTransform(np.float32([[0, 0], [1920, 0], [1920, 1080], [0, 1080]]) * s, np.float32([[40 + 46 * k, 40 - 12 * k], [1850 + 20 * k, -50 + 10 * k], [1930 + 20 * k, 1080], [-60 + 46 * k, 1010 - 8 * k]]) * s); m = cv2.warpPerspective(self.m, M, (w, h), flags=cv2.INTER_LINEAR); f = np.clip((self.x - 900) / 1300, 0, 1)[..., None]; m = (cv2.GaussianBlur(m, (0, 0), 1.6 * s)[..., None] * (1 - f) + cv2.GaussianBlur(m, (0, 0), 3.4 * s)[..., None] * f); tree = np.clip(.86 + .16 * np.sin(self.x / 170 + self.y / 260 + t * .7) * np.sin(self.y / 120 - t * .5), .55, 1)[..., None]
        x = self.al * (m * tree * np.array([4.3, 2.35, .92], "f4") + blur(m[..., 0], 60 * s)[..., None] * np.array([.32, .16, .06], "f4") + np.array([.075, .092, .125], "f4")); red(x, *self.a["lamp"], s, .9, 5); return x.astype("f4")
