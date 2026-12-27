"""The program that runs every program. A canyon of small machines without a top, a floor or an end; each is given one tick in turn, and each says NO. One says YES. Then it is only a wall again.
args: eye [[t, [pos], [at]], ...] (smooth through them), speed [[t, machines a second], ...], blank (true: nothing has answered yet), yes (time, 99 never), who (somebody on the bridge), lantern (where the red lamp stands), settle (n: come to rest at every place from the nth on), fov"""
import cv2
import numpy as np
from kit import gl, typeset
from kit.look import drift, ease

YES = (1., -57., 5.)                                             # side, how far along, which row

SRC = """
#define BOUNCES 2
#define SKY(d) (vec3(.026, .056, .068))
uniform sampler2D flag;
const float W = 7., CZ = 1., CY = .62, G = 2.86, PER = 46.;
float hash(vec3 c) { return h1(c.xy * 1.7 + c.z * 13.1); }
vec3 FOG = vec3(.026, .056, .068);
bool ell(vec3 ro, vec3 rd, vec3 c, vec3 r, float tm, out float t, out vec3 n) { vec3 o = (ro - c) / r, d = rd / r; float a = dot(d, d), b = dot(o, d), q = b * b - a * (dot(o, o) - 1.); if (q < 0.) return false; t = (-b - sqrt(q)) / a; if (t < 1e-3 || t > tm) return false; n = normalize((o + d * t) / r); return true; }
void cell(vec3 ro, vec3 rd, float t, float s, vec3 p, inout Hit h) {
  float g = floor(p.y / G), y = p.y - g * G; vec3 N = vec3(-s, 0, 0); float strip = exp(-(2.86 - y) * .62) * (.62 + .38 * cos(p.z * 3.14159)); vec3 L = vec3(.62, .95, 1.0) * strip * .85 + vec3(.020, .032, .036);
  if (y < .20 || y > 2.70) { put(h, t, N, vec3(.05, .06, .06), .5, .04); h.emi = h.alb * L; return; }
  float row = floor((y - .20) / CY), zi = floor(p.z / CZ); vec2 u = vec2((p.z / CZ - zi - .5) * CZ * s, y - .20 - (row + .5) * CY); vec3 id = vec3(s, zi, row + g * 4.);
  vec2 e = vec2(.475, .285) - abs(u); if (min(e.x, e.y) < 0.) { put(h, t, N, vec3(.012), .8, 0.); h.emi = h.alb * L; return; }
  float ph = (P[0] + zi - id.z * 1.7 + (s > 0. ? 0. : 17.)) ; float a = ph / PER, n = floor(a), age = fract(a) * PER; if (P[2] > .5) { n = ph < 0. ? 0. : 1. + n; if (ph < 0.) age = 99.; } else n = 3.;
  bool win = abs(id.x - 1.) < .1 && abs(id.y + 57.) < .1 && abs(id.z - 5.) < .1; float Y = win ? P[1] : 0.;
  float lod = clamp(t * .012, 0., 1.), glow = exp(-age / 2.6) * step(0., 98. - age), hot = exp(-age / .8) * step(0., 98. - age);
  vec3 al = mix(vec3(.17, .23, .20), vec3(.22, .24, .20), hash(id)) * (.86 + .28 * fbm(vec2(p.z, p.y) * 3.)); float ch = smoothstep(.0, .05, fbm(vec2(p.z, p.y) * 9. + id.z) - .66); al = mix(al, vec3(.055, .040, .030), ch * .8); vec3 nn = N; float ro_ = .42; bool metal = false; vec3 em = vec3(0);
  vec3 T = vec3(0, 0, s), U = vec3(0, 1, 0); float b = min(e.x, e.y); if (b < .018) { nn = normalize(N - (e.x < e.y ? T * sign(u.x) * -1. : U * sign(u.y) * -1.) * .8); }
  for (int k = 0; k < 4; k++) { vec2 q = u - vec2(k < 2 ? -.435 : .435, (k & 1) == 0 ? -.245 : .245); if (length(q) < .014) { al = vec3(.5, .45, .35) * (abs(q.x * .7 + q.y * .7) < .003 ? .1 : 1.); } }
  vec2 w = u - vec2(-.175, .045); vec2 wa = abs(w) - vec2(.215, .150);
  if (max(wa.x, wa.y) < .022) { al = vec3(.02); ro_ = .25; if (wa.x > wa.y ? wa.x > 0. : wa.y > 0.) nn = normalize(N + (wa.x > wa.y ? T * sign(w.x) : U * sign(w.y)) * .7);
    if (max(wa.x, wa.y) < 0.) { float roll = smoothstep(0., 1.1, age); float vv = w.y / .150; float an = asin(clamp(vv, -1., 1.)); float f = (an / 1.5708) * .5 + .5; float tile = n - 1. + roll; float pos = tile - (f - .5); float idx = floor(pos + .5); float v = fract(pos + .5); float ink = 0.; bool blank = idx < .5; vec2 uv = vec2(w.x / .43 + .5, v);
        if (!blank) ink = win && Y > .02 ? textureLod(flag, vec2(uv.x, uv.y * .5 + .5), log2(1. + t * .35)).r : textureLod(flag, vec2(uv.x, uv.y * .5), log2(1. + t * .35)).r; float sh = cos(an) * .85 + .15; float seam = smoothstep(.0, .03, min(v, 1. - v));
        vec3 card = blank ? vec3(.10, .10, .09) : vec3(.86, .80, .66); al = card * (1. - (win ? mix(.92, .985, Y) : .92) * ink) * sh * mix(.4, 1., seam) ; float on = blank ? .02 : .13 + 1.7 * glow; em = al * vec3(1.0, .82, .56) * on; if (win) em = mix(em, vec3(1.0, .60, .20) * (1. - min(1., 1.08 * ink)) * mix(.86, 4.2, smoothstep(9., 34., t)), Y); } }
  vec2 q = u - vec2(.265, .045); float r = length(q); if (r < .150) { float an = atan(q.y, q.x) + (n + smoothstep(0., .9, age)) * 1.2566; float sp = abs(fract(an / 1.2566) - .5) * 1.2566 * r; if (r > .118 || r < .040 || sp < .016) { metal = true; al = vec3(.72, .50, .22); ro_ = .30; float k = r > .118 ? (r - .134) / .016 : r < .04 ? -r / .06 : 0.; nn = normalize(N + (T * q.x + U * q.y) / max(r, .01) * k * .9); if (r > .128 && fract((an) * 6.) < .25) al *= .55; } else { al *= .35; } }
  vec2 l = u - vec2(.265, -.205); float lr = length(l); if (lr < .036) { al = vec3(.12, .05, .02); nn = normalize(N + (T * l.x + U * l.y) * 22.); em = vec3(1.0, .48, .10) * (glow * 5. + .02); if (win) em = mix(em, vec3(1., .62, .18) * mix(2.4, 9., smoothstep(9., 34., t)), Y); } else em += al * vec3(1., .5, .14) * hot * .35 * exp(-lr * 7.);
  vec2 c = u - vec2(-.175, -.205); if (abs(c.x) < .215 && abs(c.y) < .040) { al = vec3(.62, .55, .40); vec2 k = vec2(c.x / .0358, c.y / .026), kf = fract(k) - .5; if (length(kf * vec2(1., .75)) < .30 && h1(floor(k) + id.yz * 7.3 + id.x) > .5) al = vec3(.02); }
  put(h, t, nn, al, ro_, .04); h.metal = metal; h.emi = em + al * L * (.45 + .55 * max(dot(nn, normalize(vec3(-s * .55, .85, .1))), 0.) * 1.5) + (metal ? al * strip * .15 : vec3(0)); }
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) { float t; vec3 n; bool prim = h.t > 9e3; float t0 = h.t;
  for (int k = 0; k < 2; k++) { float s = k == 0 ? -1. : 1.; if (rd.x * s <= 1e-5) continue; float tw = (s * W - ro.x) / rd.x, tr = (s * (W - 1.15) - ro.x) / rd.x;
    if (tr > 1e-4 && tr < h.t) { vec3 p = ro + rd * tr; float y = mod(p.y + .06, G) - .06; if (y < 0.) { put(h, tr, vec3(-s, 0, 0), vec3(.10, .085, .05), .45, .05); h.emi = h.alb * .16; } else if (abs(y - .98) < .022 || abs(y - .52) < .013 || (y < .98 && abs(fract(p.z / 2.) - .5) < .010)) { put(h, tr, vec3(-s, 0, 0), vec3(.16, .13, .07), .35, .05); h.emi = h.alb * vec3(.6, .9, 1.) * .10; } }
    if (abs(rd.y) > 1e-5) { float ta = max(tr, 1e-4), y0 = ro.y + rd.y * ta; float g = rd.y > 0. ? ceil((y0 + .06) / G) * G - .06 : floor(y0 / G) * G; t = (g - ro.y) / rd.y; if (t > ta && t < tw && t < h.t) { vec3 p = ro + rd * t; vec2 f = abs(fract(p.xz * vec2(16., 5.)) - .5); bool up = rd.y > 0.; put(h, t, vec3(0, up ? -1 : 1, 0), vec3(.07, .07, .06) * (f.x > .36 || f.y > .46 ? 1.5 : .5), .5, .04); h.emi = h.alb * vec3(.10, .15, .16); if (up && abs(abs(p.x) - (W - .55)) < .05 && abs(fract(p.z / 2.) - .5) < .38) h.emi = vec3(.72, 1.0, 1.05) * 1.7; } }
    if (tw > 1e-4 && tw < h.t) cell(ro, rd, tw, s, ro + rd * tw, h); }
  for (int i = 0; i < 5; i++) { float zb = i == 0 ? -11. : i == 1 ? -58. : i == 2 ? -96. : i == 3 ? -140. : 26., yb = i == 0 ? 0. : i == 1 ? 2. * G : i == 2 ? -1. * G : i == 3 ? G : -G; if (box(ro, rd, vec3(0, yb - .05, zb), vec3(W - 1.15, .05, .62), h.t, t, n)) { put(h, t, n, vec3(.09, .08, .06), .5, .04); h.emi = h.alb * (n.y < -.5 ? .05 : .16); }
    for (int k = -1; k < 2; k += 2) { t = (zb + float(k) * .6 - ro.z) / rd.z; vec3 p = ro + rd * t; float y = p.y - yb; if (t > 1e-4 && t < h.t && abs(p.x) < W - 1.15 && y > 0. && y < 1.01 && (abs(y - .98) < .022 || abs(y - .52) < .012 || abs(fract(p.x / 1.5) - .5) < .011)) { put(h, t, vec3(0, 0, 1), vec3(.16, .13, .07), .35, .05); h.emi = h.alb * vec3(.6, .9, 1.) * .12; } } }
  if (P[3] > .5) { vec3 o = vec3(-.35, 0., -11.1); vec3 K = vec3(.010, .011, .013); if (ell(ro, rd, o + vec3(0, 1.62, 0), vec3(.095, .125, .105), h.t, t, n)) put(h, t, n, vec3(.10, .07, .05), .7, .02); if (ell(ro, rd, o + vec3(0, 1.725, .01), vec3(.19, .018, .19), h.t, t, n)) put(h, t, n, K, .7, .02); if (ell(ro, rd, o + vec3(0, 1.75, .0), vec3(.105, .085, .11), h.t, t, n)) put(h, t, n, K, .7, .02); if (ell(ro, rd, o + vec3(0, 1.08, 0), vec3(.225, .47, .15), h.t, t, n)) put(h, t, n, K * 2., .8, .02); if (ell(ro, rd, o + vec3(-.09, .45, 0), vec3(.085, .47, .09), h.t, t, n)) put(h, t, n, K, .8, .02); if (ell(ro, rd, o + vec3(.09, .45, 0), vec3(.085, .47, .09), h.t, t, n)) put(h, t, n, K, .8, .02); if (ell(ro, rd, o + vec3(.27, 1.05, .03), vec3(.055, .36, .065), h.t, t, n)) put(h, t, n, K * 2., .8, .02); }
  { vec3 c = vec3(P[4], P[5], P[6]); if (box(ro, rd, c + vec3(0, .13, 0), vec3(.075, .015, .075), h.t, t, n)) put(h, t, n, vec3(.05, .03, .02), .4, .05); if (box(ro, rd, c - vec3(0, .11, 0), vec3(.085, .02, .085), h.t, t, n)) put(h, t, n, vec3(.05, .03, .02), .4, .05); for (int i = 0; i < 4; i++) if (box(ro, rd, c + vec3((i & 1) == 0 ? -.07 : .07, .01, i < 2 ? -.07 : .07), vec3(.006, .11, .006), h.t, t, n)) put(h, t, n, vec3(.05, .03, .02), .4, .05); }
  if (prim && h.t < 1e4) { float f = exp(-h.t * .0165); h.emi = h.emi * f + FOG * (1. - f); if (h.t > 18.) { h.alb = vec3(0); h.spec = 0.; h.metal = false; } h.alb *= f; if (h.metal) h.metal = f > .5; h.spec *= f; }
}"""


class Shot:
    def __init__(self, w, h, a):
        f = np.zeros((1024, 768), "f4"); f[:512] = typeset.mask(768, 512, [("NO", "print", 400, 384, 400, "ms")]); f[512:] = typeset.mask(768, 512, [("YES", "print", 330, 384, 375, "ms")]); self.w, self.h, self.a = w, h, a; self.s = gl.Scene(SRC, w, h, dict(flag=f)); self.look = dict(exposure=1.35, vignette=.38, grain_=.024, bloom=.16, halation=.05)
        self.E = a["eye"]; v = a.get("speed", [[0, 9]]); T = np.arange(0, 80, 1 / 60); self.T = T; self.phi = np.r_[0, np.cumsum(np.interp(T, [q[0] for q in v], [q[1] for q in v]))[:-1] / 60] + a.get("phase", 0)

    def path(self, t):
        """Through the places in one smooth move: no stop at each."""
        K = self.E; T = np.array([k[0] for k in K], float); V = np.array([k[1] + k[2] for k in K], float); i = int(np.clip(np.searchsorted(T, t, "right") - 1, 0, len(T) - 2)) if len(T) > 1 else 0
        if len(T) == 1: return V[0]
        m = np.zeros_like(V)
        for j in range(1, len(T) - 1 if not self.a.get("settle") else int(self.a["settle"])): m[j] = (V[j + 1] - V[j - 1]) / (T[j + 1] - T[j - 1])
        if self.a.get("moving"): m[-1] = (V[-1] - V[-2]) / (T[-1] - T[-2]) * .6; m[0] = (V[1] - V[0]) / (T[1] - T[0]) * .8
        d = T[i + 1] - T[i]; u = np.clip((t - T[i]) / d, 0, 1); return (2 * u ** 3 - 3 * u * u + 1) * V[i] + (u ** 3 - 2 * u * u + u) * d * m[i] + (3 * u * u - 2 * u ** 3) * V[i + 1] + (u ** 3 - u * u) * d * m[i + 1]

    def cam(self, t):
        v = self.path(t); p = v[:3] + drift(t, .010, 4) * min(1, abs(v[0] - 7) * .3); D = float(np.linalg.norm(v[3:] - v[:3])); return dict(pos=p, at=v[3:], fov=self.a.get("fov", 46), focus=min(D, 26), ap=self.a.get("ap", .008), roll=self.a.get("roll", 0))

    def frame(self, t, dt, spp, n):
        a = self.a; y = lambda u: float(ease((u - a.get("yes", 99)) / .35)); L = a.get("lantern", [.02, .98, -10.9]); P = lambda u: [np.interp(u, self.T, self.phi), y(u), 1. if a.get("blank") else 0., 1. if a.get("who") else 0., *L]; c = self.cam(t); f = np.subtract(c["at"], c["pos"]); f = f / np.linalg.norm(f); K = np.array(c["pos"]); near = float(np.clip(1 - (6.9 - K[0]) / 5, 0, 1)); Y = y(t); self.look = dict(self.look, bloom=.16 - .13 * Y * near, halation=.05 - .04 * Y * near); yp = (YES[0] * 6.3, 0.20 + 1.5 * .62 + 2.86, YES[1] + .4)
        Q = [((K[0] - .6, K[1] + .75, K[2] + 1.0), .18, tuple(np.array([3.4, 2.7, 1.9]) * (near * .85 + .04)), None, -1), ((L[0], L[1], L[2]), .05, (1.6, .10, .04), None, -1)]
        if Y > .01: Q.append((yp, .3, tuple(np.array([60, 36, 11]) * Y * float(np.clip(np.linalg.norm(np.subtract(yp, K)) / 32 - .16, .004, 1))), None, -1))
        x = self.s.render(self.cam, t, dt, spp, Q, p=P, seed=n)
        if Y > .01:                                              # the air round it
            px, py, z, _ = gl.project(c, (6.9, yp[1] + .05, YES[1] + .3), self.w, self.h)
            if z > 0: yy, xx = np.mgrid[0:self.h // 4, 0:self.w // 4].astype("f4") * 4; d = np.hypot(xx - px, (yy - py)) / self.h * z / 14; g = Y * (.10 / (1 + (d / .05) ** 2) + .085 * np.exp(-(d / .55) ** 2)); x = x + cv2.resize(g, (self.w, self.h), interpolation=cv2.INTER_LINEAR)[..., None] * np.array([1., .60, .18], "f4") * float(np.clip(z / 30 - .16, 0, 1))
        return gl.lamp(x.astype("f4"), c, L, 1.2).astype("f4")
