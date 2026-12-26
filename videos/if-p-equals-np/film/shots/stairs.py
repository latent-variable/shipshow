"""The price as a flight of stairs: each step as high as bitcoin stood that day, and a brass ball going down. Heights are the real prices. args: first (down from January), touch (down from December 1), back, dur, lamp"""
import cv2
import numpy as np
from kit import gl, typeset
from kit.look import drift, ease

PRICE = ((126296, "October 2025"), (87498, "January 1"), (59540, "December 1"), (40788, "December 5,\nbefore the statement"))
W, U = .62, 1 / 72000.
SRC = """
#define BOUNCES 3
#define SKY(d) vec3(.30, .20, .17)
uniform sampler2D lab;
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) { float t; vec3 n; vec3 p; float H[4] = float[4](HH);
  t = -ro.y / rd.y; if (t > 1e-4 && t < h.t) { p = ro + rd * t; put(h, t, vec3(0, 1, 0), vec3(.62, .29, .20), .85, .01); }
  t = (-.75 - ro.z) / rd.z; if (t > 1e-4 && t < h.t) { p = ro + rd * t; put(h, t, vec3(0, 0, 1), vec3(.66, .36, .27) * (.96 + .08 * fbm(p.xy * 3.)), .9, .01); }
  for (int i = 0; i < 4; i++) if (box(ro, rd, vec3(float(i) * .62, H[i] * .5, 0), vec3(.3095, H[i] * .5, .42), h.t, t, n)) { p = ro + rd * t; vec3 al = vec3(.78, .50, .38) * (.95 + .08 * fbm(p.xy * 5. + float(i))); if (n.z > .5) { vec2 u = vec2((p.x - float(i) * .62) / .62 + .5, (H[i] - p.y) / .31); if (u.y < 1.) al = mix(al, vec3(.10, .030, .025), .93 * textureLod(lab, vec2(u.x, (u.y + float(i)) / 4.), 0.).r); } put(h, t, n, al, .8, .015); }
  vec3 c = vec3(P[0], P[1], .08); if (ball(ro, rd, c, .085, h.t, t)) { put(h, t, normalize(ro + rd * t - c), vec3(.92, .66, .26), .13, .05); h.metal = true; }
}"""


class Shot:
    def __init__(self, w, h, a):
        lab = np.concatenate([typeset.mask(1024, 512, [(f"${p:,}", "print", 196, 512, 190, "mm"), *[(l, "print", 112 if i == 0 else 88, 512, 372 + 104 * i, "mm") for i, l in enumerate(d.split("\n"))]]) for p, d in PRICE]); self.H = [p * U for p, _ in PRICE]; self.a = a; self.s = gl.Scene(SRC.replace("HH", ",".join(f"{v:.4f}" for v in self.H)), w, h, dict(lab=lab)); self.look = dict(exposure=1.05, vignette=.34, grain_=.022, bloom=.06, halation=.03)

    def ball(self, t):
        f, T = self.a.get("first", -9.), self.a["touch"]; return self.step(t, 1, f) if t < (f + T) / 2 else self.step(t, 2, T)

    def step(self, t, i, T):
        """Off step i, and down on to the next one at T: rolls off, falls, bounces twice."""
        r, H, f = .085, self.H, .42; y2, y3 = H[i] + r, H[i + 1] + r; x2, x3 = i * W, (i + 1) * W + (.05 if i == 2 else -.03)
        if t < T - f - .5: return x2 - .10, y2
        if t < T - f: k = ease((t - T + f + .5) / .5) ** 1.5; return x2 - .10 + .33 * k, y2
        e = x3 - .07
        if t < T: k = (t - T + f) / f; return x2 + .23 + (e - x2 - .23) * k, y2 + (y3 - y2) * k * k
        u, y = t - T, y3
        for d, a in ((.36, .16), (.24, .07), (.16, .025)):
            if u < d: y = y3 + 4 * a * (u / d) * (1 - u / d); break
            u -= d
        return e + (.10 if i == 2 else 0) * float(ease((t - T) / 1.6)), y

    def cam(self, t):
        k = float(ease((t - self.a["back"]) / 2.0)); j = float(ease((t - self.a.get("first", -9.) + .4) / 1.8)); p, q = np.array([2.05, 1.12, 2.35]) + np.array([-.12, .02, .20]) * (1 - j), np.array([.55, 1.75, 4.55]); g, h = np.array([1.62, .58, 0]) + np.array([-.12, .02, 0]) * (1 - j), np.array([.86, .80, 0]); return dict(pos=p + (q - p) * k + drift(t, .005, 2), at=g + (h - g) * k, fov=36, focus=2.4 + 2.4 * k, ap=.012, roll=-.05 + .05 * k)

    def frame(self, t, dt, spp, n):
        x = self.s.render(self.cam, t, dt, spp, [((4.4, 4.6, 3.4), .30, (62, 54, 44), None, -1), ((-3, 3, 4), 1.4, (9, 9, 12), None, -1)], p=lambda u: list(self.ball(u)), seed=n); return gl.lamp_at(x, self.cam(t), *self.a["lamp"], 0, 1.3)
