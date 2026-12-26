"""An apartment house at night. Every blind is lit from behind, and what each room once sent is on it. The messages are invented. args: go, dur, lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.look import blur, ease
from kit.riso import Layer, red

SAY = {(2, 2): ["the scan is back.", "call me"], (3, 2): ["please delete", "this one"], (2, 3): ["don't tell her", "I was there"], (3, 3): ["yes. I took it"]}


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; self.look = dict(exposure=1.05, vignette=.5, grain_=.030, bloom=.14, halation=.08); W, H = self.W, self.H = int(w * 2.8), int(h * 2.8); s = self.s = H / 1080 / 2.0; r = np.random.default_rng(5); y, x = np.mgrid[0:H, 0:W].astype("f4") / s
        n = typeset.noise(H, W, 180 * s, 2) * .16 + typeset.noise(H, W, 5 * s, 1) * .10; j = (np.abs(((y / 26) % 1) - .5) > .44) | (np.abs(((x / 74 + .5 * (np.floor(y / 26) % 2)) % 1) - .5) > .475); self.base = np.array([.012, .018, .040], "f4") * (1 + n)[..., None] * np.where(j, .55, 1)[..., None]; self.win = []
        for j in range(6):
            for i in range(6):
                X, Y = 72 + i * 640, 40 + j * 360; m = np.zeros((H, W), "u1"); q = lambda v: int(v * s); cut = r.uniform(.72, .97) if (i, j) not in SAY else .97; bl = (slice(q(Y), q(Y + 290)), slice(q(X), q(X + 500))); hh, ww = bl[0].stop - bl[0].start, bl[1].stop - bl[1].start; im = np.zeros((hh, ww), "f4"); T = SAY.get((i, j)) or ["".join(r.choice(list("etaoin shrdlu"), 13)) for _ in range(2)]; ft = 64 if (i, j) in SAY else 44
                typ = typeset.mask(ww, hh, [(l, "hand", max(8, int(ft * s)), ww // 2, int(hh * (.50 + (k - (len(T) - 1) / 2) * .30)), "mm") for k, l in enumerate(T)]); yy, xx = np.mgrid[0:hh, 0:ww].astype("f4"); g = .55 + .75 * np.exp(-(((xx / ww - r.uniform(.3, .7)) / .5) ** 2 + ((yy / hh - .35) / .6) ** 2)); g *= 1 - .10 * (np.abs(((yy / s) % 34) - 17) < 1.4); g *= np.where(yy > cut * hh, .28, 1); g[:, ww // 2 - q(4):ww // 2 + q(4)] *= .72
                col = np.array([(1., .62, .26), (1., .74, .40), (.95, .56, .30), (.62, .80, .95)][r.choice(4, p=[.4, .3, .22, .08])], "f4"); im = (g * (1 - .97 * np.clip(typ * 1.25, 0, 1)))[..., None] * col * r.uniform(.42, .66)
                self.win.append(((i, j), bl, im)); self.base[max(0, bl[0].start - q(10)):bl[0].stop + q(16), max(0, bl[1].start - q(12)):bl[1].stop + q(12)] = np.array([.016, .022, .042]); self.base[bl] = .0022
        c = np.array([2.5, 2.5]); self.on = {k: (0 if k in ((2, 2),) else .35 if k == (3, 2) else .70 if k == (2, 3) else 1.0 if k == (3, 3) else 1.5 + .28 * np.hypot(*(np.array(k) - c)) ** 1.3 + r.uniform(0, .5)) for k, _, _ in self.win}

    def frame(self, t, dt, spp, n):
        x = self.base.copy(); s, w, h = self.s, self.w, self.h; g = np.zeros_like(x)
        for k, b, im in self.win:
            u = t - self.a["go"] - self.on[k]
            if u > 0: v = im * (1 if u > .16 else (.7 if int(u * 30) % 3 else .15)); x[b] = v; g[b] = v
        q = 4; G = cv2.resize(g, (self.W // q, self.H // q), interpolation=cv2.INTER_AREA); x += cv2.resize(blur(G, 40 * s / q * 1.0), (self.W, self.H)) * .10; k = float(ease(t / self.a["dur"])); Z = 1.03 - .05 * k; cx, cy = .5005 * self.W, .5025 * self.H; M = np.float32([[Z, .05 * Z, w / 2 - Z * cx - .05 * Z * cy], [-.035 * Z, Z, h / 2 - Z * cy + .035 * Z * cx]])
        x = cv2.warpAffine(x, M, (w, h), flags=cv2.INTER_AREA if Z < .7 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); red(x, *self.a["lamp"], h / 1080, .9, 5); return x.astype("f4")
