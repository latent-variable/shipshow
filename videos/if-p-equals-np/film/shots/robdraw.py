"""The robbery, drawn: solid things under one cold light and one warm one, cut into ink (shots/robink.py). Times are seconds from the shot's start.
mode 'lock'   the perfect lock over the roofs; at `way` its keyhole is a man in a lit window. args: dur, say, way
mode 'tie'    two cable ties on black. args: pull [t, t]
mode 'coins'  what the company holds. args: dur
mode 'bars'   four columns of money. args: drop [t, t, t], pan [t0, t1], stop (the fourth tries, and does not)
mode 'fill'   a fifth column, empty, that takes some of it. args: open, pour [t0, t1], dur
mode 'cut'    one tie, cut: it springs open and drops. args: snip
lamp [x, y] in 1920 x 1080"""
import os
import cv2
import moderngl
import numpy as np
from kit import gl
from kit.look import keys
from shots import robink as I

SRC = os.environ.get("HARVEST_ROB", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "robbery", "src"))
HEAD = """#version 410
layout(location=0) out vec4 A; layout(location=1) out vec4 B; uniform vec2 R; uniform vec3 ro, at; uniform float fov, roll; uniform float P[16]; uniform vec3 Lc, Lw; uniform vec2 Lk; uniform int NS;
float h1(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float bx(vec3 p, vec3 b, float r) { vec3 q = abs(p) - b + r; return length(max(q, 0.)) + min(max(q.x, max(q.y, q.z)), 0.) - r; }
float b2(vec2 p, vec2 b) { vec2 q = abs(p) - b; return length(max(q, 0.)) + min(max(q.x, q.y), 0.); }
float cyl(vec3 p, float r, float h) { return b2(vec2(length(p.xz), p.y), vec2(r, h)); }
mat2 rot(float a) { float c = cos(a), s = sin(a); return mat2(c, s, -s, c); }
float ss(float a, float b, float x) { return smoothstep(a, b, x); }
vec2 U(vec2 a, vec2 b) { return a.x < b.x ? a : b; }
"""
TAIL = """
vec3 nor(vec3 p, float e) { vec2 k = vec2(1, -1); return normalize(k.xyy * map(p + k.xyy * e).x + k.yyx * map(p + k.yyx * e).x + k.yxy * map(p + k.yxy * e).x + k.xxx * map(p + k.xxx * e).x); }
float shade(vec3 p, vec3 l, float D) { float t = .02 * SC; for (int i = 0; i < 70; i++) { float d = map(p + l * t).x; if (d < .0012 * SC) return 0.; t += max(d, .004 * SC); if (t > D) break; } return 1.; }
void main() { vec3 f = normalize(at - ro), r = normalize(cross(f, vec3(sin(roll), cos(roll), 0))), u = cross(r, f); vec4 a = vec4(0); 
  for (int s = 0; s < NS; s++) { vec2 j = NS == 1 ? vec2(0) : vec2(s & 1, s >> 1) * .5 - .25; vec2 q = (gl_FragCoord.xy + j - R * .5) / R.y; q.y = -q.y; vec3 d = normalize(f + 2. * tan(fov * .00872665) * (q.x * r + q.y * u)); float t = .02 * SC; vec2 h = vec2(1e9, 0);
    for (int i = 0; i < 200; i++) { h = map(ro + d * t); if (h.x < .0006 * SC * (1. + t / SC * .3)) break; t += h.x * STEP; if (t > FAR) break; }
    if (h.x > .03 * SC) t = 2. * FAR; float c = 0., w = 0., rim = 0., id = 0.; vec3 n = vec3(0, 0, 1);
    if (t < FAR) { id = h.y; vec3 p = ro + d * t; n = nor(p, .001 * SC); float ca = 1., wa = 1., ec = 0., ew = 0., gl = .3; mat(int(id + .5), p, n, ca, wa, ec, ew, gl);
      vec3 l = Lc - p; float D = length(l); l /= D; float k = max(dot(n, l), 0.), H = pow(max(dot(n, normalize(l - d)), 0.), 40.) * gl; if (k > 0.) c = (k * ca + H) * shade(p + n * .004 * SC, l, D) * Lk.x / (1. + D * D / (SC * SC) * .02);
      l = Lw - p; D = length(l); l /= D; k = max(dot(n, l), 0.); H = pow(max(dot(n, normalize(l - d)), 0.), 40.) * gl; if (k > 0. && Lk.y > 0.) w = (k * wa + H) * shade(p + n * .004 * SC, l, D) * Lk.y / (1. + D * D / (SC * SC) * .02);
      c += ec; w += ew; } else { SKYC }
    a += vec4(c, w, 0, 0); if (s == 0) { A.w = id; B = vec4(n, t); } }
  A.xyz = a.xyz / float(NS); }"""


class March:
    def __init__(self, src, w, h, defs):
        c = gl.ctx(); self.w, self.h = w, h; self.p = c.program(vertex_shader=gl.VERT, fragment_shader=HEAD + "".join(f"#define {k} {v}\n" for k, v in defs.items()) + src + TAIL)
        self.v = c.vertex_array(self.p, [(c.buffer(np.array([-1, -1, 3, -1, -1, 3], "f4").tobytes()), "2f", "v")]); self.t = [c.texture((w, h), 4, dtype="f4") for _ in range(2)]; self.f = c.framebuffer(self.t)

    def go(self, ro, at, fov, P, Lc, Lw, Lk, roll=0., ns=4):
        P = list(map(float, P)) + [0.] * (16 - len(P))
        for k, v in dict(R=(self.w, self.h), ro=tuple(map(float, ro)), at=tuple(map(float, at)), fov=float(fov), roll=float(roll), P=P, Lc=tuple(map(float, Lc)), Lw=tuple(map(float, Lw)), Lk=tuple(map(float, Lk)), NS=ns).items():
            if k in self.p: m = self.p[k].array_length; self.p[k].value = (v[:m] if m > 1 else v[0]) if k == "P" else v
        c = gl.ctx(); c.disable(moderngl.BLEND); self.f.use(); self.f.viewport = (0, 0, self.w, self.h); self.v.render(); c.finish()
        a, b = (np.frombuffer(x.read(), "f4").reshape(self.h, self.w, 4).copy() for x in self.t); a, b = np.nan_to_num(a, nan=0., posinf=0.), np.nan_to_num(b, nan=0., posinf=1e3); return a[..., 0], a[..., 1], np.round(a[..., 3]).astype(int), b[..., :3], np.minimum(b[..., 3], 1e3)


LOCK = """
float key(vec2 p) { float a = length(p - vec2(0, .20)) - .20; vec2 q = p - vec2(0, -.22); float w = mix(.10, .20, clamp((.32 - q.y) / .64, 0., 1.)); float b = max(abs(q.x) - w, abs(q.y) - .34); return min(a, b * .95); }
uniform sampler2D T;
float man(vec2 p) { p.x += .025 * P[2] * ss(-.9, .3, p.y); return texture(T, vec2((p.x + .8) / 1.6, (.6 - p.y) / 1.6)).r; }
float fig(vec2 p) { return mix(key(p), man(p - vec2(P[3], 0)), P[1]); }
vec2 map(vec3 p) { vec3 q = p - vec3(0, 5.2, 0); float body = bx(q, vec3(3.3, 2.75, .8), .42);
  vec3 s = q - vec3(0, 3.2, 0); float ar = s.y > 0. ? length(s.xy) - 2.2 : abs(s.x) - 2.2; float sh = length(vec2(ar, s.z)) - .46; if (s.y < -1.) sh = max(sh, -1. - s.y);
  if (P[0] < .5) body = max(body, -(b2(vec2(length(q.xy - vec2(0, -.05)) - 1.25, q.z - .8), vec2(.035, .05)))); vec2 r = U(vec2(body, 1), vec2(sh, 2)); r = U(r, vec2(p.y + .02, 3));
  vec2 g = floor(p.xz / vec2(.9, 1.0)); vec2 o = p.xz - (g + .5) * vec2(.9, 1.0); float e = h1(g), hh = .15 + .07 * e; if (abs(g.x) < 60. && g.y > -30. && g.y < 12.) { vec3 b = vec3(o.x, p.y, o.y); b.x -= .12 * (e - .5); float wl = bx(b - vec3(0, hh * .5, 0), vec3(.25 + .07 * e, hh * .5, .20), .01); float rf = max(max(dot(vec2(abs(b.z), b.y - hh), vec2(.55, .83)) - .145, hh - b.y), abs(b.x) - .285 - .07 * e); r = U(r, U(vec2(wl, 4), vec2(rf, 5))); }
  r.x = min(r.x, max(length(vec2(.0)), 1e3)); return r; }
void mat(int id, vec3 p, vec3 n, inout float ca, inout float wa, inout float ec, inout float ew, inout float gl) { vec3 q = p - vec3(0, 5.2, 0);
  if (id == 1) { float r = length(q.xy - vec2(0, -.05)); ca = .55; gl = .5;
    if (n.z > .9) { float an = atan(q.y + .05, q.x); float ang = P[4]; if (r < 1.22) { float s = pow(abs(cos(an - ang)), 14.); ca = .30 + 1.7 * s * (.75 + .25 * sin(r * 90.)); } else ca = .34 + .7 * ss(.3, 1., sin(q.x * .55 + q.y * .35 - ang * 2.6)); gl = .15;
      ca *= 1. - .9 * P[0]; vec2 k = q.xy - vec2(0, -.05); float d = fig(k);
      float win = b2(k - vec2(0, -.16), vec2(.70, .82)); if (P[0] > 0.) { if (win < 0.) { ew = P[0] * (.62 + .5 * ss(.9, .0, length(k - vec2(.25, .35)))); float mu = min(abs(abs(k.x) - .0) - .022, abs(k.y + .02) - .020); if (win > -.045) { ew = 0.; ec = .05; } if (k.y < -.86) { ew = 0.; ec = .16; } ca *= 1. - P[0]; if (mu < 0.) { ew = 0.; ca = 0.; } } else if (win < .07) { ec = P[0] * .13; } else { float l = fract(k.y * 7.); ca *= l < .1 ? .1 : 1.; ec = P[0] * (l < .12 ? 0. : .040 + .045 * ss(1.4, .0, win)); } }
      if (d < 0. && (P[0] < .5 || (win < -.045 && k.y > -.86))) { ca = 0.; gl = 0.; ew = 0.; ec = 0.; } } }
  else if (id == 2) { ca = .8; gl = .9; } else if (id == 3) { ca = .10; gl = 0.; } else if (id == 4) { ca = .30; gl = 0.; vec2 g = floor(p.xz / vec2(.9, 1.0)); vec2 o = p.xz - (g + .5) * vec2(.9, 1.0); if (n.z > .9 && h1(g + 3.) > .80 && b2(vec2(o.x - .05, p.y - .09), vec2(.045, .042)) < 0.) ec = .10; } else { ca = .25 + .75 * step(.1, n.z) * (.6 + .4 * h1(floor(p.xz / vec2(.9, 1.0)))); gl = 0.; } }
"""
TIE = """
vec2 strap(vec3 p, float r, float L, float id, float gap) { float a = atan(p.x, p.z); float ring = length(p.xz) - r; float teeth = .010 * step(.5, fract(a * r * 15.)) * step(abs(p.y), .085) * step(0., -ring); float d = b2(vec2(ring, p.y), vec2(.022 - teeth, .125)) - .008; if (gap > 0.) d = max(d, (gap - abs(a - 1.25)) * r * .8);
  vec3 h = p - vec3(.0, 0, r + .05); float hd = max(bx(h, vec3(.19, .19, .125), .035), -b2(vec2(h.y, h.z + .02), vec2(.135, .032))); float tx = h.x; float bend = h.z + .02 - .10 * max(tx - .2, 0.) * max(tx - .2, 0.) * .35; float te = .010 * step(.5, fract(tx * 15.)) * step(abs(h.y), .085); float tl = max(b2(vec2(bend, h.y), vec2(.022 - te, .125 - .05 * ss(L - .4, L, tx))) - .008, max(-tx, tx - L)); return U(U(vec2(d, id), vec2(tl * .8, id)), vec2(hd, id + 1.)); }
vec2 map(vec3 p) { vec3 a = p - vec3(0, P[6], 0); a.xy *= rot(P[7]); a.yz *= rot(-.42); a.xz *= rot(P[3]); vec3 b = p - vec3(-.55, -.9, -1.55); b.yz *= rot(-.25); b.xy *= rot(-.18); b.xz *= rot(-.55); vec2 o = strap(a, P[0], P[1], 1., P[5]); return P[8] > .5 ? o : U(o, strap(b, P[2], P[4], 3., 0.)); }
void mat(int id, vec3 p, vec3 n, inout float ca, inout float wa, inout float ec, inout float ew, inout float gl) { ca = id > 2 ? .5 : .95; wa = id > 2 ? .2 : .9; gl = id > 2 ? .1 : .5; }
"""
COINS = """
float stk(vec3 p, float n) { float h = .055 * n; return max(cyl(p - vec3(0, h, 0), .30, h), 0.) + 0. - .004 * step(.35, fract(p.y / .11)); }
vec2 map(vec3 p) { vec2 r = vec2(p.y, 1); r = U(r, vec2(4.6 - p.y, 2)); vec3 q = p; float sx = q.x; q.x = abs(q.x); r = U(r, vec2(6.2 - q.x, 2));
  float cz = clamp(floor(p.z / 2.4), -14., -1.); float lz = p.z - (cz + .5) * 2.4; { float sh = 1e9; for (int j = 0; j < 4; j++) sh = min(sh, bx(vec3(q.x - 3.9, p.y - (.25 + 1.12 * float(j)), lz), vec3(1.15, .035, 1.12), .01)); sh = min(sh, bx(vec3(q.x - 3.9, p.y - 2.3, abs(lz) - 1.16), vec3(1.2, 2.3, .035), .01)); r = U(r, vec2(sh, 3));
    float ly = clamp(floor((p.y - .285) / 1.12), 0., 3.); vec2 g = vec2(clamp(floor((q.x - 2.85) / .70), 0., 2.), clamp(floor((lz + 1.05) / .70), 0., 2.)); float e = h1(g + vec2(cz * 7. + ly * 3., sx > 0. ? 11. : 5.)); vec3 s = vec3(q.x - 2.85 - .35 - g.x * .70, p.y - .285 - ly * 1.12, lz + 1.05 - .35 - g.y * .70); r = U(r, vec2(stk(s, 3. + floor(5.8 * e)) * .75, 4)); }
  float br = length(vec2(mod(p.x + .55, 1.1) - .55, p.z - 1.6)) - .085; br = min(br, b2(vec2(p.y - .95, p.z - 1.6), vec2(.05, .05))); br = min(br, b2(vec2(p.y - 3.4, p.z - 1.6), vec2(.05, .05))); r = U(r, vec2(br, 5)); return r; }
void mat(int id, vec3 p, vec3 n, inout float ca, inout float wa, inout float ec, inout float ew, inout float gl) { if (id == 1) { ca = .35; wa = .5; gl = .2; } else if (id == 2) { ca = .1; wa = .15; gl = 0.; } else if (id == 3) { ca = .45; wa = .3; gl = .2; } else if (id == 4) { ca = .5; wa = 1.; gl = .8; } else { ca = .5; wa = .2; gl = .5; } }
"""
BARS = """
float lev(int i) { return P[i]; }
vec2 map(vec3 p) { vec2 r = vec2(p.y, 1); r = U(r, vec2(p.z + 2.6, 2)); for (int i = P[10] > 0. ? 3 : 0; i < 4; i++) { float x = float(i) * 2.5; vec3 q = p - vec3(x, 0, 0); float L = lev(i); float up = P[10] > 0. ? P[10] - 1. : 6.15; if (L > .012) r = U(r, vec2(bx(q - vec3(0, .12 + L * 2.9, 0), vec3(.80, L * 2.9, .80), .02), 10 + i)); 
    float fr = b2(vec2(abs(q.x) - .92, abs(q.z) - .92), vec2(.045)); fr = max(fr, q.y - up); vec3 c = q - vec3(0, up - .03, 0); fr = min(fr, max(b2(vec2(max(abs(c.x), abs(c.z)) - .92, c.y), vec2(.045, .06)), 0.)); vec3 b = q - vec3(0, .06, 0); fr = min(fr, bx(b, vec3(.99, .06, .99), .01)); r = U(r, vec2(fr, 3)); }
  if (P[6] > .5) { vec3 q = p - vec3(7.5, 0, 0); float yy = q.y + P[7] * 9.; float st = 1e9; for (int j = -1; j < 2; j++) { float c = floor(yy / .30) + float(j), e = h1(vec2(c, 3.)), g = h1(vec2(c, 8.)); vec3 o = vec3(q.x - .8 * (e - .5), yy - (c + .5) * .30, q.z - .8 * (g - .5)); o.xy *= rot((e - .5) * 2.2); o.yz *= rot((g - .5) * 2.); st = min(st, cyl(o, .20, .035)); } st = max(st, lev(3) * 5.8 + .1 - q.y); st = max(st, P[8] - q.y); st = max(st, q.y - 12. + P[9]); r = U(r, vec2(st * .8, 13)); }
  if (P[4] < 5.) { vec3 g = p - vec3(7.5, P[5], .0); r = U(r, vec2(bx(g - vec3(P[4], 0, 0), vec3(1.25, .10, 1.12), .015), 4)); } return r; }
void mat(int id, vec3 p, vec3 n, inout float ca, inout float wa, inout float ec, inout float ew, inout float gl) { if (id >= 10) { ca = 0.; float s = n.z > .5 ? .50 : n.y > .5 ? 1.0 : .15; ew = s + (n.z > .5 ? .34 * ss(.55, .60, h1(vec2(floor(p.y * 8.), float(id)))) * ss(.0, 1., p.y) * step(.3, h1(vec2(floor(p.y * 8.), floor(p.x * 2.)))) : 0.); gl = 0.; }
  else if (id == 1 || id == 2) { ca = id == 1 ? .26 : .13; gl = 0.; float w = 0.; for (int i = 0; i < 4; i++) { vec2 d = id == 1 ? vec2(max(abs(p.x - float(i) * 2.5) - .8, 0.), max(p.z - .8, 0.)) : vec2(max(abs(p.x - float(i) * 2.5) - .6, 0.) * .8, max(p.y - lev(i) * 5.8, 0.) * .8 + .8); w += step(.012, lev(i)) * (.25 + .75 * min(1., lev(i) * 1.6)) * exp(-dot(d, d) * .55); } ew = w * (id == 1 ? .40 : .17); } else if (id == 4) { ca = 1.; gl = .9; ec = .32; } else { ca = .6; gl = .6; ec = .03; } }
"""


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a, self.look = w, h, a, {}; self.k = h / 1080; self.m = a["mode"]; self.rain = I.Rain()
        s, d = dict(lock=(LOCK, dict(SC="1.", FAR="60.", STEP=".8", SKYC="float y = d.y; c = .055 + .16 * ss(.35, -.05, y); id = 0.;")), tie=(TIE, dict(SC=".5", FAR="14.", STEP=".7", SKYC="")), cut=(TIE, dict(SC=".5", FAR="14.", STEP=".6", SKYC="")), coins=(COINS, dict(SC="1.", FAR="40.", STEP=".75", SKYC="")), fill=(BARS, dict(SC="1.", FAR="40.", STEP=".8", SKYC="")), bars=(BARS, dict(SC="1.", FAR="40.", STEP=".9", SKYC="")))[self.m]
        self.r = March(s, w, h, d)
        if self.m == "lock": self.man()

    def man(self):
        """Who the keyhole was: an outline, as distances, so that one can become the other."""
        x = cv2.imread(SRC + "/man-image.png"); m = (cv2.GaussianBlur(x, (0, 0), 2).max(2) < 90).astype("u1"); f, L, S, _ = cv2.connectedComponentsWithStats(m); m = (L == 1 + int(S[1:, 4].argmax())).astype("u1"); ys, xs = np.nonzero(m); top, bot = ys.min(), ys.max(); row = np.nonzero(m[top + int(.10 * (bot - top))])[0]; cx = row.mean(); px = 1.36 / (bot - top)          # his head sits where the keyhole's round part was
        d = (cv2.distanceTransform(1 - m, cv2.DIST_L2, 5) - cv2.distanceTransform(m, cv2.DIST_L2, 5)) * px; N = 800; M = np.float32([[1.6 / N / px, 0, cx - .8 / px], [0, 1.6 / N / px, top - (.6 - .40) / px]]); d = cv2.warpAffine(d.astype("f4"), M, (N, N), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
        t = gl.ctx().texture((N, N), 1, np.ascontiguousarray(d).tobytes(), dtype="f4"); t.filter = moderngl.LINEAR, moderngl.LINEAR; t.repeat_x = t.repeat_y = False; self.tex = t; t.use(0); self.r.p["T"].value = 0

    def ink(self, g, sd, cools=I.COOL, warms=I.WARM, dry=.5, line=1., soft=.9):
        C, W, ident, nrm, z = g; k = self.k; C, W = I.blur(C, soft * k), I.blur(W, soft * k); x = I.paint(C, W, sd, k, dry, cools, warms); o, cr = I.outline(ident, z, nrm, k); wn = .55 + .9 * I.noise(C.shape, 20 * k, 5 + sd)
        return I.mix(x, I.INK, I.sm(.35, .75, I.blur(np.maximum(o, I.sm(.12, .5, cr) * .8), 1.2 * k) * 2.2 * wn * line))

    def frame(self, t, dt, spp, n):
        a, k = self.a, self.k; sd = I.boil(n); x = getattr(self, self.m)(t, sd); x = I.paper(x, sd, k)
        if a.get("lamp"): I.lamp(x, *a["lamp"], k)
        return I.out(x)

    def lock(self, t, sd):
        self.tex.use(0); a = self.a; d, w = a["dur"], a["way"]; on = I.sm(w, w + .10, t); mo = I.ease((t - w) / .55); q = I.ease((t - w - .75) / 1.1)
        c = keys(t, (0, (4.6, 1.25, 16.0, .7, 4.7)), (a["say"], (3.7, 1.35, 13.6, .45, 4.9)), (w, (.35, 4.3, 4.6, .0, 5.12)), (d, (.12, 4.75, 3.55, .0, 5.02)))
        g = self.r.go(c[:3], (c[3], c[4], .8), 46, [on, mo, q, .10 * q, -.9 + 2.2 * t / w], (-9, 13, 15), (0, 3, 9), (1.45, 0), roll=.05 * (1 - I.ease(t / w))); x = self.ink(g, sd)
        return self.rain.on(x, t, self.k, .8, sd=sd)

    def tie(self, t, sd):
        p = self.a["pull"]; z = lambda u: .22 * I.ease(u / .10) + .34 * I.ease((u - .16) / .10) + .44 * I.ease((u - .32) / .13); q = z(t - p[0]); r = 1.02 - .62 * q; e = z(t - p[1]); s = .95 - .55 * e
        j = .012 * np.sin(t * 60) * np.exp(-max(t - p[0], 0) * 5) * (t > p[0])
        g = self.r.go((.35, 2.75 - .08 * t, 2.75 - .1 * t), (.48 + j, .0, .10), 42, [r, .7 + 6.28 * (1.02 - r), s, .35 - .1 * q + .02 * t, .7 + 6.28 * (.95 - s)], (-.6, 4.4, 4.2), (4, .8, -1.5), (2.3, .95)); return self.ink(g, sd)

    def fill(self, t, sd):
        a = self.a; g, e = a["pour"]; d = max(0, 12 - 26 * max(t - g, 0) ** 1.4) if t > g else 12; off = max(0, 15 * (t - e)) if t > e else 0; L = .17 * np.clip((t - g - .62) / max(e + .5 - g - .62, .1), 0, 1) ** .8; u = t / a["dur"]
        o = a["open"]; hi = 1.12 + 6.03 * I.ease((t - o) / .75) + .10 * np.exp(-max(t - o - .75, 0) * 9) * np.sin(max(t - o - .75, 0) * 40)
        g_ = self.r.go((8.6 - .5 * u, 2.3 - .5 * u, 10.2 - 1.2 * u), (7.0, 2.85, 0), 44, [0, 0, 0, L, 5, 0, 1 if t > g and off < 12 else 0, t, d, off, hi], (12, 9, 8), (0, 0, 0), (1.5, 0), roll=.05); return self.ink(g_, sd)

    def cut(self, t, sd):
        u = t - self.a["snip"]; o = max(u, 0); g = .035 * (u > 0) + .42 * (1 - np.exp(-o / .05)) + .05 * np.exp(-o * 9) * np.sin(o * 60); r = .42 + .20 * (1 - np.exp(-o / .06)); f = max(o - .30, 0)
        j = .02 * np.sin(t * 70) * np.exp(-o * 8) * (u > 0)
        g_ = self.r.go((.35, 2.35 - .05 * t, 2.35 - .08 * t), (.42 + j, .0, .10), 42, [r, 4.6, .4, .30 + .5 * f, 4., g if u > 0 else 0, -5.2 * f * f, -1.3 * f, 1], (2.4, 4.0, 3.2), (-4, .9, -.5), (2.5, 1.1)); return self.ink(g_, sd)

    def coins(self, t, sd):
        u = t / self.a["dur"]; g = self.r.go((.5 - .35 * u, 1.62, 4.9 - .7 * u), (-.1, 2.0, -6), 52, [], (.4, 4.2, 4.2), (0, 3.9, -9.), (1.0, 1.45), roll=.03); return self.ink(g, sd)

    def bars(self, t, sd):
        a = self.a; L = [1 - I.ease((t - q) / .55) ** 1.5 for q in a["drop"]]; s = a["stop"]; L.append(1 - .085 * min(1, max(0, (t - s) / .12))); L[3] = max(L[3], .915); L = [v * z for v, z in zip(L, (.47, .94, .66, .80))];          # four sums, none of them known: no two alike
        b = I.ease((t - s - .02) / .10); p = I.ease((t - a["pan"][0]) / (a["pan"][1] - a["pan"][0])); P = [max(v, 0) if v > .004 else 0 for v in L] + [5. if t < s - .1 else 3.6 * (1 - b), .12 + .80 * .915 * 5.8 + .02]
        shake = .05 * np.sin(t * 70) * np.exp(-max(t - s - .1, 0) * 9) * (t > s + .1); x = 2.5 + 3.3 * p
        g = self.r.go((x - .9 + shake, 1.15, 10.6 - .9 * p), (x + shake * .6, 3.05, 0), 42, P, (x - 5, 9, 8), (0, 0, 0), (.95, 0), roll=-.035 + .035 * p); return self.ink(g, sd)
