"""A letter home. The pen is put down, and the letter goes on. args: write (starts), stop (the pen lies down), end (it signs), dur, lamp"""
import cv2
import numpy as np
from kit import typeset
from kit.gl import lamp_at
from kit.look import blur, ease
from kit.riso import Layer

ROWS = ["Dear Anna,", "the snow is gone, and I have", "been meaning to write since", "Sunday. I am well. I still", "think of the lake, and what", "you said there. I would", "write more often if I could.", "As always,", "me"]
HAND = 3.13                                                     # the hand gets this far: "Sun"


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; s = self.s = h / 1080; self.look = dict(exposure=1.0, vignette=.42, grain_=.026, bloom=.08, halation=.03); W, H = self.W, self.H = int(1920 * s), int(1960 * s); z = int(112 * s); f = typeset.font("hand", z); self.x0 = [300, 380, 300, 300, 300, 300, 300, 380, 640]; self.y = [250 + 172 * i for i in range(9)]; m = np.zeros((H, W), "f4"); self.len = [f.getlength(q) / s for q in ROWS]
        hh = self.hh = int(270 * s); self.top = [int((q - 150) * s) for q in self.y]; self.rows = [cv2.GaussianBlur(typeset.mask(W, hh, [(q, "hand", z, int(x * s), int(150 * s), "ls")]), (0, 0), .7 * s) for q, x in zip(ROWS, self.x0)]; self.un = 1 - .22 * np.clip(typeset.noise(H, W, 26 * s, 8), 0, 1); al, ht = typeset.paper(H, W, 41, (.62, .66, .78), .25); y, x = np.mgrid[0:H, 0:W].astype("f4") / s
        for i in range(-1, 12): al = al * (1 - .20 * np.exp(-((y - 268 - 172 * i) / 1.6) ** 2))[..., None]
        self.pg = (al * (1 + .03 * np.clip(ht, -3, 3))[..., None]).astype("f4"); self.cum = np.r_[0, np.cumsum(self.len)]; self.px = x; self.py = y

    def at(self, g):
        i = min(int(g), 8); u = min(g - i, 1) if g < 9 else 1; return i, self.x0[i] + self.len[i] * u

    def frame(self, t, dt, spp, n):
        w, h, s, a = self.w, self.h, self.s, self.a; g0 = 1.55
        if t < a["stop"]: g = g0 + (HAND - g0) * np.clip((t - a["write"]) / (a["stop"] - a["write"]), 0, 1)
        else: v = np.clip((t - a["stop"] - .9) / (a["end"] - a["stop"] - .9), 0, 1); g = HAND + (9 - HAND) * (v * .82 + .18 * v * v)
        i, X = self.at(g); m = np.zeros((self.H, self.W), "f4")
        for j in range(i + 1):
            y0 = self.top[j]; q = self.rows[j]; y1 = min(self.H, y0 + self.hh); q = q[max(0, -y0):y1 - y0]; r = slice(max(0, y0), y1)
            if j == i and g < 9: q = q * np.clip((X - self.px[r] + (self.y[j] - self.py[r]) * .22) / 6, 0, 1)
            m[r] = np.maximum(m[r], q)
        m = m * self.un; x = self.pg * (1 - m * .93)[..., None] + (m * .93)[..., None] * np.array([.010, .012, .045], "f4"); off = 60 + 172 * float(np.interp(g, [0, 2.6, 3.6, 8, 9], [0, .1, .7, 4.2, 4.6]))
        e = float(ease((t - a["stop"]) / .85)); hx, hy = self.at(min(g, HAND))[1], self.y[3 if t >= a["stop"] else i]; wob = np.array([4 * np.sin(t * 17), 13 * np.sin(t * 23)]) * (t < a["stop"]) * (t > a["write"]); tip = np.array([hx, hy - 16.]) + wob; rest = np.array([1270, self.y[3] + 250]); tp = tip * (1 - e) + rest * e + np.array([0, -120 * np.sin(np.pi * e)]); an = np.radians(-52 * (1 - e) - 9 * e + (3 * np.sin(max(0, t - a["stop"] - .85) * 9) * np.exp(-max(0, t - a["stop"] - .85) * 3) if e >= 1 else 0)); c, q = np.cos(an), np.sin(an); lift = 34 * (1 - e) + 60 * np.sin(np.pi * e)
        ax = np.array([c, q]); nx = np.array([-q, c]); P = lambda u, v, o=(0, 0): tp + ax * u + nx * v + np.array(o) - [0, off]; bd = [(0, 0), (34, -9), (62, -15), (74, -21), (330, -25), (560, -22), (585, -14), (590, 0)]; body = [P(u, v) for u, v in bd] + [P(u, -v) for u, v in bd[::-1]]
        top = int(off * s); x = cv2.warpAffine(x, np.float32([[1, 0, 0], [0, 1, -off * s]]), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); yy, xx = np.mgrid[0:h, 0:w].astype("f4") / s
        S = Layer(w, h).poly([P(u, v, (-(16 + lift * u / 260), 20 + lift * u / 200)) for u, v in bd] + [P(u, -v, (-(16 + lift * u / 260), 20 + lift * u / 200)) for u, v in bd[::-1]]).f(); sh = .5 * cv2.GaussianBlur(S, (0, 0), 5 * s) + .5 * cv2.GaussianBlur(S, (0, 0), 14 * s); li = (.10 + 1.0 * np.exp(-((xx - 1150) / 900) ** 2 - ((yy - 420) / 560) ** 2)) * (1 - .80 * sh); x = x * li[..., None] * np.array([.86, .93, 1.1], "f4")
        b = Layer(w, h).poly(body).f()[..., None]; v = ((xx - tp[0]) * nx[0] + (yy + off - tp[1]) * nx[1]) / 25; u = (xx - tp[0]) * ax[0] + (yy + off - tp[1]) * ax[1]; sp = np.exp(-((v + .42) / .13) ** 2) * .85 + np.exp(-((v - .55) / .2) ** 2) * .07; col = (np.array([.016, .018, .024], "f4") + sp[..., None] * np.array([.62, .70, .85], "f4")) ; gold = ((u < 66) | (np.abs(u - 318) < 9) | (np.abs(u - 340) < 3))[..., None]; col = np.where(gold, np.array([.42, .27, .08], "f4") * (.35 + 1.5 * sp[..., None] + .3 * (1 - np.abs(np.clip(v, -1, 1)))[..., None]), col); x = x * (1 - b) + b * col
        k = t / a["dur"]; Z = 1.12 - .06 * float(ease(k)); x = cv2.warpAffine(x.astype("f4"), cv2.getRotationMatrix2D((w * .45, h * .5), 3.4 - 1.2 * k, Z), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        return lamp_at(x, dict(pos=(0, 0, 0), at=(0, 0, -1), fov=40, focus=12), *a["lamp"], 0, 1.).astype("f4")
