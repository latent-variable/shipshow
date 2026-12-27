"""A proof that a lock cannot be opened, kept behind that lock. To take it out is to show that it is wrong. A whole family of them, in the dark.
args: eye [[t, [pos], [at]], ...], family (the others light up), turn (somebody tries the lock, 99 never),
pick [t, t, t] (the page itself has become a key; it is in the lock; the bolts are back), shut (they go home again), lamp"""
import numpy as np
from kit import gl, typeset
from kit.look import drift, ease

SRC = """
#define BOUNCES 3
#define SKY(d) (vec3(.95, .80, .58) * .55 * smoothstep(.25, .8, d.z) * smoothstep(-.35, .5, d.y))
uniform sampler2D pap;
const float SP = 2.05;
bool cyl(vec3 ro, vec3 rd, vec3 c, float r, float hz, float tm, out float t, out vec3 n) { vec3 o = ro - c; float a = dot(rd.xy, rd.xy), b = dot(o.xy, rd.xy), q = b * b - a * (dot(o.xy, o.xy) - r * r); t = 1e9; if (abs(rd.z) > 1e-5) { float u = ((rd.z < 0. ? hz : -hz) - o.z) / rd.z; vec3 p = o + rd * u; if (u > 1e-4 && dot(p.xy, p.xy) < r * r) { t = u; n = vec3(0, 0, -sign(rd.z)); } }
  if (q > 0.) { float u = (-b - sqrt(q)) / a; vec3 p = o + rd * u; if (u > 1e-4 && u < t && abs(p.z) < hz) { t = u; n = vec3(p.xy / r, 0); } } return t < tm; }
void safe(vec3 ro, vec3 rd, float i, inout Hit h, bool sh) { float t; vec3 n; vec3 o = ro - vec3(i * SP, 0, 0); if (!box(o, rd, vec3(0, 0, 0), vec3(.80, .66, .56), h.t, t, n)) return;
  vec3 st = vec3(.085, .10, .115); float on = i == 0. ? 1. : P[2 + int(mod(abs(i), 6.))];
  for (int k = 0; k < 9; k++) { vec3 c, b; if (k == 0) { c = vec3(0, 0, -.52); b = vec3(.76, .62, .02); } else if (k == 1) { c = vec3(0, .60, 0); b = vec3(.76, .035, .50); } else if (k == 2) { c = vec3(0, -.60, 0); b = vec3(.76, .035, .50); } else if (k < 5) { c = vec3(k == 3 ? -.735 : .735, 0, 0); b = vec3(.035, .62, .50); } else if (k < 7) { c = vec3(0, k == 5 ? .53 : -.53, .47); b = vec3(.70, .055, .045); } else { c = vec3(k == 7 ? -.645 : .645, 0, .47); b = vec3(.055, .50, .045); }
    if (box(o, rd, c, b, h.t, t, n)) { vec3 q = o + rd * t; bool in_ = q.z < .42 && abs(q.x) < .71 && abs(q.y) < .575; vec3 al = in_ ? vec3(.020, .085, .058) * (.8 + .4 * vn(q.xy * 90. + q.z * 70.)) : st * (.85 + .3 * vn(vec2(q.x * 3. + i, q.y * 140.))); put(h, t, n, al, in_ ? .9 : .32, in_ ? .01 : .05); if (!in_) { h.metal = true; h.alb *= 2.2; vec2 r = abs(q.xy) - vec2(.645, .53); if (n.z > .5 && length(r) < .020) h.alb = vec3(.62, .44, .19); } } }
  if (box(o, rd, vec3(0, .555, .30), vec3(.60, .008, .022), h.t, t, n)) { put(h, t, n, vec3(0), 1., 0.); h.emi = vec3(1.0, .82, .55) * 5. * on; }
  t = (-.18 - o.z) / rd.z; vec3 p = o + rd * t; vec2 u = vec2(p.x / 1.06 + .5, .5 - (p.y + .005) / .795); if (!(i == 0. && P[13] > .5) && t > 1e-4 && t < h.t && u.x > 0. && u.x < 1. && u.y > 0. && u.y < 1.) { float ink = textureLod(pap, u, max(0., log2(t * .9))).r, sl = textureLod(pap, u, max(0., log2(t * .9))).g; vec3 al = mix(vec3(.82, .76, .62) * (.94 + .1 * fbm(p.xy * 9.)), vec3(.02, .018, .025), ink); al = mix(al, vec3(.42, .28, .07), sl); put(h, t, vec3(.03 * sin(p.x * 5.), 0, 1), al, .75, .02); h.emi = al * on * .10 * vec3(1., .82, .58) * (i == 0. ? 0. : 5.) * (.6 + .8 * smoothstep(-.4, .5, p.y)); }
  float a = i == 0. ? P[0] : 0.; vec3 L = vec3(0, -.03, .52);
  if (cyl(o, rd, L, .185, .035, h.t, t, n)) { vec3 q = o + rd * t - L; float r = length(q.xy); vec3 al = vec3(.60, .42, .17); if (n.z > .5) { float an = atan(q.y, q.x); n = normalize(vec3(-sin(r * 700.) * .05 * q.xy / max(r, .01), 1)); al *= .55 + .95 * pow(abs(cos(an - 1.05)), 10.) + .25 * pow(abs(cos(an + .5)), 14.); if (r > .150 && r < .176 && abs(fract(an * 6. / 3.14159 * 2.) - .5) < .14) al = vec3(.06, .04, .02); if (abs(r - .145) < .004) al *= .25; } put(h, t, n, al, .24, .05); h.metal = true; }
  if (cyl(o, rd, L + vec3(0, 0, .055), .100, .03, h.t, t, n)) { vec3 q = o + rd * t - L; vec2 k = vec2(cos(a) * q.x + sin(a) * q.y, -sin(a) * q.x + cos(a) * q.y); float r = length(k); vec3 al = vec3(.66, .47, .20); bool hole = length(k - vec2(0, .016)) < .017 || (abs(k.x) < .0075 + (.016 - k.y) * .10 && k.y < .016 && k.y > -.046); if (n.z > .5) { n = normalize(vec3(-sin(r * 900.) * .05 * q.xy / max(r, .01), 1)); float an = atan(q.y, q.x) - a; al *= .55 + 1.0 * pow(abs(cos(an - .9)), 10.); if (abs(r - .078) < .003) al *= .2; } put(h, t, n, al, .20, .05); h.metal = true; if (hole && n.z > .3) { h.alb = vec3(.003); h.metal = false; h.spec = 0.; h.rough = 1.; } }
  for (int k = 0; k < 2; k++) { float bl = .215 - .115 * P[1]; vec3 c = vec3((k == 0 ? -1. : 1.) * (.185 + bl), -.03, .505); if (box(o, rd, c, vec3(bl, .030, .012), h.t, t, n)) { put(h, t, n, vec3(.55, .39, .16), .28, .05); h.metal = true; } }
  if (!sh) { t = (.47 - o.z) / rd.z; p = o + rd * t; if (t > 1e-3 && t < h.t && abs(p.x) < .59 && abs(p.y) < .475) { float f = .045 + .9 * pow(1. - abs(rd.z), 5.); if (rnd() < f) { put(h, t, vec3(0, 0, 1), vec3(1), .02, .05); h.metal = true; } } }
}
float kd(vec2 q) { float bow = length(q - vec2(-.27, 0)) - .165; float hole = .050 - length(q - vec2(-.335, 0)); vec2 a = abs(q - vec2(.10, 0)) - vec2(.26, .026); float sh_ = max(a.x, a.y); vec2 b1 = abs(q - vec2(.325, -.030)) - vec2(.030, .034), b2 = abs(q - vec2(.235, -.026)) - vec2(.022, .026); return max(min(min(bow, sh_), min(max(b1.x, b1.y), max(b2.x, b2.y))), hole); }
void paper(vec3 ro, vec3 rd, inout Hit h) { if (P[13] < .5) return; float cy = cos(P[9]), sy = sin(P[9]), ca = cos(P[0]), sa = sin(P[0]); vec3 R_ = vec3(cy, 0, -sy), U0 = vec3(0, 1, 0), N0 = vec3(sy, 0, cy), U_ = U0 * ca - N0 * sa, N_ = N0 * ca + U0 * sa; vec3 o = ro - vec3(P[10], P[11], P[12]); float t = -dot(o, N_) / dot(rd, N_); if (t < 1e-4 || t > h.t) return; vec3 p = o + rd * t; vec2 q = vec2(dot(p, R_), dot(p, U_)); vec2 b = abs(q) - vec2(.53, .3975); if (mix(max(b.x, b.y), kd(q), P[8]) > 0.) return;
  vec2 u = vec2(q.x / 1.06 + .5, .5 - q.y / .795); vec4 k = textureLod(pap, u, max(0., log2(t * .9))); vec3 al = mix(vec3(.82, .76, .62) * (.94 + .1 * fbm(q * 9.)), vec3(.02, .018, .025), k.r); al = mix(al, vec3(.42, .28, .07), k.g); put(h, t, dot(rd, N_) > 0. ? -N_ : N_, al, .75, .02); h.emi = al * .16 * vec3(1., .85, .62); }
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) { bool sh = h.t < 9e3; float t; vec3 n;
  t = (-.66 - ro.y) / rd.y; if (t > 1e-4 && t < h.t) { vec3 p = ro + rd * t; float g = fbm(p.xz * vec2(1.2, 9.)); put(h, t, vec3(0, 1, 0), vec3(.030, .020, .026) * (.6 + .8 * g), .20, .05); }
  paper(ro, rd, h);
  float c0 = round(ro.x / SP), dirn = rd.x >= 0. ? 1. : -1.; for (int k = -1; k < 11; k++) safe(ro, rd, c0 + float(k) * dirn, h, sh); }
"""


class Shot:
    def __init__(self, w, h, a):
        W, H = 2048, 1536; m = typeset.mask(W, H, [("PROOF", "print", 300, 1024, 300, "mm"), ("that this lock", "book", 190, 1024, 640, "mm"), ("can never be opened", "book", 190, 1024, 900, "mm")]); import cv2
        cv2.rectangle(m, (70, 70), (W - 70, H - 70), 1., 7); cv2.rectangle(m, (100, 100), (W - 100, H - 100), 1., 3); cv2.line(m, (740, 455), (1308, 455), 1., 6); u = np.linspace(0, 1, 160); cv2.polylines(m, [np.int32(np.stack([300 + 620 * u + 26 * np.cos(44 * u), 1270 - 58 * np.sin(44 * u) * (1 - .6 * u) - 30 * u], 1))], False, 1., 8, cv2.LINE_AA); cv2.line(m, (270, 1350), (960, 1350), .8, 3)
        g = np.zeros((H, W), "f4"); th = np.linspace(0, 2 * np.pi, 97); cv2.fillPoly(g, [np.int32(np.stack([1600 + (150 + 14 * (np.arange(97) % 2)) * np.cos(th), 1230 + (150 + 14 * (np.arange(97) % 2)) * np.sin(th)], 1))], 1., cv2.LINE_AA); cv2.circle(g, (1600, 1230), 112, .55, 7, cv2.LINE_AA); cv2.circle(g, (1600, 1230), 60, .55, 7, cv2.LINE_AA)
        self.a = a; self.s = gl.Scene(SRC, w, h, dict(pap=np.stack([m, g], 2).astype("f4"))); self.look = dict(exposure=1.25, vignette=.42, grain_=.026, bloom=.16, halation=.05)

    def cam(self, t):
        K = self.a["eye"]; from kit.look import keys; v = keys(t, *[(k[0], tuple(k[1]) + tuple(k[2]) + (k[3],)) for k in K]); return dict(pos=v[:3] + drift(t, .006, 7), at=v[3:6], fov=float(v[6]), focus=float(np.linalg.norm(v[3:6] - v[:3])), ap=self.a.get("ap", .010), roll=0)

    def frame(self, t, dt, spp, n):
        a = self.a; f = a.get("family", 99); on = [float(ease((t - f - .30 * k) / .5)) for k in range(6)]; tr = a.get("turn", 99); w = lambda u: .30 * float(ease((u - tr) / .35)) * (1 if u < tr + .5 else float(np.exp(-(u - tr - .5) * 9) * np.cos((u - tr - .5) * 30))) if u > tr else 0.
        pk, st = a.get("pick"), a.get("shut", 99); up = float(ease((t - pk[2]) / .16)) if pk else 0.; dn = float(ease((t - st - .16) / .18)); back = (1 - dn) if st < 99 else up; W = w
        if pk: w = lambda u: 1.45 * float(ease((u - pk[1]) / max(.1, pk[2] - pk[1])))
        elif st < 99: w = lambda u: 1.45 * (1 - float(ease((u - st) / .34)))
        def key(u):
            if not pk: return [0, 0, 0, 0, 0, 0]
            m = float(ease((u - pk[0] + 1.15) / .95)); y = float(ease((u - pk[0] + .70) / .95)); i = float(ease((u - pk[0] - .20) / max(.2, pk[1] - pk[0] - .28))); return [m, 1.5708 * y, 0, -.036 + .036 * (1 - y), 1.10 - .495 * i, 1.]
        L = [((0, .50, .24), .06, (.75, .60, .40), None, -1), ((-1.9, 1.7, 2.6), .30, (8, 9.4, 11.5), (1.9, -1.7, -2.6), .80), ((1.3, 1.3, 2.7), .45, (4.2, 3.2, 2.1), None, -1)] + [((S * 2.05, .50, .24), .06, tuple(np.array([.75, .60, .40]) * on[abs(S)]), None, -1) for S in (1, 2) if on[abs(S)] > .01]
        x = self.s.render(self.cam, t, dt, spp, L, p=lambda u: [w(u), back] + on + key(u), seed=n)
        return gl.lamp_at(x, self.cam(t), *a["lamp"], 0, 1.).astype("f4")
