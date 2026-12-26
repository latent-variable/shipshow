"""A smoke detector on a ceiling, seen from the bed. Its light says everything is fine. args: dur, lamp unused: the light is the detector's own"""
import numpy as np
from kit import gl
from kit.look import drift

SRC = """
#define BOUNCES 3
float sd(vec3 p) { float r = length(p.xz); vec2 d = abs(vec2(r, p.y + .035)) - vec2(.46, .035); float a = length(max(d, 0.)) + min(max(d.x, d.y), 0.) - .012; float y = -p.y; vec2 e = vec2(r - (.40 - .10 * smoothstep(.07, .22, y)), y - .20); float b = max(max(e.x, e.y), -y) - .012; float g = abs(fract(atan(p.z, p.x) / 6.2831853 * 26.) - .5); float slot = max(max(.10 - y, y - .165), (g - .33) * .06); slot = max(slot, .27 - r); b = max(b, -slot); float c = length(vec2(r - .115, y - .215)) - .012; float btn = max(r - .105, abs(y - .205) - .018) - .004; return min(min(a, b), min(btn, max(c, -1.))); }
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) { float t = -ro.y / rd.y; if (t > 1e-4 && t < h.t) { vec3 p = ro + rd * t; vec2 q = p.xz * 34.; vec3 n = normalize(vec3((vn(q) - vn(q + vec2(.6, 0))) * .30, -1., (vn(q) - vn(q + vec2(0, .6))) * .30)); put(h, t, n, vec3(.76, .73, .66), .95, .0); }
  float u = 1e-3, t0; vec3 n0; if (!box(ro, rd, vec3(0, -.12, 0), vec3(.50, .13, .50), 1e4, t0, n0)) return; if (!all(lessThan(abs(ro - vec3(0, -.12, 0)), vec3(.50, .13, .50)))) u = t0;
  for (int i = 0; i < 90; i++) { vec3 p = ro + rd * u; if (u > h.t || length(p.xz) > .75 || p.y < -.30) return; float d = sd(p); if (d < 5e-4) { vec2 e = vec2(8e-4, 0); vec3 n = normalize(vec3(sd(p + e.xyy) - sd(p - e.xyy), sd(p + e.yxy) - sd(p - e.yxy), sd(p + e.yyx) - sd(p - e.yyx))); put(h, u, n, vec3(.80, .77, .68), .35, .045); return; } u += d * .7; } }"""


class Shot:
    def __init__(self, w, h, a):
        self.a = a; self.s = gl.Scene(SRC, w, h); self.look = dict(exposure=1.02, vignette=.42, grain_=.022, bloom=.06, halation=.05)

    def cam(self, t):
        k = t / self.a["dur"]; return dict(pos=np.array([.95 - .06 * k, -1.75 + .10 * k, 1.35 - .08 * k]) + drift(t, .004, 5), at=[-.22, -.04, -.10], fov=40, focus=2.35, ap=.010, roll=.35)

    def frame(self, t, dt, spp, n):
        x = self.s.render(self.cam, t, dt, spp, [((-3.4, -1.1, -.6), .35, (21, 17.5, 13.5), None, -1), ((2.6, -2.4, 3.0), .9, (6.0, 7.4, 9.4), None, -1)], seed=n); u = (t - .9) % 2.4; on = float(np.exp(-max(0, u - .16) / .10)) if t > .9 else 0.; return gl.lamp(x, dict(self.cam(t), ap=0), (.20, -.222, .13), .10 + 1.5 * on, core=3.2)
