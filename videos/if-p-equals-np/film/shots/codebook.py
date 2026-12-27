"""A page of digits, and it comes off; under it is a book of numbers and words. Then the book is shut. The groups and words are ours.
args: peel (the page starts to come away), shut (the cover starts to turn), dur, lamp"""
import numpy as np
from kit import gl, typeset
from kit.look import drift, ease
from kit.riso import Layer

SRC = """
#define BOUNCES 2
uniform sampler2D pg, rt, lf;
const vec2 HS = vec2(.80, 1.06);
bool sheet(vec3 ro, vec3 rd, float t, inout Hit h, vec2 a, float so, float w, bool cur, vec3 n, float c) { vec2 b = vec2(-a.y, a.x); vec2 q = a * so + b * w - vec2(.80, 0); if (abs(q.x) > HS.x || abs(q.y) > HS.y || t < 1e-4 || t > h.t) return false; vec2 u = q / (2. * HS) + .5; bool back = dot(n, -rd) < 0. ? !cur : cur; vec3 al = vec3(.70, .64, .48) * (.93 + .1 * vn(q * 9.)); float m = textureLod(pg, u, 0.).r; al = mix(al, back ? al * .80 : vec3(.045, .045, .06), back ? m * .6 : m); put(h, t, n, al, .75, .015); return true; }
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) { float t; vec3 n;
  t = -ro.y / rd.y; if (t > 1e-4 && t < h.t) { vec3 p = ro + rd * t; float g = vn(p.xz * 70.); put(h, t, normalize(vec3((g - .5) * .35, 1, (vn(p.xz * 70. + 4.) - .5) * .35)), vec3(.028, .085, .062) * (.75 + .5 * fbm(p.xz * 2.)), .7, .025); }
  // the block of pages, its boards, and the left side, which is the cover when it turns
  if (box(ro, rd, vec3(.83, .018, 0), vec3(.86, .018, 1.14), h.t, t, n)) put(h, t, n, vec3(.055, .030, .022), .5, .04);
  if (box(ro, rd, vec3(.80, .115, 0), vec3(.80, .08, 1.07), h.t, t, n)) { vec3 p = ro + rd * t; if (n.y > .5) { float e = p.x; float m = textureLod(rt, vec2(p.x / 1.6, p.z / 2.14 + .5), 0.).r; vec3 al = vec3(.74, .70, .58) * (.90 + .1 * vn(p.xz * 7.)) * (.45 + .55 * smoothstep(0., .22, e)); put(h, t, normalize(vec3(-.38 * exp(-e * 7.), 1., 0.)), mix(al, vec3(.030), m), .7, .02); } else put(h, t, n, vec3(.62, .56, .42) * (.45 + .55 * vn(vec2(p.y * 520., (p.x + p.z) * 2.))), .85, .01); }
  float an = P[1], c = cos(an), s = sin(an); vec3 o = ro - vec3(0, .115, 0), d = rd; vec3 O = vec3(c * o.x + s * o.y, -s * o.x + c * o.y, o.z), D = vec3(c * d.x + s * d.y, -s * d.x + c * d.y, d.z);
  if (box(O, D, vec3(.83, .105, 0), vec3(.86, .020, 1.14), h.t, t, n)) { vec3 q = O + D * t; bool lab = n.y > .5 && abs(q.x - .84) < .42 && abs(q.z + .52) < .16; float cl = vn(q.xz * 230.); vec3 al = lab ? vec3(.66, .60, .46) : vec3(.075, .040, .030) * (.7 + .6 * cl); if (lab && max(abs(q.x - .84) / .42, abs(q.z + .52) / .16) > .0) { vec2 f = vec2(.42, .16) - abs(vec2(q.x - .84, q.z + .52)); if (abs(min(f.x, f.y) - .025) < .004) al *= .25; } n = vec3(c * n.x - s * n.y, s * n.x + c * n.y, n.z); put(h, t, normalize(n + (cl - .5) * .10), al, lab ? .8 : .45, .04); }
  if (box(O, D, vec3(.80, .045, 0), vec3(.79, .040, 1.06), h.t, t, n)) { vec3 q = O + D * t; if (n.y < -.5) { float e = q.x; float m = textureLod(lf, vec2(1. - q.x / 1.6, q.z / 2.14 + .5), 0.).r; vec3 al = vec3(.74, .70, .58) * (.90 + .1 * vn(q.xz * 7.)) * (.45 + .55 * smoothstep(0., .22, e)); vec3 N = normalize(vec3(-.38 * exp(-e * 7.), -1., 0.)); put(h, t, vec3(c * N.x - s * N.y, s * N.x + c * N.y, N.z), mix(al, vec3(.030), m), .7, .02); } else put(h, t, vec3(c * n.x - s * n.y, s * n.x + c * n.y, n.z), vec3(.62, .56, .42) * (.5 + .5 * vn(vec2(q.y * 520., q.z * 2.))), .85, .01); }
  // the loose page: flat, then round a roll, then over on its own back
  float C = P[0], r = .15, y0 = .203; if (C > -2.4) { vec2 a = normalize(vec2(.90, .43)), b = vec2(-a.y, a.x); vec2 X = vec2(dot(ro.xz, a), dot(ro.xz, b)), V = vec2(dot(rd.xz, a), dot(rd.xz, b));
    t = (y0 - ro.y) / rd.y; vec2 q = X + V * t; if (q.x < C) sheet(ro, rd, t, h, a, q.x, q.y, false, vec3(0, 1, 0), C);
    t = (y0 + 2. * r - ro.y) / rd.y; q = X + V * t; if (q.x < C) sheet(ro, rd, t, h, a, 2. * C - q.x + PI * r, q.y, true, vec3(0, 1, 0), C);
    vec2 oo = vec2(X.x - C, ro.y - y0 - r), dd = vec2(V.x, rd.y); float A = dot(dd, dd), B = dot(oo, dd), Dq = B * B - A * (dot(oo, oo) - r * r); if (Dq > 0.) for (int k = -1; k < 2; k += 2) { t = (-B + float(k) * sqrt(Dq)) / A; vec2 z = oo + dd * t; if (z.x < 0. || t < 1e-4 || t > h.t) continue; float th = atan(z.x, -z.y); vec2 nn = z / r; if (sheet(ro, rd, t, h, a, C + r * th, X.y + V.y * t, true, vec3(a.x * nn.x, nn.y, a.y * nn.x), C)) break; } }
}"""
RIGHT = "harbor hat heavy help hidden home hospital hotel hour house hundred".split()
LEFT = "factory false family father ferry few field film find finger fire".split()


def leaf(words, start, seed):
    L = Layer(1200, 1605); u = 1080 / 1605; r = np.random.default_rng(seed); g = start; WW = 1200 * u; y = 98
    for w in words: L.text(f"{g:04d}", "typed", 74, 105, y, "lm").text(w, "print", 74, 372, y, "lm").line([(100, y + 44), (WW - 80, y + 44)], 1.6); g += int(r.integers(3, 29)); y += 88.5
    L.line([(338, 40), (338, 1040)], 3); return (typeset.ink(L.f(), seed, .12, 1.2, 2.3) * 255).astype("u1")


class Shot:
    def __init__(self, w, h, a):
        r = np.random.default_rng(60); L = Layer(1200, 1590); u = 1080 / 1590; WW = 1200 * u
        for j in range(12):
            for i in range(3): L.text("".join(map(str, r.integers(0, 10, 5))), "typed", 74, WW / 2 + (i - 1) * 262, 88 + j * 82, "mm")
        self.a = a; self.s = gl.Scene(SRC, w, h, dict(pg=(typeset.ink(L.f(), 4, .3, 1., 1.8) * 255).astype("u1"), rt=leaf(RIGHT, 3071, 5), lf=leaf(LEFT, 2418, 6))); self.look = dict(exposure=1.30, vignette=.5, grain_=.026, bloom=.05, halation=.03, tint=(1.0, 1.02, .96))

    def cam(self, t):
        k = float(ease(t / self.a["dur"])); return dict(pos=np.array([.55 - .20 * k, 2.62 + .10 * k, 1.42]) + drift(t, .005, 4), at=[.42 - .20 * k + .55 * float(ease((t - self.a["shut"]) / .9)), .1, .03], fov=42, focus=2.8, ap=.012, roll=.05 - .03 * k)

    def frame(self, t, dt, spp, n):
        a = self.a; p = lambda u: [2.05 - 5.6 * float(ease((u - a["peel"]) / 1.15) if u < a["peel"] + 1.15 else 1.), np.pi * (1 - float(ease((u - a["shut"]) / .75)) ** 1.35) + .0]
        x = self.s.render(self.cam, t, dt, spp, [((-2.2, 2.3, -1.9), .16, (31, 26, 17), None, -1), ((3, 3, 3), 1., (.5, .8, 1.0), None, -1)], p=p, seed=n); return gl.lamp_at(x, self.cam(t), *a["lamp"], 0, 1.)
