"""A shelf of thick books, and room for one more. Nothing is written on them. args: dur, near (the camera starts into the gap), lamp"""
import numpy as np
from kit import gl
from kit.look import drift, ease

SRC = """
#define BOUNCES 3
#define SKY(d) vec3(.02, .016, .012)
const float X[8] = float[8](-1.62, -1.20, -.80, -.42, .32, .72, 1.16, 1.58); const float WD[8] = float[8](.20, .19, .19, .165, .18, .20, .215, .19); const float HT[8] = float[8](.62, .655, .60, .64, .655, .61, .645, .60);
vec3 cloth(int i) { return i == 0 ? vec3(.030, .085, .060) : i == 1 ? vec3(.21, .030, .028) : i == 2 ? vec3(.030, .045, .11) : i == 3 ? vec3(.20, .115, .035) : i == 4 ? vec3(.035, .080, .062) : i == 5 ? vec3(.17, .024, .040) : i == 6 ? vec3(.035, .050, .105) : vec3(.16, .085, .03); }
void book(vec3 ro, vec3 rd, int i, inout Hit h) { float r = .30; float hw = WD[i], hh = HT[i]; float lean = i == 3 ? P[0] : 0.; vec3 o = ro - vec3(X[i], .0, 0), d = rd; float c = cos(lean), s = sin(lean); vec2 pv = vec2(hw, 0.); o.xy -= pv; o.xy = vec2(c * o.x + s * o.y, -s * o.x + c * o.y); d.xy = vec2(c * d.x + s * d.y, -s * d.x + c * d.y); o.xy += pv; float t; vec3 n;
  if (box(o, d, vec3(0, hh, -.45), vec3(hw - .012, hh - .02, .42), h.t, t, n)) { vec3 q = o + d * t; vec3 al = vec3(.62, .54, .40) * (.6 + .5 * vn(vec2(q.x * 260., q.z * 3. + q.y))); put(h, t, vec3(c * n.x - s * n.y, s * n.x + c * n.y, n.z), al, .9, 0.); }
  for (int k = -1; k < 2; k += 2) if (box(o, d, vec3(float(k) * (hw - .008), hh, -.46), vec3(.010, hh, .45), h.t, t, n)) { vec3 q = o + d * t; put(h, t, vec3(c * n.x - s * n.y, s * n.x + c * n.y, n.z), cloth(i) * (.8 + .35 * vn(q.yz * 240.)), .55, .04); }
  { float D = .5 * (hw * hw / .075 + .075), z0 = .075 - D; float a = dot(d.xz, d.xz); vec2 oz = vec2(o.x, o.z - z0); float b = dot(oz, d.xz), q = b * b - a * (dot(oz, oz) - D * D); if (q > 0.) { t = (-b - sqrt(q)) / a; vec3 p = o + d * t; if (t > 1e-4 && t < h.t && p.y > 0. && p.y < hh * 2. && p.z > -.03 && abs(p.x) < hw) { n = vec3(vec2(p.x, p.z - z0) / D, 0).xzy; n = normalize(vec3(p.x, 0, p.z - z0)); float v = p.y / (2. * hh); vec3 al = cloth(i) * (.80 + .4 * vn(vec2(atan(p.x, p.z - z0) * D, p.y) * 260.)) ; float wear = smoothstep(.72, .9, fbm(vec2(p.x, p.y) * 7. + float(i) * 9.) + .25 * smoothstep(.06, .0, min(v, 1. - v))); al = mix(al, al * 1.9 + .02, wear * .6); float ro_ = .55; bool g = false;
      float bd = 1e3; bd = min(bd, abs(v - .10)); bd = min(bd, abs(v - .125)); bd = min(bd, abs(v - .90)); bd = min(bd, abs(v - .875)); bd = min(bd, abs(v - .62)); bd = min(bd, abs(v - .80)); if (bd < .0035) g = true; if (v > .635 && v < .785) { al = mix(al, vec3(.018, .014, .012), .85); vec2 e = vec2(abs(p.x) / hw, abs(v - .71) / .06); if (abs(max(e.x * 1.25, e.y) - 1.) < .03) g = true; } vec2 or_ = vec2(p.x, (v - .36) * 2. * hh); float ra = length(or_), an = atan(or_.y, or_.x); if (abs(ra - .085 - .012 * cos(an * 8.)) < .006 || abs(ra - .035) < .005) g = true; float rib = 0.; for (int k = 0; k < 3; k++) { float y = k == 0 ? .22 : k == 1 ? .50 : .59; rib += (smoothstep(.013, .0, abs(v - y - .006)) - smoothstep(.013, .0, abs(v - y + .006))); } n = normalize(n + vec3(0, rib * .7, 0));
      if (g) { al = vec3(.78, .54, .20); ro_ = .28; } put(h, t, vec3(c * n.x - s * n.y, s * n.x + c * n.y, n.z), al, ro_, .045); h.metal = g; } } } }
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) { float t; vec3 n; vec3 w = vec3(.12, .052, .022);
  for (int k = 0; k < 2; k++) if (box(ro, rd, vec3(0, k == 0 ? -.06 : 1.62, -.40), vec3(6., .06, .62), h.t, t, n)) { vec3 p = ro + rd * t; float dust = k == 0 && n.y > .5 ? smoothstep(-.19, -.13, p.x) * smoothstep(.10, .04, p.x) : 0.; vec3 al = w * (.6 + .9 * fbm(vec2(p.x * 2., (p.y + p.z) * 24.))); if (k == 0 && n.y > .5) al = mix(al, vec3(.20, .17, .14), .55 * (1. - dust) * (.6 + .4 * vn(p.xz * 40.))); put(h, t, n, al, .34, .015); }
  t = (-.98 - ro.z) / rd.z; if (t > 1e-4 && t < h.t) { vec3 p = ro + rd * t; if (p.y > 0. && p.y < 1.57 && !(p.x > -.24 && p.x < .13)) put(h, t, vec3(0, 0, 1), w * .5, .7, .02); }
  if (rd.z < 0.) { for (int s = 0; s < 2; s++) { float X0 = s == 0 ? -.24 : .13; t = (X0 - ro.x) / rd.x; vec3 p = ro + rd * t; if (t > 1e-4 && t < h.t && p.z < -.98 && p.y > 0. && p.y < 1.57) { float f = exp((p.z + .98) * .30); put(h, t, vec3(s == 0 ? 1. : -1., 0, 0), w * .5 * f, .7, .0); h.emi = w * vec3(1.25, 1., .72) * (.5 + .9 * fbm(vec2(p.z * 1.5, (p.x + p.y) * 22.))) * 1.6 * exp((-11. - p.z) * .55) * step(-11., p.z); } } for (int s = 0; s < 2; s++) { float Y0 = s == 0 ? 0. : 1.57; t = (Y0 - ro.y) / rd.y; vec3 p = ro + rd * t; if (t > 1e-4 && t < h.t && p.z < -.98 && p.x > -.24 && p.x < .13) { float f = exp((p.z + .98) * .30); put(h, t, vec3(0, s == 0 ? 1. : -1., 0), w * .5 * f, .7, 0.); h.emi = w * vec3(1.25, 1., .72) * (.5 + .9 * fbm(vec2(p.z * 1.5, (p.x + p.y) * 22.))) * 1.6 * exp((-11. - p.z) * .55) * step(-11., p.z); } } }
  t = (-11. - ro.z) / rd.z; if (t > 1e-4 && t < h.t) { vec3 p = ro + rd * t; if (p.y > 0. && p.y < 1.57 && p.x > -.24 && p.x < .13) { put(h, t, vec3(0, 0, 1), vec3(0), 1., 0.); h.emi = vec3(1., .80, .48) * 3.2; } }
  for (int i = 0; i < 8; i++) { if (i > 0 && i < 7 || true) book(ro, rd, i, h); }
  for (int k = 0; k < 2; k++) for (int j = 0; j < 5; j++) { float x = (k == 0 ? -2.02 : 2.02) + (k == 0 ? -1. : 1.) * float(j) * .43; int q = (j * 3 + k * 5) % 8; if (box(ro, rd, vec3(x, HT[q], -.44), vec3(.195, HT[q], .48), h.t, t, n)) { vec3 p = ro + rd * t; float v = p.y / (2. * HT[q]); bool g = abs(v - .1) < .004 || abs(v - .9) < .004; put(h, t, n, g ? vec3(.7, .5, .2) : cloth(q) * (.8 + .4 * vn(p.xy * 200.)), .5, .04); h.metal = g; } }
}"""


class Shot:
    def __init__(self, w, h, a):
        self.a = a; self.s = gl.Scene(SRC, w, h); self.look = dict(exposure=1.25, vignette=.42, grain_=.024, bloom=.10, halation=.03)

    def cam(self, t):
        d, q = self.a["dur"], self.a["near"]; k = float(np.clip(t / q, 0, 1)); m = float(np.clip((t - q) / (d - q), 0, 1)) ** 2.; p = np.array([1.05 - 1.05 * float(ease(k)), .92 + .02 * k, 3.7 - .35 * k]); p = p + (np.array([-.055, .80, .35]) - p) * float(ease(t / d)) ** 3 if 0 else p * (1 - m) + np.array([-.055, .80, -.25]) * m; return dict(pos=p + drift(t, .004 * (1 - m), 5), at=[.15 * (1 - k) * (1 - m) - .055 * m, .76, -1.2 - 6 * m], fov=36, focus=3.4 - .1 * k if m < .02 else max(.5, 3.3 - 2.6 * m), ap=.012, roll=0)

    def frame(self, t, dt, spp, n):
        x = self.s.render(self.cam, t, dt, spp, [((-2.6, 2.7, 3.4), .45, (46, 32, 19), None, -1), ((3.2, 1.6, 3.6), .7, (5, 7, 10), None, -1)], p=lambda u: [.055], seed=n); return gl.lamp_at(x, self.cam(t), *self.a["lamp"], 0, 1.).astype("f4")
