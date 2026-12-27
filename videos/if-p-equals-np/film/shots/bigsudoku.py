"""A sudoku with no far side to it, and a pencil the size of a tree. The answers are written in outwards from the pencil. args: go, fast (how quickly they spread), view, dur, lamp"""
import numpy as np
from kit import gl, typeset
from kit.look import drift, ease
from kit.riso import Layer

SRC = """
#define BOUNCES 2
#define SKY(d) mix(vec3(1.10, .62, .34), vec3(.11, .20, .34), smoothstep(-.02, .32, d.y)) * .75
uniform sampler2D num;
int at(vec2 c) { ivec2 q = ivec2(mod(c, 9.)); int pr[9] = int[9](4, 3, 5, 7, 8, 6, 2, 0, 1), pc[9] = int[9](2, 0, 1, 7, 6, 8, 3, 5, 4), pd[9] = int[9](5, 2, 7, 0, 8, 3, 1, 6, 4); int r = pr[q.y], k = pc[q.x]; ivec2 b = ivec2(floor(c / 9.)); int g = int(mod(float(3 * (r % 3) + r / 3 + k), 9.)); return pd[int(mod(float(g) + floor(h1(vec2(b) + 3.) * 9.), 9.))]; }
void pencil(vec3 ro, vec3 rd, inout Hit h) { vec3 a = vec3(-1.1, .33, 1.9), u = normalize(vec3(.93, 0., -.36)); vec3 v = vec3(0, 1, 0), w = cross(u, v); vec3 o = ro - a; o = vec3(dot(o, u), dot(o, v), dot(o, w)); vec3 d = vec3(dot(rd, u), dot(rd, v), dot(rd, w)); float t; vec3 n;
  float tn = -1e9, tf = 1e9; vec3 N = vec3(0); for (int i = 0; i < 6; i++) { float an = PI / 3. * float(i) + PI / 6.; vec2 m = vec2(cos(an), sin(an)); float q = dot(d.yz, m), s = .33 - dot(o.yz, m); if (abs(q) < 1e-6) { if (s < 0.) return; continue; } float z = s / q; if (q < 0.) { if (z > tn) { tn = z; N = vec3(0, m); } } else tf = min(tf, z); }
  { float q = d.x, z0 = -o.x / q, z1 = (9.5 - o.x) / q; float a0 = min(z0, z1), a1 = max(z0, z1); if (a0 > tn) { tn = a0; N = vec3(-sign(q), 0, 0); } tf = min(tf, a1); }
  if (tn < tf && tn > 1e-4 && tn < h.t) { vec3 p = o + d * tn; vec3 al = p.x > 9.0 ? vec3(.55, .30, .28) : p.x > 8.4 ? vec3(.42, .43, .40) : vec3(.05, .15, .12); if (abs(p.x - 7.9) < .07) al = vec3(.62, .52, .24); put(h, tn, normalize(N.x * u + N.y * v + N.z * w), al, .25, .05); }
  float k = .33 / 1.35; vec3 c = o; float A = d.y * d.y + d.z * d.z - k * k * d.x * d.x, X = o.x + 1.35, B = o.y * d.y + o.z * d.z - k * k * X * d.x, C = o.y * o.y + o.z * o.z - k * k * X * X, D = B * B - A * C; if (D > 0.) for (int s = -1; s < 2; s += 2) { t = (-B + float(s) * sqrt(D)) / A; vec3 p = o + d * t; if (t > 1e-4 && t < h.t && p.x < 0. && p.x > -1.35) { vec3 q = normalize(vec3(-k, normalize(p.yz))); put(h, t, normalize(q.x * u + q.y * v + q.z * w), p.x < -.98 ? vec3(.03) : vec3(.58, .38, .20) * (.8 + .3 * vn(vec2(p.x * 3., atan(p.y, p.z) * 14.))), .5, .03); } } }
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) { float t = -ro.y / rd.y; pencil(ro, rd, h);
  if (t > 1e-4 && t < h.t && t < 900.) { vec3 p = ro + rd * t; vec2 c = floor(p.xz), f = p.xz - c; float px = t * t * .00066 / max(ro.y, .6), py = t * .00066; vec2 e = min(f, 1. - f), b3 = abs(p.xz / 3. - floor(p.xz / 3. + .5)) * 3.; float far = smoothstep(30., 140., t);
    vec3 al = vec3(.70, .66, .57) * (.80 + .28 * fbm(vec2(p.x * .9, p.z * 4.2)) + .10 * (h1(c) - .5)); float ln = max(smoothstep(.020 + py, .020, min(e.x, e.y)) * .55, smoothstep(.075 + py, .075, min(b3.x, b3.y))); al = mix(al, vec3(.030, .032, .036), ln);
    int g = at(c); bool giv = h1(c + 11.) < .30; float R = length(p.xz - vec2(-2.3, 2.3)); float wr = giv ? 1. : smoothstep(0., 1.2, P[0] - R - 1.5 * h1(c + 5.)); vec2 u = vec2((float(g) + clamp((f.x - .5) * 1.12 + .5, .01, .99)) / 9., (clamp((f.y - .5) * 1.12 + .5, .01, .99) + (giv ? 0. : 1.)) / 2.); float m = textureLod(num, u, clamp(log2(t * .00068 * 256. * 2.2), 0., 7.)).r; al = mix(al, giv ? vec3(.030, .032, .036) : vec3(.030, .085, .20), m * wr * (giv ? 1. : .92));
    put(h, t, normalize(vec3((vn(p.xz * 14.) - .5) * .02, 1, (vn(p.xz * 14. + 4.) - .5) * .02)), al, .30, .045); h.emi = mix(vec3(0), vec3(.80, .46, .27) * .7, far * far); h.alb *= 1. - .7 * far; } }"""


def dot(x, px, py, u):
    """the red lamp where everything round it is bright: it is ink there, not light"""
    X, Y, R = int(px * u), int(py * u), int(46 * u); a, b = max(0, Y - R), max(0, X - R); z = x[a:Y + R, b:X + R]; yy, xx = np.mgrid[a:a + z.shape[0], b:b + z.shape[1]].astype("f4"); d = np.hypot(xx - px * u, yy - py * u) / u
    g = (np.clip(1 - d / 44, 0, 1) ** 2.2 * .55)[..., None]; k = np.clip((7.5 - d) * u + .5, 0, 1)[..., None]; z = z * (1 - g * np.array([.1, .8, .85], "f4")); x[a:Y + R, b:X + R] = z * (1 - k) + k * np.array([1.5, .035, .02], "f4")


class Shot:
    def __init__(self, w, h, a):
        L = Layer(2304, 512); u = 1080 / 512
        for i in range(9): L.text(str(i + 1), "print", 420, (i + .5) * 256 * u, 270, "mm").text(str(i + 1), "hand", 500, (i + .5) * 256 * u, 810, "mm")
        self.a = a; self.s = gl.Scene(SRC, w, h, dict(num=L.a)); self.look = dict(exposure=.95, vignette=.42, grain_=.022, bloom=.09, halation=.04, tint=(1.04, 1., .95))

    def cam(self, t):
        k = t / self.a["dur"]
        if "view" in self.a:                                              # another place to stand: [[pos, at], [pos, at], fov]
            (p0, a0), (p1, a1), fv = self.a["view"]; q = lambda x, y: np.array(x, float) * (1 - k) + np.array(y, float) * k; p, z = q(p0, p1), q(a0, a1); return dict(pos=p + drift(t, .004, 3), at=z, fov=fv, focus=float(np.linalg.norm(p - z)), ap=.012, roll=self.a.get("roll", 0))
        e = k ** 1.5; y = 6.2 * (3.6 ** e); return dict(pos=np.array([-1.2 + 1.6 * e, y, 6.0 + 7.5 * e]) + drift(t, .01, 4), at=[.3 + .8 * e, 0, .2 - 9.5 * e], fov=46, ap=.007, roll=.05 - .06 * k)

    def frame(self, t, dt, spp, n):
        x = self.s.render(self.cam, t, dt, spp, [((-62, 21, -37), 2.2, (17500, 11800, 6400), None, -1), ((10, 40, 30), 8, (560, 760, 1100), None, -1)], p=lambda v: [self.a.get("fast", 60) * max(0., v - self.a["go"]) ** 1.5], seed=n)
        x = np.array(x); dot(x, *self.a["lamp"], x.shape[0] / 1080); return x
