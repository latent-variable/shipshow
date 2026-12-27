"""One chair, lit, and nobody on it. The wall says somebody is. args: come (the shadow sits down), go (99: it stays), dur, lamp"""
import numpy as np
from kit import gl
from kit.look import drift, ease

SRC = """
#define BOUNCES 3
float cap(vec3 p, vec3 a, vec3 b, float r) { vec3 q = p - a, w = b - a; return length(q - w * clamp(dot(q, w) / dot(w, w), 0., 1.)) - r; }
float man(vec3 p) { float d = length((p - vec3(0, 1.36, .02)) / vec3(.095, .13, .11)); d = (d - 1.) * .095; d = min(d, cap(p, vec3(0, 1.24, .0), vec3(0, 1.12, -.02), .055)); d = min(d, cap(p, vec3(0, 1.00, -.03), vec3(0, .62, -.05), .155)); for (int s = -1; s < 2; s += 2) { float x = float(s); d = min(d, cap(p, vec3(.16 * x, 1.03, -.02), vec3(.24 * x, .78, .06), .055)); d = min(d, cap(p, vec3(.24 * x, .78, .06), vec3(.13 * x, .62, .34), .045)); d = min(d, cap(p, vec3(.09 * x, .54, 0), vec3(.11 * x, .54, .44), .08)); d = min(d, cap(p, vec3(.11 * x, .52, .44), vec3(.12 * x, .08, .42), .06)); } return d; }
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) { bool sh = h.t < 9e3; float t; vec3 n; vec3 p;
  t = -ro.y / rd.y; if (t > 1e-4 && t < h.t) { p = ro + rd * t; float g = fbm(p.xz * 1.6); put(h, t, normalize(vec3((vn(p.xz * 30.) - .5) * .06, 1, (vn(p.xz * 30. + 5.) - .5) * .06)), vec3(.20, .185, .19) * (.6 + .6 * g), .5, .04); }
  t = (-2.6 - ro.z) / rd.z; if (t > 1e-4 && t < h.t) { p = ro + rd * t; vec2 q = vec2(p.x / 2.4 + .5, p.y / 1.5); vec2 e = min(fract(q), 1. - fract(q)) * vec2(2.4, 1.5); float g = fbm(p.xy * 1.3) * .7 + .3 * fbm(p.xy * 9.); vec3 al = vec3(.46, .40, .42) * (.6 + .6 * g); if (min(e.x, e.y) < .008) al *= .35; vec2 b = abs(abs(fract(q) - .5) * vec2(2.4, 1.5) - vec2(.85, .5)); if (length(b) < .022) al *= .25; put(h, t, vec3(0, 0, 1), al, .85, .01); }
  for (int i = 0; i < 12; i++) { vec3 c, b; if (i < 2) { c = vec3(i == 0 ? -.20 : .20, .225, .19); b = vec3(.018, .225, .018); } else if (i < 4) { c = vec3(i == 2 ? -.20 : .20, .48, -.20); b = vec3(.018, .48, .016); } else if (i == 4) { c = vec3(0, .455, 0); b = vec3(.225, .015, .22); } else if (i == 5) { c = vec3(0, .90, -.20); b = vec3(.19, .045, .012); } else if (i == 6) { c = vec3(0, .70, -.20); b = vec3(.19, .025, .010); } else if (i < 9) { c = vec3(i == 7 ? -.2 : .2, .20, 0); b = vec3(.010, .013, .18); } else { c = vec3(float(i - 10) * .1, .79, -.20); b = vec3(.012, .09, .007); }
    if (box(ro, rd, c, b, h.t, t, n)) { p = ro + rd * t; put(h, t, n, vec3(.26, .11, .042) * (.6 + .7 * vn(vec2(p.x * 12. + p.z * 9., p.y * 70.))), .32, .05); } }
  if (sh && P[0] > .001 && ro.z < 2. && h.t > .5) { vec3 c = vec3(0, .75, .1); float b = dot(c - ro, rd); if (b > .0 && length(ro + rd * b - c) < .85) { float u = max(b - .9, .01); for (int i = 0; i < 44; i++) { float d = man(ro + rd * u); if (d < .004) { if (rnd() < P[0]) { put(h, u, vec3(0, 1, 0), vec3(0), 1., 0.); } return; } u += d; if (u > b + .9) break; } } }
}"""


class Shot:
    def __init__(self, w, h, a):
        self.a = a; self.s = gl.Scene(SRC, w, h); self.look = dict(exposure=1.15, vignette=.48, grain_=.028, bloom=.12, halation=.04)

    def cam(self, t):
        k = float(ease(t / self.a["dur"])); return dict(pos=np.array([-.9 + .35 * k, 1.35 - .15 * k, 4.6 - .9 * k]) + drift(t, .006, 4), at=[1.05, 1.02, -1.3], fov=38, focus=4.8 - .8 * k, ap=.010, roll=0)

    def frame(self, t, dt, spp, n):
        a = self.a; f = lambda u: [float(ease((u - a["come"]) / 1.1)) * (1 - float(ease((u - a.get("go", 99)) / .5)))]
        x = self.s.render(self.cam, t, dt, spp, [((-2.7, 1.12, 2.6), .045, (62, 51, 37), (3.45, -.10, -3.9), .885), ((3.5, 3.6, 2.5), .8, (1.1, 1.4, 2.0), None, -1)], p=f, seed=n)
        return gl.lamp_at(x, self.cam(t), *a["lamp"], 0, 1.).astype("f4")
