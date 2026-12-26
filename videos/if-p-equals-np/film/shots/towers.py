"""Thousands of sheets, stacked in the dark like a town. An aisle, and the lamp at the end of it."""
import numpy as np
from kit import gl, typeset
from kit.look import drift
from shots.cipher import groups

SRC = """
#define BOUNCES 3
uniform sampler2D ti;
void stack(vec3 ro, vec3 rd, vec2 id, inout Hit h) {
  float H = P[0] * (1.1 + 1.9 * h1(id * 1.7) ) * (h1(id + 40.) < .12 ? .35 : 1.); if (id.x == 0.) return; if (abs(id.x) == 1.) H *= .85;
  vec3 c0 = vec3(id.x * .98 + .10 * sign(id.x), 0., -id.y * 1.16); float t; vec3 n;
  if (!box(ro, rd, c0 + vec3(0, H * .5, 0), vec3(.60, H * .5 + .01, .66), 1e4, t, n)) return;
  int m = 5; float y = 0.; for (int k = 0; k < m; k++) { float hh = H / float(m) * (.7 + .6 * h1(id + float(k) * 3.1)); if (k == m - 1) hh = max(.05, H - y); float a = (h1(id * 3. + float(k)) - .5) * .20; vec2 of = (vec2(h1(id + float(k) * 5.), h1(id + float(k) * 7.)) - .5) * .085;
    vec3 c = c0 + vec3(of.x, y + hh * .5, of.y); y += hh; float cs = cos(a), sn = sin(a); mat2 M = mat2(cs, sn, -sn, cs); vec3 o = ro - c, d = rd; o.xz = M * o.xz; d.xz = M * d.xz;
    if (box(o, d, vec3(0), vec3(.40, hh * .5, .52), h.t, t, n)) { vec3 p = o + d * t; float ly = p.y + c.y; vec3 al; vec3 nn = n; float ro_ = .85;
      if (abs(n.y) > .5) { vec2 uv = p.xz / vec2(.80, 1.04) + .5; float ik = texture(ti, uv).r; al = mix(vec3(.74, .67, .53), vec3(.05), ik); }
      else { float u = n.x != 0. ? p.z : p.x; float l1 = vn(vec2(u * .7, ly * 520.)), l2 = vn(vec2(u * 1.1 + 3., ly * 150.)), l3 = vn(vec2(u * .3, ly * 34.));
        al = vec3(.74, .69, .57) * (.40 + .62 * l1 + .20 * l2 + .10 * l3); al *= mix(vec3(1), vec3(.80, .74, .66), step(.6, h1(floor(ly * 13.) + id.x)) * .9);
        nn = normalize(n + vec3(n.z * (l2 - .5) * .5, (l1 - .5) * 1.1, n.x * (l2 - .5) * .5));
        if (n.z != 0. ) { float s = smoothstep(.012, .008, abs(abs(p.x) - .0)); al = mix(al, vec3(.34, .25, .15), s * step(.35, h1(id + float(k) * 9.))); } }
      nn.xz = nn.xz * M; put(h, t, nn, al, ro_, .015); } } }
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) {
  float t = -ro.y / rd.y; if (t > 1e-4 && t < h.t) { vec3 p = ro + rd * t; put(h, t, normalize(vec3((vn(p.xz * 30.) - .5) * .04, 1., (vn(p.xz * 30. + 5.) - .5) * .04)), vec3(.045, .036, .028) * (.6 + .8 * fbm(p.xz * 2.)), .30, .05); }
  t = (P[1] - ro.y) / rd.y; if (t > 1e-4 && t < h.t) put(h, t, vec3(0, -1, 0), vec3(.05), .9, .01);
  // walk the grid
  vec2 s = vec2(.98, 1.16); vec2 g = vec2(ro.x, -ro.z) / s, dg = vec2(rd.x, -rd.z) / s; vec2 c = floor(g + .5); vec2 st = sign(dg), dl = 1. / max(abs(dg), vec2(1e-6)), sd = (c + st * .5 - g) / (dg + vec2(1e-9));
  for (int i = 0; i < 44; i++) { if (abs(c.x) < 14. && c.y > -4. && c.y < 34.) { for (int k = 0; k < 1; k++) stack(ro, rd, c, h); } float nx = min(sd.x, sd.y); if (nx > h.t + 1.) break; if (sd.x < sd.y) { sd.x += dl.x; c.x += st.x; } else { sd.y += dl.y; c.y += st.y; } }
}"""


class Shot:
    def __init__(self, w, h, a):
        self.a = a
        k = typeset.typed(1024, 1332, groups(30, 6, 8), 34, 90, 110, 40, 8)
        self.s = gl.Scene(SRC, w, h, dict(ti=(typeset.ink(k, 3, .3, 1., 1.8) * 255).astype("u1")))
        self.look = dict(exposure=1.45, bloom=.08, halation=.06, vignette=.55, grain_=.030, tint=(1.05, 1., .90))

    def cam(self, t):
        k = t / self.a.get("dur", 3.5)
        return dict(pos=np.array([.12, 1.42 + .10 * k, 1.9 - 1.5 * k]) + drift(t, .010, 31), at=[.30, 1.36 + .05 * k, -8.], fov=47, focus=4.5, ap=.022)

    def frame(self, t, dt, spp, n):
        L = [((0., 3.55, -z), .10, (c * 1.0, c * .76, c * .46), None, -1) for z, c in ((3.2, 13), (10.5, 17), (19., 14))] + [((.32, 1.62, -26.), .06, (2.2, .08, .03), None, -1)]
        x = self.s.render(self.cam, t, dt, spp, L, [1.0, 4.2], seed=n)
        return gl.lamp(x, self.cam(t), (.36, 1.75, -27.), 1.)
