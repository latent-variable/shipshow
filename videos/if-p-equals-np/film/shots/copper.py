"""A copper plate, engraved as we watch. P, what can be solved quickly. Round it NP, what can be checked quickly: P is
inside. args: p, items_p, np, items_np, close, stop, dur,
view (two cameras: place, target), lamp (place in the picture)"""
import cv2
import numpy as np
from kit import gl, typeset
from kit.look import drift, ease
from kit.riso import Layer

W, H = 2880, 1620
SRC = """
#define BOUNCES 2
uniform sampler2D ink, met;
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) {
  float t = -ro.z / rd.z; if (t < 1e-4 || t > h.t) return; vec3 p = ro + rd * t; vec2 uv = vec2(p.x / 16. + .5, .5 - p.y / 9.);
  if (abs(p.x) > 8.4 || abs(p.y) > 4.9) { put(h, t, vec3(0, 0, 1), vec3(.02, .017, .015), .5, .03); return; }
  vec2 e = vec2(1. / 2880., 0.), f = vec2(0., 1. / 1620.); float lod = .3;
  float g = textureLod(ink, uv, lod).r; vec2 d = vec2(textureLod(ink, uv - e, lod).r - textureLod(ink, uv + e, lod).r, textureLod(ink, uv + f, lod).r - textureLod(ink, uv - f, lod).r);
  vec4 m = textureLod(met, uv, 0.); vec3 n = normalize(vec3(-d * 1.5 + (m.rg - .5) * vec2(.05, .30), 1.));
  float edge = smoothstep(8.4, 8.25, abs(p.x)) * smoothstep(4.9, 4.75, abs(p.y));
  put(h, t, n, mix(vec3(.94, .50, .30) * (.80 + .30 * m.b), vec3(.012, .010, .010), g), mix(.72 + .08 * m.b, .85, g), .04); h.metal = g < .5; if (edge < .5) h.n = normalize(vec3(p.xy * .05, .6)); }
"""
P_IN = [("add two numbers", 0, -86), ("sort a list", 0, -4), ("the shortest way home", 0, 78)]
NP_IN = [("the timetable", -615, -95), ("the bitcoin key", 612, -95), ("a giant sudoku", 612, 95), ("packing the truck", -604, 95)]
CX, CY, RP, RN = 960, 560, 262, 470
XP, XN = 372, 860                # both rings are wider than they are high, so that every label has room


class Shot:
    def __init__(self, w, h, a):
        self.a = a
        r = np.random.default_rng(3); b = cv2.GaussianBlur(r.standard_normal((H, W)).astype("f4"), (0, 0), sigmaX=60, sigmaY=.7); b /= b.std()
        b2 = typeset.noise(H, W, 200, 4)
        self.met = np.stack([np.full((H, W), .5, "f4"), np.clip(.5 + .16 * b, 0, 1), np.clip(.5 + .10 * b + .18 * b2, 0, 1), b * 0], -1).astype("f4")
        self.s = gl.Scene(SRC, w, h, dict(met=self.met))
        self.look = dict(exposure=2.1, vignette=.35, bloom=.08, grain_=.022, contrast=1.05)
        self.base = None

    def art(self, t):
        a = self.a; L = Layer(W, H)
        X = lambda r: r * (XP / RP if r < RP + 20 else XN / RN)
        def arc(r, e, wd, off=-90, n=260):
            if e > 0:
                q = np.radians(off) + np.linspace(0, 2 * np.pi * min(e, 1), max(3, int(n * min(e, 1)))); L.line(np.stack([CX + X(r) * np.cos(q), CY + r * np.sin(q)], 1), wd)
        ep = float(ease((t - a["p"]) / .9)); en = float(ease((t - a["np"]) / 1.2))
        c = float(ease((t - a["close"]) / (a["stop"] - a["close"]))) ** 1.1; rn = RN - (RN - RP) * .60 * c
        # the ground of P: fine level lines, cut after its edge
        ef = float(np.clip((t - a["p"] - .5) / 1.2, 0, 1))
        for i, y in enumerate(np.arange(-RP + 9, RP, 9)):
            if i / (2 * RP / 9) < ef:
                q = np.sqrt(max(RP ** 2 - y ** 2, 0)); q *= XP / RP; L.line([(CX - q, CY + y), (CX + q, CY + y)], 1, 60)
        arc(RP, ep, 7); arc(RP - 11, ep, 2); arc(rn, en, 7, -60); arc(rn + 11, en, 2, -60)
        def word(s, face, z, x, y, t0, v=1.):
            e = float(np.clip((t - t0) / .35, 0, 1))
            if e > 0:
                m = Layer(W, H).text(s, face, z, x, y, "mm", v=max(v, .01)); q = np.nonzero(m.a.any(0))[0]
                if len(q): cut = int(q[0] + (q[-1] - q[0] + 2) * e); m.a[:, cut:] = 0; g = cv2.dilate(m.a, np.ones((37, 37), "u1")) if v else m.a; L.a[:] = np.maximum((L.a * (1 - 1. * (g > 60) * (m.a.max() > 0))).astype("u1"), m.a)
        word("P", "print", 140, CX, CY - 160, a["p"] + .1)
        for i, (s, x, y) in enumerate(P_IN): word(s, "print", 50, CX + x, CY + y + 40, a["items_p"] + .45 * i)
        word("NP", "print", 124, CX, CY - (rn + RP) / 2, a["np"] + .1) if c < .02 else word("NP", "print", 100 - 34 * c, CX, CY - (rn + RP) / 2, a["np"])
        for i, (s, x, y) in enumerate(NP_IN): word(s, "print", 48, CX + x, CY + y, a["items_np"] + .42 * i)
        if a.get("plain"): return L.a
        gone = 1. - float(np.clip((t - a["close"] - .8) / .6, 0, 1))
        if gone <= 0: return L.a
        word("solved quickly", "print", 68, 290, 78, a["p"] + .5, gone); word("checked quickly", "print", 68, 1630, 78, a["np"] + .5, gone)
        if t > a["p"] + .6: L.line([(330, 136), (CX - XP * .74, CY - RP * .69)], 2)
        if t > a["np"] + .7: L.line([(1590, 136), (CX + XN * .62, CY - RN * .80)], 2)
        return L.a

    def cam(self, t):
        (p0, a0), (p1, a1) = self.a["view"]; k = float(ease(t / self.a["dur"])); d = drift(t, .02, 9); m = lambda x, y: np.array(x, float) * (1 - k) + np.array(y, float) * k
        p, q = m(p0, p1) + d, m(a0, a1)
        return dict(pos=p, at=q, fov=44, focus=float(np.linalg.norm(p - q)), ap=self.a.get("ap", .05), roll=.012)

    def frame(self, t, dt, spp, n):
        self.s.set_tex("ink", self.art(t))
        a = self.a; k = t / a["dur"]
        x = self.s.render(self.cam, t, dt, spp, [((-6 + 10 * k, 5.4, 5.2), 3.4, (30, 27, 23), None, -1), ((7, -6, 9), 4.5, (17, 18, 19), None, -1), ((-9 + 4 * k, -2, 7), 3.4, (17, 14, 11), None, -1), ((5.5, 6, 6), 3., (15, 13, 11), None, -1)], seed=n)
        return gl.lamp_at(x, self.cam(t), *a["lamp"], 0, .8 + .2 * np.cos(2 * np.pi * t / 2.4))
