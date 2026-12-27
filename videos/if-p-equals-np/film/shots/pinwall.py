"""Black paper with 4,294,967,296 pinholes in it, sixteen by sixteen by sixteen by sixteen each way, and daylight behind. It can be counted.
mode 'count': from 256 holes to the whole wall. 'threads': twenty-five wallets, and where each one's thread begins (dark, then: light runs back).
'sweep': a light goes over every hole there is, and the beginnings answer. args: mode, dur, steps (count: when each scale gives way to the next), run (threads: when the light sets off),
go, over (sweep: from, to), lamp"""
import cv2
import numpy as np
from kit import gl
from kit.look import blur, drift, ease

G = 1.11
S = [1., 16 * G, (16 * G) ** 2, (16 * G) ** 3]
HALF = 8 * S[3]
SRC = """
#define BOUNCES 2
uniform vec4 W0[25], Q0[25], M; uniform vec2 ctr;
const float SZ[4] = float[4](%f, %f, %f, %f);
float holes(vec2 q, float fp) { float m = 1., L = 0., cov = 1.; vec2 e = 8. * SZ[3] - abs(q); m *= clamp(e.x / fp + .5, 0., 1.) * clamp(e.y / fp + .5, 0., 1.); if (m <= 0.) return 0.;
  for (int k = 3; k >= 0; k--) { float a = .150 * pow(%f, float(k)); float w = smoothstep(.22, .75, fp / SZ[k]); vec2 i = floor(q / SZ[k]); q -= (i + .5) * SZ[k]; L += m * w * a * cov; m *= 1. - w; if (m < .003) return L; cov *= .62 + .76 * h1(i + float(k) * 17.3);
    if (k > 0) { e = 8. * SZ[k - 1] - abs(q); m *= clamp(e.x / fp + .5, 0., 1.) * clamp(e.y / fp + .5, 0., 1.); if (m <= 0.) return L; }
    else { vec2 j = vec2(h1(i + 3.7), h1(i + 9.1)) - .5; vec2 d = q - j * .10; float r = .205 + .05 * (h1(i + 1.3) - .5) + .007 * sin(atan(d.y, d.x) * 3. + 40. * h1(i)); float l = length(d); L += m * cov * (clamp((r - l) / max(fp, .01) + .5, 0., 1.) * 1.1 + .05 * exp(-l * 5.)); } } return L; }
float glit(vec2 q, float fp) { float c = exp2(ceil(log2(fp * 1.6))), w = fract(log2(fp * 1.6)); w = w == 0. ? 1. : w; float a = h1(floor(q / c) + 5.), b = h1(floor(q / c * 2.) + 5.); a = .30 + 2.8 * a * a * a; b = .30 + 2.8 * b * b * b; return mix(b, a, w); }
bool rod(vec3 ro, vec3 rd, vec3 a, vec3 b, float r, float tmax, out float t, out float s, out vec3 n) { vec3 u = b - a; float L = length(u); u /= L; vec3 o = ro - a; vec3 d = rd - dot(rd, u) * u, e = o - dot(o, u) * u; float A = dot(d, d), B = dot(d, e), D = B * B - A * (dot(e, e) - r * r); if (D < 0.) return false; t = (-B - sqrt(D)) / A; if (t < 1e-4 || t > tmax) return false; vec3 p = o + rd * t; s = dot(p, u); if (s < 0. || s > L) return false; n = (p - s * u) / r; s /= L; return true; }
float X(vec3 p, vec3 b, float r) { vec3 q = abs(p) - b + r; return length(max(q, 0.)) + min(max(q.x, max(q.y, q.z)), 0.) - r; }
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) { float t, s; vec3 n; float Z = M.x;
  t = -ro.z / rd.z; if (t > 1e-4 && t < h.t) { vec3 p = ro + rd * t; vec2 q = p.xy * Z + ctr; float fp = t * 2. * tan(cq0.x * PI / 360.) / R.y * Z / max(abs(rd.z), .12); bool on = max(abs(q.x), abs(q.y)) < 8.3 * SZ[3]; float L = holes(q, fp); L *= mix(1., glit(q, fp), smoothstep(.35, 1., fp));
    vec3 al = vec3(.017, .019, .024) * (.7 + .6 * vn(p.xy * 160.)); put(h, t, normalize(vec3((vn(p.xy * 210.) - .5) * .25, (vn(p.xy * 210. + 8.) - .5) * .25, 1.)), on ? al : al * .7, .7, .02);
    vec3 c = vec3(.66, .86, 1.12); float g = M.y; if (P[2] > 0.) { float u = (q.x / SZ[3] / 8. - P[1]); g *= (u < 0. ? .62 : .30) + 9. * exp(-u * u * 900.) + 1.3 * exp(-abs(u) * 16.) * step(u, 0.); c = mix(c, vec3(1.15, .95, .70), exp(-u * u * 160.)); } h.emi = c * L * g; }
  if (M.w > 0.) { t = (-M.w - ro.y) / rd.y; if (t > 1e-4 && t < h.t) { vec3 p = ro + rd * t; put(h, t, normalize(vec3((vn(p.xz * 5.) - .5) * .015, 1, (vn(p.xz * 5. + 7.) - .5) * .015)), vec3(.010, .012, .015), .16, .06); } }
  if (M.z > 0.) for (int i = 0; i < 25; i++) { vec3 w = W0[i].xyz, q = Q0[i].xyz; float f = P[0] - W0[i].w;
    if (rod(ro, rd, q, w, .0042, h.t, t, s, n)) { put(h, t, n, vec3(.42, .40, .34), .6, .02); float u = M.z > 1.5 ? s : 1. - s; float l = smoothstep(f - .02, f - .035, u); h.emi = vec3(1., .56, .13) * (l * .55 + 9. * exp(-pow((u - f) * 26., 2.))) * step(0., f); }
    if (M.z > 1.5) continue; vec3 o = ro - w; float b = dot(o, rd), D = b * b - dot(o, o) + .075; if (D < 0.) continue; D = sqrt(D); float u = max(-b - D, 2e-4), e = -b + D; if (e < u || u > h.t) continue; float a = Q0[i].w, c = cos(a), z = sin(a); mat3 Mx = mat3(c, 0, z, 0, 1, 0, -z, 0, c); vec3 x = o * Mx, d = rd * Mx; bool ok = false; x.y += .115;
    for (int j = 0; j < 40; j++) { vec3 y = x + d * u; float g = min(X(y, vec3(.155, .100, .026), .024), X(y - vec3(0, .034, .012), vec3(.159, .070, .024), .02)); g = min(g, length(y - vec3(0, -.030, .036)) - .015); if (g < .0005) { if (u < .03) { u += .004; continue; } ok = true; break; } u += g; if (u > e) break; } if (!ok || u > h.t) continue;
    vec3 y = x + d * u; bool st = length(y - vec3(0, -.030, .036)) < .018; vec2 v = vec2(.159, .070) - abs(y.xy - vec2(0, .034)); float se = abs(min(v.x, v.y) - .014); vec3 nn = abs(y.z) > .020 ? vec3(0, 0, sign(y.z)) : abs(y.y) / .1 > abs(y.x) / .155 ? vec3(0, sign(y.y), 0) : vec3(sign(y.x), 0, 0); if (st) nn = normalize(y - vec3(0, -.030, .036)); nn = normalize(nn + (vec3(vn(y.xy * 130.), vn(y.xy * 130. + 5.), 0) - .5) * .22);
    put(h, u, Mx * nn, st ? vec3(.80, .58, .25) : se < .003 && y.z > .03 ? vec3(.42, .30, .16) : mix(vec3(.20, .085, .035), vec3(.10, .045, .025), h1(float(i))), st ? .2 : .42, .05); h.metal = st; } }
""" % (*S, 1 / G ** 2)
# which beginning each wallet has; some share one
WHO = [0, 1, 2, 3, 4, 5, 6, 7, 8, 0, 1, 2, 3, 4, 5, 6, 7, 0, 2, 3, 5, 6, 8, 1, 4]
PIN = [(-.78, .42), (-.55, -.51), (-.36, .13), (-.12, .71), (.04, -.24), (.31, .37), (.47, -.66), (.68, .05), (.86, .62)]      # where the beginnings are on the wall in 'sweep'


class Shot:
    def __init__(self, w, h, a):
        self.a, self.m, self.w, self.h = a, a["mode"], w, h; r = np.random.default_rng(32); self.s = gl.Scene(SRC, w, h); self.look = dict(exposure=1.2, vignette=.45, grain_=.026, bloom=.13, halation=.05)
        if self.m == "threads":
            self.pin = np.array([(-3.3, .75), (-2.7, -.62), (-2.2, 1.15), (-1.6, .12), (-1.0, -.92), (-.55, .92), (-.3, -.25), (-3.7, -.15), (.45, .45)]); snap = lambda v: (np.round(v * 34 - .5) + .5) / 34
            self.wal = [(.55 + 2.0 * ((i * .618) % 1), 1.10 - 1.95 * ((i + .5) / 25), 1.0 + 1.15 * ((i * .271 + .3) % 1), .0) for i in range(25)]
        else:
            self.pin = np.array(PIN)

    LIT = 1.5, 2.6, 3.4, 4.3                                                          # the light behind, at each scale

    def frame(self, t, dt, spp, n):
        a = self.a; s = self.s; k = t / a["dur"]
        if self.m == "count":                                                        # the wall is the same at every sixteenth: each hole turns out to be a block of 256, three times over, and the fourth has an edge
            q = lambda u: .76 + .24 * float(ease(u / a["dur"] * .96 + .04)) ** .8; on = [1.] + [float(ease((t - v) / .62)) for v in a["steps"]]; W = [o * (1 - (on[i + 1] if i < 3 else 0.)) for i, o in enumerate(on)]; W = [v / sum(W) for v in W]
            cam = lambda u: dict(pos=np.array([.12, -.05, 3.45]) + drift(u, .004, 3), at=[.0, -.06, 0], fov=41, focus=3.45, ap=.004, roll=.012 * (1 - u / a["dur"])); x = 0.; live = [i for i in range(4) if W[i] > .002]
            for i in live:
                Z = 8 * S[i] * q(t); c = sum(S[i + 1:]) * .5; s.u("M", (Z, self.LIT[i], 0., HALF * 1.06 / Z if i == 3 else 0.)); s.u("ctr", (c, c))
                x = x + W[i] * s.render(cam, t, dt, max(1, spp // len(live)), [((-3.5, 2.6, 2.6), .3, (3.5, 2.6, 1.7), None, -1)], p=[0.] * 3, seed=n * 4 + i)
            return gl.lamp_at(x, cam(t), *a["lamp"], 0, 1.)
        if self.m == "threads":
            W = [(*p[:3], .035 * i % .45) for i, p in enumerate(self.wal)]; s.u("W0", [tuple(map(float, q)) for q in W]); s.u("Q0", [(float(self.pin[WHO[i]][0]), float(self.pin[WHO[i]][1]), 0.001, float(.7 + .5 * np.sin(i * 2.4 + .5 * t))) for i in range(25)]); s.u("M", (34., 2.7, 1., 0.)); s.u("ctr", (.5 * S[3] + 157., .5 * S[3] + 140.))
            e = float(ease(k)); cam = lambda u: dict(pos=np.array([2.9 - 1.3 * e, .30 - .15 * e, 4.9 - .75 * e]) + drift(u, .010, 3), at=[.15 - .75 * e, .10, .3], fov=43, focus=3.0 + 1.0 * e, ap=.028, roll=-.04)
            f = lambda u: max(-.01, (u - a["run"]) / max(.2, (a["dur"] - a["run"]) * .52)); x = s.render(cam, t, dt, spp, [((4.6, 3.4, 5.2), .4, (52, 38, 22), None, -1), ((-7, 4.2, 4.0), .3, (16, 22, 34), None, -1)], p=lambda u: [f(u) if f(u) > 0 else -9., 0., 0.], seed=n)
            on = [float(ease((f(t) - 1.0 - min(W[i][3] for i in range(25) if WHO[i] == j)) / .12)) for j in range(9)]; x = self.spark(x, cam(t), [(*p, .004) for p in self.pin], on, .85)
            return gl.lamp_at(x, cam(t), *a["lamp"], 0, 1.)
        Z = HALF; b = lambda u: -1.12 + 2.3 * float(np.clip((u - a["go"]) / (a["over"] - a["go"]), 0, 1)); s.u("M", (Z, 5.2, 2., 1.05)); s.u("ctr", (0., 0.)); sp = 2.3 / (a["over"] - a["go"]); s.u("Q0", [(float(self.pin[WHO[i]][0]), float(self.pin[WHO[i]][1]), .001, 0.) for i in range(25)]); s.u("W0", [(float(1.05 + .9 * ((i * .618) % 1)), float(1.0 - 1.75 * (i + .5) / 25), 2.9, float(a["go"] + (self.pin[WHO[i]][0] + 1.12) / sp) / .75) for i in range(25)])
        cam = lambda u: dict(pos=np.array([-.75 + .40 * k, -.20, 2.62 - .12 * k]) + drift(u, .006, 3), at=[.34, -.05, 0], fov=46, focus=3.0, ap=.006, roll=.015)
        x = s.render(cam, t, dt, spp, [((-3.5, 2.6, 2.6), .3, (2.2, 1.7, 1.2), None, -1)], p=lambda u: [u / .75, b(u), 1.], seed=n); on = [float(np.clip((b(t) - p[0]) / .05, 0, 1)) * (1 + 1.6 * np.exp(-max(0, b(t) - p[0]) * 6)) for p in self.pin]
        x = self.spark(x, cam(t), [(*p, .004) for p in self.pin], on, 1.25); return gl.lamp_at(x, cam(t), *a["lamp"], 0, 1.)

    def spark(self, x, cam, P, on, g):
        """a beginning, found: gold, and a thin star"""
        h, w = x.shape[:2]; s = h / 1080; A = np.zeros((h, w), "f4")
        for p, o in zip(P, on):
            if o <= 0: continue
            X, Y, z, _ = gl.project(cam, p, w, h)
            if not (0 <= X < w and 0 <= Y < h): continue
            c = (int(X * 16), int(Y * 16)); v = float(min(3., o)); cv2.circle(A, c, int(5.2 * s * 16), v * 1.0, -1, cv2.LINE_AA, 4)
        big = blur(A, 26 * s) * 9 + blur(A, 7 * s) * 1.6; sx = cv2.blur(A, (int(150 * s) | 1, 1)) * 2.4 + cv2.blur(A, (1, int(150 * s) | 1)) * 2.4
        return x + (A * 5 + cv2.GaussianBlur(sx, (0, 0), 1.1 * s) + big)[..., None] * np.array([1., .56, .14], "f4") * g
