"""A third lock, with no keyhole and no seam. It comes together by itself. Very still. args: shut (it meets), dur, lamp"""
import numpy as np
from kit import gl
from kit.look import drift, ease

SRC = """
#define BOUNCES 4
#define SKY(d) (vec3(.62, .72, .84) * (.05 + .95 * smoothstep(-.15, .9, d.y)) * .55 + vec3(1., .97, .92) * 2.6 * smoothstep(.32, .36, d.x * -.8 + d.y * .3) * smoothstep(.95, .90, d.x * -.8 + d.y * .3) * smoothstep(-.05, .25, d.y) + vec3(.7, .85, 1.) * 1.1 * smoothstep(.72, .76, d.x) * smoothstep(.0, .3, d.y))
float smin(float a, float b, float k) { float h = clamp(.5 + .5 * (b - a) / k, 0., 1.); return mix(b, a, h) - k * h * (1. - h); }
float map(vec3 p) { vec3 q = abs(p) - vec3(.60, .47, .27) + .19; float b = length(max(q, 0.)) + min(max(q.x, max(q.y, q.z)), 0.) - .19; vec3 s = p - vec3(0, .66 + P[0], 0); float a = s.y > 0. ? length(vec2(length(s.xy) - .36, s.z)) - .088 : max(length(vec2(abs(s.x) - .36, s.z)) - .088, -s.y - (s.x < 0. ? .70 : .30)); return smin(b, a, .003 + .035 * P[1]); }
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) { float t = (-.47 - ro.y) / rd.y; if (t > 1e-4 && t < h.t) { vec3 p = ro + rd * t; float f = exp(-dot(p.xz, p.xz) * .055); put(h, t, vec3(0, 1, 0), vec3(.42, .47, .53) * (.06 + .60 * f) * smoothstep(-5., -1., p.z), .16, .05); }
  t = (-5. - ro.z) / rd.z; if (t > 1e-4 && t < h.t) { vec3 p = ro + rd * t; put(h, t, vec3(0, 0, 1), vec3(0), 1., 0.); h.emi = vec3(.045, .060, .080) * (.35 + 1.5 * exp(-dot(p.xy - vec2(0, .3), p.xy - vec2(0, .3)) * .16)); }
  vec3 c = vec3(0, .35, 0); float b = dot(c - ro, rd); vec3 e = ro + rd * b - c; float q = 1.96 - dot(e, e); if (q < 0.) return; float u = max(b - sqrt(q), 1e-3), z = b + sqrt(q);
  for (int i = 0; i < 130; i++) { if (u > min(h.t, z)) return; vec3 p = ro + rd * u; float d = map(p); if (d < .0006) { vec2 k = vec2(.0012, 0); vec3 n = normalize(vec3(map(p + k.xyy) - map(p - k.xyy), map(p + k.yxy) - map(p - k.yxy), map(p + k.yyx) - map(p - k.yyx))); put(h, u, n, vec3(.80, .84, .88), .09, .05); h.metal = true; return; } u += d * .75; } }"""


class Shot:
    def __init__(self, w, h, a):
        self.a = a; self.s = gl.Scene(SRC, w, h); self.look = dict(exposure=1.05, vignette=.40, grain_=.018, bloom=.12, halation=.02, tint=(.98, 1., 1.03))

    def cam(self, t):
        k = t / self.a["dur"]; return dict(pos=np.array([.10, .62, 4.35 - .16 * k]) + drift(t, .002, 6), at=[.0, .40, 0], fov=33, focus=4.0, ap=.010, roll=0)

    def frame(self, t, dt, spp, n):
        s = self.a["shut"]; f = lambda u: [.34 * (1 - float(ease((u - s + 1.5) / 1.5))), float(ease((u - s + .06) / .5))]
        x = self.s.render(self.cam, t, dt, spp, [((-2.6, 3.6, 2.4), .8, (26, 25, 24), None, -1)], p=f, seed=n); return gl.lamp_at(x, self.cam(t), *self.a["lamp"], 0, 1.).astype("f4")
