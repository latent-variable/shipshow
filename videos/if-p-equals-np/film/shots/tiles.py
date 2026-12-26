"""Fourteen small squares of card, numbers up. They turn over one at a time. args: rows, turns (when each goes)"""
import numpy as np
from kit import gl, typeset
from kit.look import drift, ease
from kit.riso import Layer

SRC = """
#define BOUNCES 2
uniform sampler2D at; uniform vec4 T[16];
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) { float t; vec3 n;
  for (int i = 0; i < 16; i++) { vec4 q = T[i]; if (q.w < -9.) continue; vec3 c = vec3(q.x, .035 + q.z, q.y); vec3 o = ro - c; float bb = dot(o, rd), cc = dot(o, o) - .11; if (bb * bb < cc) continue;
    float a = q.w, cs = cos(a), sn = sin(a); vec3 d = rd; o.yz = vec2(cs * o.y + sn * o.z, -sn * o.y + cs * o.z); d.yz = vec2(cs * d.y + sn * d.z, -sn * d.y + cs * d.z);
    if (box(o, d, vec3(0), vec3(.205, .012, .235), h.t, t, n)) { vec3 p = o + d * t; vec3 al = vec3(.62, .57, .45) * (.8 + .3 * vn(p.xz * 9. + float(i))); 
      if (abs(n.y) > .5) { bool up = n.y > 0.; vec2 uv = vec2(p.x / .41 + .5, (up ? p.z : -p.z) / .47 + .5); uv = (vec2(float(i), up ? 0. : 1.) + clamp(uv, .01, .99)) / vec2(16., 2.); float k = textureLod(at, uv, max(0., log2(t * .9))).r; al = mix(al * (up ? vec3(.86, .88, .86) : vec3(1.08, 1.05, .98)), up ? vec3(.05) : vec3(.05, .06, .14), k); }
      vec3 m = n; m.yz = vec2(cs * n.y - sn * n.z, sn * n.y + cs * n.z); put(h, t, m, al, .75, .02); } }
  t = -ro.y / rd.y; if (t > 1e-4 && t < h.t) { vec3 p = ro + rd * t; put(h, t, normalize(vec3((vn(p.xz * 160.) - .5) * .2, 1., (vn(p.xz * 160. + 5.) - .5) * .2)), vec3(.020, .034, .030) * (.7 + .6 * fbm(p.xz * 3.)), .9, .01); } }"""


class Shot:
    def __init__(self, w, h, a):
        self.a = a; r = np.random.default_rng(1699); L = Layer(4096, 588); u = 1080 / 588; W = 256 * u; self.at = []; k = 0
        for j, s in enumerate(a["rows"]):
            for i, c in enumerate(s):
                L.text(a["front"][j][i] if "front" in a else str(r.integers(10)), "typed", 370, (k + .5) * W, 270, "mm").text(c, "print", 380, (k + .5) * W, 810, "mm"); self.at.append(((i - (len(s) - 1) / 2) * .47 + r.normal(0, .008), (j - (len(a["rows"]) - 1) / 2) * .56 + r.normal(0, .008))); k += 1
        self.s = gl.Scene(SRC, w, h, dict(at=(typeset.ink(L.f(), 3, .25, 1., 1.6) * 255).astype("u1"))); self.look = dict(exposure=1.45, vignette=.6, grain_=.030, halation=.05, tint=(1.02, 1., .93))

    def cam(self, t):
        k = t / self.a["dur"]; p = np.array([-.35 + .45 * k, 2.35 - .15 * k, 1.35 - .1 * k]) * self.a.get("near", 1.) + drift(t, .005, 5)
        return dict(pos=p, at=[0, 0, .10], fov=42, focus=float(np.linalg.norm(p)), ap=.02, roll=.02)

    def frame(self, t, dt, spp, n):
        q = []
        for (x, z), t0 in zip(self.at, self.a["turns"]): e = float(ease((t - t0) / .42)); q.append((x, z, .26 * np.sin(np.pi * e), np.pi * e))
        self.s.u("T", q + [(0., 0., 0., -10.)] * (16 - len(q)))
        x = self.s.render(self.cam, t, dt, spp, [((-2.2, 1.9, -1.7), .14, (24, 19, 12.5), None, -1), ((3, 3, 3), 1., (.5, .7, 1.1), None, -1)], seed=n)
        return gl.lamp_at(x, self.cam(t), .93, .12, 0, .8 + .2 * np.cos(2 * np.pi * t / 2.4))
