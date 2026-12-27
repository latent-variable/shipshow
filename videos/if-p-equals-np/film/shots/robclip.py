"""The robbery, from a generated clip or still that is never seen as one: its light is sorted into cold and warm and drawn again in ink (shots/robink.py).
args: file (mp4, or png with move), in and speed, or map [[t, clip second], ...], gain [cold, warm] or [[clip second, cold, warm], ...], gamma, warmth (how orange a thing must be), look: night | dawn | dusk,
zoom [[t, cx, cy, share], ...], mirror, soft, lines, rain, sky [top, horizon, its lowest row], post (dims the porch post), bulge, dim [[t, k], ...], mode (peep, fisheye, ...), lamp [x, y],
fall [[t, x, y], ...] (from this point down, everything goes into black), spot [[t, x, y, rx, ry], ...] (a mark put out),
gap [[clip second, x, y, r], ...] in the clip's own pixels: a thin pale thing is cut through here, dark [[clip second, x, y, r], ...] (a head that stays in the dark, in the clip's own pixels), hide [[x, y], ...] (a near thing in the clip, put in the dark)"""
import os
import cv2
import numpy as np
from kit.look import keys
from shots import robink as I

LOOK = dict(night=I.COOL, dawn=((.02, I.DEEP), (.10, I.BLUE), (.30, I.SKYB), (.60, I.ICE)), dusk=((.03, I.NIGHT), (.13, I.DEEP), (.34, I.RUST), (.58, I.AMBER), (.86, I.CREAM)))


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a, self.look = w, h, a, {}; self.k = h / 1080; f = os.path.expandvars(a["file"]); self.still = None; self.rain = I.Rain(int(a.get("rain", 0) * 230) or 1)
        if f.endswith(".mp4"):
            from shots.glide import Shot as G; self.g = G(1920, 1080, dict(file=f, grain=0))
        else:
            x = cv2.imread(f)[..., ::-1]; self.still = cv2.resize(x, (1920, 1080), interpolation=cv2.INTER_AREA).astype("f4")
        y, x = np.mgrid[0:h, 0:w].astype("f4"); self.xy = x, y

    def source(self, t):
        a = self.a
        if self.still is not None: self.at = t; return self.still
        if "map" in a: s = float(np.interp(t, *zip(*a["map"])))
        else: s = a.get("in", 0) + t * a.get("speed", 1)
        self.at = s; return self.g.at(min(s, (self.g.n - 1) / self.g.fps))[..., ::-1]

    def split(self, x):
        """cold light, warm light, both linear-ish 0..1"""
        a = self.a; x = x / 255; s = a.get("soft", 1.); x = cv2.bilateralFilter(x.astype("f4"), 7, .07 * s, 3.5 * s); r, g, b = x[..., 0], x[..., 1], x[..., 2]; W = a.get("warmth", .10)
        v = np.maximum(np.maximum(r, g), b); q = I.sm(W * .6, W * 1.4, (r - b) / (v + .08)); gc, gw = keys(self.at, *[(q[0], q[1:]) for q in a["gain"]]) if np.ndim(a.get("gain", (1, 1))) == 2 else a.get("gain", (1, 1)); p = a.get("gamma", 1.8); l = .25 * r + .45 * g + .30 * b
        C, Q = (l * (1 - q)) ** p * gc, ((.6 * r + .4 * g) * q) ** p * gw
        if a.get("sky"): H = (a["sky"] + [640])[2]; yy, xx = np.mgrid[0:1080, 0:1920].astype("f4"); S = I.sm(.05, .12, b - r) * (1 - I.sm(H - 8, H, yy)) * (xx < (1610 if H == 640 else 1920)); C = np.maximum(C, S * (a["sky"][0] + (a["sky"][1] - a["sky"][0]) * np.clip((yy - .19 * H) / (.75 * H), 0, 1)))          # the time of day, behind the roofs
        if a.get("post"): xx = np.mgrid[0:1080, 0:1920][1]; k = I.sm(1540, 1570, xx + 0. * xx); C *= 1 - k * (1 - a["post"])
        if a.get("hide"):
            if not hasattr(self, "H"): m = np.zeros((1080, 1920), "f4"); cv2.fillPoly(m, [np.int32(a["hide"])], 1.); self.H = 1 - .97 * cv2.GaussianBlur(m, (0, 0), 1.5)
            C, Q = C * self.H, Q * self.H
        if a.get("dark"): gx, gy, gr = keys(self.at, *[(q[0], q[1:]) for q in a["dark"]]); yy, xx = np.mgrid[0:1080, 0:1920].astype("f4"); K = I.sm(gr * .82, gr, np.hypot(xx - gx, (yy - gy) / 1.3)); C, Q, l = C * K, Q * K, l * K + .02 * (1 - K)
        if a.get("gap"):
            gx, gy, gr = keys(self.at, *[(q[0], q[1:]) for q in a["gap"]]); yy, xx = np.mgrid[0:1080, 0:1920].astype("f4"); K = I.sm(gr, gr - 3, np.hypot(xx - gx, yy - gy)); e = np.ones((45, 45), "u1"); C, l = (q * (1 - K) + cv2.GaussianBlur(cv2.morphologyEx(q.astype("f4"), cv2.MORPH_OPEN, e), (0, 0), 6) * K for q in (C, l))
        return C, Q, l

    def frame(self, t, dt, spp, n):
        a, w, h, k = self.a, self.w, self.h, self.k; sd = I.boil(n); C, W, l = self.split(self.source(t)); z = keys(t, *[(q[0], q[1:]) for q in a["zoom"]]) if a.get("zoom") else (.5, .5, 1.)
        d = cv2.GaussianBlur(l, (0, 0), 1.6) - cv2.GaussianBlur(l, (0, 0), 4.5)
        x, y = self.xy; mx, my = (x / w - .5), (y / h - .5); peep = a.get("mode") == "peep"; edge = cv2.BORDER_REPLICATE if peep else cv2.BORDER_REFLECT
        if peep or a.get("mode") == "fisheye":
            u, v = mx * 16 / 9, my; r = np.hypot(u, v); q = a.get("bulge", .9); f = (1 + q * r * r) / (1 + q * .16); mx, my = mx * f, my * f
        if a.get("mirror"): mx = -mx
        px, py = ((z[0] + mx * z[2]) * 1920).astype("f4"), ((z[1] + my * z[2]) * 1080).astype("f4"); m = lambda q: cv2.remap(q.astype("f4"), px, py, cv2.INTER_LINEAR, borderMode=edge)
        C, W, d = m(C), m(W), m(d); D = float(keys(t, *[(q[0], (q[1],)) for q in a["dim"]])[0]) if a.get("dim") else 1.; C, W = C * D, W * D
        if a.get("fall"): q = keys(t, *[(q[0], q[1:]) for q in a["fall"]]); K = 1 - I.sm(20, 250, (x / k - q[0]) * .30 + (y / k - q[1]) * .95); C, W = C * K, W * K
        if a.get("spot"): q = keys(t, *[(q[0], q[1:]) for q in a["spot"]]); K = I.sm(.75, 1.1, np.hypot((x / k - q[0]) / q[2], (y / k - q[1]) / q[3])); C, W, d = C * K, W * K, d * K
        s = 1.2 * k * a.get("soft", 1.); C, W = I.blur(C, s), I.blur(W, s); x_ = I.paint(C, W, sd, k, a.get("dry", .5), LOOK[a.get("look", "night")])
        ln = I.sm(.018, .05, -d * a.get("lines", 1.)) * (.4 + .9 * I.noise((h, w), 20 * k, 5 + sd)); x_ = I.mix(x_, I.INK, np.clip(ln, 0, 1))
        if a.get("rain"): x_ = self.rain.on(x_, t + a.get("rt", 0), k, .8, sd=sd)
        if peep: x_ = self.door(x_, t, sd)
        x_ = I.paper(x_, sd, k)
        if a.get("lamp"): I.lamp(x_, *a["lamp"], k)
        return I.out(x_)

    def door(self, a, t, sd):
        """We are inside. A dark door, and one round of glass in it."""
        w, h, k = self.w, self.h, self.k; x, y = self.xy; u, v = (x - w * .5) / h, (y - h * .5) / h; r = np.hypot(u, v) + .006 * (I.noise((h, w), 26 * k, 31 + sd) - .5); R = .432; ang = np.arctan2(v, u)
        a = I.mix(a, I.INK, I.sm(.80, 1.0, r / R + .25 * (I.noise((h, w), 3.6 * k, 1 + sd, 62, 14) - .5)))
        rim = np.exp(-((r - R * 1.055) / .016) ** 2) * (.55 + .45 * np.cos(ang + 2.2)); rim2 = np.exp(-((r - R * 1.15) / .006) ** 2) * (.5 + .5 * np.cos(ang - .7)); wood = .012 + .035 * I.noise((h, w), 9 * k, 40, 90, 40) + .05 * np.exp(-((r - R) / .12) ** 2)
        b = I.brush((rim * .95 + rim2 * .5) + wood * (r > R * 1.2), I.COOL, I.INK, sd, k); return I.mix(a, b, I.sm(R - .002, R + .002, r))
