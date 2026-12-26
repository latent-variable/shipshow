"""The clip with the blank cheque, and the writing put on it: its four edges are found in every frame, and whoever stands in front stays in front.
args: file, quad (its corners in the first frame), size (of the words' line), and glide's in, speed, hold, zoom"""
import os
import cv2
import numpy as np
from scipy.signal import savgol_filter
from kit.riso import Layer
from shots.glide import Shot as Glide


def edges(file, quad, n):
    v = cv2.VideoCapture(os.path.expandvars(file)); q = np.array(quad, float); out = []
    for _ in range(n):
        ok, f = v.read()
        if not ok: out.append(q.copy()); continue
        g = cv2.GaussianBlur(f.min(2).astype("f4"), (0, 0), 1.5); lines = []
        for i in range(4):
            a, b = q[i], q[(i + 1) % 4]; d = b - a; m = np.array([d[1], -d[0]]) / np.hypot(*d); P = []                       # m points outwards
            for u in np.linspace(.04, .96, 60):
                c = a + d * u; o = np.arange(-13, 13.5, .5); xy = c + o[:, None] * m; z = cv2.remap(g, xy[:, 0].astype("f4")[None], xy[:, 1].astype("f4")[None], cv2.INTER_LINEAR)[0]; e = z[:-4] - z[4:]; j = int(np.argmax(e))
                if e[j] > 26 and z[max(0, j - 3)] > 110: P.append(c + m * (o[j] + 1.))
            P = np.array(P) if len(P) > 7 else np.array([a, b])
            for _ in range(4):
                c = P.mean(0); w = np.linalg.svd(P - c)[2][0]; r = np.abs((P - c) @ np.array([w[1], -w[0]])); k = r < max(1.2, 1.6 * np.median(r))
                if k.sum() < 6: break
                P = P[k]
            c = P.mean(0); w = np.linalg.svd(P - c)[2][0]; lines.append((c, w))
        new = []
        for i in range(4): (c, w), (e, x) = lines[i - 1], lines[i]; s = np.linalg.solve(np.stack([w, -x], 1), e - c); new.append(c + w * s[0])
        new = np.array(new); q = np.where(np.abs(new - q).max(1, keepdims=True) < 14, new, q); out.append(q.copy())
    return savgol_filter(np.array(out), 15, 2, axis=0)


class Shot(Glide):
    def __init__(self, w, h, a):
        super().__init__(w, h, a); self.q = edges(a["file"], a["quad"], self.n); L = Layer(1920, 1080); D = Layer(1920, 1080)
        L.text("ONE MILLION DOLLARS", "print", 134, 960, 205, "mm").line([(130, 300), (1790, 300)], 5); L.text("for", "book", 92, 190, 620, "lm").text("P = NP", "print", 112, 190, 760, "lm"); L.text("$1,000,000", "print", 84, 1760, 760, "rm").line([(1300, 830), (1760, 830)], 5)
        self.t = L.f(); self.rgb = np.array([.045, .06, .13], "f4")

    def src(self, k):
        k = min(max(k, 0), self.n - 1)
        if k in self.c: return self.c[k]
        f = super().src(k); self.done = getattr(self, "done", {})
        q = self.q[k]; M = cv2.getPerspectiveTransform(np.float32([[0, 0], [1920, 0], [1920, 1080], [0, 1080]]), np.float32(q)); m = cv2.warpPerspective(self.t, M, (1920, 1080), flags=cv2.INTER_AREA); x = f.astype("f4") / 255; b = np.zeros((1080, 1920), "u1"); cv2.fillPoly(b, [np.round(q).astype("i4")], 1); lo = cv2.GaussianBlur(x.min(2), (0, 0), 1.2); ref = np.percentile(lo[b > 0], 88); free = np.clip((lo / ref - .80) / .12, 0, 1); free = cv2.GaussianBlur(cv2.erode(free, np.ones((3, 3), "u1")), (0, 0), .8); m = m * free * .93
        self.c[k] = (np.clip(x * (1 - m[..., None]) + m[..., None] * self.rgb[::-1] * ref, 0, 1) * 255 + .5).astype("u1"); return self.c[k]
