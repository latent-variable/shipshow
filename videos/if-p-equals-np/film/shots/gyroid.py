"""A part nobody would have drawn: as strong as the solid block, and mostly air. args: dur, lamp"""
import numpy as np
from kit import gl
from kit.look import drift

SRC = """
#define BOUNCES 3
#define SKY(d) (mix(vec3(1.0, .52, .36), vec3(.42, .56, .82), clamp(d.y * 1.3 + .35, 0., 1.)) * .62)
float sd(vec3 p) { float r = length(p.xz), a = atan(p.z, p.x); float w = max(abs(r - 1.05) - .52, abs(p.y) - .34 + .10 * r); vec3 q = p * (10.5 - 2.2 * r); float g = (abs(dot(sin(q), cos(q.yzx))) - .34 - .25 * smoothstep(1.35, 1.55, r) - .25 * smoothstep(.72, .55, r)) / 13.; return max(w, g); }
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) { float c = cos(P[0]), s = sin(P[0]); vec3 o = ro, d = rd; o.xz = vec2(c * o.x + s * o.z, -s * o.x + c * o.z); d.xz = vec2(c * d.x + s * d.z, -s * d.x + c * d.z);
  vec3 n; float t; if (!box(o, d, vec3(0), vec3(1.6, .36, 1.6), 1e4, t, n)) return; bool ins = all(lessThan(abs(o), vec3(1.6, .36, 1.6))); float u = ins ? 2e-3 : t + 1e-3;
  for (int i = 0; i < 110; i++) { vec3 p = o + d * u; if (u > h.t || abs(p.y) > .37 || abs(p.x) > 1.62 || abs(p.z) > 1.62) return; float k = sd(p); if (k < 6e-4) { vec2 e = vec2(7e-4, 0); vec3 m = normalize(vec3(sd(p + e.xyy) - sd(p - e.xyy), sd(p + e.yxy) - sd(p - e.yxy), sd(p + e.yyx) - sd(p - e.yyx))); m.xz = vec2(c * m.x - s * m.z, s * m.x + c * m.z);
      put(h, u, m, mix(vec3(.86, .80, .74), vec3(.95, .62, .50), smoothstep(.5, 1.5, length(p.xz))), .30, .06); return; } u += k * .85; }
}"""


class Shot:
    def __init__(self, w, h, a):
        self.a = a; self.s = gl.Scene(SRC, w, h); self.look = dict(exposure=1.05, vignette=.28, grain_=.018, bloom=.10, halation=.05)

    def cam(self, t):
        k = t / self.a["dur"]; return dict(pos=np.array([.55 - .5 * k, .95 + .35 * k, 1.75 + .55 * k]) + drift(t, .004, 2), at=[.12 - .12 * k, -.05, .25 - .2 * k], fov=40, focus=1.35 + .5 * k, ap=.018, roll=.10)

    def frame(self, t, dt, spp, n):
        x = self.s.render(self.cam, t, dt, spp, [((-3.4, 3.6, -1.6), .5, (72, 46, 26), None, -1), ((3.5, 2.4, 3), 1.2, (8, 12, 20), None, -1)], p=lambda u: [.35 * u], seed=n)
        return gl.lamp_at(x, self.cam(t), *self.a["lamp"], 0, 1.3)
