"""A confectioner's marble slab. Two sweets change places, three of a kind go, and the row above slides down. args: swap, pop, slide, dur, lamp"""
import numpy as np
from kit import gl
from kit.look import drift, ease

NX, NZ = 13, 9
SRC = """
#define BOUNCES 3
#define SKY(d) (vec3(.62, .60, .66) * .30 + vec3(3.4, 3.2, 3.0) * smoothstep(.02, 0., max(abs(d.x / max(d.y, .01) + .55) - .42, abs(d.z / max(d.y, .01) + .5) - .28)) * step(.05, d.y))
uniform vec4 A0[117], A1[117], B[117];
float rb(vec3 p, vec3 b, float r) { vec3 q = abs(p) - b + r; return length(max(q, 0.)) + min(max(q.x, max(q.y, q.z)), 0.) - r; }
float sd(int k, vec3 p) {
  if (k == 0) { float a = atan(p.z, p.x); vec3 q = p / vec3(.45, .29, .31); return (length(q) - 1. - .035 * cos(a * 2.) ) * .27; }
  if (k == 1) return rb(p, vec3(.33, .30, .33), .045);
  if (k == 2) { float y = p.x * .8; return (length(vec3(p.x * .80, p.y * 1.25, p.z * (1.18 + .55 * smoothstep(-.3, .5, p.x)))) - .36) * .72; }
  if (k == 3) return length(p) - .345 + .004 * sin(p.x * 60.) * sin(p.y * 60.) * sin(p.z * 60.);
  if (k == 4) { vec2 q = vec2(length(p.xz) - .245, p.y); return length(q) - .135; }
  float a = atan(p.z, p.x); return max(rb(p, vec3(.40, .22, .40), .12), length(p.xz) - .37 - .028 * cos(a * 8.)) * .8; }
void col(int k, vec3 p, out vec3 al, out float ro, out float sp) { ro = .10; sp = .06;
  if (k == 0) { float a = atan(p.z, p.y) + p.x * 3.4; al = fract(a / 6.2832 * 6.) < .42 ? vec3(.025, .012, .010) : vec3(.80, .74, .60); }
  else if (k == 1) { float y = p.y / .30; al = y > .40 ? vec3(.90, .30, .42) : y > -.05 ? vec3(.86, .84, .78) : y > -.50 ? vec3(.02) : vec3(.88, .60, .10); ro = .5; sp = .03; if (abs(p.x) + abs(p.z) < 0.) al *= .5; }
  else if (k == 2) { al = mix(vec3(.95, .62, .05), vec3(.92, .16, .24), smoothstep(-.12, .14, p.x)); }
  else if (k == 3) { al = vec3(.16, .035, .26); ro = .07; }
  else if (k == 4) { al = vec3(.55, .86, .70); ro = .30; }
  else { al = vec3(.95, .38, .03); ro = .55; sp = .05; float s = h1(floor(p.xz * 60.) + floor(p.y * 60.) * 7.); al = mix(al, vec3(.95, .85, .75), step(.60, s) * .55); } }
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) { float t; float k = clamp((tm - tt.x) / max(tt.y - tt.x, 1e-5), 0., 1.);
  t = -ro.y / rd.y; if (t > 1e-4 && t < h.t) { vec3 p = ro + rd * t; float v = fbm(p.xz * .7 + 1.6 * vec2(fbm(p.xz * .9), fbm(p.xz * .9 + 7.))); float ve = 1. - smoothstep(0., .07, abs(v - .52)); vec2 g = abs(fract(p.xz + vec2(.5)) - .5); put(h, t, vec3(0, 1, 0), mix(vec3(.62, .74, .72), vec3(.24, .38, .38), ve * .75) * (.92 + .1 * vn(p.xz * 5.)) * (max(g.x, g.y) > .488 ? .62 : 1.), .16, .05); }
  float ya = (1.75 - ro.y) / rd.y, yb = -ro.y / rd.y; float ta = max(min(ya, yb), 0.), tb = min(max(ya, yb), h.t); if (ta >= tb) return; vec4 zx = vec4(ro.zx + rd.zx * ta, ro.zx + rd.zx * tb); vec2 lo = min(zx.xy, zx.zw) - .95, hi = max(zx.xy, zx.zw) + .95;          // only the sweets this ray can pass
  for (int j_ = 0; j_ < 9; j_++) { float zz = float(j_) - 4.; if (zz + 1. < lo.x || zz > hi.x) continue; for (int i_ = 0; i_ < 13; i_++) { float xx = float(i_) - 6.; if (xx < lo.y || xx > hi.y) continue; int i = j_ * 13 + i_; vec4 a = mix(A0[i], A1[i], k); if (a.w < .02) continue; vec3 o = (ro - a.xyz) / a.w; float b = dot(o, rd), q = b * b - dot(o, o) + .27; if (q < 0.) continue; q = sqrt(q); float s = max(-b - q, 2e-4 / a.w), e = -b + q; if (e < s || s * a.w > h.t) continue;
    int id = int(B[i].x + .5); float c = cos(B[i].y), sn = sin(B[i].y); vec3 x = vec3(c * o.x + sn * o.z, o.y, -sn * o.x + c * o.z), d = vec3(c * rd.x + sn * rd.z, rd.y, -sn * rd.x + c * rd.z); bool ok = false; float u = s;
    for (int j = 0; j < 56; j++) { float f = sd(id, x + d * u); if (f < .0005) { if (u < .03) { u += .004; continue; } ok = true; break; } u += f; if (u > e) break; }
    if (!ok || u * a.w >= h.t || u * a.w < 1e-4) continue; vec3 p = x + d * u; vec2 E = vec2(.004, 0); vec3 n = normalize(vec3(sd(id, p + E.xyy) - sd(id, p - E.xyy), sd(id, p + E.yxy) - sd(id, p - E.yxy), sd(id, p + E.yyx) - sd(id, p - E.yyx))); vec3 al; float r, sp; col(id, p, al, r, sp); n = vec3(c * n.x - sn * n.z, n.y, sn * n.x + c * n.z); put(h, u * a.w, n, al, r, sp); } }
}"""
HT = [.29, .30, .29, .345, .135, .22]


def dot(x, px, py, u):
    """the red lamp where everything round it is bright: it is ink there, not light"""
    X, Y, R = int(px * u), int(py * u), int(46 * u); a, b = max(0, Y - R), max(0, X - R); z = x[a:Y + R, b:X + R]; yy, xx = np.mgrid[a:a + z.shape[0], b:b + z.shape[1]].astype("f4"); d = np.hypot(xx - px * u, yy - py * u) / u
    g = (np.clip(1 - d / 44, 0, 1) ** 2.2 * .55)[..., None]; k = np.clip((7.5 - d) * u + .5, 0, 1)[..., None]; z = z * (1 - g * np.array([.1, .8, .85], "f4")); x[a:Y + R, b:X + R] = z * (1 - k) + k * np.array([1.5, .035, .02], "f4")


class Shot:
    def __init__(self, w, h, a):
        self.a = a; r = np.random.default_rng(5); g = np.zeros((NZ, NX), int)
        for j in range(NZ):
            for i in range(NX):
                o = [k for k in range(6) if not (i > 1 and g[j, i - 1] == g[j, i - 2] == k) and not (j > 1 and g[j - 1, i] == g[j - 2, i] == k)]; g[j, i] = o[int(r.integers(len(o)))]
        J, I = 4, 6; g[J, I - 1:I + 2] = [2, 0, 2]; g[J - 1, I] = 2; g[J - 1, I - 1] = 4; g[J - 1, I + 1] = 5; g[J, I - 2] = 3; g[J, I + 2] = 1; g[J - 2, I] = 3; g[J + 1, I] = 5; g[J, I] = 0
        self.g, self.J, self.I, self.rot = g, J, I, r.uniform(-.7, .7, (NZ, NX)); self.rot[g == 1] *= .25; self.s = gl.Scene(SRC, w, h); self.look = dict(exposure=.80, vignette=.34, grain_=.020, bloom=.06, halation=.02, tint=(1.02, 1., .99))
        self.s.u("B", [(float(g[j, i]), float(self.rot[j, i]), 0., 0.) for j in range(NZ) for i in range(NX)])

    def place(self, t):
        a, J, I, o = self.a, self.J, self.I, []; s = float(ease((t - a["swap"]) / .24)); b = float(np.clip((t - a["pop"]) / .16, 0, 1)); d = float(np.clip((t - a["slide"]) / .20, 0, 1)); d = d * d; hop = .10 * abs(np.sin(np.clip((t - a["slide"] - .20) / .16, 0, 1) * np.pi))
        for j in range(NZ):
            for i in range(NX):
                k = self.g[j, i]; x, z, y, q = i - (NX - 1) / 2, j - (NZ - 1) / 2, HT[k], 1.
                if i == I and j in (J, J - 1): m = 1 if j == J - 1 else -1; z += m * s; y += (.85 if m > 0 else .10) * np.sin(np.pi * s); x += .30 * m * np.sin(np.pi * s)
                three = (j == J - 1 and i == I) or (j == J and i in (I - 1, I + 1)); above = (i == I and (j == J or j < J - 1)) or (i in (I - 1, I + 1) and j < J)
                if three: q = (1 + .28 * np.sin(np.pi * min(1, b * 1.6))) * (1 - b ** 3); y += .5 * b
                if above: z += d; y += hop
                o.append((float(x), float(y), float(z), float(q)))
        return o

    def cam(self, t):
        k = t / self.a["dur"]; return dict(pos=np.array([1.1 - .5 * k, 5.4 - .35 * k, 4.3 - .2 * k]) + drift(t, .006, 5), at=[.0, 0, -.25], fov=40, focus=6.6, ap=.05, roll=.10 - .02 * k)

    def frame(self, t, dt, spp, n):
        self.s.u("A0", self.place(t)); self.s.u("A1", self.place(t + dt * .5))
        x = self.s.render(self.cam, t, dt, spp, [((-4.5, 6.5, -4.), .8, (78, 72, 64), None, -1)], seed=n)
        x = np.array(x); dot(x, *self.a["lamp"], x.shape[0] / 1080); return x
