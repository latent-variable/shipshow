"""Paper with numbers on it. mode 'stamp': a date, struck in ink, whole. 'page': five-digit groups under
a lens. 'pad': the same groups lit from below. 'word': one typed word over a row of groups; it is a prop and claims nothing. The digits are ours, drawn at random: no real telegram is shown or implied."""
import numpy as np
from kit import gl, typeset
from kit.look import drift, keys

W, H = 4096, 4096
SRC = """
#define BOUNCES 2
uniform sampler2D ti, tp, th;
float Hf(vec2 p) { return P[0] * (.5 * sin(p.x * 1.1 + 1.) * sin(p.y * .9) + .35 * vn(p * .9 + 3.)) + P[1] * pow(max(0., abs(p.x) - 1.15), 2.); }
void sheet(vec3 ro, vec3 rd, float y0, vec2 off, float rot, int id, inout Hit h) {
  float t = max(rd.y > 0. ? .006 : .001, (y0 + .5 - ro.y) / rd.y * step(.5 + y0, ro.y)), lt = t; bool ok = false; float cs = cos(rot), sn = sin(rot); mat2 M = mat2(cs, sn, -sn, cs);
  for (int i = 0; i < 90 && t < min(h.t, 30.); i++) { vec3 p = ro + rd * t; vec2 q = M * (p.xz - off); float d = p.y - y0 - Hf(q); if (d < (rd.y > 0. ? -.0004 : .0001)) { ok = true; break; } if (rd.y > 0. && p.y > y0 + .8) return; lt = t; t += max(d * .6, .0006 * t); }
  if (!ok || t >= h.t) return; vec3 p = ro + rd * t; vec2 q = M * (p.xz - off); if (abs(q.x) > 1.6 || abs(q.y) > 1.6) return;
  vec2 uv = q / 3.2 + .5; vec2 e = vec2(1. / 4096., 0); float lod = max(0., log2(t * 2. * tan(cq0.x * PI / 360.) / R.y * 1280. * .8));
  if (id > 0) uv = fract(uv + vec2(0., .37 * float(id)));
  float ik = textureLod(ti, uv, lod).r; vec3 al = textureLod(tp, uv, lod).rgb;
  float k = P[2]; vec2 g = vec2(textureLod(th, uv - e.xy, lod).r - textureLod(th, uv + e.xy, lod).r, textureLod(th, uv - e.yx, lod).r - textureLod(th, uv + e.yx, lod).r) * k;
  vec2 c = vec2(textureLod(ti, uv - e.xy * 2., lod).r - textureLod(ti, uv + e.xy * 2., lod).r, textureLod(ti, uv - e.yx * 2., lod).r - textureLod(ti, uv + e.yx * 2., lod).r) * P[3];
  vec2 s = vec2(Hf(q - e.xy * 40.) - Hf(q + e.xy * 40.), Hf(q - e.yx * 40.) - Hf(q + e.yx * 40.)) / (80. / 4096.);
  vec2 nn = (g - c + s) * M; put(h, t, normalize(vec3(nn.x, 1., nn.y)), mix(al, vec3(P[4], P[5], P[6]), ik), mix(.8, .6, ik), mix(.015, .02, ik));
  h.emi = float(id == 0) * al * al * P[7] * (1. - ik) * vec3(1., .93, .80) * (.03 + .97 * exp(-dot(q - vec2(P[8], P[9]), q - vec2(P[8], P[9])) * 1.5)); }
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) {
  if (ro.y < -1.) return;
  if (rd.y < 0. || ro.y < 1.) { sheet(ro, rd, 0., vec2(0), 0., 0, h); if (P[10] > .5) { sheet(ro, rd, -.02, vec2(2.35, -1.4), .16, 1, h); sheet(ro, rd, -.04, vec2(-2.2, -2.1), -.11, 2, h); sheet(ro, rd, -.06, vec2(.4, -3.3), .05, 3, h); } }
  float t = (-.12 - ro.y) / rd.y; if (t > 1e-4 && t < h.t) { vec3 p = ro + rd * t; put(h, t, vec3(0, 1, 0), vec3(.05, .032, .02) * (.7 + .6 * fbm(p.xz * vec2(1., 14.))), .35, .04); } }
"""


def groups(rows, cols, seed):
    r = np.random.default_rng(seed)
    return ["  ".join("".join(str(d) for d in r.integers(0, 10, 5)) for _ in range(cols)) for _ in range(rows)]


class Shot:
    def __init__(self, w, h, a):
        self.a, m = a, a["mode"]
        al, ht = typeset.paper(H, W, 11 if m == "stamp" else 21, {"stamp": (.80, .73, .60), "page": (.78, .70, .55), "pad": (.86, .82, .72), "word": (.84, .79, .68)}[m])
        if m == "stamp":
            g = typeset.mask(W, H, [(a["text"][0], "print", 500, 1830, 2010, "mm"), (a["text"][1], "print", 500, 1830, 2500, "mm")])
            k = typeset.ink(g, 5, .55, 5.)
            ghost = typeset.ink(np.roll(g, (26, 15), (0, 1)), 9, .9, 12) * .16
            k = np.maximum(k, ghost)
            ht = ht * 1.4
        elif m == "word":
            k = np.maximum(typeset.typed(W, H, [a["text"]], 230, 1700, 2100, 400, 8), typeset.typed(W, H, groups(4, 6, 31), 110, 1300, 2420, 200, 9))
            k = typeset.ink(k, 3, .30, 1.8, 1.7)
        else:
            z = 86
            rows, x0, y0 = groups(int(H / (z * 1.75)) - 3, 10, a.get("seed", 3)), 330 if m == "page" else 420, 260
            if a.get("close"):                              # the same digits, 2.3 times nearer: drawn larger, so the ink holds up
                q = 2.3; cx, cy = W / 2 + 385, H / 2 - 62
                x0, y0, z = cx + (x0 - cx) * q, cy + (y0 - cy) * q, int(z * q)
            k = typeset.typed(W, H, rows, z, x0, y0, z * 1.75, a.get("seed", 3))
            k = typeset.ink(k, 3, .30, 1.6, 1.9)
        self.s = gl.Scene(SRC, w, h, dict(ti=(k * 255).astype("u1"), tp=(al * 255).astype("u1"), th=ht.astype("f4")))
        self.look = {"stamp": dict(exposure=1.25, vignette=.6, grain_=.030, halation=.04, tint=(1.04, 1., .92)),
                     "page": dict(exposure=1.3, vignette=.6, grain_=.030, halation=.05, tint=(1.05, 1., .90)),
                     "word": dict(exposure=1.35, vignette=.6, grain_=.028, halation=.05, tint=(.98, 1., .97)),
                     "pad": dict(exposure=1.10, vignette=.6, grain_=.028, bloom=.12, halation=.08, tint=(1.0, 1., .97))}[m]

    def cam(self, t):
        a, m = self.a, self.a["mode"]
        k = t / a.get("dur", 3.)
        if m == "stamp":
            return dict(pos=np.array([-.86 + .20 * k, 1.04 - .06 * k, 1.56]) + drift(t, .006, 4), at=[-.32 + .14 * k, 0, .10], fov=44, focus=1.72, ap=.030, roll=-.035)
        if m == "word":
            return dict(pos=np.array([-.16 + .10 * k, .66, .62 - .04 * k]) + drift(t, .004, 15), at=[.0 + .08 * k, 0, .02], fov=36, focus=.90, ap=.016, roll=.05)
        if m == "page":
            p, q = np.array(a.get("from", (-.75, .80, .95))), np.array(a.get("to", (-.15, .74, .80)))
            return dict(pos=p + (q - p) * k + drift(t, .004, 5), at=np.array(a.get("at0", (-.45, 0, .2))) + (np.array(a.get("at1", (.2, 0, .1))) - np.array(a.get("at0", (-.45, 0, .2)))) * k, fov=a.get("fov", 34), focus=a.get("focus", 1.12), ap=a.get("ap", .022), roll=a.get("roll", .06))
        if a.get("close"):                              # one group, so near it is only ink
            return dict(pos=np.array([.30 - .05 * k, .34, .44 - .02 * k]) + drift(t, .002, 7), at=[.20 - .03 * k, 0, .02], fov=34, focus=.55, ap=.014, roll=-.05)
        return dict(pos=np.array([-.55 + .42 * k, .80 - .05 * k, 1.05 - .10 * k]) + drift(t, .004, 6), at=[-.10 + .22 * k, 0, .05], fov=40, focus=1.22 - .08 * k, ap=.020, roll=.09)

    def frame(self, t, dt, spp, n):
        m, a = self.a["mode"], self.a
        if m == "stamp":
            L, p, q = [((-3.4, .85, -1.9), .16, (27, 23, 16.6), None, -1), ((3, 4, 3), 1., (1.6, 1.9, 2.6), None, -1)], [.05, 0, .010, .30, .035, .028, .045], (1.62, .10, -2.05)
        elif m in ("page", "word"):
            L, p, q = [((2.3, 1.0, -2.0), .12, (25, 21, 14.5), None, -1), ((-3, 3, 3), 1., (.5, .65, 1.0), None, -1)], [.10, .25, .010, .10, .035, .03, .045, 0, 0, 0, 1], a.get("lamp", (.72, .10, -.95) if m == "page" else (-.62, .05, -.28))
        else:
            off = keys(t, *[(x, (y,)) for x, y in a.get("light", ((0, 1.), (9, 1.)))])[0]
            L, p, q = [((-2.4, 1.2, -1.8), .2, (1.2 * off + .05, 1.2 * off + .07, 1.3 * off + .12), None, -1)], [.03, .1, .008, .06, .03, .03, .04, .62 * off, .15, .05, 1], (.62, .05, -.42) if a.get('close') else (.78, .05, -.86)
        x = self.s.render(self.cam, t, dt, spp, L, p, seed=n)
        if a.get("lamp_at"):
            return gl.lamp_at(x, self.cam(t), *a["lamp_at"])
        return gl.lamp(x, self.cam(t), q, 1.)
