"""A museum case, properly lit, with nothing in it. args: dur, lamp"""
import numpy as np
from kit import gl, typeset
from kit.look import drift

SRC = """
#define BOUNCES 3
uniform sampler2D card;
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) { float t; vec3 n; vec3 p;
  t = -ro.y / rd.y; if (t > 1e-4 && t < h.t) { p = ro + rd * t; float g = vn(vec2(p.x * 3., p.z * 60.)); float b = fract(p.x / .16); put(h, t, vec3(0, 1, 0), vec3(.20, .105, .055) * (.7 + .5 * g) * (b < .02 ? .3 : 1.), .22, .05); }
  t = (-2.1 - ro.z) / rd.z; if (t > 1e-4 && t < h.t) { p = ro + rd * t; put(h, t, vec3(0, 0, 1), vec3(.26, .10, .19) * (.9 + .2 * fbm(p.xy * 3.)), .9, .01); }
  if (box(ro, rd, vec3(0, .48, 0), vec3(.42, .48, .42), h.t, t, n)) { p = ro + rd * t; vec3 al = vec3(.46, .44, .41); vec2 u = vec2(p.x / .62 + .5, 1. - (p.y - .56) / .27); if (n.z > .5 && u.x > 0. && u.x < 1. && u.y > 0. && u.y < 1.) al = vec3(.82, .79, .70) * (1. - .95 * textureLod(card, u, 0.).r); put(h, t, n, al, .6, .03); }
  if (box(ro, rd, vec3(0, .985, 0), vec3(.34, .025, .34), h.t, t, n)) { p = ro + rd * t; float d = length(p.xz); vec3 al = vec3(.40, .37, .31) * (.8 + .4 * vn(p.xz * 180.)); if (n.y > .5) al *= mix(.55, 1., smoothstep(.10, .13, d)) ; put(h, t, n, al, .95, .0); }
  for (int i = 0; i < 12; i++) { int k = i / 4; float a = (i % 2 == 0) ? -1. : 1., b = (i / 2 % 2 == 0) ? -1. : 1.; vec3 c, e; float W = .40, y0 = .965, y1 = 1.765; if (k == 0) { c = vec3(a * W, (y0 + y1) * .5, b * W); e = vec3(.0045, (y1 - y0) * .5, .0045); } else if (k == 1) { c = vec3(0, a < 0. ? y0 : y1, b * W); e = vec3(W, .0045, .0045); } else { c = vec3(b * W, a < 0. ? y0 : y1, 0); e = vec3(.0045, .0045, W); }
    if (box(ro, rd, c, e, h.t, t, n)) { put(h, t, n, vec3(.80, .90, .88), .18, .05); h.metal = true; } }
}"""


class Shot:
    def __init__(self, w, h, a):
        self.a = a; self.s = gl.Scene(SRC, w, h, dict(card=typeset.mask(1024, 452, [("No example given.", "print", 118, 512, 226, "mm")]))); self.look = dict(exposure=1.2, vignette=.5, grain_=.026, bloom=.10, halation=.03)

    def cam(self, t):
        k = t / self.a["dur"]; return dict(pos=np.array([1.05 - .4 * k, 1.36, 2.55 - .12 * k]) + drift(t, .005, 3), at=[.0, 1.10, 0], fov=34, focus=2.9, ap=.012, roll=.0)

    def frame(self, t, dt, spp, n):
        x = self.s.render(self.cam, t, dt, spp, [((.25, 3.6, .5), .10, (62, 52, 38), (-.07, -1, -.14), .955), ((-3, 2.6, 3), .8, (5.4, 6.2, 7.4), None, -1), ((2.4, 1.8, 2.6), .5, (3.0, 2.6, 2.4), None, -1)], seed=n); return gl.lamp_at(x, self.cam(t), *self.a["lamp"], 0, 1.)
