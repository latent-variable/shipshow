"""A wall of steel drawers. One is too full. It is pushed, it jams, it is pushed again, and it goes home."""
import numpy as np
from kit import gl, typeset
from kit.look import drift

SRC = """
#define BOUNCES 3
uniform sampler2D ti, cd;
const vec2 C = vec2(1.30, .80);
void face(vec3 ro, vec3 rd, float z, bool only, inout Hit h) {     // fronts of the drawers in the plane z; only = just the open one
  float t = (z - ro.z) / rd.z; if (t < 1e-4 || t >= h.t) return; vec3 p = ro + rd * t; vec2 g = p.xy / C; vec2 id = floor(g + .5), q = (g - id) * C; bool me = id == vec2(0);
  if (only != me) { if (only) return; } vec2 d = abs(q) - (C * .5 - .018); float ed = max(d.x, d.y);
  if (only && ed > 0.) return;
  if (!only && me) return;                                          // the hole the open drawer came out of
  vec3 n = vec3(0, 0, 1); float bev = smoothstep(-.03, -.004, ed); n.xy += (d.x > d.y ? vec2(sign(q.x), 0) : vec2(0, sign(q.y))) * bev * .8;
  float w = fbm(p.xy * 2.2 + id * 7.), sc = smoothstep(.70, .80, vn(vec2(q.x * 3. + id.x * 5., q.y * 160.))) * smoothstep(.55, .75, vn(q * 4. + id * 3.)); n.xy += (vec2(vn(p.xy * 60.), vn(p.xy * 60. + 4.)) - .5) * .05;
  put(h, t, normalize(n), vec3(.085, .105, .085) * (.7 + .6 * w), .38 + .2 * w, .05); if (ed > -.006) h.alb = vec3(.004);
  float chip = smoothstep(.80, .90, fbm(p.xy * 34.) * .75 + .55 * bev); h.alb = mix(h.alb, vec3(.20, .19, .17), (sc * .5 + chip) * .55);
  vec2 l = q - vec2(0, .14); vec2 a = abs(l) - vec2(.30, .105); float m = max(a.x, a.y);
  if (m < 0.) { bool in_ = m < -.022; h.n = normalize(vec3((in_ ? 0. : 1.) * (a.x > a.y ? vec2(sign(l.x), 0) : vec2(0, sign(l.y))) * (m < -.011 ? -1. : 1.) * .8, 1.)); h.alb = vec3(.62, .45, .22) * (.5 + .5 * w); h.metal = true; h.rough = .34;
    if (in_) { h.metal = false; h.rough = .8; h.spec = .02; vec2 u = l / vec2(.556, .166) + .5; float row = clamp(3. - id.x, 0., 8.) * 4. + mod(1. - id.y, 4.); float k = texture(cd, vec2(u.x, (row + 1. - u.y) / 36.)).r; h.alb = mix(vec3(.76, .69, .53) * (.8 + .3 * w), vec3(.05), k); } } }
void pull(vec3 ro, vec3 rd, vec3 c, inout Hit h) { // a cup handle: half a lying cylinder
  vec3 o = ro - c; float A = dot(rd.yz, rd.yz), B = dot(o.yz, rd.yz), K = dot(o.yz, o.yz) - .0064, D = B * B - A * K; if (D < 0.) return; D = sqrt(D);
  for (int s = 0; s < 2; s++) { float t = (-B + (s == 0 ? -D : D)) / A; vec3 p = o + rd * t; if (t > 1e-4 && t < h.t && abs(p.x) < .19 && p.z > 0. && p.y > -.03) { put(h, t, normalize(vec3(0, p.yz)), vec3(.62, .45, .22) * (.6 + .5 * vn(p.xy * 30. + c.xy)), .28, .05); h.metal = true; return; } } }
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) {
  float z = P[0]; face(ro, rd, 0., false, h); face(ro, rd, z, true, h);
  float t; vec3 n;
  vec2 g = (ro.xy + rd.xy * (-ro.z / rd.z)) / C; vec2 b = floor(g + .5); for (int i = -1; i < 2; i++) for (int j = -1; j < 2; j++) { vec2 id = b + vec2(i, j); if (id != vec2(0)) pull(ro, rd, vec3(id * C + vec2(0, -.14), 0.), h); } pull(ro, rd, vec3(0, -.14, z), h);
  if (ro.z > -.01 || rd.z < 0. || true) { vec3 hw = vec3(C.x * .5 - .025, 0, 0);
    for (int s = -1; s < 2; s += 2) if (box(ro, rd, vec3(float(s) * hw.x, -.10, z - 1.1), vec3(.012, .26, 1.1), h.t, t, n)) put(h, t, n, vec3(.10, .11, .09), .4, .05);
    // paper, on edge, packed past the rim; ragged tops
    float k0 = ro.y; for (int i = 0; i < 26; i++) { float zz = z - .05 - float(i) * .062 - .012 * h1(float(i)); float top = .24 + .20 * h1(float(i) * 1.7) + P[1] * .05 * h1(float(i) * 3.) ; float lean = (h1(float(i) * 2.3) - .5) * .05; float wd = .57 + .03 * h1(float(i) * 5.);
      if (box(ro, rd, vec3((h1(float(i) * 9.) - .5) * .03, top * .5 - .19, zz + lean * .3), vec3(wd, top * .5 + .19, .024), h.t, t, n)) { vec3 p = ro + rd * t; vec3 al = vec3(.76, .69, .54) * (.8 + .25 * h1(float(i) * 7.));
        if (abs(n.y) > .5) al *= .45 + .65 * vn(vec2(p.x * 2., (p.z - z) * 900.)); else if (n.z > .5) { vec2 uv = vec2(p.x / 1.24 + .5, (top - p.y) * .9 + h1(float(i)) * .4); al = mix(al, vec3(.05), texture(ti, uv).r * .9); }
        put(h, t, normalize(n + vec3(vn(p.xy * 9.) - .5, 0., vn(p.xy * 9. + 3.) - .5) * .25), al, .8, .015); } } }
  t = (-2.4 - ro.z) / rd.z; if (t > 1e-4 && t < h.t) put(h, t, vec3(0, 0, 1), vec3(.004), .9, .0);
}"""


class Shot:
    """args: out = how far open at the start; pushes = (time, how far open after it), ..."""

    def __init__(self, w, h, a):
        self.a = a
        r = np.random.default_rng(4)
        it = []
        for i in range(36):                                                                  # a column is a year, from 1939 at the right; down it, the quarters. It is February 1943: nothing later has a label yet
            if 4 <= i <= 20: it += [(f"{1938 + i // 4}", "typed", 92, 256, i * 160 + 56, "mm"), (("Jan - Mar", "Apr - Jun", "Jul - Sep", "Oct - Dec")[i % 4], "typed", 50, 256, i * 160 + 122, "mm")]
        from shots.cipher import groups
        k = typeset.typed(1024, 1024, groups(18, 7, 12), 32, 70, 60, 54, 12)
        self.s = gl.Scene(SRC, w, h, dict(cd=(typeset.ink(typeset.mask(512, 5760, it), 2, .3, .8, 1.8) * 255).astype("u1"), ti=(typeset.ink(k, 3, .3, 1., 1.8) * 255).astype("u1")))
        self.look = dict(exposure=1.35, bloom=.06, halation=.06, vignette=.6, grain_=.030, tint=(1.03, 1., .92))

    def z(self, t):
        x = 0. if self.a.get("mode") == "labels" else self.a.get("out", .95)
        for i, (at, to) in enumerate(self.a.get("pushes", [])):
            if t > at:
                u = np.clip((t - at) / .30, 0, 1)
                y = x + (to - x) * (1 - (1 - u) ** 2)
                if u >= 1:
                    s = t - at - .30
                    y += (.030 if to > .05 else .006) * np.exp(-s * 16) * np.sin(s * 40)
                x = y
        return max(0., x)

    def cam(self, t):
        k = t / self.a.get("dur", 3.5)
        if self.a.get("mode") == "labels":        # along the years, back to the first
            e = k * k * (3 - 2 * k)
            p = np.array([-2.7 + 5.35 * e, .30, 1.75 - .35 * e])
            return dict(pos=p + drift(t, .006, 42), at=[p[0] + .28 - .30 * e, .14, 0], fov=40, focus=float(p[2] + .03), ap=.028, roll=.02)
        if self.a.get("cam") == "still":
            return dict(pos=np.array([.75, 1.25, 3.3 - .10 * k]) + drift(t, .008, 43), at=[.02, .16, .2], fov=44, focus=3.2, ap=.024)
        sh = sum(np.exp(-(t - a - .28) * 14) * (t > a + .28) * np.sin((t - a) * 70) for a, _ in self.a.get("pushes", [])) * .008
        return dict(pos=np.array([1.15 - .18 * k, 1.05 + sh, 2.30 - .22 * k]) + drift(t, .008, 41), at=[.02, .04 + sh, .22], fov=42, focus=2.25, ap=.030, roll=-.02)

    def frame(self, t, dt, spp, n):
        L = [((-2.6, 2.9, 1.9), .16, (30, 24, 15.6), None, -1), ((3.5, .5, 4.), .8, (1.8, 2.3, 3.4), None, -1), ((*((-.28, .75) if self.a.get('cam') == 'still' else (-.66, .66)), .12), .02, (.03, .0012, .0004), None, -1)]
        if self.a.get("mode") == "labels":
            c = self.cam(t)["pos"]
            L[0] = ((c[0] - 1.3, 1.9, 1.5), .16, (10, 8, 5.2), None, -1)
        x = self.s.render(self.cam, t, dt, spp, L, lambda u: [self.z(u), 1.], seed=n)
        return gl.lamp(x, self.cam(t), (2.6 + .52, .22, .02) if self.a.get('mode') == 'labels' else (-.28, .75, .03) if self.a.get('cam') == 'still' else (-.66, .66, .03), 1., core=2.4)
