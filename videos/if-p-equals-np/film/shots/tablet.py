"""A clay tablet under a low light. As the light goes across, what was pressed into it with a reed is seen to be numbers.
The marks are made up here; they copy no real tablet and say nothing. args: turn, over (the light sets off; it is across), dur, lamp"""
import cv2
import numpy as np
from kit import gl, typeset
from kit.look import drift, ease
from kit.riso import Layer

W, H = 2400, 1700
SRC = """
#define BOUNCES 2
uniform sampler2D ht;
const vec2 E = vec2(1.62, 1.12);
float hf(vec2 p, float l) { vec4 m = textureLod(ht, p / (E * 2.06) + .5, l); float y = m.a; if (y < 0.) return -1.; float k = smoothstep(-.10, .10, P[0] - p.x + .10 * (m.b - .5)); return y - mix(m.r, m.g, k) * .058 + (m.b - .5) * .016; }
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) { float t; 
  t = -ro.y / rd.y; if (t > 1e-4 && t < h.t) { vec3 p = ro + rd * t; float g = vn(p.xz * vec2(190., 190.)); put(h, t, normalize(vec3((g - .5) * .3, 1, (vn(p.xz * 190. + 5.) - .5) * .3)), vec3(.020, .026, .034) * (.7 + .6 * fbm(p.xz * 3.)), .8, .02); }
  float a = (.42 - ro.y) / rd.y, b = -ro.y / rd.y; float t0 = max(min(a, b), 2e-4), t1 = min(max(a, b), h.t); if (ro.y > 0. && ro.y < .42) t0 = 2e-4; vec2 B = E * 1.03; vec2 m = 1. / rd.xz, u = (-B - ro.xz) * m, v = (B - ro.xz) * m; t0 = max(t0, max(min(u.x, v.x), min(u.y, v.y))); t1 = min(t1, min(max(u.x, v.x), max(u.y, v.y))); if (t0 >= t1) return;
  float n = 72., st = (t1 - t0) / n; st = clamp(st, .004, .03); t = t0; float pd = 1.; for (int i = 0; i < 130; i++) { vec3 p = ro + rd * t; float d = p.y - hf(p.xz, 0.); if (d < 0.) { if (i == 0) { if (d > -.004) { t += st; continue; } } float lo = t - st, hi = t; for (int j = 0; j < 7; j++) { float c = .5 * (lo + hi); vec3 q = ro + rd * c; if (q.y < hf(q.xz, 0.)) hi = c; else lo = c; } t = lo; if (t < 1e-4 || t > h.t) return; vec2 q = (ro + rd * t).xz; float e = .0016; vec3 N = normalize(vec3(hf(q - vec2(e, 0), 0.) - hf(q + vec2(e, 0), 0.), 2. * e, hf(q - vec2(0, e), 0.) - hf(q + vec2(0, e), 0.))); if (hf(q, 0.) < 0.) N = normalize(vec3(q, 0).xzy); float s = vn(q * 5.), f = vn(q * 260.); put(h, t, N, vec3(.52, .32, .175) * (.72 + .36 * s + .16 * (f - .5)) , .75, .02); return; } t += max(st * .6, min(d * .45, .05)); if (t > t1) return; } }"""


def reed(L, x, y, a, l, z):
    """one push of a cut reed: a deep head and a tail"""
    c, s = np.cos(a), np.sin(a); L.poly([(x + (u * c - v * s) * z, y + (u * s + v * c) * z) for u, v in ((-2, -15), (17, 0), (-2, 15))]); L.poly([(x + (u * c - v * s) * z, y + (u * s + v * c) * z) for u, v in ((4, -7.5), (l, -1.2), (l, 1.2), (4, 7.5))])


def slab():
    """the height of the bare clay: a pillow of it, one corner broken off. Worked out once, not at every step of every ray"""
    n = lambda px, k: np.clip(typeset.noise(H, W, px, k) * .16, -.5, .5); y, x = np.mgrid[0:H, 0:W].astype("f4"); x = ((x + .5) / W - .5) * 1.62 * 2.06; y = ((y + .5) / H - .5) * 1.12 * 2.06; g = 1 + .036 * n(260, 11)
    q, v = (np.abs(x) / (1.62 * g)) ** 4, (np.abs(y) / (1.12 * g)) ** 4; k = 1 - q * q * .6 - q * .4 - v * v * .6 - v * .4; c = ((x - 1.36) - .85 * (y + .90)) / np.hypot(1, .85) + .05 * n(50, 12); K = np.maximum(k, 0)
    h = np.where(k <= 0, -1., .34 * K ** .30 + .05 * K); return np.where(c > 0, np.minimum(h, .30 - c * 1.5 + .10 * (n(40, 13) + .5)), h).astype("f4")


def deep(m, cap):
    d = cv2.distanceTransform((m > .5).astype("u1"), cv2.DIST_L2, 5); return cv2.GaussianBlur(np.clip(d / cap, 0, 1) ** .8, (0, 0), 1.6)


class Shot:
    def __init__(self, w, h, a):
        self.a = a; r = np.random.default_rng(1932); A, B, U = Layer(W, H), Layer(W, H), 1080 / H; WW = W * U; R = 5; y0, dy = 178, 181
        for j in range(R):
            y = y0 + j * dy; x = 150 + r.uniform(-8, 8)
            for g in range(3):
                B.text("".join(map(str, r.integers(0, 10, 5))), "typed", 140, WW / 2 + (g - 1) * 450, y, "mm")
            while x < WW - 175:                                                      # signs of our own, a few pushes each
                n = int(r.integers(3, 7)); wd = r.uniform(62, 104); k = int(r.integers(4))
                for i in range(n):
                    if k == 0: reed(A, x + i * wd / n, y - 50 + 13 * (i % 2), np.pi / 2, r.uniform(70, 100), 1.05)
                    elif k == 1: reed(A, x - 4, y - 48 + i * 96 / n, 0, r.uniform(74, 104), 1.0)
                    elif k == 2: reed(A, x + 14 + (i % 3) * 27, y - 34 + (i // 3) * 48, (.8, -.8, 1.57)[i % 3], r.uniform(24, 44), 1.12)
                    else: reed(A, x + (0 if i < 2 else 22 + (i - 2) * 19), y - 44 + (44 * i if i < 2 else 0), 0 if i < 2 else np.pi / 2, 78, 1.05)
                x += wd + 34
            if j < R - 1:
                for L in (A, B): L.line([(105, y + dy / 2 + r.uniform(-4, 4)), (WW * .5, y + dy / 2 + r.uniform(-4, 4)), (WW - 110, y + dy / 2 + r.uniform(-4, 4))], 5)
        n = typeset.noise; N = .5 + .045 * n(H, W, 4, 1) + .11 * n(H, W, 22, 2) + .13 * n(H, W, 70, 3); cr = np.zeros((H, W), "f4")
        for q in range(4):
            p = np.array([r.uniform(.1, .9) * W, (q % 2) * H], float); d = np.array([r.normal(0, 7), 13. * (1 - 2 * (q % 2))]); L = [p.copy()]
            for _ in range(int(r.integers(30, 90))): d[0] = d[0] * .85 + r.normal(0, 5); p = p + d; L.append(p.copy())
            cv2.polylines(cr, [np.array(L, "i4")], False, 1., 3, cv2.LINE_AA)
        N = N - .9 * cv2.GaussianBlur(cr, (0, 0), 1.3); f = cv2.GaussianBlur(B.f(), (0, 0), 3.5); B_ = (f > .34).astype("f4")
        self.s = gl.Scene(SRC, w, h, dict(ht=np.dstack([deep(A.f(), 13), deep(B_, 7), N.astype("f4"), slab()]).astype("f4"))); self.look = dict(exposure=1.25, vignette=.5, grain_=.026, bloom=.05, halation=.03, tint=(1.04, 1., .92))

    def cam(self, t):
        k = t / self.a["dur"]; return dict(pos=np.array([-.42 + .50 * k, 2.55 - .22 * k, 1.42 - .10 * k]) + drift(t, .004, 6), at=[.03, .2, .06], fov=43, focus=2.72, ap=.012, roll=-.05 + .03 * k)

    def frame(self, t, dt, spp, n):
        a = self.a; e = float(ease((t - a["turn"]) / (a["over"] - a["turn"]))); X = -1.95 + 3.9 * e; an = -.35 + .7 * e
        x = self.s.render(self.cam, t, dt, spp, [((-3.3 + 1.5 * e, .92 + .1 * np.sin(np.pi * e), -1.25 - .35 * e), .10, (29, 21.5, 12.6), None, -1), ((X, .95, -.55), .06, tuple(np.array([1.9, 1.45, .9]) * (np.sin(np.pi * e) if e < .5 else .35 + .65 * np.sin(np.pi * e))), None, -1), ((3, 2.6, 2), .8, (.25, .4, .7), None, -1)], p=[X * .98], seed=n)
        return gl.lamp_at(x, self.cam(t), *a["lamp"], 0, 1.)
