"""Two hundred thousand dollars, pushed across a table: twenty bundles. args: push [from, to], dur, lamp"""
import numpy as np
from kit import gl
from kit.look import drift, ease

SRC = """
#define BOUNCES 3
void note(vec2 u, inout vec3 al) { vec2 e = min(u, 1. - u) * vec2(1.56, .66); float m = min(e.x, e.y); vec3 ink = vec3(.10, .17, .12); float w = .5 + .5 * sin(u.x * 150. + 9. * sin(u.y * 22.)); al = vec3(.42, .52, .38); if (m > .035) al = mix(al, ink, .22 + .45 * w); if (abs(m - .035) < .006) al = ink; vec2 c = (u - .5) * vec2(1.56, .66); float r = length(c * vec2(1., 1.)); if (r < .235) al = mix(vec3(.42, .52, .38), ink, .25 + .35 * step(.5, fract(r * 22.))); if (r < .13) al = vec3(.60, .64, .50); for (int s = -1; s < 2; s += 2) { float q = length(c - vec2(.56 * float(s), 0.)); if (q < .10) al = mix(vec3(.6, .64, .5), ink, step(.5, fract(q * 26. + atan(c.y, c.x - .56 * float(s)) * 1.6))); } }
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) { float t; vec3 n; vec3 p;
  t = -ro.y / rd.y; if (t > 1e-4 && t < h.t) { p = ro + rd * t; float f = vn(p.xz * 260.) * .6 + .4 * vn(p.xz * 110.); vec3 al = vec3(.014, .115, .058) * (.65 + .7 * f) * (.85 + .3 * fbm(p.xz * 2.)); float ln = min(abs(p.x + 1.15), abs(length(p.xz - vec2(-6.2, 0.)) - 8.0)); if (ln < .022) al = mix(al, vec3(.62, .52, .22), .75); put(h, t, normalize(vec3((f - .5) * .5, 1, (vn(p.xz * 240. + 7.) - .5) * .5)), al, .95, 0.); }
  float X = P[0]; vec3 bo = vec3(X, .45, 0); if (box(ro, rd, bo, vec3(1.75, .50, 1.05), 1e4, t, n)) for (int i = 0; i < 20; i++) { int l = i / 4, q = i % 4; vec2 g = vec2(q % 2, q / 2); float a = (h1(float(i) * 3.3) - .5) * .13; vec3 c = vec3(X + (g.x - .5) * 1.62 + (h1(float(i)) - .5) * .06, .0855 + float(l) * .171, (g.y - .5) * .74 + (h1(float(i) + 40.) - .5) * .05); vec3 o = ro - c, d = rd; float cs = cos(a), sn = sin(a); o.xz = vec2(cs * o.x + sn * o.z, -sn * o.x + cs * o.z); d.xz = vec2(cs * d.x + sn * d.z, -sn * d.x + cs * d.z);
      if (box(o, d, vec3(0), vec3(.78, .085, .33), h.t, t, n)) { p = o + d * t; vec3 al; if (abs(n.y) > .5) note(vec2(p.x / 1.56 + .5, p.z / .66 + .5), al); else al = vec3(.60, .62, .52) * (.35 + .75 * vn(vec2(p.y * 420., (p.x + p.z) * 3. + float(i)))); put(h, t, vec3(cs * n.x - sn * n.z, n.y, sn * n.x + cs * n.z), al, .8, .02); } if (box(o, d, vec3(0), vec3(.13, .0875, .3325), h.t, t, n)) { p = o + d * t; vec3 al = vec3(.72, .60, .36) * (.9 + .15 * vn(p.xz * 60.)); if (abs(abs(p.x) - .11) < .008) al = vec3(.45, .22, .05); put(h, t, vec3(cs * n.x - sn * n.z, n.y, sn * n.x + cs * n.z), al, .7, .02); } }
  { float RX = X + 1.72 + P[1]; if (box(ro, rd, vec3(RX, .13, 0), vec3(.035, .13, 1.0), h.t, t, n)) put(h, t, n, vec3(.10, .035, .015), .22, .05); vec3 o = ro - vec3(RX, .20, 0), d = rd; float c = cos(.14), s = sin(.14); o.xy = vec2(c * o.x + s * o.y, -s * o.x + c * o.y); d.xy = vec2(c * d.x + s * d.y, -s * d.x + c * d.y); if (box(o, d, vec3(4., 0, 0), vec3(4., .032, .032), h.t, t, n)) put(h, t, vec3(c * n.x - s * n.y, s * n.x + c * n.y, n.z), vec3(.20, .085, .03), .25, .05); }
}"""


class Shot:
    def __init__(self, w, h, a):
        self.a = a; self.s = gl.Scene(SRC, w, h); self.look = dict(exposure=1.15, vignette=.50, grain_=.026, bloom=.10, halation=.04)

    def x(self, t):
        a, b = self.a["push"]; k = np.clip((t - a) / (b - a), 0, 1); return 4.3 - 4.3 * float(1 - (1 - k) ** 2.4)

    def cam(self, t):
        k = t / self.a["dur"]; return dict(pos=np.array([-3.5 + .35 * k, 2.15 - .25 * k, 3.6 - .2 * k]) + drift(t, .006, 8), at=[.20, .34, 0], fov=39, focus=4.6, ap=.030, roll=.05)

    def frame(self, t, dt, spp, n):
        b = self.a["push"][1]; x = self.s.render(self.cam, t, dt, spp, [((-.3, 4.0, .1), .28, (46, 38, 26), (.05, -1, 0), .62), ((-5.5, 2.2, 1.5), .6, (17, 14, 10), None, -1), ((-1.5, 1.6, 6), .8, (9, 8, 6.5), None, -1)], p=lambda u: [self.x(u), .8 * float(ease((u - b - .12) / .5))], seed=n); return gl.lamp_at(x, self.cam(t), *self.a["lamp"], 0, 1.).astype("f4")
