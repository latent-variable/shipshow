"""Twenty-one small things on threads. Each is one famous problem and none is like another; walk round to one place and they are a key.
Then the key goes on growing, out of the picture. args: line (from there they are one thing), more (others join), dur, lamp"""
import numpy as np
from kit import gl
from kit.look import drift, ease

N = 57
SRC = """
#define BOUNCES 3
#define SKY(d) (vec3(.014, .026, .044) + vec3(.62, .50, .36) * smoothstep(.35, .95, d.y) + vec3(.30, .40, .55) * smoothstep(.55, 1., d.z))
#define NO %d
uniform vec4 A[NO], B[NO];
float C(vec3 p, float r, float h_) { vec2 d = vec2(length(p.xz) - r, abs(p.y) - h_); return min(max(d.x, d.y), 0.) + length(max(d, 0.)); }
float X(vec3 p, vec3 b, float r) { vec3 q = abs(p) - b + r; return length(max(q, 0.)) + min(max(q.x, max(q.y, q.z)), 0.) - r; }
float K(vec3 p, vec3 a, vec3 b, float r) { vec3 q = p - a, e = b - a; return length(q - e * clamp(dot(q, e) / dot(e, e), 0., 1.)) - r; }
float T(vec3 p, float R_, float r) { return length(vec2(length(p.xy) - R_, p.z)) - r; }
vec2 U(vec2 a, vec2 b) { return a.x < b.x ? a : b; }
// second number: 0 the thing's own colour, 1 pale, 2 dark
vec2 ob(int k, vec3 p) { vec2 d = vec2(9, 0);
  if (k == 0) { d = vec2(X(p, vec3(.62, .84, .12), .08), 1); d = U(d, vec2(C(p.xzy - vec3(0, .16, 0), .26, .07), 2)); return U(d, vec2(K(p, vec3(0, 0, .15), vec3(0, .42, .52), .13), 0)); }                      // a switch
  if (k == 1) { vec3 q = abs(p); d = vec2(max(X(p, vec3(.88, .72, .10), .04), -X(p, vec3(.74, .58, .3), .02)), 0); for (int i = -1; i < 2; i++) { float y = float(i) * .36; d = U(d, vec2(K(p, vec3(-.8, y, 0), vec3(.8, y, 0), .025), 2)); for (int j = 0; j < 5; j++) { float x = -.62 + float(j) * .24 + (j > 1 + i ? .28 : 0.); vec3 e = p - vec3(x, y, 0); d = U(d, vec2((length(e * vec3(1.5, 1, 1)) - .155) * .66, 1)); } } return d; }      // beads on wires
  if (k == 2) { vec3 v[4] = vec3[4](vec3(0, .72, 0), vec3(-.70, -.42, .25), vec3(.70, -.42, .25), vec3(0, -.18, -.62)); for (int i = 0; i < 4; i++) { d = U(d, vec2(length(p - v[i]) - .25, 0)); for (int j = i + 1; j < 4; j++) d = U(d, vec2(K(p, v[i], v[j], .055), 1)); } return d; }      // everybody knows everybody
  if (k == 3) { d = vec2(C(p + vec3(0, .42, 0), .56, .36), 0); d = U(d, vec2(C(p - vec3(.06, .40, 0), .46, .36), 1)); d = U(d, vec2(C(p + vec3(0, .04, 0), .60, .03), 2)); return U(d, vec2(C(p - vec3(.06, .78, 0), .49, .03), 2)); }      // tins
  if (k == 4) { d = vec2(K(p, vec3(-.35, -.92, 0), vec3(-.35, .55, 0), .07), 2); d = U(d, vec2(K(p, vec3(-.35, .55, 0), vec3(.32, .80, 0), .06), 2)); d = U(d, vec2(C(p - vec3(-.35, -.90, 0), .34, .07), 2)); vec3 q = p - vec3(.36, .52, 0); float r = .50 - .55 * (q.y + .2); return U(d, vec2(max(abs(q.y) - .24, length(q.xz) - r) * .75, 0)); }      // a street lamp
  if (k == 5) { vec3 q = p + vec3(0, .15, 0); float a = atan(p.z, p.x); d = vec2(max(abs(length(q * vec3(1, 1.0, 1)) - .95) - .035, -(q.y - .22 - .06 * abs(sin(a * 4.)))) * .8, 0); d = U(d, vec2(K(p, vec3(0, .86, 0), vec3(0, -.78, 0), .045), 2)); vec3 z = p - vec3(.16, -.78, 0); return U(d, vec2(max(T(z, .16, .05), z.y), 2)); }     // an umbrella
  if (k == 6) { d = vec2(T(p, .74, .13), 0); for (int i = 0; i < 3; i++) { float a = float(i) * PI / 3.; vec3 e = vec3(cos(a), sin(a), 0) * .74; d = U(d, vec2(K(p, -e, e, .07), 0)); } return U(d, vec2(C(p.xzy, .20, .17), 2)); }      // a valve
  if (k == 7) { d = vec2(X(p + vec3(.22, 0, 0), vec3(.62, .28, .09), .03), 0); vec3 q = p - vec3(.40, 0, 0); return U(d, vec2(max(max(abs(q.y) * .78 + q.x * .63 - .36, -q.x), abs(q.z) - .09), 0)); }      // one way
  if (k == 8) { d = vec2(C(p.xzy, .86, .13), 0); d = U(d, vec2(C(p.xzy - vec3(0, .10, 0), .72, .05), 1)); vec2 q = vec2(p.x * .8 + p.y * .6, -p.x * .6 + p.y * .8); return U(d, vec2(max(abs(q.x) / .62 + abs(q.y) / .15 - 1., abs(p.z - .18) / .05 - 1.) * .05, 2)); }      // a compass
  if (k == 9) { d = vec2(length(p - vec3(0, .12, 0)) - .66, 0); vec3 q = p - vec3(0, .12, 0); q.xy = mat2(.92, .39, -.39, .92) * q.xy; d = U(d, vec2(max(T(q, .80, .05), -q.x - .1), 2)); d = U(d, vec2(C(p + vec3(0, .88, 0), .42, .06), 2)); return U(d, vec2(K(p, vec3(0, -.85, 0), vec3(.2, -.62, 0), .07), 2)); }      // a globe
  if (k == 10) { p.xz = mat2(.8, .6, -.6, .8) * p.xz; p.yz = mat2(.85, .53, -.53, .85) * p.yz; d = vec2(max(X(p, vec3(.62), .13), length(p) - .92), 0); vec3 q = abs(p); float m = max(q.x, max(q.y, q.z)); vec2 f = m == q.x ? p.yz : m == q.y ? p.xz : p.xy; float c = m == q.x ? length(f) : m == q.y ? min(length(f - .27), length(f + .27)) : length(abs(f) - .27); if (c < .115 && d.x < .02) d.y = 1.; return d; }     // a die
  if (k == 11) { d = vec2(C(p + vec3(0, .18, 0), .60, .56), 1); d = U(d, vec2(C(p + vec3(0, .10, 0), .615, .22), 0)); d = U(d, vec2(C(p - vec3(0, .38, 0), .63, .04), 0)); return U(d, vec2(max(T(p - vec3(0, .30, 0), .62, .035), -(p.y - .30)), 2)); }      // a pot of paint
  if (k == 12) { for (int i = 0; i < 9; i++) { float a = float(i) * 2. * PI / 9.; d = U(d, vec2(length(p - vec3(cos(a), sin(a), .14 * sin(3. * a)) * vec3(.70, .70, 1.)) - .215, i %% 3 == 0 ? 1 : 0)); } return d; }      // a ring of beads
  if (k == 13) { float b = X(p, vec3(.58, .58, .11), .02); b = min(b, C(p.xzy - vec3(.74, 0, 0), .23, .11)); b = min(b, C(p.xzy - vec3(0, 0, .74), .23, .11)); b = max(b, -(length(p.xy - vec2(-.45, 0)) - .22)); return vec2(max(b, -(length(p.xy - vec2(0, -.45)) - .22)), 0); }      // a piece of a jigsaw
  if (k == 14) { float r = length(p.xy); d = vec2(C(p.xzy, .88, .10), r > .68 ? 0 : r > .46 ? 1 : r > .24 ? 0 : 1); d = U(d, vec2(K(p, vec3(.02, .05, .1), vec3(.34, .30, .95), .045), 2)); return U(d, vec2(max(max(abs(p.x - .36 - .0), abs(p.y - .32)) - .16, abs(p.z - .92) - .16) + .06 , 2)); }      // a target
  if (k == 15) { d = vec2(K(p, vec3(0, -.92, 0), vec3(0, -.1, 0), .10), 0); d = U(d, vec2(K(p, vec3(0, -.1, 0), vec3(-.45, .30, .1), .08), 0)); d = U(d, vec2(K(p, vec3(0, -.1, 0), vec3(.40, .22, -.1), .08), 0)); vec3 e[5] = vec3[5](vec3(-.80, .45, .25), vec3(-.38, .85, 0), vec3(.15, .82, -.2), vec3(.62, .78, 0), vec3(.86, .25, .1)); for (int i = 0; i < 5; i++) { d = U(d, vec2(K(p, i < 2 ? vec3(-.45, .30, .1) : vec3(.40, .22, -.1), e[i], .055), 0)); d = U(d, vec2(length(p - e[i]) - .16, 1)); } return d; }      // the shortest branches
  if (k == 16) { d = vec2(T(p - vec3(-.36, -.22, 0), .48, .10), 0); vec3 q = p - vec3(.36, -.22, 0); q.xz = mat2(.94, .34, -.34, .94) * q.xz; d = U(d, vec2(T(q, .48, .10), 1)); q = p - vec3(0, .38, 0); q.yz = mat2(.94, .34, -.34, .94) * q.yz; return U(d, vec2(T(q, .48, .10), 2)); }      // three rings
  if (k == 17) { d = vec2(X(p + vec3(0, .06, 0), vec3(.62, .76, .34), .26), 0); d = U(d, vec2(X(p - vec3(0, -.36, .34), vec3(.44, .28, .14), .10), 1)); d = U(d, vec2(X(p - vec3(0, .36, .30), vec3(.58, .20, .12), .10), 2)); return U(d, vec2(T(p - vec3(0, .74, 0), .18, .055), 2)); }      // a knapsack
  if (k == 18) { float r = .12 + .46 * smoothstep(.04, .55, abs(p.y)); d = vec2(max(length(p.xz) - r, abs(p.y) - .72) * .62, 1); d = U(d, vec2(C(vec3(p.x, abs(p.y) - .80, p.z), .66, .08), 0)); for (int i = 0; i < 3; i++) { float a = float(i) * 2.094 + .5; vec2 e = vec2(cos(a), sin(a)) * .56; d = U(d, vec2(K(p, vec3(e.x, -.8, e.y), vec3(e.x, .8, e.y), .045), 0)); } return d; }      // an hourglass
  if (k == 19) { d = vec2(K(p, vec3(0, -.80, 0), vec3(0, .72, 0), .06), 0); d = U(d, vec2(C(p + vec3(0, .82, 0), .40, .07), 0)); d = U(d, vec2(K(p, vec3(-.72, .60, 0), vec3(.72, .60, 0), .05), 0)); for (int s = -1; s < 2; s += 2) { vec3 q = p - vec3(.70 * float(s), -.10, 0); d = U(d, vec2(max(abs(length(q) - .33) - .03, q.y), 1)); d = U(d, vec2(K(q, vec3(-.3, 0, 0), vec3(0, .7, 0), .018), 2)); d = U(d, vec2(K(q, vec3(.3, 0, 0), vec3(0, .7, 0), .018), 2)); } return d; }      // a balance
  for (int s = -1; s < 2; s += 2) { float f = float(s); vec3 q = p; q.xy = mat2(.94, -f * .34, f * .34, .94) * q.xy; d = U(d, vec2(max(max(abs(q.z - f * .04) - .035, abs(q.x) - .11 - .06 * (q.y < .3 ? 1. : 0.)), max(-q.y - .05, q.y - .98 + abs(q.x) * 1.5)) * .8, 1)); d = U(d, vec2(T(q - vec3(f * .06, -.58, 0), .27, .085), 0)); d = U(d, vec2(K(q, vec3(0, -.34, 0), vec3(0, .02, 0), .09), 0)); } return U(d, vec2(C(p.xzy, .10, .10), 2)); }      // scissors
vec3 own(int k) { vec3 c[7] = vec3[7](vec3(.78, .20, .10), vec3(.05, .36, .34), vec3(.86, .52, .06), vec3(.62, .30, .42), vec3(.20, .42, .12), vec3(.86, .40, .22), vec3(.32, .20, .44)); return c[(k * 3) %% 7]; }
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) { float t;
  t = (P[1] - ro.y) / rd.y; if (t > 1e-4 && t < h.t) { vec3 p = ro + rd * t; put(h, t, vec3(0, 1, 0), vec3(.090, .155, .235), .8, .0); }
  t = (P[2] - ro.z) / rd.z; if (t > 1e-4 && t < h.t) put(h, t, vec3(0, 0, 1), vec3(.090, .155, .235) * (.94 + .1 * vn((ro + rd * t).xy * .7)), .9, 0.);
  for (int i = 0; i < NO; i++) { vec4 a = A[i], b = B[i]; if (a.w <= 0.) continue; vec3 o0 = ro - a.xyz;
    { float A2 = dot(rd.xz, rd.xz), Bq = dot(o0.xz, rd.xz), r = .006 * a.w + .0035, D = Bq * Bq - A2 * (dot(o0.xz, o0.xz) - r * r); if (D > 0.) { float s = (-Bq - sqrt(D)) / A2; vec3 p = o0 + rd * s; if (s > 1e-4 && s < h.t && p.y > a.w * .55) put(h, s, vec3(p.xz / r, 0).xzy, vec3(.30, .32, .34), .8, 0.); } }
    vec3 o = o0 / a.w; float B0 = dot(o, rd), q = B0 * B0 - dot(o, o) + 1.13; if (q < 0.) continue; q = sqrt(q); float s = max(-B0 - q, 3e-4 / a.w), e = -B0 + q; if (e < s || s * a.w > h.t) continue; int k = int(b.x + .5);
    float c = cos(b.y), n_ = sin(b.y), c2 = cos(b.z), s2 = sin(b.z); mat3 M = mat3(c, 0, n_, 0, 1, 0, -n_, 0, c) * mat3(1, 0, 0, 0, c2, -s2, 0, s2, c2); vec3 x = o * M, d = rd * M; float u = s; bool ok = false; vec2 f;
    for (int j = 0; j < 72; j++) { f = ob(k, x + d * u); if (f.x < .0008) { if (u * a.w < .05) { u += .006; continue; } ok = true; break; } u += f.x; if (u > e) break; } if (!ok || u * a.w >= h.t || u * a.w < 1e-4) continue;
    vec3 p = x + d * u; vec2 E = vec2(.005, 0); vec3 n = normalize(vec3(ob(k, p + E.xyy).x - ob(k, p - E.xyy).x, ob(k, p + E.yxy).x - ob(k, p - E.yxy).x, ob(k, p + E.yyx).x - ob(k, p - E.yyx).x)); f = ob(k, p); vec3 al = f.y < .5 ? own(i) : f.y < 1.5 ? vec3(.80, .74, .62) : vec3(.055, .055, .065);
    float g = b.w; al = mix(al, vec3(.74, .44, .13) * (f.y < .5 ? 1. : f.y < 1.5 ? 1.08 : .62), g); put(h, u * a.w, M * n, al, mix(.42, .44, g), .05); h.metal = g > .5; }
}""" % N
V, G = np.array([0., 0., 15.]), np.array([0., 0., 0.])                      # the one place to stand


class Shot:
    def __init__(self, w, h, a):
        self.a = a; r = np.random.default_rng(1972); Q = [(-3.15 + 1.72 * np.cos(q), 1.72 * np.sin(q)) for q in np.arange(11) * 2 * np.pi / 11]; Q += [(-.62 + .99 * i, 0.) for i in range(6)]; Q += [(2.40, -.98), (2.40, -1.86), (4.34, -.98), (4.34, -1.80)]
        X = -.62 + .99 * 6
        for i in range(N - 21 - 12): Q.append((X + .99 * i, 0.))                                             # and on
        for i in range(6): Q += [(X + .33 + 2.7 * i + .6, -.98), (X + .33 + 2.7 * i + .6, -1.82)]
        self.Q = Q; o = [6, 17, 9, 14, 12, 2, 5, 8, 16, 10, 11, 13, 3, 7, 1, 20, 0, 18, 15, 4, 19]; self.k = o + [o[i] for i in r.integers(0, 21, N - 21)]; dep = np.linspace(8.5, 23.5, 21)[r.permutation(21)]; self.d = np.concatenate([dep, r.uniform(9, 23, N - 21)])
        self.yaw = np.where(np.isin(self.k, (18, 11, 3, 5, 10, 17)), r.uniform(-.5, .5, N), r.uniform(-.28, .28, N)); self.yaw[[i for i in range(N) if self.k[i] == 14]] = .62; self.pit = r.uniform(.02, .2, N); self.R = .60; self.j = np.argsort(np.argsort([q[0] + .3 * q[1] for q in Q[21:]]))
        self.s = gl.Scene(SRC, w, h); self.look = dict(exposure=1.30, vignette=.42, grain_=.022, bloom=.07, halation=.03)

    def put(self, t):
        A, B = [], []; a = self.a
        for i, (x, y) in enumerate(self.Q):
            f = self.d[i] / 15.; ray = np.array([x, y, -15.]); p = V + ray * f; s = self.R * f; k = 1. - float(ease((a["line"] - t + .1) / .5)) if i < 21 else 1.
            if i >= 21:
                u = np.clip((t - a["more"] - .055 * self.j[i - 21]) / .45, 0, 1); e = 1 - (1 - u) ** 3
                if u <= 0: s = 0.
                p = p + np.array([0, (1 - e) * 9 * f, 0])
            sp = float(np.exp(-max(0., t) * .0)) * .10 * np.sin(.9 * t + i * 1.7); A.append((*map(float, p), float(s))); B.append((float(self.k[i]), float(self.yaw[i] + sp * (1 - k)), float(self.pit[i]), float(k)))
        return A, B

    def cam(self, t):
        a = self.a; e = float(np.clip(t / a["line"], 0, 1)); e = 1 - (1 - e) ** 2.2 * (1 + .0 * e); m = float(ease((t - a["more"] + .1) / 2.2)); an = (1 - e) * 1.18; c = np.array([-.3, .0, -1.2]); q = V - c; R = np.hypot(q[0], q[2]); b = np.arctan2(q[0], q[2])
        far = 1 + .10 * np.sin(np.pi * e); p = c + np.array([R * np.sin(b + an) * far, 2.6 * (1 - e), R * np.cos(b + an) * far])
        return dict(pos=p + drift(t, .02, 7) * (1 - e), at=np.array([-.05 + 4.3 * m, -.15, 0]) * e + c * (1 - e), fov=33 + 17 * m, focus=float(np.linalg.norm(p - c)), ap=.03 * (1 - e) + .004, roll=.05 * (1 - e))

    def frame(self, t, dt, spp, n):
        A, B = self.put(t); self.s.u("A", A); self.s.u("B", B)
        x = self.s.render(self.cam, t, dt, spp, [((-9, 12, 17), 1.6, (880, 760, 560), None, -1), ((12, 6, 12), 2.5, (130, 190, 290), None, -1), ((0, 9, -8.5), 1.5, (110, 120, 150), None, -1)], p=[0., -8.5, -13.], seed=n)
        return gl.lamp_at(x, self.cam(t), *self.a["lamp"], 0, 1.)
