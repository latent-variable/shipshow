"""A machine for yes and no. Questions go in on cards; it thinks about the first for a long time, and then hardly at all. args: cards [t of each card going in], says [[t, 1 yes or 0 no], ...], dur, lamp"""
import numpy as np
from kit import gl, typeset
from kit.look import drift, ease

SRC = """
#define BOUNCES 3
#define SKY(d) (vec3(.55, .42, .28) * .22 * smoothstep(.0, 1., d.y))
uniform sampler2D lab, crd;
void jewel(vec3 ro, vec3 rd, vec3 c, float on, vec3 col, float which, inout Hit h) { float t; vec3 n; vec3 o = ro - c; float zt = (.05 - o.z) / rd.z; vec3 q = o + rd * zt; float r = length(q.xy); if (zt > 1e-4 && zt < h.t && r < .36 && r > .295) { float k = (r - .3275) / .0325; put(h, zt, normalize(vec3(q.xy / r * k * 1.2, 1.)), vec3(.62, .46, .24), .22, .05); h.metal = true; }
  if (ball(o, rd, vec3(0, 0, -.40), .52, h.t, t)) { vec3 p = o + rd * t; if (p.z > 0.02 && length(p.xy) < .30) { n = normalize(p - vec3(0, 0, -.40)); vec2 g = p.xy; float rib = .75 + .25 * cos(length(g) * 150.); vec2 u = vec2(g.x / .62 + .5, .5 - g.y / .62); float ink = textureLod(lab, vec2((u.x + which) * .5, u.y), max(0., log2(t * .8))).r; put(h, t, n, col * .10, .06, .05); float f = exp(-dot(g, g) * 9.); h.emi = col * (.010 + on * 2.0 * f) * mix(rib, .0, ink) + vec3(1., .85, .6) * on * f * f * .5 * (1. - ink); } } }
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) { float t; vec3 n;
  t = -ro.z / rd.z; if (t > 1e-4 && t < h.t) { vec3 p = ro + rd * t; vec2 s = abs(p.xy - vec2(0, -.70)); if (!(s.x < .47 && s.y < .035)) { float w = fbm(vec2(p.x * 1.4, p.y * 26.) + 4.) ; float ring = .5 + .5 * sin(p.y * 60. + 9. * fbm(p.xy * vec2(1.2, 3.))); vec3 al = mix(vec3(.115, .042, .016), vec3(.24, .095, .035), w * .7 + ring * .3); put(h, t, normalize(vec3((vn(p.xy * vec2(6., 120.)) - .5) * .03, (vn(p.xy * vec2(6., 120.) + 3.) - .5) * .05, 1.)), al, .20, .05); } else { t = (-.3 - ro.z) / rd.z; put(h, t, vec3(0, 0, 1), vec3(.004), 1., 0.); } }
  for (int k = 0; k < 2; k++) if (box(ro, rd, vec3(0, -.70 + (k == 0 ? .062 : -.062), .015), vec3(.52, .027, .03), h.t, t, n)) { put(h, t, n, vec3(.62, .46, .24), .24, .05); h.metal = true; } for (int k = -1; k < 2; k += 2) if (box(ro, rd, vec3(.495 * float(k), -.70, .015), vec3(.025, .089, .03), h.t, t, n)) { put(h, t, n, vec3(.62, .46, .24), .24, .05); h.metal = true; }
  for (int i = 0; i < 6; i++) { vec2 c = vec2(i % 3 == 0 ? -1.42 : i % 3 == 1 ? 0. : 1.42, i < 3 ? 1.02 : -1.02); if (ball(ro, rd, vec3(c, -.03), .055, h.t, t)) { put(h, t, normalize(ro + rd * t - vec3(c, -.03)), vec3(.62, .46, .24), .25, .05); h.metal = true; } }
  jewel(ro, rd, vec3(-.62, .22, 0), P[0], vec3(1., .56, .12), 0., h); jewel(ro, rd, vec3(.62, .22, 0), P[1], vec3(.45, .80, 1.), 1., h);
  for (int k = 0; k < 2; k++) { float d = P[2 + k]; if (d > .999 || d < -.5) continue; float z0 = .92 * (1. - d); float th = .20; vec3 o = ro - vec3(0, -.70 , 0), dd = rd; float c = cos(th), s = sin(th); if (z0 < .01) continue; vec3 nn = vec3(0, c, s); float tt = -dot(o, vec3(0, c, s) * vec3(1, 1, 1)) / dot(dd, vec3(0, c, s)); vec3 p = o + dd * tt; float l = dot(p, vec3(0, -s, c)); if (tt > 1e-4 && tt < h.t && abs(p.x) < .43 && l > -.02 && l < z0) { vec2 u = vec2(p.x / .86 + .5, (z0 - l) / .92); u.y = 1. - u.y; float cut = u.x + (1. - u.y) * 0.; float ink = textureLod(crd, u, max(0., log2(tt))).r; put(h, tt, nn, mix(vec3(.80, .70, .50) * (.95 + .08 * vn(p.xz * 70.)), vec3(.03, .025, .03), ink), .7, .02); } }
}"""


class Shot:
    def __init__(self, w, h, a):
        lab = np.concatenate([typeset.mask(768, 768, [("YES", "print", 270, 384, 384, "mm")]), typeset.mask(768, 768, [("NO", "print", 310, 384, 384, "mm")])], 1); c = typeset.mask(1024, 1096, [("?", "print", 760, 512, 560, "mm")]); import cv2
        r = np.random.default_rng(3); [cv2.rectangle(c, (70 + i * 56, 60 + int(r.integers(3)) * 60), (92 + i * 56, 104 + 0), .0, 1) for i in range(0)]
        cv2.rectangle(c, (34, 34), (990, 1062), 1., 5); self.a = a; self.s = gl.Scene(SRC, w, h, dict(lab=lab, crd=c)); self.look = dict(exposure=1.2, vignette=.45, grain_=.026, bloom=.20, halation=.08)

    def cam(self, t):
        k = float(ease(t / self.a["dur"])); return dict(pos=np.array([.75 - .75 * k, -.05 + .10 * k, 3.6 - .75 * k]) + drift(t, .008, 9), at=[.05 - .05 * k, -.16 + .22 * k, 0], fov=40, focus=3.3 - .6 * k, ap=.012, roll=-.03 * (1 - k))

    def frame(self, t, dt, spp, n):
        S = self.a["says"]

        def st(u):
            y = no = 0.
            for i, (q, v) in enumerate(S):
                e = S[i + 1][0] if i + 1 < len(S) else 1e9; b = float(np.clip((u - q) / .06, 0, 1)) * (1. if u < e - .05 else float(np.exp(-(u - e + .05) / .10)))
                if v: y = max(y, b)
                else: no = max(no, b)
            K = [q for q in self.a["cards"] if u >= q - .5][-2:]; D = [float(np.clip((u - q + .5) / .5, 0, 1)) for q in K]; D = [-1. + 0 if d <= 0 else d * d * .999 for d in D] + [-1., -1.]; return [y, no, D[0], D[1]]
        y, no = st(t)[:2]; L = [((-2.6, 2.6, 2.8), .5, (26, 19, 12), None, -1), ((1.2, -2.8, 3.2), .6, (5, 5.4, 6.2), None, -1), ((-.62, .22, .45), .16, (3.2 * y, 1.8 * y, .4 * y), None, -1), ((.62, .22, .45), .16, (1.3 * no, 2.4 * no, 3.1 * no), None, -1)]
        x = self.s.render(self.cam, t, dt, spp, L, p=st, seed=n); return gl.lamp_at(x, self.cam(t), *self.a["lamp"], 0, 1.).astype("f4")
