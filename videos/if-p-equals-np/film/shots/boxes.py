"""A wall of safe deposit boxes, and every small door coming open by itself. args: dur, go, lamp"""
import numpy as np
from kit import gl
from kit.look import drift, ease

SRC = """
#define BOUNCES 2
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) { float t; vec3 n;
  t = -ro.z / rd.z; vec3 p = ro + rd * t; vec2 S = vec2(.46, .26);
  if (t > 1e-4 && t < h.t) { vec2 g = p.xy / S, q = (fract(g) - .5) * S; vec2 e = S * .5 - abs(q); if (min(e.x, e.y) < .014) put(h, t, vec3(0, 0, 1), vec3(.16, .21, .18), .30, .05); else { t = (-.35 - ro.z) / rd.z; put(h, t, vec3(0, 0, 1), vec3(.05, .06, .05), .9, 0.); } if (h.spec > 0.) h.metal = true; }
  for (int j = -3; j < 4; j++) for (int i = -4; i < 6; i++) { vec2 c0 = (vec2(float(i), float(j)) + .5) * S; float a = P[0] - (float(i + 4) * .13 + h1(vec2(float(i), float(j))) * .55); float an = 1.9 * smoothstep(0., .8, a) * (.75 + .35 * h1(vec2(float(j), float(i))));
    if (abs(rd.z) > 1e-4) { vec3 z = ro + rd * (-ro.z + .1) / rd.z; if (length(z.xy - c0) > 1.1) continue; }
    float c = cos(an), s = sin(an); vec3 H = vec3(c0.x - S.x * .5 + .016, c0.y, .004), o = ro - H, d = rd; o.xz = vec2(c * o.x + s * o.z, -s * o.x + c * o.z); d.xz = vec2(c * d.x + s * d.z, -s * d.x + c * d.z); float W = S.x * .5 - .017, V = S.y * .5 - .016;
    if (box(o, d, vec3(W, 0, 0), vec3(W, V, .007), h.t, t, n)) { vec3 q = o + d * t; vec3 al = vec3(.20, .30, .25) * (.85 + .3 * vn(vec2(q.x * 4., q.y * 160.))); float r = .34; vec2 k = vec2(q.x - W * 1.62, q.y); if (n.z > .5) { float l = min(length(k - vec2(0, .03)), length(k + vec2(0, .03))); if (l < .015) { al = vec3(.75, .52, .20); r = .2; } if (l < .004) al = vec3(.01); vec2 b = abs(vec2(q.x - W * .62, q.y - .03)); if (b.x < .055 && b.y < .022) { al = vec3(.72, .52, .24); if (vn(vec2(q.x * 210., float(i * 7 + j))) > .55 && b.x < .035 && b.y < .012) al = vec3(.05); } }
      n.xz = vec2(c * n.x - s * n.z, s * n.x + c * n.z); put(h, t, n, al, r, .05); h.metal = true; } }
}"""


class Shot:
    def __init__(self, w, h, a):
        self.a = a; self.s = gl.Scene(SRC, w, h); self.look = dict(exposure=1.25, vignette=.45, grain_=.026, bloom=.08, halation=.03, tint=(.96, 1.03, .98))

    def cam(self, t):
        k = t / self.a["dur"]; return dict(pos=np.array([1.55 - .25 * k, -.42, 1.55 + .15 * k]) + drift(t, .003, 8), at=[.05, .10, 0], fov=44, focus=1.9, ap=.012, roll=-.09)

    def frame(self, t, dt, spp, n):
        x = self.s.render(self.cam, t, dt, spp, [((-1.6, 1.5, 2.0), .35, (26, 29, 24), None, -1), ((2.6, .9, 2.4), .7, (24, 28, 26), None, -1), ((0, -2.2, 2.4), .8, (12, 16, 15), None, -1)], p=lambda u: [u - self.a["go"]], seed=n)
        return gl.lamp_at(x, self.cam(t), *self.a["lamp"], 0, 1.)
