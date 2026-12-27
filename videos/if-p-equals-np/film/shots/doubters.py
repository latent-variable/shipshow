"""A long table, ten chairs pushed back and nobody in them, and at the near end one page, twice. args: view, dur, lamp"""
import numpy as np
from kit import gl, typeset
from kit.look import drift, ease
from kit.riso import Layer

SRC = """
#define BOUNCES 3
uniform sampler2D pg; uniform vec4 Cc[10];
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) { float t; vec3 n;
  t = -ro.y / rd.y; if (t > 1e-4 && t < h.t) { vec3 p = ro + rd * t; vec2 q = vec2(p.x + p.z, p.x - p.z) * .7071 / .16; float s = mod(floor(q.x / 6.) + floor(q.y), 2.); float g = vn(vec2(q.x * 2., q.y * 34.)); vec2 f = abs(fract(q) - .5); put(h, t, vec3(0, 1, 0), vec3(.23, .235, .24) * (.72 + .22 * s + .16 * g) * (f.y > .47 ? .5 : 1.), .30, .04); }
  if (box(ro, rd, vec3(0, .74, -.6), vec3(.62, .028, 3.3), h.t, t, n)) { vec3 p = ro + rd * t; float g = fbm(vec2(p.x * 20., p.z * 1.2)); put(h, t, n, vec3(.034, .040, .050) * (.5 + g), .09, .05); }
  for (int i = 0; i < 2; i++) if (box(ro, rd, vec3(0, .36, i == 0 ? 1.9 : -3.1), vec3(.34, .36, .05), h.t, t, n)) put(h, t, n, vec3(.03), .4, .04);
  for (int i = 0; i < 10; i++) { vec4 c = Cc[i]; vec3 o = ro - vec3(c.x, 0, c.y), d = rd; float a = c.z, k = cos(a), s = sin(a); o.xz = vec2(k * o.x + s * o.z, -s * o.x + k * o.z); d.xz = vec2(k * d.x + s * d.z, -s * d.x + k * d.z); float tb; vec3 nb; if (!box(o, d, vec3(0, .5, 0), vec3(.27, .52, .27), h.t, tb, nb)) continue;
    for (int j = 0; j < 9; j++) { vec3 e, b; if (j < 4) { e = vec3(j % 2 == 0 ? -.20 : .20, j < 2 ? .225 : .48, j < 2 ? .19 : -.21); b = vec3(.018, j < 2 ? .225 : .48, .018); } else if (j == 4) { e = vec3(0, .455, 0); b = vec3(.225, .02, .22); } else if (j == 5) { e = vec3(0, .90, -.21); b = vec3(.20, .055, .012); } else { e = vec3(-.10 + .10 * float(j - 6), .66, -.21); b = vec3(.014, .20, .008); }
      if (box(o, d, e, b, h.t, t, n)) { vec3 N = vec3(k * n.x - s * n.z, n.y, s * n.x + k * n.z); put(h, t, N, vec3(.055, .060, .068), .35, .04); } } }
  for (int i = 0; i < 2; i++) { float a = i == 0 ? .06 : -.05, k = cos(a), s = sin(a); t = (.7705 - ro.y) / rd.y; vec3 p = ro + rd * t - vec3(i == 0 ? -.205 : .205, 0, 1.92); vec2 q = vec2(k * p.x + s * p.z, -s * p.x + k * p.z); if (t > 1e-4 && t < h.t && abs(q.x) < .165 && abs(q.y) < .23) { float m = textureLod(pg, q / vec2(.33, .46) + .5, 0.).r; put(h, t, vec3(0, 1, 0), mix(vec3(.80, .77, .68), vec3(.04), m), .75, .015); } } }"""


class Shot:
    def __init__(self, w, h, a):
        r = np.random.default_rng(35); L = Layer(900, 1254); u = 1080 / 1254; WW = 900 * u
        for j in range(5): L.text("".join(map(str, r.integers(0, 10, 5))), "typed", 218, WW / 2, 128 + j * 206, "mm")
        self.a = a; self.s = gl.Scene(SRC, w, h, dict(pg=(typeset.ink(L.f(), 4, .1, 1.3, 2.6) * 255).astype("u1"))); C = []
        for i in range(5):
            for s in (-1, 1): C.append((s * (1.02 + r.uniform(-.05, .28)), 1.15 - i * 1.05 + r.uniform(-.08, .08), -s * np.pi / 2 * -1 + r.uniform(-.35, .35), 0.))
        self.s.u("Cc", [tuple(map(float, c)) for c in C]); self.look = dict(exposure=1.35, vignette=.5, grain_=.028, bloom=.08, halation=.03, tint=(.96, 1., 1.05))

    def cam(self, t):
        k = t / self.a["dur"]
        if "view" in self.a:                                              # another place to stand: [[pos, at], [pos, at], fov]
            (p0, a0), (p1, a1), fv = self.a["view"]; q = lambda x, y: np.array(x, float) * (1 - k) + np.array(y, float) * k; p, z = q(p0, p1), q(a0, a1); return dict(pos=p + drift(t, .004, 3), at=z, fov=fv, focus=float(np.linalg.norm(p - z)), ap=.012, roll=self.a.get("roll", 0))
        return dict(pos=np.array([.10, 1.98 - .14 * k, 3.16 - .26 * k]) + drift(t, .005, 9), at=[0, .62, 1.22 - .04 * k], fov=43, focus=2.1, ap=.012, roll=.02)

    def frame(self, t, dt, spp, n):
        x = self.s.render(self.cam, t, dt, spp, [((0, 2.7, 1.5), .16, (8.5, 9, 9.5), (0, -1, .05), .74), ((-3.6, 2.9, -4.2), .7, (22, 30, 42), None, -1)], seed=n); return gl.lamp_at(x, self.cam(t), *self.a["lamp"], 0, 1.)
