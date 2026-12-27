"""A pit of glass shapes with no sides to it. They drop into the last gaps, the full rows go, and overhead hangs every shape that is still to come.
args: go (first one lands), clear (the rows go), up (we look at what is coming), dur, lamp"""
import numpy as np
from kit import gl
from kit.look import drift, ease

NX, NY = 64, 128
SRC = """
#define BOUNCES 3
uniform sampler2D G;
vec4 cell(ivec2 c) { if (c.x < 0 || c.y < 0 || c.x >= 64 || c.y >= 128) return vec4(0); return texelFetch(G, c, 0); }
vec3 ink(float k) { int i = int(k * 255. + .5); return i == 1 ? vec3(.03, .62, .42) : i == 2 ? vec3(1.0, .42, .05) : i == 3 ? vec3(.80, .74, .56) : vec3(.10, .20, .95); }
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) { float t; vec3 n;
  t = -ro.y / rd.y; if (t > 1e-4 && t < h.t) { vec3 p = ro + rd * t; put(h, t, normalize(vec3((vn(p.xz * 3.) - .5) * .03, 1, (vn(p.xz * 3. + 5.) - .5) * .03)), vec3(.012, .014, .018), .10, .06); }
  t = (-1.6 - ro.z) / rd.z; if (t > 1e-4 && t < h.t) { vec3 p = ro + rd * t; vec2 f = abs(fract(p.xy) - .5); put(h, t, vec3(0, 0, 1), vec3(.030, .036, .050) * (max(f.x, f.y) > .47 ? 2.1 : 1.) * (.7 + .6 * vn(p.xy * .6)), .6, .03); }
  vec3 m = 1. / rd, a = (vec3(0) - ro) * m, b = (vec3(64, 128, .86) - ro) * m, lo = min(a, b), hi = max(a, b); float t0 = max(max(lo.x, lo.y), max(lo.z, 1e-4)), t1 = min(min(hi.x, hi.y), min(hi.z, h.t)); if (t0 >= t1) return;
  vec3 p = ro + rd * (t0 + 1e-4); ivec2 c = ivec2(floor(p.xy)), st = ivec2(sign(rd.xy)); vec2 nx = (vec2(c) + max(vec2(st), 0.) - ro.xy) * m.xy, dl = abs(m.xy); t = t0; n = t0 == lo.z ? vec3(0, 0, -sign(rd.z)) : t0 == lo.x ? vec3(-sign(rd.x), 0, 0) : vec3(0, -sign(rd.y), 0);
  for (int i = 0; i < 90; i++) { vec4 q = cell(c); if (q.r > 0.) { vec3 P = ro + rd * t; vec2 f = P.xy - vec2(c); float e = 9.; vec2 g = vec2(0);
      if (cell(c + ivec2(1, 0)).g != q.g && 1. - f.x < e) { e = 1. - f.x; g = vec2(1, 0); } if (cell(c - ivec2(1, 0)).g != q.g && f.x < e) { e = f.x; g = vec2(-1, 0); } if (cell(c + ivec2(0, 1)).g != q.g && 1. - f.y < e) { e = 1. - f.y; g = vec2(0, 1); } if (cell(c - ivec2(0, 1)).g != q.g && f.y < e) { e = f.y; g = vec2(0, -1); }
      vec2 z = min(f, 1. - f); float seam = min(z.x, z.y); vec3 k = ink(q.r); bool fr = abs(n.z) > .5; if (fr && e < .11) n = normalize(vec3(g * (1. - e / .11) * 1.1, n.z)); if (fr && e < .022) { put(h, t, n, vec3(.004), .5, .02); return; }
      put(h, t, n, k * .30, .13, .06); float gl = fr ? .16 + .95 * exp(-e * 6.) + .18 * exp(-seam * 22.) : .75; float bub = vn(P.xy * 9. + q.g * 90.); h.emi = k * gl * (.75 + .5 * bub) * q.b * 2.3 + vec3(1., .95, .85) * q.a * 2.2; return; }
    if (nx.x < nx.y) { t = nx.x; nx.x += dl.x; c.x += st.x; n = vec3(-float(st.x), 0, 0); } else { t = nx.y; nx.y += dl.y; c.y += st.y; n = vec3(0, -float(st.y), 0); } if (t >= t1) return; }
}"""


def grow(r, full, x, y, top):
    """one shape, three to six squares, into empty places"""
    s = [(x, y)]
    for _ in range(int(r.integers(2, 6))):
        c = {(a + i, b + j) for a, b in s for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))} - set(s); c = [q for q in sorted(c) if 0 <= q[0] < NX and 0 <= q[1] < top and not full[q[1], q[0]]]
        if not c: break
        s.append(c[int(r.integers(len(c)))])
    return s


class Shot:
    def __init__(self, w, h, a):
        self.a = a; r = np.random.default_rng(12); R = self.R = 8; full = np.zeros((NY, NX), bool); full[:4] = r.random((4, NX)) < .07; hole = full.copy(); P = []
        for y in range(R):
            for x in r.permutation(NX):
                if not full[y, x]:
                    s = grow(r, full, x, y, R + 3)
                    for i, j in s: full[j, i] = True
                    P.append((s, int(r.integers(1, 5))))
        free = [k for k, (s, _) in enumerate(P) if all(not full[j + 1:, i].any() or all((i, q) in s for q in range(j + 1, NY) if full[q, i]) for i, j in s) and min(j for _, j in s) >= 4 and len(s) >= 4]
        mid = [k for k in free if 17 < np.mean([i for i, _ in P[k][0]]) < 47]; pick, used = [], []
        for k in mid:
            c = np.mean([i for i, _ in P[k][0]])
            if all(abs(c - u) > 2.6 for u in used): pick.append(k); used.append(c)
        pick = list(r.permutation(pick)[:8]); self.fall = {int(k): i for i, k in enumerate(pick)}; self.P = P; n = len(pick); self.land = [a["go"] + (a["clear"] - .12 - a["go"]) * i / max(1, n - 1) for i in range(n)]
        self.sky = []
        for j in range(18):
            for i in range(-1, 12): s = grow(r, np.zeros((NY, NX), bool), 30, 60, 90); self.sky.append(([(u - 30 + i * 6 + 3 * (j % 2), v - 60 + 19 + j * 6) for u, v in s], int(r.integers(1, 5))))
        self.s = gl.Scene(SRC, w, h); self.look = dict(exposure=1.25, vignette=.45, grain_=.026, bloom=.16, halation=.05)

    def grid(self, t):
        G = np.zeros((NY, NX, 4), "f4"); a = self.a; gone = t - a["clear"]
        def put(s, c, k, dy=0, b=1., white=0.):
            for i, j in s:
                if 0 <= i < NX and 0 <= j + dy < NY: G[j + dy, i] = (c / 255, (k * 37 % 251 + 1) / 255, b, white)
        for k, (s, c) in enumerate(self.P):
            if k in self.fall:
                T = self.land[self.fall[k]]; d = int(np.ceil(max(0., T - t) / .034)); put(s, c, k, d, 1.) if d < 40 else None
                if 0 <= t - T < .3: [G.__setitem__((j, i, 2), 1. + 1.1 * (1 - (t - T) / .3)) for i, j in s]
            else: put(s, c, k)
        if gone > 0:                                               # the full rows brighten from the middle, and are gone
            if gone < .26:
                x = np.arange(NX); G[4:self.R, :, 3] = np.clip((gone * 190 - abs(x - 32)) / 8, 0, 1) * (1 - gone / .26 * .3) * .20
            else: G = np.concatenate([G[:4], G[self.R:], np.zeros((self.R - 4, NX, 4), "f4")])
        F = G.copy(); G = np.zeros_like(F); G[:] = F
        for k, (s, c) in enumerate(self.sky): put(s, c, k + 91, -int(max(0., t + .4) / .30), max(.16, .95 - .035 * (s[0][1] - 19)))
        return G

    def cam(self, t):
        a = self.a; k = t / a["dur"]
        if "view" in self.a:                                              # another place to stand: [[pos, at], [pos, at], fov]
            (p0, a0), (p1, a1), fv = self.a["view"]; q = lambda x, y: np.array(x, float) * (1 - k) + np.array(y, float) * k; p, z = q(p0, p1), q(a0, a1); return dict(pos=p + drift(t, .004, 3), at=z, fov=fv, focus=float(np.linalg.norm(p - z)), ap=.012, roll=self.a.get("roll", 0))
        e = float(ease((t - a["up"]) / max(.1, a["dur"] - a["up"] + .5))); k = t / a["dur"]
        return dict(pos=np.array([37.5 - 2 * k, 5.6 + 2 * e, 18.5 + 3 * e]) + drift(t, .02, 5), at=[32, 6.6 + 34 * e, 0], fov=44 + 8 * e, focus=19 + 12 * e, ap=.05, roll=-.06 + .03 * k)

    def frame(self, t, dt, spp, n):
        self.s.set_tex("G", self.grid(t), True)
        x = self.s.render(self.cam, t, dt, spp, [((22, 30, 16), 2., (900, 1000, 1200), None, -1), ((52, 12, 14), 1.5, (260, 200, 140), None, -1)], seed=n)
        return gl.lamp_at(x, self.cam(t), *self.a["lamp"], 0, 1.)
