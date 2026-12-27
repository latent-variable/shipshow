"""Noon. The newest kind of lock, on a yellow wall in hard sun. Nothing touches it, and it opens. args: go, dur, lamp"""
import numpy as np
from kit import gl
from kit.look import drift, ease
from kit.riso import spring

SRC = """
#define BOUNCES 3
#define SKY(d) (mix(vec3(.55, .68, .85), vec3(.05, .16, .45), clamp(d.y * .8 + .35, 0., 1.)) * .95)
float rb(vec3 p, vec3 b, float r) { vec3 q = abs(p) - b + r; return length(max(q, 0.)) + min(max(q.x, max(q.y, q.z)), 0.) - r; }
float hexd(vec2 p) { p = abs(p); return max(p.x * .866 + p.y * .5, p.y); }
float shk(vec3 p) { p.y -= P[0]; p.x += .30; float c = cos(P[1]), s = sin(P[1]); p.xz = vec2(c * p.x - s * p.z, s * p.x + c * p.z); p.x -= .30; float d; vec3 q = p - vec3(0, .92, 0); if (q.y > 0.) d = length(vec2(length(q.xy) - .30, q.z)) - .078; else { float l = q.x < 0. ? .85 : .58 ; d = length(vec2(abs(q.x) - .30, q.z)) - .078; d = max(d, -q.y - l); } return d; }
float map(vec3 p, out int m) { float b = rb(p, vec3(.52, .46, .17), .11); b = max(b, -(rb(p - vec3(0, -.05, .17), vec3(.40, .29, .012), .01))); float d = b; m = 0; float k = shk(p); if (k < d) { d = k; m = 1; } return d; }
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) { float t = (-.42 - ro.z) / rd.z; if (t > 1e-4 && t < h.t) { vec3 p = ro + rd * t; float g = fbm(p.xy * 6.); vec2 q = p.xy * vec2(1., 1.); put(h, t, normalize(vec3((vn(p.xy * 50.) - .5) * .25, (vn(p.xy * 50. + 7.) - .5) * .25, 1)), vec3(1.0, .62, .055) * (.86 + .2 * g), .9, .01); }
  { float tt; vec3 n; if (box(ro, rd, vec3(0, 1.10, -.30), vec3(.10, .10, .14), h.t, tt, n)) put(h, tt, n, vec3(.30, .32, .34), .4, .05); }
  float a, z; vec3 n; float u = .0; { vec3 c = vec3(0, .5, 0); float b = dot(c - ro, rd); vec3 e = ro + rd * b - c; float q = 1.9 - dot(e, e); if (q < 0.) return; u = max(b - sqrt(q), 1e-3); a = b + sqrt(q); } int m;
  for (int i = 0; i < 110; i++) { if (u > min(h.t, a)) return; vec3 p = ro + rd * u; float d = map(p, m); if (d < .0008) { vec2 e = vec2(.0012, 0); int z; vec3 n = normalize(vec3(map(p + e.xyy, z) - map(p - e.xyy, z), map(p + e.yxy, z) - map(p - e.yxy, z), map(p + e.yyx, z) - map(p - e.yyx, z)));
      if (m == 1) { put(h, u, n, vec3(.70, .72, .75), .08, .05); h.metal = true; } else { put(h, u, n, vec3(.20, .22, .25), .26, .05); h.metal = true; vec2 q = p.xy - vec2(0, -.05); if (p.z > .15 && abs(q.x) < .395 && abs(q.y) < .285) { h.metal = false; h.alb = vec3(.012, .016, .024); h.rough = .10; h.spec = .05; vec2 g = mat2(1., 0., -.42, 1.) * q / .078; vec2 f = fract(g) - .5; vec2 id = floor(g); float r = length(f * vec2(1, 1)); float w = h1(id + 3.); float on = P[2]; float pulse = .55 + .45 * sin(tm * 3. + w * 6.28 + id.x * .7); if (r < .17) h.emi = mix(vec3(.05, .85, .80), vec3(1.0, .10, .03), on * 0.) * (.5 + 1.8 * pulse * step(.45, w)) * (1. - on); vec2 l = abs(f); if (min(l.x, l.y) < .018 && r > .17) h.emi = vec3(.04, .42, .42) * .35 * (1. - on); } }
      return; } u += d * .8; }
}"""


class Shot:
    def __init__(self, w, h, a):
        self.a = a; self.s = gl.Scene(SRC, w, h); self.look = dict(exposure=1.0, vignette=.22, grain_=.018, bloom=.08, halation=.03)

    def cam(self, t):
        k = float(ease(t / self.a["dur"])); return dict(pos=np.array([1.05 - .55 * k, .30 + .16 * k, 3.75 - .35 * k]) + drift(t, .005, 5), at=[.10 - .06 * k, .57, 0], fov=36, focus=3.3, ap=.006, roll=-.05)

    def frame(self, t, dt, spp, n):
        g = self.a["go"]; p = lambda u: [0.36 * spring(u - g, .10, 2.2), 2.3 * float(ease((u - g - .16) / .75)) + (.12 * np.sin((u - g - .91) * 8) * np.exp(-(u - g - .91) * 3) if u > g + .91 else 0), float(ease((u - g + .02) / .10))]
        x = self.s.render(self.cam, t, dt, spp, [((-7, 14, 9), .32, (1150, 1060, 900), None, -1)], p=p, seed=n)
        return gl.lamp(x, self.cam(t), self.a["lamp"], 1.).astype("f4")
