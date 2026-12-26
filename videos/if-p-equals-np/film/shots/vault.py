"""Rows of cabinets in a room with no visible end. One drawer is open, and there is a light on it. args: dur, lamp"""
import numpy as np
from kit import gl
from kit.look import drift

SRC = """
#define BOUNCES 2
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) { float t; vec3 n;
  t = -ro.y / rd.y; if (t > 1e-4 && t < h.t) { vec3 p = ro + rd * t; put(h, t, normalize(vec3((vn(p.xz * 20.) - .5) * .03, 1, (vn(p.xz * 20. + 9.) - .5) * .03)), vec3(.055, .060, .058) * (.6 + .7 * fbm(p.xz)), .22, .05); }
  for (int i = -7; i < 11; i++) { float X = float(i) * 3.1; vec3 b = vec3(.62, 1.15, 40.); if (!box(ro, rd, vec3(X, 1.15, -40.), b, h.t, t, n)) continue; vec3 p = ro + rd * t; vec3 al = vec3(.070, .105, .085) * (.7 + .5 * fbm(p.zy * 1.5 + float(i)));
    if (abs(n.x) > .5) { vec2 g = vec2(p.z / .62, p.y / .383); vec2 id = floor(g), q = fract(g) - .5; vec2 e = abs(q); float j = max(e.x * .62, e.y * .383 + .118); if (j > .299) al = vec3(.006); vec2 c = abs(q * vec2(.62, .383) - vec2(0, .07)); if (c.x < .10 && c.y < .035) al = vec3(.55, .48, .34); vec2 k = abs(q * vec2(.62, .383) + vec2(0, .06)); if (k.x < .07 && k.y < .014) { put(h, t, n, vec3(.55, .40, .2), .3, .05); h.metal = true; continue; } n = normalize(n + vec3(0, q.y * .12, q.x * .12)); }
    else if (n.y > .5) al *= .6 + .5 * vn(p.xz * vec2(3., 14.)); put(h, t, n, al, .42, .04); }
  if (box(ro, rd, vec3(1.02, 1.34, -7.13), vec3(.40, .16, .28), h.t, t, n)) { vec3 p = ro + rd * t; vec3 al = vec3(.07, .105, .085); put(h, t, n, al, .4, .04); if (n.y > .5) { h.alb = vec3(.80, .72, .55) * (.35 + .75 * vn(vec2(p.x * 260., p.z * 3.))); h.spec = .0; } else if (abs(p.y - 1.40) < .035 && abs(p.z + 7.13) < .10) h.alb = vec3(.6, .53, .38); }
}"""


class Shot:
    def __init__(self, w, h, a):
        self.a = a; self.s = gl.Scene(SRC, w, h); self.look = dict(exposure=1.9, vignette=.6, grain_=.032, halation=.06, bloom=.10, tint=(.96, 1., 1.02))

    def cam(self, t):
        k = t / self.a["dur"]; p = np.array([3.0 + .5 * k, 3.9 + 1.5 * k, -1.2 + 2.6 * k]) + drift(t, .008, 4); return dict(pos=p, at=[.9, .75 - .3 * k, -8.8], fov=50, focus=10., ap=.02, roll=-.02)

    def frame(self, t, dt, spp, n):
        L = [((1.35, 3.0, -7.1), .07, (15, 9.4, 4.4), (0, -1, 0), .45), ((-16, 13, -34), 1.6, (520, 640, 690), None, -1), ((24, 14, -14), 1.6, (330, 410, 470), None, -1)]
        x = self.s.render(self.cam, t, dt, spp, L, seed=n); x = gl.lamp(x, dict(self.cam(t), ap=0), (1.35, 3.0, -7.1), .8, (1., .62, .28), 2.4, 1.); return gl.lamp(x, dict(self.cam(t), ap=0), self.a.get("lamp", (-3.1, 2.7, -30.)), .8)
