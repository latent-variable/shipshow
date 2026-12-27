"""Two trucks backed up in the rain at night, and boxes going in, each where it fits. One box is still in the air.
args: go (when the first box leaves), step (seconds between boxes), dur"""
import numpy as np
from kit import gl
from kit.look import drift, ease

SRC = """
#define BOUNCES 3
#define SKY(d) (vec3(.010, .018, .040) * (1.2 - d.y))
uniform vec4 A0[20], A1[20], Sz[20];
bool cylx(vec3 ro, vec3 rd, vec3 c, float R, float w, float tmax, out float t, out vec3 n) { vec3 o = ro - c; float a = dot(rd.yz, rd.yz), b = dot(o.yz, rd.yz), q = b * b - a * (dot(o.yz, o.yz) - R * R); if (q < 0.) return false; bool ok = false; t = (-b - sqrt(q)) / a; vec3 p = o + rd * t; if (t > 1e-4 && t < tmax && abs(p.x) < w) { n = vec3(0, p.yz / R); return true; } t = (sign(-rd.x) * w - o.x) / rd.x; p = o + rd * t; if (t > 1e-4 && t < tmax && dot(p.yz, p.yz) < R * R) { n = vec3(sign(-rd.x), 0, 0); return true; } return false; }
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) { float t; vec3 n; float k = clamp((tm - tt.x) / max(tt.y - tt.x, 1e-5), 0., 1.);
  t = -ro.y / rd.y; if (t > 1e-4 && t < h.t) { vec3 p = ro + rd * t; float w = smoothstep(.42, .62, fbm(p.xz * 1.1 + 4.)); vec2 g = vec2(vn(p.xz * 46.), vn(p.xz * 46. + 7.)) - .5; g *= mix(.75, .05, w); vec3 al = vec3(.030, .032, .036) * (.6 + .8 * vn(p.xz * 60.)); if (abs(p.x) < .055 && p.z < 4.) al = mix(al, vec3(.42, .36, .16), .75); put(h, t, normalize(vec3(g.x, 1, g.y)), al * mix(1., .4, w), mix(.55, .07, w), .05); }
  for (int s = 0; s < 2; s++) { float X = s == 0 ? -1.62 : 1.62; vec3 pc = s == 0 ? vec3(.55, .30, .07) : vec3(.12, .27, .36); vec3 B = vec3(X, 2.02, -2.2); float bt; vec3 bn;
    if (!box(ro, rd, vec3(X, 1.6, -1.6), vec3(2.6, 1.9, 3.4), h.t + 9., bt, bn) ) continue;
    for (int j = 0; j < 6; j++) { vec3 c, b; vec3 al = pc; bool in_ = false;                                                       // floor, roof, sides, end wall, step
      if (j == 0) { c = vec3(X, .86, -2.2); b = vec3(1.22, .07, 2.2); al = vec3(.20, .13, .075); } else if (j == 1) { c = vec3(X, 3.15, -2.2); b = vec3(1.22, .06, 2.2); } else if (j == 2) { c = vec3(X - 1.18, 2.0, -2.2); b = vec3(.045, 1.10, 2.2); } else if (j == 3) { c = vec3(X + 1.18, 2.0, -2.2); b = vec3(.045, 1.10, 2.2); } else if (j == 4) { c = vec3(X, 2., -4.35); b = vec3(1.2, 1.1, .05); al = vec3(.42, .30, .17); } else { c = vec3(X, .60, .05); b = vec3(1.16, .055, .07); al = vec3(.10); }
      if (box(ro, rd, c, b, h.t, t, n)) { vec3 p = ro + rd * t; if ((j == 2 || j == 3) && abs(p.x - X) < 1.16) al = vec3(.42, .30, .17) * (abs(fract(p.y * 2.2) - .5) < .06 ? .5 : 1.) * (.8 + .4 * vn(vec2(p.z * 3., p.y * 40.))); if (j == 0) al *= .6 + .7 * vn(vec2(p.x * 26., p.z * 1.4)); put(h, t, n, al, .35, .04); } }
    for (int d = 0; d < 2; d++) { float g = d == 0 ? -1. : 1.; float an = g * 1.98; vec3 H = vec3(X + g * 1.2, 2.0, .03), o = ro - H, r = rd; float c = cos(an), q = sin(an); o.xz = vec2(c * o.x - q * o.z, q * o.x + c * o.z); r.xz = vec2(c * r.x - q * r.z, q * r.x + c * r.z);          // doors, folded right back
      if (box(o, r, vec3(-g * .30, 0, 0), vec3(.30, 1.10, .028), h.t, t, n)) { vec3 p = o + r * t; vec3 al = pc * 1.05; if (abs(abs(p.x + g * .30) - .24) < .012) al *= .4; n.xz = vec2(c * n.x + q * n.z, -q * n.x + c * n.z); put(h, t, n, al, .30, .05); } }
    for (int w = 0; w < 2; w++) if (cylx(ro, rd, vec3(X + (w == 0 ? -.86 : .86), .40, -1.1), .40, .19, h.t, t, n)) put(h, t, n, vec3(.012), .6, .03);
    for (int w = 0; w < 2; w++) if (box(ro, rd, vec3(X + (w == 0 ? -1. : 1.), .60, .13), vec3(.095, .048, .02), h.t, t, n)) put(h, t, n, vec3(.10, .008, .006), .2, .05);
    if (box(ro, rd, vec3(X, .46, .06), vec3(.26, .065, .015), h.t, t, n)) put(h, t, n, vec3(.55, .54, .48), .4, .03);
    if (box(ro, rd, vec3(X, 3.075, -.75), vec3(.50, .012, .05), h.t, t, n)) { put(h, t, n, vec3(0), 1., 0.); h.emi = vec3(9., 7.4, 4.6); } }
  for (int i = 0; i < 20; i++) { vec4 s = Sz[i]; if (s.x <= 0.) continue; vec4 a = mix(A0[i], A1[i], k); vec3 o = ro - a.xyz; float bb = dot(o, rd); if (bb * bb < dot(o, o) - dot(s.xyz, s.xyz)) continue; float c = cos(a.w), q = sin(a.w), c2 = cos(a.w * .6), q2 = sin(a.w * .6); vec3 d = rd;
    o.xy = vec2(c * o.x + q * o.y, -q * o.x + c * o.y); d.xy = vec2(c * d.x + q * d.y, -q * d.x + c * d.y); o.yz = vec2(c2 * o.y + q2 * o.z, -q2 * o.y + c2 * o.z); d.yz = vec2(c2 * d.y + q2 * d.z, -q2 * d.y + c2 * d.z);
    if (box(o, d, vec3(0), s.xyz, h.t, t, n)) { vec3 p = o + d * t; float f = float(i); vec3 al = mix(vec3(.44, .27, .135), vec3(.56, .39, .22), h1(f * 3.1)) * (.88 + .16 * vn(vec2((abs(n.y) > .5 ? p.z : p.y) * 5., (p.x + p.z) * 90.))); vec2 u = abs(n.z) > .5 ? p.xy : abs(n.y) > .5 ? p.xz : p.zy;
      if (abs(u.x) < .055) al = vec3(.60, .49, .30); vec3 e = s.xyz - abs(p); float m = min(max(e.x, e.y), min(max(e.y, e.z), max(e.x, e.z))); al *= .55 + .45 * smoothstep(0., .022, m); if (abs(n.z) > .5) { vec2 v = abs(p.xy - vec2(s.x * .55, -s.y * .5)); if (v.x < .10 && v.y < .075) al = vec3(.62, .61, .55); }
      n.yz = vec2(c2 * n.y - q2 * n.z, q2 * n.y + c2 * n.z); n.xy = vec2(c * n.x - q * n.y, q * n.x + c * n.y); put(h, t, n, al, .75, .015); } }
}"""
F, Z = .935, -.52
# x, y, half width, half height, half depth: every face of a load that fits, and what is behind it
L_ = [(-.72, 0, .42, .40), (.12, 0, .40, .28), (.80, 0, .26, .46), (.12, .56, .40, .12), (-.86, .80, .28, .30), (-.18, .80, .38, .36), (.62, .92, .44, .28), (-.52, 1.52, .62, .22), (.58, 1.48, .48, .27)]
R_ = [(-.62, 0, .52, .34), (.44, 0, .52, .24), (.22, .48, .30, .42), (.80, .48, .27, .30), (-.62, .68, .52, .25), (.80, 1.08, .27, .24), (-.28, 1.32, .50, .30)]


class Shot:
    def __init__(self, w, h, a):
        self.a = a; self.B = []
        for X, T in ((-1.62, L_), (1.62, R_)):
            for x, y, hw, hh in T: self.B.append((X + x, F + y + hh, hw - .012, hh - .010, .42))
        for X in (-1.62, 1.62): self.B.append((X, F + .9, 1.10, .88, .35))
        self.s = gl.Scene(SRC, w, h); self.look = dict(exposure=1.55, vignette=.5, grain_=.028, bloom=.10, halation=.05, tint=(.98, 1., 1.03)); self.s.u("Sz", [(b[2], b[3], b[4], 0.) for b in self.B] + [(0., 0., 0., 0.)] * (20 - len(self.B)))
        o = [0, 9, 1, 10, 2, 3, 11, 12, 4, 13, 5, 14, 6, 7, 15, 8]; self.t0 = {b: a["go"] + a["step"] * (i - 6) for i, b in enumerate(o)}

    def cam(self, t):
        k = t / self.a["dur"]
        if "view" in self.a:                                              # another place to stand: [[pos, at], [pos, at], fov]
            (p0, a0), (p1, a1), fv = self.a["view"]; q = lambda x, y: np.array(x, float) * (1 - k) + np.array(y, float) * k; p, z = q(p0, p1), q(a0, a1); return dict(pos=p + drift(t, .004, 3), at=z, fov=fv, focus=float(np.linalg.norm(p - z)), ap=.012, roll=self.a.get("roll", 0))
        return dict(pos=np.array([.55 - .35 * k, 1.42, 6.1 - .35 * k]) + drift(t, .005, 8), at=[.02, 1.62, 0], fov=39, focus=6.0, ap=.02, roll=.02)

    def place(self, t):
        A = []
        for i, b in enumerate(self.B):
            if i not in self.t0: A.append((b[0], b[1], -1.6, 0.)); continue
            u = float(np.clip((t - self.t0[i]) / .52, 0, 1)); e = u * u * (3 - 2 * u); r = np.random.default_rng(i); p0 = np.array([b[0] * .55 + r.uniform(-.3, .3), 5.0, 2.2]); m = np.array([b[0] * .9, b[1] + .55, 1.9]); p1 = np.array([b[0], b[1], Z]); p = p0 * (1 - e) ** 2 + 2 * m * e * (1 - e) + p1 * e * e
            if u <= 0: p = np.array([0, -9., 0])
            A.append((*map(float, p), float((1 - e) * r.choice([-1, 1]) * 1.5)))
        return A + [(0., -9., 0., 0.)] * (20 - len(A))

    def frame(self, t, dt, spp, n):
        self.s.u("A0", self.place(t)); self.s.u("A1", self.place(t + dt * .5))
        x = self.s.render(self.cam, t, dt, spp, [((-1.62, 2.86, -.35), .10, (5.5, 4.4, 2.7), None, -1), ((1.62, 2.86, -.35), .10, (5.5, 4.4, 2.7), None, -1), ((-5.5, 5.2, 5.4), .25, (120, 62, 18), None, -1), ((6.5, 4.6, 3.6), .5, (14, 26, 44), None, -1)], seed=n)
        return gl.lamp(x, self.cam(t), (2.62, .60, .17), 1.2, core=3.2)
