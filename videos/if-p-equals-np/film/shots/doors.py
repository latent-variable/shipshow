"""Three doors in a dark hall, one for each way it could go. args: eye [[pos, at], [pos, at]], dur, open [t, t, t] (99: stays shut; negative: already open), title, lamp (0..1), fov"""
import numpy as np
from kit import gl, typeset
from kit.look import drift, ease

SRC = """
#define BOUNCES 3
uniform sampler2D lab, ttl;
vec3 GL(int i) { return i == 0 ? vec3(.80, .93, 1.05) : i == 1 ? vec3(1.10, .56, .16) : vec3(.40, .42, .43); }
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) { float t; vec3 n;
  t = -ro.y / rd.y; if (t > 1e-4 && t < h.t) { vec3 p = ro + rd * t; vec2 g = floor(p.xz / .6); float c = mod(g.x + g.y, 2.); vec2 e = abs(fract(p.xz / .6) - .5); put(h, t, normalize(vec3((vn(p.xz * 9.) - .5) * .02, 1, (vn(p.xz * 9. + 5.) - .5) * .02)), (c > .5 ? vec3(.30, .29, .26) : vec3(.035, .04, .045)) * (.7 + .5 * fbm(p.xz * 2.)) * (max(e.x, e.y) > .492 ? .4 : 1.), .16, .05); }
  for (int s = 0; s < 2; s++) { float X = s == 0 ? -4.6 : 4.6; t = (X - ro.x) / rd.x; vec3 p = ro + rd * t; if (t > 1e-4 && t < h.t && p.z > 0. && p.y < 4.2) put(h, t, vec3(-sign(X), 0, 0), vec3(.075, .115, .125), .7, .02); }
  t = (4.2 - ro.y) / rd.y; if (t > 1e-4 && t < h.t) put(h, t, vec3(0, -1, 0), vec3(.10), .9, 0.);
  t = -ro.z / rd.z; if (t > 1e-4 && t < h.t) { vec3 p = ro + rd * t; bool hole = false; for (int i = 0; i < 3; i++) if (abs(p.x - float(i - 1) * 2.3) < .55 && p.y < 2.25) hole = true;
    if (!hole && p.y < 4.2) { bool low = p.y < 1.15; vec3 al = (low ? vec3(.030, .060, .068) : vec3(.105, .165, .175)) * (.85 + .3 * fbm(p.xy * 2.)); if (abs(p.y - 1.15) < .02) al = vec3(.02);
      vec2 u = vec2(p.x / 5.2 + .5, 1. - (p.y - 2.62) / 1.3); if (u.x > 0. && u.x < 1. && u.y > 0. && u.y < 1.) al = mix(al, vec3(.80, .74, .58), textureLod(ttl, u, 0.).r * .92);
      put(h, t, vec3(0, 0, 1), al, .55, .03); } }
  for (int i = 0; i < 3; i++) { float X = float(i - 1) * 2.3; vec3 g = GL(i) * P[3 + i];
    for (int k = 0; k < 3; k++) { vec3 c = k == 0 ? vec3(X - .59, 1.15, .02) : k == 1 ? vec3(X + .59, 1.15, .02) : vec3(X, 2.30, .02); vec3 b = k < 2 ? vec3(.045, 1.15, .05) : vec3(.635, .05, .05); if (box(ro, rd, c, b, h.t, t, n)) put(h, t, n, vec3(.045, .040, .036), .35, .05); }
    t = (-3.2 - ro.z) / rd.z; vec3 p = ro + rd * t; if (t > 1e-4 && t < h.t && abs(p.x - X) < 1.1 && p.y < 3. && p.y > 0.) { put(h, t, vec3(0, 0, 1), vec3(.8), 1., 0.); h.emi = g * (i == 2 ? .045 : 1.5) * (.75 + .5 * smoothstep(2.6, .2, length(vec2(p.x - X, (p.y - 1.3) * .8)))); }
    for (int s = -1; s < 2; s += 2) { t = (X + float(s) * 1.1 - ro.x) / rd.x; p = ro + rd * t; if (t > 1e-4 && t < h.t && p.z < -.02 && p.z > -3.3 && p.y < 3. && p.y > 0.) put(h, t, vec3(-float(s), 0, 0), i == 2 ? vec3(.3) : vec3(.75), .9, 0.); }
    float an = P[i], c = cos(an), s = sin(an); vec3 H = vec3(X - .54, 0, -.03); vec3 o = ro - H, d = rd; o.xz = vec2(c * o.x - s * o.z, s * o.x + c * o.z); d.xz = vec2(c * d.x - s * d.z, s * d.x + c * d.z);
    if (box(o, d, vec3(.54, 1.135, 0), vec3(.535, 1.115, .025), h.t, t, n)) { vec3 q = o + d * t; vec3 al = i == 0 ? vec3(.030, .040, .050) : i == 1 ? vec3(.115, .050, .020) * (.6 + .8 * vn(vec2(q.x * 60., q.y * 2.))) : vec3(.16, .155, .145); vec2 u = vec2(q.x / 1.08, 1. - q.y / 2.25);
      if (n.z > .5) { vec2 e = abs(vec2(q.x - .54, abs(q.y - 1.12) - .52)); float m = max(e.x / .40, e.y / .42); if (abs(m - 1.) < .03) al *= .35; float l = textureLod(lab, vec2((u.x + float(i)) / 3., u.y), 0.).r; al = mix(al, i == 2 ? vec3(.70, .68, .62) : vec3(.72, .52, .20), l * .95); }
      n.xz = vec2(c * n.x + s * n.z, -s * n.x + c * n.z); put(h, t, n, al, .32, .05); }
    if (ball(o, d, vec3(1.0, 1.02, .07), .035, h.t, t)) { put(h, t, normalize(o + d * t - vec3(1., 1.02, .07)), vec3(.75, .55, .25), .22, .05); h.metal = true; }
    t = (-.02 - ro.z) / rd.z; p = ro + rd * t; if (t > 1e-4 && t < h.t && p.y < .022 && p.y > 0. && abs(p.x - X) < .53) { put(h, t, vec3(0, 0, 1), vec3(0), 1., 0.); h.emi = GL(i) * (i == 2 ? .5 : 2.2); } }
}"""


class Shot:
    def __init__(self, w, h, a):
        lab = np.zeros((1024, 1536), "f4")
        for i, (s, u) in enumerate((("P = NP", ""), ("P = NP", "slowly"), ("P = NP", ""))):
            lab[:, i * 512:i * 512 + 512] = typeset.mask(512, 1024, [(s, "print", 112, 256, 262, "mm")] + ([(u, "book", 74, 256, 352, "mm")] if u else []))
        import cv2
        F = typeset.font("print", 112); x0 = 1024 + 256 - F.getlength("P = NP") / 2; e0, e1 = int(x0 + F.getlength("P ")), int(x0 + F.getlength("P =")); q = lab[180:345, e0:e1]; yy, xx = np.nonzero(q > .5); cx, cy = e0 + (xx.min() + xx.max()) / 2, 180 + (yy.min() + yy.max()) / 2
        cv2.line(lab, (int(round(cx - 22)), int(round(cy + 46))), (int(round(cx + 22)), int(round(cy - 46))), 1., 9, cv2.LINE_AA)          # struck through the middle of its own equals sign
        T = typeset.mask(2048, 512, [("SUPPOSE", "print", 230, 1024, 200, "mm"), ("PART THREE", "book", 84, 1024, 385, "mm")]) if a.get("title") else np.zeros((512, 2048), "f4")
        self.a = a; self.s = gl.Scene(SRC, w, h, dict(lab=lab, ttl=T)); self.look = dict(exposure=1.15, vignette=.45, grain_=.030, bloom=.14, halation=.05)

    def cam(self, t):
        k = float(ease(t / self.a["dur"])); (p, q), (r, s) = self.a["eye"]; f = lambda a, b: np.array(a, float) + (np.array(b, float) - a) * k
        return dict(pos=f(p, r) + drift(t, .006, 6), at=f(q, s), fov=self.a.get("fov", 42), focus=float(np.linalg.norm(f(p, r) - f(q, s))), ap=.008, roll=self.a.get("roll", 0))

    def frame(self, t, dt, spp, n):
        o = [float(ease((t - q) / 1.5)) for q in self.a["open"]]; f = [min(1., v * 2.2) for v in o]
        C = [(620, 730, 820), (760, 380, 105), (8, 9, 10)]; L = [((-2.3 + 2.3 * i, 2.2, -2.3), .45, tuple(f[i] * c * .55 for c in C[i]), None, -1) for i in range(3)] + [((.5, 4.0, 3.4), .5, (11, 14, 16), None, -1)]
        x = self.s.render(self.cam, t, dt, spp, L, p=lambda u: [1.75 * float(ease((u - q) / 1.5)) for q in self.a["open"]] + [.25 + .75 * v for v in f], seed=n)
        return gl.lamp_at(x, self.cam(t), *self.a["lamp"], 0, 1.)
