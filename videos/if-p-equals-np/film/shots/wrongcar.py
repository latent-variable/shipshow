"""Eight in the morning, straight down on a frosted car park. Somebody's long shadow holds something out, and a car answers. args: go (it answers), dur, lamp"""
import numpy as np
from kit import gl
from kit.look import drift, ease

SRC = """
#define BOUNCES 2
#define SKY(d) (vec3(.34, .50, .78) * .58)
float rb(vec3 p, vec3 b, float r) { vec3 q = abs(p) - b + r; return length(max(q, 0.)) + min(max(q.x, max(q.y, q.z)), 0.) - r; }
const vec2 PK = vec2(2.75, 6.6);
bool there(vec2 g) { return h1(g * 3.7 + 1.3) > .24 || (g.x == 0. && g.y == 0.); }
vec3 loc(vec3 p, vec2 g) { p.x -= g.x * PK.x + (h1(g + 4.) - .5) * .25; p.z -= g.y * PK.y + (h1(g + 9.) - .5) * .5; float a = (h1(g + 2.) - .5) * .06; p.xz = vec2(cos(a) * p.x - sin(a) * p.z, sin(a) * p.x + cos(a) * p.z); return p; }
float body(vec3 q) { float tw = 1. - .07 * smoothstep(1.2, 2.15, abs(q.z)); return min(rb((q - vec3(0, .52, 0)) / vec3(tw, 1, 1), vec3(.90, .33, 2.16), .26) * .9, rb(q - vec3(0, .98, .16), vec3(.745 - .20 * clamp(q.y - .8, 0., 1.), .42, 1.18 - .85 * clamp(q.y - .8, 0., 1.)), .22) * .72); }
float map(vec3 p, out vec2 id) { vec2 g = round(p.xz / PK); float d = 1e3; id = g; if (g.y >= -1. && g.y <= 1. && abs(g.x) < 5. && there(g)) d = body(loc(p, g)); return min(d, .55); }
float cap(vec3 p, vec3 a, vec3 b, float r) { vec3 q = p - a, w = b - a; return length(q - w * clamp(dot(q, w) / dot(w, w), 0., 1.)) - r; }
const float SZ = 1.22;
float man(vec3 p) { p -= vec3(P[1], 0, P[2]); p /= SZ; float d = length((p - vec3(0, 1.66, 0)) / vec3(.10, .13, .10)) * .1 - .1; d = min(d, length((p - vec3(0, 1.74, 0)) / vec3(.17, .025, .17)) * .025 - .025); d = min(d, cap(p, vec3(0, 1.40, 0), vec3(0, .90, 0), .19)); d = min(d, cap(p, vec3(0, .9, .10), vec3(0, .06, .22), .09)); d = min(d, cap(p, vec3(0, .9, -.10), vec3(0, .06, -.24), .09)); d = min(d, cap(p, vec3(0, 1.38, .2), vec3(-.05, 1.33, .54), .055)); d = min(d, length((p - vec3(-.05, 1.33, .59)) / vec3(.03, .048, .085)) * .048 - .048); d = min(d, cap(p, vec3(-.05, 1.33, .62), vec3(-.05, 1.33, .90), .020)); d = min(d, cap(p, vec3(-.05, 1.33, .885), vec3(-.05, 1.27, .885), .018)); d = min(d, cap(p, vec3(-.05, 1.33, .81), vec3(-.05, 1.28, .81), .018)); d = min(d, cap(p, vec3(0, 1.38, -.2), vec3(0, .85, -.28), .06)); return d * SZ; }
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) { bool sh = h.t < 9e3 && h.t > 20.; float t = -ro.y / rd.y;
  if (t > 1e-4 && t < h.t) { vec3 p = ro + rd * t; float fr = smoothstep(.35, .75, fbm(p.xz * 1.1) + .25 * vn(p.xz * 14.)); vec3 al = mix(vec3(.045, .050, .060), vec3(.30, .36, .43), fr * .55) * (.8 + .4 * vn(p.xz * 60.)); fr = max(fr, .95 * smoothstep(1.7, 1.0, abs(p.z + 3.45))); al = mix(vec3(.045, .050, .060), vec3(.30, .36, .43), fr * .55) * (.8 + .4 * vn(p.xz * 60.)); vec2 g = floor(p.xz / PK + .5); float lx = abs(fract(p.x / PK.x) - .5) * PK.x; if (abs(p.z - round(p.z / PK.y) * PK.y) < 2.6 && lx < .055) al = mix(al, vec3(.75, .76, .74), .75);
    vec3 q = loc(p, vec2(0)); float w = P[0]; vec3 e = vec3(0); for (int k = 0; k < 4; k++) { vec2 c = vec2((k & 1) == 0 ? -.75 : .75, k < 2 ? -2.25 : 2.25); float r = length(q.xz - c); e += vec3(1., .46, .07) * 3.4 / (1. + r * r * 3.); } for (int k = -1; k < 2; k += 2) { vec2 v = q.xz - vec2(.6 * float(k), -2.1); if (v.y < 0.) e += vec3(1., .92, .75) * P[3] * 1.4 * exp(v.y * .55) * smoothstep(.0, .5, .34 - v.y * .25 - abs(v.x)); } put(h, t, normalize(vec3((vn(p.xz * 40.) - .5) * .12, 1, (vn(p.xz * 40. + 9.) - .5) * .12)), al, .7, .03); h.emi = al * (e * vec3(w) * step(2., 2.) + vec3(0)); if (P[3] > 0.) { vec3 hb = vec3(0); for (int k = -1; k < 2; k += 2) { vec2 v = q.xz - vec2(.6 * float(k), -2.1); if (v.y < 0.) hb += vec3(1., .92, .75) * P[3] * 1.6 * exp(v.y * .5) * smoothstep(.0, .5, .34 - v.y * .25 - abs(v.x)); } h.emi += al * hb; } }
  if (sh) { float u = .02; vec3 c = vec3(P[1], .9 * SZ, P[2]); float b = dot(c - ro, rd); if (b > 0. && length(ro + rd * b - c) < 1.7 * SZ) { u = max(b - 2.6, .01); for (int i = 0; i < 60; i++) { float d = man(ro + rd * u); if (d < .004) { put(h, u, vec3(0, 1, 0), vec3(0), 1., 0.); return; } u += d; if (u > b + 2.6) break; } } }
  float a = (1.45 - ro.y) / rd.y; float u = rd.y < 0. ? max(a, .03) : .03; float lim = min(h.t, rd.y > 0. ? max(a, 0.) : h.t); vec2 id;
  for (int i = 0; i < 110; i++) { if (u >= lim) break; vec3 p = ro + rd * u; float d = map(p, id); if (d < .0010) { vec3 q = loc(p, id); vec2 e = vec2(.002, 0); vec2 z; vec3 n = normalize(vec3(map(p + e.xyy, z) - map(p - e.xyy, z), map(p + e.yxy, z) - map(p - e.yxy, z), map(p + e.yyx, z) - map(p - e.yyx, z)));
      float k = h1(id + 17.); vec3 al = k < .25 ? vec3(.05, .07, .10) : k < .45 ? vec3(.30, .32, .34) : k < .6 ? vec3(.10, .16, .15) : k < .8 ? vec3(.20, .055, .035) : vec3(.42, .42, .40); if (id == vec2(0)) al = vec3(.035, .11, .19); float fr = smoothstep(.44, .90, fbm(q.xz * 1.3 + id * 7.) + .30 * vn(q.xz * 34.)); bool cabin = q.y > .865; bool glass = cabin && n.y < .93; bool roof = cabin && !glass;
      if (glass) { al = vec3(.012, .016, .022); fr *= .25; } al = mix(al, vec3(.62, .70, .80), fr * (n.y > .5 ? .62 : .25)); float ro_ = mix(.18, .7, fr); if (!cabin && q.y > .6 && (abs(abs(q.x) - .50) < .008 && q.z < -1.) ) al *= .4; if (!cabin && abs(q.z + 1.02) < .012 && q.y > .7) al *= .3; put(h, u, n, al, ro_, .05);
      if (id == vec2(0)) { bool f = abs(q.z) > 1.93 && q.y > .42 && q.y < .80 && abs(abs(q.x) - .68) < .16; if (f) { h.emi = vec3(1., .46, .07) * 22. * P[0]; if (q.z < 0. && abs(abs(q.x) - .58) < .11) h.emi += vec3(1., .92, .75) * 7. * P[3]; } if (abs(q.x) > .80 && abs(q.z + .55) < .10 && q.y > .7 && q.y < .9) h.emi = vec3(1., .46, .07) * 12. * P[0]; }
      return; } u += max(d, .0012); }
}"""


class Shot:
    def __init__(self, w, h, a):
        self.a = a; self.s = gl.Scene(SRC, w, h); self.look = dict(exposure=1.12, vignette=.34, grain_=.024, bloom=.12, halation=.06, tint=(.97, 1., 1.05))

    def cam(self, t):
        k = t / self.a["dur"]; e = float(ease(k)); return dict(pos=np.array([.35 - .2 * e, 13.2 - 2.0 * e, .3]) + drift(t, .02, 3), at=[.30 - .2 * e, 0, .05], fov=47, focus=12, ap=.004, roll=.10)

    def frame(self, t, dt, spp, n):
        g = t - self.a["go"]; pul = lambda u: float(np.clip(u / .06, 0, 1) * np.clip((.30 - u) / .10, 0, 1)) if 0 < u < .30 else 0.; w = pul(g) + pul(g - .52); hb = float(ease((g - 1.05) / .35)); mx = 4.85 - .25 * float(ease(t / 1.2))
        x = self.s.render(self.cam, t, dt, spp, [((52, 16.5, 1.2), .28, (15500, 9900, 5600), None, -1)], p=[w, mx, -3.36, 0.], seed=n)
        return gl.lamp_at(x, self.cam(t), *self.a["lamp"], 0, 1.).astype("f4")
