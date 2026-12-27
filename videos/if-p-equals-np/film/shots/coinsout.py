"""A city at night, a coin behind every window. The coins leave, one window at a time, and the windows go dark. args: go, over (seconds until nearly all have gone), dur, lamp (where they are going)"""
import cv2
import numpy as np
from kit import gl
from kit.look import blur, drift, ease

SRC = """
#define BOUNCES 2
#define SKY(d) (mix(vec3(.030, .034, .060), vec3(.004, .006, .016), clamp(d.y * 2.5 + .1, 0., 1.)))
const float CS = 3.;
float ht(vec2 g) { float a = h1(g * 1.31 + 5.); return 1.6 + 7.5 * a * a * a + 2.6 * h1(g + 20.); }
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) { float t = -ro.y / rd.y; vec3 n;
  if (t > 1e-4 && t < h.t) { vec3 p = ro + rd * t; vec2 f = abs(fract(p.xz / CS) - .5) * CS; float road = max(f.x, f.y); float wet = fbm(p.xz * 2.); put(h, t, vec3(0, 1, 0), vec3(.018, .020, .026), .15 + .3 * wet, .05); float lamp_ = smoothstep(.10, .0, abs(min(abs(f.x - 1.45), abs(f.y - 1.45)))) * step(.80, fract((p.x + p.z) * .9)); h.emi = vec3(1., .50, .16) * .10 * lamp_ * (1. - P[1] * .5); }
  vec2 g = floor(ro.xz / CS); vec2 st = sign(rd.xz), iv = 1. / abs(rd.xz); vec2 tn = ((g + .5 + st * .5) * CS - ro.xz) * st * iv; float t0 = 0.;
  for (int i = 0; i < 30; i++) { float H = ht(g); vec2 c = (g + .5) * CS; if (box(ro, rd, vec3(c.x, H * .5, c.y), vec3(1.08, H * .5, 1.08), h.t, t, n)) { vec3 p = ro + rd * t; put(h, t, n, vec3(.040, .044, .058), .5, .04); if (abs(n.y) < .5) { float s = abs(n.x) > .5 ? (p.z - c.y) : (p.x - c.x); float face = n.x > .5 ? 1. : n.x < -.5 ? 2. : n.z > .5 ? 3. : 4.; vec2 u = vec2((s + 1.08) / .27, p.y / .36); vec2 id = floor(u), f = fract(u) - .5; bool lit = id.x >= 0. && id.x < 8. && h1(vec2(id.x * 3.1 + face * 11.7 + g.x * 5.3, id.y * 7.7 + g.y * 9.1)) > .40 && p.y < H - .12; if (abs(f.x) < .30 && abs(f.y) < .33) { h.alb = vec3(.012, .016, .024); h.rough = .08; h.spec = .05; if (lit) { float o = h1(vec2(id.x * 5.7 + face * 3.3 + g.x * 2.9, id.y * 4.1 + g.y * 6.7)); float a = P[0] - o; float k = a < 0. ? 1. : exp(-a * 60.); float w = h1(id + g * 3.); vec3 C = mix(vec3(1., .60, .22), vec3(1., .82, .55), w); if (w > .92) C = vec3(.55, .80, 1.); h.emi = C * (.55 + .8 * h1(id * 1.7 + g)) * k * (.8 + .3 * f.y) + vec3(1., .75, .3) * 5. * exp(-pow((a - .004) / .006, 2.)); } } } else if (h1(g + 31.) > .5) { vec2 q = abs(p.xz - c); if (max(q.x, q.y) > .98) h.alb *= 1.8; }
      return; } if (t0 > h.t) return; if (tn.x < tn.y) { t0 = tn.x; tn.x += CS * iv.x; g.x += st.x; } else { t0 = tn.y; tn.y += CS * iv.y; g.y += st.y; } if (ro.y + rd.y * t0 > 12. && rd.y > 0.) return; }
}"""


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a; self.s = gl.Scene(SRC, w, h); self.look = dict(exposure=1.2, vignette=.36, grain_=.026, bloom=.20, halation=.07); r = np.random.default_rng(14); n = self.n = 300; z = r.uniform(3, 34, n); self.p0 = np.stack([(r.uniform(-1, 1, n)) * z * .85, r.uniform(.6, 5., n), -z], 1); self.o = r.uniform(0, 1, n); self.v = r.uniform(.8, 1.3, n); self.sw = r.uniform(-1, 1, (n, 3)); self.ph = r.uniform(0, 6, n); H = 16; self.p0[:H] = np.stack([np.tile([-1.5, .9, -.5, 1.7], 4) + r.uniform(-.3, .3, H), r.uniform(4.9, 5.4, H), r.uniform(-.4, 1.7, H)], 1); self.o[:H] = np.linspace(0, .50, H) ** 1.35; self.v[:H] = 1.; self.sw[:H] *= .4; self.order = np.argsort(self.p0[:, 2])

    def cam(self, t):
        k = t / self.a["dur"]; return dict(pos=np.array([-.6 + .5 * k, 7.6 + 1.1 * k, 5.5 - 1.6 * k]) + drift(t, .02, 2), at=[.6, 5.2 + .7 * k, -12], fov=50, focus=16, ap=.01, roll=0)

    def prog(self, t):
        u = (t - self.a["go"]) / self.a["over"]; return float(np.clip(u, -1, 3) if u < 0 else u ** 1.35 if u < 1 else 1 + (u - 1) * .3)

    def frame(self, t, dt, spp, n):
        a = self.a; w, h = self.w, self.h; s = h / 1080; x = self.s.render(self.cam, t, dt, spp, [((-30, 34, -30), 5., (900, 1050, 1500), None, -1)], p=lambda u: [self.prog(u), float(np.clip(self.prog(u), 0, 1))], seed=n); c = self.cam(t); T = np.array([a["lamp"][0] * w, a["lamp"][1] * h]); C, G = np.zeros((h, w, 3), "f4"), np.zeros((h, w), "f4")
        t0 = a["go"] + a["over"] * self.o ** (1 / 1.35); f = np.subtract(c["at"], c["pos"]); f = f / np.linalg.norm(f)

        def at(i, u):
            k = np.clip(u / 2.2 * self.v[i], 0, 1); e = k * k * (3 - 2 * k) if k < 1 else 1.; p = self.p0[i] + np.array([self.sw[i, 0] * .8 * np.sin(k * 3), 3.4 * k + 1.2 * k * k, self.sw[i, 2] * .5]); X, Y, z, _ = gl.project(c, p, w, h); g = k ** 2.2; return (X * (1 - g) + T[0] * g + 60 * s * self.sw[i, 1] * np.sin(np.pi * k) * k, Y * (1 - g) + T[1] * g), z, k
        for i in [j for j in self.order if t0[j] < t < t0[j] + 2.3]:
            u = t - t0[i]; (X, Y), z, k = at(i, u)
            if z < .5 or k >= .99: continue
            R = max(1.6 * s, min(135 * s, 340 * s / z) * (1 - .85 * k)); ph = self.ph[i] + u * (4.5 if i < 16 else 8); q = max(abs(np.cos(ph)), .10); (X1, Y1), _, _ = at(i, max(u - .07, 0)); b = float(np.clip(u / .10, 0, 1)); tl = 14 * self.sw[i, 0]
            if R < 26 * s: cv2.line(G, (int(X1 * 16), int(Y1 * 16)), (int(X * 16), int(Y * 16)), .30 * b, max(1, int(R * .3)), cv2.LINE_AA, 4)
            E = lambda ox, k_, rgb, th=-1: cv2.ellipse(C, (int((X + ox) * 16), int(Y * 16)), (int(max(R * q * k_, .5) * 16), int(R * k_ * 16)), tl, 0, 360, tuple(float(v) for v in np.array(rgb) * b), th, cv2.LINE_AA, 4); L = .45 + .75 * q ** 4
            if R > 6 * s: [E(R * .16 * (1 - e_) * np.sqrt(1 - q * q), 1., (.55, .27, .05)) for e_ in (0, .33, .66)]           # the edge
            E(0, 1., np.array([1.75, 1.02, .27]) * L)
            if R > 6 * s: E(0, .84, np.array([.62, .32, .06]) * L); E(0, .79, np.array([1.25, .70, .16]) * L); E(0, .50, np.array([.62, .32, .06]) * L, max(1, int(R * .05))); E(0, .30, np.array([1.9, 1.15, .34]) * L)
        m = np.clip(C.max(2), 0, 1)[..., None]; x = x * (1 - m) + C + (G * .6)[..., None] * np.array([1., .55, .14], "f4") + blur(G + C[..., 0] * .3, 9 * s)[..., None] * np.array([.8, .42, .10], "f4") * .5; q = float(np.clip((t - a["go"]) / a["over"], 0, 1)); return gl.lamp_at(x.astype("f4"), c, *a["lamp"], 0, 1. + 1.2 * q).astype("f4")
