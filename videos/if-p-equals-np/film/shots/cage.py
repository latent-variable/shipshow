"""Fifteen billion dollars, in custody: a wire room, and one envelope on its floor. args: dur, lamp, empty (only the clean place where it lay)"""
import numpy as np
from kit import gl, typeset
from kit.look import drift

SRC = """
#define BOUNCES 2
uniform sampler2D env;
bool wire(vec2 q) { vec2 g = abs(fract(q / .19) - .5) * .19; return max(g.x, g.y) > .19 * .5 - .0085; }
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) { float t; vec3 n; vec3 p;
  t = -ro.y / rd.y; if (t > 1e-4 && t < h.t) { p = ro + rd * t; put(h, t, vec3(0, 1, 0), vec3(.150, .165, .175) * (.82 + .26 * fbm(p.xz * 2.5) + .10 * vn(p.xz * 60.)), .42, .035); }
  t = (-2.6 - ro.z) / rd.z; if (t > 1e-4 && t < h.t) { p = ro + rd * t; put(h, t, vec3(0, 0, 1), vec3(.50, .53, .40) * (p.y < 1.2 ? .62 : 1.) * (.93 + .12 * fbm(p.xy * 2.)), .8, .02); }
  for (int i = 0; i < 2; i++) { float z = i == 0 ? 1.35 : -1.35; t = (z - ro.z) / rd.z; if (t > 1e-4 && t < h.t) { p = ro + rd * t; if (p.y > 0. && p.y < 2.6 && abs(p.x) < 2.2 && wire(p.xy)) put(h, t, vec3(0, 0, -sign(rd.z)), vec3(.34, .35, .34), .4, .05); } }
  for (int i = 0; i < 2; i++) { float x = i == 0 ? 2.2 : -2.2; t = (x - ro.x) / rd.x; if (t > 1e-4 && t < h.t) { p = ro + rd * t; if (p.y > 0. && p.y < 2.6 && abs(p.z) < 1.35 && wire(p.zy)) put(h, t, vec3(-sign(rd.x), 0, 0), vec3(.34, .35, .34), .4, .05); } }
  for (int i = 0; i < 4; i++) { vec3 c = vec3(i % 2 == 0 ? -2.2 : 2.2, 1.3, i < 2 ? -1.35 : 1.35); if (box(ro, rd, c, vec3(.028, 1.3, .028), h.t, t, n)) put(h, t, n, vec3(.30, .31, .30), .4, .05); }
  float a = .22, ca = cos(a), sa = sin(a); vec3 o = ro - vec3(0, .012, .15); vec3 q = vec3(ca * o.x - sa * o.z, o.y, sa * o.x + ca * o.z), d = vec3(ca * rd.x - sa * rd.z, rd.y, sa * rd.x + ca * rd.z);
  if (box(q, d, vec3(0), vec3(.40, .012, .25), h.t, t, n)) { p = q + d * t; vec2 u = vec2(p.x / .80 + .5, p.z / .50 + .5); vec3 al = vec3(.74, .52, .26) * (.94 + .1 * vn(p.xz * 40.)); if (n.y > .5) { al *= 1. - .93 * textureLod(env, vec2(u.x, u.y), 0.).r; float f = abs(u.y - .13); if (f < .004) al *= .6; } put(h, t, vec3(ca * n.x + sa * n.z, n.y, -sa * n.x + ca * n.z), al, .7, .02); }
}"""

A, B = SRC.index("  if (box(q, d, vec3(0)"), SRC.rindex("}")
GONE = SRC[:A] + "  t = (-.012 - o.y) / rd.y; if (abs(t - h.t) < 2e-3) { p = q + d * t; vec2 e = vec2(.40, .25) - abs(p.xz); h.alb *= 1. + 1.1 * smoothstep(0., .012, min(e.x, e.y)); }\n" + SRC[B:]


class Shot:
    def __init__(self, w, h, a):
        self.a = a; self.s = gl.Scene(GONE if a.get("empty") else SRC, w, h, dict(env=typeset.mask(1600, 1000, [("$15 billion", "print", 270, 800, 520, "mm"), ("approximately", "print", 104, 800, 740, "mm")]))); self.look = dict(exposure=1.1, vignette=.42, grain_=.024, bloom=.08, halation=.03)

    def cam(self, t):
        k = t / self.a["dur"]; k = .92 - .55 * k if self.a.get("empty") else k; return dict(pos=np.array([.55 - .35 * k, 1.75 - .28 * k, 3.35 - 1.65 * k]) + drift(t, .005, 4), at=[0, .10, .12], fov=27, focus=3.45 - 1.5 * k, ap=.030)

    def frame(self, t, dt, spp, n):
        x = self.s.render(self.cam, t, dt, spp, [((-3.6, 4.2, 2.6), .030, (150, 118, 74), (.60, -.70, -.42), .952), ((3, 3, 5), 1.2, (5, 6.5, 9), None, -1)], seed=n); return gl.lamp_at(x, self.cam(t), *self.a["lamp"], 0, 1.2)
