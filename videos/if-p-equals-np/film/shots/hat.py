"""A white hat, on the edge of a steel shelf. Nobody under it. Felt, one hard light, and the lamp a long way behind."""
import numpy as np
from kit import gl
from kit.look import drift

SRC = """
#define BOUNCES 2
float sm(float a, float b, float k) { float h = clamp(.5 + .5 * (b - a) / k, 0., 1.); return mix(b, a, h) - k * h * (1. - h); }
vec2 hat(vec3 p) {                       // distance, part (0 felt, 1 band)
  float an = atan(p.z, p.x), r = length(vec2(p.x, p.z * .86));
  float bend = .17 * pow(abs(p.z) / 1.05, 2.) - .10 * smoothstep(.45, 1.35, p.x) - .10 * smoothstep(.45, 1.35, -p.x);
  float br = length(vec2(max(r - 1.20, 0.), max(abs(p.y - bend) - .010, 0.))) - .013;
  vec3 q = p - vec3(-.02, 0., 0.); float tp = 1. - .15 * smoothstep(.0, .95, q.y); q.xz /= tp;
  float pinch = .17 * smoothstep(.30, .85, q.y) * exp(-pow((q.x - .42) / .30, 2.)); q.z = sign(q.z) * (abs(q.z) + pinch * smoothstep(.0, .3, abs(q.z)));
  float rr = length(vec2(q.x * .86, q.z)) - .60; float top = .86 + .05 * q.x * -1. - .20 * exp(-pow(q.z / .17, 2.)) * smoothstep(-.72, -.2, q.x) * smoothstep(.75, .35, q.x) + .03 * cos(q.x * 2.);
  vec2 w = vec2(rr, q.y - top) + .12; float cr = (min(max(w.x, w.y), 0.) + length(max(w, 0.)) - .12) * .80; cr = max(cr, -p.y - .0);
  float f = sm(cr, br, .05); float band = max(abs(p.y - .125) - .085, abs(rr) - .016) * .9;
  return band < f ? vec2(band, 1) : vec2(f, 0); }
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) {
  float t; vec3 n; vec3 p;
  if (box(ro, rd, vec3(.3, -.430, 0.), vec3(3.4, .30, 1.45), h.t, t, n)) { p = ro + rd * t; float s = fbm(p.xz * vec2(3., 60.)); vec3 a = vec3(.10, .105, .11) * (.7 + .6 * s); float hole = 0.;
    put(h, t, normalize(n + .03 * (vec3(vn(p.xz * 40.), 0., vn(p.xz * 40. + 7.)) - .5)), vec3(.36, .37, .39) * (.6 + .5 * s), .34 + .2 * s, .05); h.metal = true; }
  if (box(ro, rd, vec3(0., .5, 0.), vec3(1.42, .62, 1.42), h.t, t, n)) { t = max(t, .001); if (all(lessThan(abs(ro - vec3(0, .5, 0)), vec3(1.42, .62, 1.42)))) t = .004;
    float t0 = t; for (int i = 0; i < 110; i++) { p = ro + rd * t; vec2 d = hat(p); if (d.x < .0006) { if (t >= h.t) return; vec2 e = vec2(.0025, 0); n = normalize(vec3(hat(p + e.xyy).x - hat(p - e.xyy).x, hat(p + e.yxy).x - hat(p - e.yxy).x, hat(p + e.yyx).x - hat(p - e.yyx).x));
        float fz = vn(p.xz * 170. + p.y * 130.) + vn(p.xy * 260.) - 1.; n = normalize(n + .10 * fz);
        if (d.y > .5) { put(h, t, n, vec3(.012, .012, .014), .38, .05); } else put(h, t, n, vec3(.80, .78, .73) * (.95 + .06 * fz - .10 * smoothstep(.5, .75, fbm(p.xz * 2.5 + 3.))), .85, .02); return; }
      t += d.x * .7; if (t - t0 > 4.2) return; } }
}"""


class Shot:
    def __init__(self, w, h, a):
        self.a = a
        self.s = gl.Scene(SRC, w, h)
        self.look = dict(exposure=1.3, bloom=.05, halation=.05, vignette=.45, grain_=.028, sat=.7, contrast=1.10, lift=(.0008, .0009, .0012))

    def cam(self, t):
        k = t / self.a.get("dur", 4.)
        return dict(pos=np.array([1.75 - .5 * k, .62 + .06 * k, 3.75 - .25 * k]) + drift(t, .010, 21), at=[.50, .36, 0], fov=38, focus=3.35, ap=.05)

    def frame(self, t, dt, spp, n):
        L = [((-3.6, 3.1, 1.9), .20, (62, 61, 58), (3.6, -2.75, -1.9), .90), ((3.8, 1.8, -3.2), .35, (2.6, 3.4, 5.2), None, -1)]
        x = self.s.render(self.cam, t, dt, spp, L, seed=n)
        return gl.lamp(x, self.cam(t), (4.2, 1.9, -11), 1.)
