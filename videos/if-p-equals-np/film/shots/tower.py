"""35,000 sheets in one pile, at a tenth of a millimetre each, is three and a half metres. A chair for scale. args: dur, dim, lamp"""
import numpy as np
from kit import gl
from kit.look import drift, ease

SRC = """
#define BOUNCES 3
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) { float t; vec3 n; vec3 bg = vec3(.34, .43, .37);
  t = -ro.y / rd.y; if (t > 1e-4 && t < h.t && ro.z + rd.z * t > -1.2) { vec3 p = ro + rd * t; put(h, t, vec3(0, 1, 0), bg * (.92 + .12 * fbm(p.xz * 3.)), .7, .02); }
  { vec3 o = ro - vec3(0, 1.2, -1.2); float a = dot(rd.yz, rd.yz), b = dot(o.yz, rd.yz), c = dot(o.yz, o.yz) - 1.44, d = b * b - a * c; if (d > 0.) { t = (-b + sqrt(d)) / a; vec3 p = o + rd * t; if (t > 1e-4 && t < h.t && p.y < 0. && p.z < 0.) put(h, t, vec3(0, -p.yz / 1.2), bg, .8, .01); } }
  t = (-2.4 - ro.z) / rd.z; if (t > 1e-4 && t < h.t && ro.y + rd.y * t > 1.2) put(h, t, vec3(0, 0, 1), bg, .8, .01);
  for (int i = 0; i < 14; i++) { float f = float(i); float a = (h1(f * 3.1) - .5) * .10, c = cos(a), s = sin(a); vec3 q = vec3(.55 + (h1(f) - .5) * .05, .125 + .25 * f, -.2 + (h1(f * 1.7) - .5) * .05); vec3 o = ro - q, d = rd; o.xz = vec2(c * o.x + s * o.z, -s * o.x + c * o.z); d.xz = vec2(c * d.x + s * d.z, -s * d.x + c * d.z);
    if (box(o, d, vec3(0), vec3(.21, .1245, .15), h.t, t, n)) { vec3 p = o + d * t; float e = vn(vec2(p.y * 700., (abs(n.x) > .5 ? p.z : p.x) * 3. + f)), g = vn(vec2(p.y * 90., f)); vec3 al = vec3(.80, .74, .60) * (abs(n.y) > .5 ? 1. : .45 + .45 * e + .25 * g); put(h, t, vec3(c * n.x - s * n.z, n.y, s * n.x + c * n.z), al, .85, .01); } }
  vec3 w = vec3(.10, .035, .016); vec3 C = vec3(-.62, 0, .05);
  for (int i = 0; i < 9; i++) { vec3 c, b; if (i < 2) { c = vec3(i == 0 ? -.19 : .19, .22, .19); b = vec3(.019, .22, .019); } else if (i < 4) { c = vec3(i == 2 ? -.19 : .19, .45, -.19); b = vec3(.019, .45, .019); } else if (i == 4) { c = vec3(0, .45, 0); b = vec3(.215, .014, .215); } else if (i == 5) { c = vec3(0, .86, -.19); b = vec3(.18, .035, .012); } else { c = vec3(float(i - 7) * .10, .65, -.19); b = vec3(.013, .19, .008); }
    if (box(ro, rd, C + c, b, h.t, t, n)) { vec3 p = ro + rd * t; put(h, t, n, w * (.6 + .8 * vn(vec2(p.x * 9., p.y * 60.))), .35, .05); } }
}"""


class Shot:
    def __init__(self, w, h, a):
        self.a = a; self.s = gl.Scene(SRC, w, h); self.look = dict(exposure=1.0, vignette=.35, grain_=.024, halation=.02, bloom=.03, tint=(.98, 1., .98))

    def cam(self, t):
        k = float(ease(t / (self.a["dur"] * .75))); p = np.array([-.10, .62 + .75 * k, 3.6 + 3.3 * k]) + drift(t, .006, 3); return dict(pos=p, at=[.02 + .05 * k, .62 + 1.12 * k, -.2], fov=36, focus=3.8 + 3.1 * k, ap=.012, roll=0)

    def frame(self, t, dt, spp, n):
        f = 1 - .94 * float(ease((t - self.a["dim"]) / 1.4)); x = self.s.render(self.cam, t, dt, spp, [((-3.6, 5.2, 3.2), .55, (62 * f, 60 * f, 52 * f), None, -1), ((4, 3, 5), 1.4, (17 * f, 19 * f, 21 * f), None, -1)], seed=n)
        return gl.lamp_at(x, self.cam(t), *self.a.get("lamp", (.16, .86)), 0, 2.2)
