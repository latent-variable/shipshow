"""The bank's sign, later. Nobody touches it, and it turns over: CLOSED. args: dur, turn, lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.look import blur
from kit.riso import Layer, red
from shots.usual import Shot as Usual


class Shot(Usual):
    def __init__(self, w, h, a):
        super().__init__(w, h, a); s = h / 1080; H, W = self.sm.shape; r = np.random.default_rng(5); b = np.array([.70, .67, .58], "f4") * (1 - .10 * np.clip(typeset.noise(H, W, 60 * s, 16), 0, 2) + .025 * typeset.noise(H, W, 3 * s, 17))[..., None]; L = Layer(w, h).rect(26, 26, 1188, 348, 22).f()[:H, :W] - Layer(w, h).rect(34, 34, 1172, 332, 18).f()[:H, :W]; k = np.maximum(np.clip(L, 0, 1), Layer(w, h).text("CLOSED", "print", 168, 620, 200, "mm").f()[:H, :W])[..., None]; self.back = (b * 1.10 * (1 - k) + k * np.array([.23, .022, .016], "f4")).astype("f4"); self.yy, self.xx = np.mgrid[0:h, 0:w].astype("f4") / s; self.base = self.bg

    def frame(self, t, dt, spp, n):
        s, w, h, a = self.h / 1080, self.w, self.h, self.a; u = max(0., t - a["turn"]); ph = np.pi * (1 - np.exp(-u / .42) * (np.cos(u * 3.4) + .55 * np.sin(u * 3.4))) if u > 0 else 0.; cp = np.cos(ph); face = cp >= 0; k = max(abs(cp), .012); an = .02 * np.sin(1.9 * t + .7) + .03 * np.sin(ph) ; c, z = np.cos(an), np.sin(an); P = np.array([960, 420]); per = .10 * np.sin(ph)
        src = np.float32([(0, 0), (1240, 0), (1240, 400), (0, 400)]) * s; q = lambda X, Y: (P + np.array([c * X * k - z * Y * (1 + per * X / 620), z * X * k + c * Y * (1 + per * X / 620)])) * s; M = cv2.getPerspectiveTransform(src, np.float32([q(-620, 130 + 0), q(620, 130), q(620, 530), q(-620, 530)])); W = lambda m: cv2.warpPerspective(m.astype("f4"), M, (w, h), flags=cv2.INTER_AREA if k < .4 else cv2.INTER_LINEAR); m = W(self.sm); dim = 1 - .45 * float(np.clip((t - a["turn"]) / 2.2, 0, 1)); x = self.base * dim; sh = blur(np.roll(np.roll(m, int(30 * s), 0), int(22 * s), 1), 16 * s); x = x * (1 - .7 * sh[..., None])
        ch = Layer(w, h).line([P + (0, -20), q(-470, 150) / s], 7).line([P + (0, -20), q(470, 150) / s], 7).f()[..., None]; x = x * (1 - ch) + ch * np.array([.30, .22, .10], "f4"); li = .95 * (.30 + .70 * k + .5 * np.sin(ph) * np.cos(ph) * -1) * (1 if face else .86); x = x * (1 - m[..., None]) + W(self.sign if face else self.back) * max(li, .1)
        Z = 1.07 + .05 * t / a["dur"]; A = np.float32([[Z, .07, (1 - Z) * w / 2 - .035 * h], [-.05, Z, (1 - Z) * h / 2 + .025 * w]]); x = cv2.warpAffine(x.astype("f4"), A, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); red(x, *a["lamp"], s, .9, 5); return x
