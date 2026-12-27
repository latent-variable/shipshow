"""An exam hall wall in the morning: four clocks, an hour each, and the papers finding their hours. args: land [t, t, t] (when three of
the papers get there), swap (the last one tries the wrong hour first, and moves), dur, lamp"""
import numpy as np
from kit import gl, typeset
from kit.look import drift, ease
from kit.riso import Layer

SRC = """
#define BOUNCES 3
#define SKY(d) vec3(.17, .22, .28)
uniform sampler2D face, sheet; uniform vec4 A0[4], A1[4], B0[4], B1[4];
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) { float t; vec3 n; float k = clamp((tm - tt.x) / max(tt.y - tt.x, 1e-5), 0., 1.);
  t = -ro.z / rd.z; if (t > 1e-4 && t < h.t) { vec3 p = ro + rd * t; bool low = p.y < -.98; float g = vn(p.xy * 60.) - .5, e = vn(p.xy * 60. + 9.) - .5; vec3 al = low ? vec3(.085, .20, .17) : vec3(.62, .70, .62); al *= .92 + .14 * fbm(p.xy * 1.7); if (abs(p.y + .98) < .018) al = vec3(.03, .06, .05); put(h, t, normalize(vec3(g * .10, e * .10, 1.)), al, low ? .3 : .6, .03); }
  if (abs(rd.y) > 1e-5) { t = (-1.62 - ro.y) / rd.y; vec3 p = ro + rd * t; if (t > 1e-4 && t < h.t) put(h, t, vec3(0, 1, 0), vec3(.16, .10, .06), .3, .04); }
  if (box(ro, rd, vec3(0, -.0, .03), vec3(9., .022, .03), h.t, t, n)) put(h, t, n, vec3(.24, .14, .07), .35, .04);
  for (int i = 0; i < 4; i++) { vec2 c = vec2(-1.86 + 1.24 * float(i), .72); float R = .43;
    vec3 o = ro - vec3(c, 0); float a = dot(rd.xy, rd.xy), b = dot(o.xy, rd.xy), q = b * b - a * (dot(o.xy, o.xy) - R * R);
    if (q > 0.) { t = (-b - sqrt(q)) / a; float z = o.z + rd.z * t; if (t > 1e-4 && t < h.t && z > 0. && z < .13) { put(h, t, vec3((o.xy + rd.xy * t) / R, 0), vec3(.05, .055, .06), .25, .05); }
      t = (.13 - o.z) / rd.z; vec2 p = o.xy + rd.xy * t; float l = length(p); if (t > 1e-4 && t < h.t && l < R && l > R - .045) put(h, t, normalize(vec3(-p / l * (l - R + .022) * 14., 1.)), vec3(.05, .055, .06), .25, .05);
      t = (.09 - o.z) / rd.z; p = o.xy + rd.xy * t; l = length(p); if (t > 1e-4 && t < h.t && l < R - .044) { vec2 u = vec2((p.x / .78 + .5 + float(i)) / 4., .5 - p.y / .78); float m = textureLod(face, u, 0.).r; put(h, t, vec3(0, 0, 1), mix(vec3(.80, .77, .68), vec3(.02), m), .5, .03); } }
    vec4 A = mix(A0[i], A1[i], k), B = mix(B0[i], B1[i], k); float cz = cos(A.w), sz = sin(A.w), cx = cos(B.x), sx = sin(B.x);          // the paper: hung by its top edge, so it swings
    o = ro - A.xyz; vec3 d = rd; o.xy = vec2(cz * o.x + sz * o.y, -sz * o.x + cz * o.y); d.xy = vec2(cz * d.x + sz * d.y, -sz * d.x + cz * d.y); o.yz = vec2(cx * o.y + sx * o.z, -sx * o.y + cx * o.z); d.yz = vec2(cx * d.y + sx * d.z, -sx * d.y + cx * d.z);
    vec3 H = vec3(.47, .615, 0); t = 1e5; vec3 q3 = vec3(0); bool on = false; float tn = -o.z / d.z; q3 = o + d * tn; q3.y += H.y; float bow = .05 * B.y * sin(q3.y * 4.); tn = (bow - o.z) / d.z; q3 = o + d * tn; q3.y += H.y;
    if (tn > 1e-4 && tn < h.t && abs(q3.x) < H.x && abs(q3.y) < H.y) { vec2 u = vec2((q3.x / (2. * H.x) + .5 + float(i)) / 4., .5 - q3.y / (2. * H.y)); vec3 al = textureLod(sheet, u, 0.).rgb; vec3 nn = normalize(vec3((vn(q3.xy * 5. + float(i) * 7.) - .5) * .12, .2 * B.y * cos(q3.y * 4.), 1.)); nn.yz = vec2(cx * nn.y - sx * nn.z, sx * nn.y + cx * nn.z); nn.xy = vec2(cz * nn.x - sz * nn.y, sz * nn.x + cz * nn.y); put(h, tn, nn, al * al, .7, .02); } }
  // the window, out of the picture to the left: what is not glass keeps the sun off the wall
  if (abs(rd.x) > 1e-5) { t = (-4.6 - ro.x) / rd.x; vec3 p = ro + rd * t; if (t > 1e-4 && t < h.t && p.z > .4) { vec2 w = vec2(p.z - 3.3, p.y - 2.2); vec2 f = abs(fract(w / vec2(.95, .95)) - .5); if (max(f.x, f.y) > .44 || abs(w.x) > 1.9 || abs(w.y) > 1.9) put(h, t, vec3(1, 0, 0), vec3(.25), .9, 0.); } }
}"""


def clock(hour):
    L = Layer(512, 512); u = 1080 / 512; c = 540
    for i in range(60):
        a = i * np.pi / 30; r0 = 408 if i % 5 else 380; L.line([(c + r0 * np.sin(a), c - r0 * np.cos(a)), (c + 440 * np.sin(a), c - 440 * np.cos(a))], 7 if i % 5 else 17)
    for i in range(1, 13): a = i * np.pi / 6; L.text(str(i), "print", 132, c + 306 * np.sin(a), c - 306 * np.cos(a), "mm")
    a = hour * np.pi / 6
    L.poly([(c + x * np.cos(a) + y * np.sin(a), c + x * np.sin(a) - y * np.cos(a)) for x, y in ((-22, -50), (22, -50), (13, 236), (0, 262), (-13, 236))]); L.poly([(c - 14, c + 70), (c + 14, c + 70), (c + 8, c - 390), (c - 8, c - 390)]); L.disc(c, c, 34)
    return L.a


def dot(x, px, py, u):
    """the red lamp where everything round it is bright: it is ink there, not light"""
    X, Y, R = int(px * u), int(py * u), int(46 * u); a, b = max(0, Y - R), max(0, X - R); z = x[a:Y + R, b:X + R]; yy, xx = np.mgrid[a:a + z.shape[0], b:b + z.shape[1]].astype("f4"); d = np.hypot(xx - px * u, yy - py * u) / u
    g = (np.clip(1 - d / 44, 0, 1) ** 2.2 * .55)[..., None]; k = np.clip((7.5 - d) * u + .5, 0, 1)[..., None]; z = z * (1 - g * np.array([.1, .8, .85], "f4")); x[a:Y + R, b:X + R] = z * (1 - k) + k * np.array([1.5, .035, .02], "f4")


class Shot:
    def __init__(self, w, h, a):
        self.a = a; S = []
        for i, (s, c) in enumerate(zip(("FRENCH", "PHYSICS", "HISTORY", "MATH"), ((.97, .90, .68), (.70, .84, .94), (.97, .78, .72), (.93, .93, .88)))):
            L = Layer(940, 1230); r = np.random.default_rng(i); u = 1080 / 1230; W = 940 * u
            L.text(s, "print", {"PHYSICS": 158, "HISTORY": 158}.get(s, 176), W / 2, 205, "mm").line([(80, 330), (W - 80, 330)], 12).line([(80, 350), (W - 80, 350)], 4); K = Layer(940, 1230); y = 430
            for q in range(4):
                L.text(str(q + 1), "print", 128, 122, y + 40, "mm")
                for j in range(2): K.rect(200, y + 8 + j * 58, (W - 290) * (1 if j == 0 else r.uniform(.3, .85)), 21)
                y += 160
            m = typeset.ink(L.f(), i + 3, .3, 1.2, 1.7)[..., None]; k = K.f()[..., None] * .62; pap = np.array(c, "f4") * (1 + .02 * typeset.noise(1230, 940, 3, i))[..., None]; S.append(pap * (1 - m) * (1 - k) + .12 * np.maximum(m, k))
        self.s = gl.Scene(SRC, w, h, dict(face=np.hstack([clock(q) for q in (9, 10, 11, 12)]), sheet=(np.clip(np.hstack(S), 0, 1) * 255).astype("u1")))
        self.look = dict(exposure=1.12, vignette=.38, grain_=.022, bloom=.06, halation=.02, tint=(1.03, 1., .95))

    def cam(self, t):
        k = t / self.a["dur"]
        if "view" in self.a:                                              # another place to stand: [[pos, at], [pos, at], fov]
            (p0, a0), (p1, a1), fv = self.a["view"]; q = lambda x, y: np.array(x, float) * (1 - k) + np.array(y, float) * k; p, z = q(p0, p1), q(a0, a1); return dict(pos=p + drift(t, .004, 3), at=z, fov=fv, focus=float(np.linalg.norm(p - z)), ap=.012, roll=self.a.get("roll", 0))
        return dict(pos=np.array([-.75 + .30 * k, -.42, 3.95 - .22 * k]) + drift(t, .004, 3), at=[.02, -.12, 0], fov=43, focus=4.0, ap=.012, roll=-.035)

    def place(self, t):
        A, B = [], []; X = [-1.86, -.62, .62, 1.86]
        for i, q in enumerate(self.a["land"] + [self.a["swap"]]):
            slot = (0, 2, 1, 3)[i]; u = np.clip((t - q) / .20 + 1, 0, 1); e = 1 - (1 - u) ** 2; far = np.array([(-1.0, 1.0, .4, 0)[i], -1.5, 2.3]); x = X[slot]; z = .035; tilt = 0.
            if i == 3:                                            # it had an hour, and it is the wrong one
                e = float(ease((t - q) / .26)); x = X[3]; p = np.array([X[1] + (X[3] - X[1]) * e, -.09 - .10 * np.sin(np.pi * e), .035 + .62 * np.sin(np.pi * e)]); tilt = -.30 * np.sin(2 * np.pi * e); sw = .55 * np.sin(np.pi * e) + (.10 * np.sin((t - q - .26) * 26) * np.exp(-(t - q - .26) * 9) if t > q + .26 else 0)
            else: p = np.array([x, -.09, z]) * e + far * (1 - e); tilt = (1 - e) * (.7, -.6, .5)[i]; v = t - q; sw = 1.2 * (1 - e) + (.16 * np.exp(-v * 9) * abs(np.sin(v * 22)) if v > 0 else 0)
            A.append((*map(float, p), float(tilt + (.012, -.016, .010, -.02)[i]))); B.append((float(-sw), float(min(1, abs(sw) * 1.4)), 0., 0.))
        return A, B

    def frame(self, t, dt, spp, n):
        (a0, b0), (a1, b1) = self.place(t), self.place(t + dt * .5)
        o = [1, 2, 0, 3]; s = self.s                                              # the sheet's words follow the paper, not the place
        for k, v in (("A0", a0), ("A1", a1), ("B0", b0), ("B1", b1)): s.u(k, [v[i] for i in (0, 1, 2, 3)])
        x = s.render(self.cam, t, dt, spp, [((-9.4, 5.6, 6.6), .22, (1750, 1420, 960), None, -1), ((1.5, 3.4, 4.5), 1.4, (2.6, 3.8, 5.0), None, -1)], seed=n)
        x = np.array(x); dot(x, *self.a["lamp"], x.shape[0] / 1080); return x
