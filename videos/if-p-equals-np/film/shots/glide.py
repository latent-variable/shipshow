"""A 24-frame clip at 30, without the stutter: each frame is moved along its own motion to the moment we need.
args: file, in, speed (or hit), hold (stop the clip here, seconds into it), zoom ((t, cx, cy, width share), ...), fade [in, out start, out end], grain, calm (seconds: how slowly the light of any part of the frame may change, so that turning metal does not flash)"""
import os
import cv2
import numpy as np
from kit.look import grain, keys


class Shot:
    def __init__(self, w, h, a):
        if "hit" in a: a = dict(a, speed=(a["hit"][0] - a.get("in", 0)) / a["hit"][1])          # hit = [clip second, moment]: played at the pace that puts one on the other
        self.w, self.h, self.a, self.look = w, h, a, {}
        self.v = cv2.VideoCapture(os.path.expandvars(a["file"])); assert self.v.isOpened(), a["file"]
        self.fps, self.n = self.v.get(5), int(self.v.get(7)); self.c = {}; self.i = -1; self.fl = {}
        self.dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
        self.yx = np.mgrid[0:1080, 0:1920].astype("f4")[::-1]

    def src(self, k):
        k = min(max(k, 0), self.n - 1)
        if k not in self.c:
            if k <= self.i or k > self.i + 20:
                self.v.set(1, k); self.i = k - 1
            while self.i < k:
                ok, f = self.v.read(); self.i += 1
                self.c[self.i] = cv2.resize(f, (1920, 1080), interpolation=cv2.INTER_LANCZOS4) if ok else self.c.get(self.i - 1)
            for q in [q for q in self.c if q < k - 3]:
                del self.c[q]
        return self.c[k]

    def at(self, s):
        k = s * self.fps; k = round(k) if abs(self.fps - 30) < .1 and self.a.get("speed", 1) == 1 else k; i = int(k + 1e-6); f = max(0., k - i)          # already 30: leave it alone
        A = self.src(i)
        if f < .04 or i >= self.n - 1:
            return A.astype("f4")
        B = self.src(i + 1)
        if i not in self.fl:
            g = [cv2.resize(cv2.cvtColor(q, 6), (960, 540), interpolation=cv2.INTER_AREA) for q in (A, B)]
            self.fl = {i: [cv2.resize(self.dis.calc(*p, None), (1920, 1080)) * 2 for p in (g, g[::-1])]}
        F, G = self.fl[i]
        m = lambda I, V, q: cv2.remap(I, self.yx[0] - V[..., 0] * q, self.yx[1] - V[..., 1] * q, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype("f4")
        a, b = m(A, F, f), m(B, G, 1 - f)
        u = np.clip((cv2.GaussianBlur(np.abs(a - b).max(-1), (0, 0), 3.) - 10) / 20, 0, 1)[..., None]                 # where the two do not agree, one of them alone: never a double image
        q = f * (1 - u) + (f > .5) * u; return a * (1 - q) + b * q

    def frame(self, t, dt, spp, n):
        a, w, h = self.a, self.w, self.h
        s = a.get("in", 0) + t * a.get("speed", 1); x = self.at(min(s, a.get("hold", 1e9)))[..., ::-1]
        z = keys(t, *[(k[0], k[1:]) for k in a["zoom"]]) if a.get("zoom") else (.5, .5, 1.)
        q = w / 1920 / z[2]
        x = cv2.warpAffine(x, np.float32([[q, 0, w / 2 - z[0] * 1920 * q], [0, q, h / 2 - z[1] * 1080 * q]]), (w, h), flags=cv2.INTER_AREA if q < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE) / 255
        if a.get("calm"):
            l = cv2.resize(x @ np.array([.114, .587, .299][::-1], "f4"), (96, 54), interpolation=cv2.INTER_AREA) + .02; l = cv2.GaussianBlur(l, (0, 0), 2.5)
            self.l = l if t < dt / 2 or not hasattr(self, "l") else self.l + (l - self.l) * (1 - np.exp(-dt / a["calm"])); x = x * cv2.resize(np.clip(self.l / l, *a.get('within', (.75, 1.2))), (w, h), interpolation=cv2.INTER_CUBIC)[..., None]
        if a.get("fade"):
            i, o0, o1 = a["fade"]; x = x * float(np.clip(t / i if i else 1, 0, 1) * np.clip((o1 - t) / max(o1 - o0, 1e-3), 0, 1)) ** 1.5
        return (np.clip(x + grain(h, w, .8 * max(h / 1080, .5), n)[..., None] * a.get("grain", .010), 0, 1) * 255 + .5).astype("u1")
