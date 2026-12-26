"""One dark table, one light, sheets of paper. What is on them changes with args.mode; see MODES at the foot.
Through the whole section: a secret is handwritten, a page of the pad is typed, what is sent is on a telegram card.
All the arithmetic is worked out here, a digit at a time, tens dropped. The messages and digits are ours; the telegram in 'doc' is real."""
import cv2
import numpy as np
from kit import gl, typeset
from kit.look import drift, ease, keys
from kit.riso import Layer

SRC = """
#define BOUNCES 2
uniform sampler2D s0, s1, s2, s3, s4, s5, gob, h0; uniform vec4 A[6], B[6], G, K; uniform vec3 Wd;
vec4 tx(int i, vec2 u, float l) { if (i == 0) return textureLod(s0, u, l); if (i == 1) return textureLod(s1, u, l); if (i == 2) return textureLod(s2, u, l); if (i == 3) return textureLod(s3, u, l); if (i == 4) return textureLod(s4, u, l); return textureLod(s5, u, l); }
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) {
  for (int i = 0; i < 6; i++) { vec4 a = A[i], b = B[i]; if (b.w < 0.) continue; float c = cos(a.w), s = sin(a.w), cp = cos(b.x), sp = sin(b.x);
    vec3 o = ro - a.xyz, d = rd; o.xz = vec2(c * o.x + s * o.z, -s * o.x + c * o.z); d.xz = vec2(c * d.x + s * d.z, -s * d.x + c * d.z); o.z += b.z;
    o.yz = vec2(cp * o.y - sp * o.z, sp * o.y + cp * o.z); d.yz = vec2(cp * d.y - sp * d.z, sp * d.y + cp * d.z);
    float t = -o.y / d.y; if (t < 1e-4 || t >= h.t) continue; if (K.y > 1.5 && i < 2 && abs(ro.z + rd.z * t) > .8) continue; vec3 q = o + d * t; if (abs(q.x) > b.y || q.z < 0. || q.z > 2. * b.z) continue;
    vec2 uv = clamp(vec2(q.x / b.y * .5 + .5, q.z / (2. * b.z)), .002, .998); vec2 sz = vec2(textureSize(s0, 0)); float l = max(0., log2(t * 2. * tan(cq0.x * PI / 360.) / R.y / (2. * b.z) * 1500.)) * .8; vec4 k = tx(i, uv, l); if (k.a < .25) continue;
    vec2 w = vec2(vn(q.xz * 3. + float(i) * 9.) - vn(q.xz * 3. + vec2(.2, 0) + float(i) * 9.), vn(q.xz * 3.) - vn(q.xz * 3. + vec2(0, .2))) * .22 + (vec2(vn(q.xz * 210.), vn(q.xz * 210. + 7.)) - .5) * .07;
    if (i == 0 && K.w > 0.) { vec2 e = vec2(1. / 1024., 0); w += K.w * vec2(textureLod(h0, uv - e.xy, 0.).r - textureLod(h0, uv + e.xy, 0.).r, textureLod(h0, uv - e.yx, 0.).r - textureLod(h0, uv + e.yx, 0.).r); }
    vec3 n = normalize(vec3(w.x, 1., w.y)); n.yz = vec2(cp * n.y + sp * n.z, -sp * n.y + cp * n.z); n.xz = vec2(c * n.x - s * n.z, s * n.x + c * n.z);
    put(h, t, n, k.rgb * k.rgb, b.w > .5 ? .36 : .82, b.w > .5 ? .045 : .012);
    if (k.a < .6 && K.y > .5 && K.y < 1.5) { float g = (k.a - .25) / .35; h.alb = vec3(.004); h.emi = vec3(1., .20, .025) * 7. * g * g * (.4 + .9 * vn(q.xz * 60. + tm * 3.)); } }
  float t; vec3 n;
  if (K.x > 0.) { vec4 a = A[1]; float c = cos(a.w), s = sin(a.w); vec3 o = ro - vec3(a.x, K.x * .5 - .003, a.z), d = rd; o.xz = vec2(c * o.x + s * o.z, -s * o.x + c * o.z); d.xz = vec2(c * d.x + s * d.z, -s * d.x + c * d.z);
    if (box(o, d, vec3(0), vec3(B[1].y, K.x * .5, B[1].z), h.t, t, n)) { vec3 q = o + d * t; float e = vn(vec2(q.y * 420., (abs(n.x) > .5 ? q.z : q.x) * 1.5)); put(h, t, vec3(c * n.x - s * n.z, n.y, s * n.x + c * n.z), vec3(.60, .52, .37) * (.25 + .75 * e), .85, .01); if (q.z < -B[1].z + .10) h.alb = vec3(.16, .025, .018); } }
  t = -ro.y / rd.y; if (t > 1e-4 && t < h.t) { vec3 p = ro + rd * t; float g = fbm(p.xz * vec2(1.3, 17.)); put(h, t, normalize(vec3((g - .5) * .05, 1., 0.)), Wd * (.45 + 1.1 * g), .42, .035); }
  if (G.z > 0.) { t = (2.2 - ro.y) / rd.y; if (t > 1e-4 && t < h.t && rd.y > 0.) { vec2 u = (ro + rd * t).xz * G.w + G.xy; if (textureLod(gob, clamp(u, .003, .997), 0.).r > .5) put(h, t, vec3(0, -1, 0), vec3(0), 1., 0.); } }
}"""
BONE, PAD, GRAM, NIGHT = (.80, .75, .64), (.79, .68, .47), (.66, .62, .47), (.045, .05, .055)
INKS = dict(ink=(.05, .06, .13), black=(.05, .045, .04), red=(.45, .05, .04), white=(.86, .88, .86), dim=(.36, .39, .40), pencil=(.25, .25, .26))
_p = {}


def sheet(w, h, base, inks=(), seed=1, age=.6, alpha=None):
    """inks: (name, 0..1 mask). h pixels stand for 1080 units."""
    k = (w, h, base, seed, age)
    if k not in _p:
        _p[k] = typeset.paper(h, w, seed, base, age)[0].astype("f4")
    x = _p[k]
    for name, m in inks:
        m = np.clip(m.f() if isinstance(m, Layer) else m, 0, 1)[..., None]
        x = x * (1 - m) + m * np.array(INKS[name], "f4")
    a = np.ones((h, w), "f4") if alpha is None else alpha
    return (np.clip(np.dstack([np.sqrt(np.clip(x, 0, 1)), a]), 0, 1) * 255).astype("u1")


def soft(L, seed=2, bite=.35, spread=1.2, gain=1.7):
    return typeset.ink(L.f(), seed, bite, spread, gain)


def card(s, face, base, ink, seed, size=640, w=800, h=1000, dy=0):
    L = Layer(w, h).text(s, face, size, 540 * w / h, 540 + dy, "mm")
    if base == GRAM:
        L.line([(60, 90), (1080 * w / h - 60, 90)], 5).line([(60, 104), (1080 * w / h - 60, 104)], 2).line([(60, 990), (1080 * w / h - 60, 990)], 3)
    return sheet(w, h, base, [(ink, soft(L, seed, .30, 1.6))], seed)


def digits(m):
    return "".join("%02d" % (ord(c) - 64) for c in m)


def plus(a, b):
    return "".join(str((int(x) + int(y)) % 10) for x, y in zip(a, b))


def minus(a, b):
    return "".join(str((int(x) - int(y)) % 10) for x, y in zip(a, b))


def letters(d):
    return "".join(chr(64 + int(d[i:i + 2])) if 1 <= int(d[i:i + 2]) <= 26 else "?" for i in range(0, len(d), 2))


PAGE = "".join(map(str, np.random.default_rng(1942).integers(0, 10, 400)))
FITS = ["MEETATNOON", "SELLTHEDOG", "TRUSTNOONE", "BUYMOREJAM", "TELLNOBODY", "SENDMYHATS"]
MANY = "MEETATNOON SELLTHEDOG TRUSTNOONE BUYMOREJAM SENDMYHATS TELLNOBODY THEYAREOUT COMEATONCE STAYINSIDE FEEDTHECAT TAKETHEBUS LEAVETHEKEY BRINGMONEY RAINISLATE IAMATHOTEL WAITFORSUE BURNLETTER SENDNOTHIN GOODNIGHTS PAINTITRED CALLMYWIFE THESOUPWAS CHANGECARS OPENWINDOW LOSETHEMAP DOTHEDISHES NOTTUESDAY ASKTHECOOK FORGETITAL WEARTHETIE KEEPDRIVIN SHESINLOVE CROSSRIVER HEKNOWSYOU ITWASABOOK EATSOMETHIN".split()
MANY = [m for m in MANY if len(m) == 10]
A_, B_ = "MEETATNOON", "TELLNOBODY"


def row(L, s, face, size, x0, dx, y, n=99, every=1, gap=0):
    for i, c in enumerate(s[:n]):
        L.text(c, face, size, x0 + (i // every) * dx * every + (i % every) * dx * (1 - gap) + (dx * gap * (every - 1) / 2), y, "mm")
    return L


class Shot:
    def __init__(self, w, h, a):
        self.a, self.m = a, a["mode"]
        self.K, self.G, self.wd = [0, 0, 0, 0], [0, 0, 0, 1], (.060, .036, .022)
        self.look = dict(exposure=1.35, vignette=.6, grain_=.030, halation=.05, bloom=.05, tint=(1.03, 1., .93))
        self.eye = a.get("eye")
        self.S = [None] * 6                                         # texture, place (x, y, z, rot), (pitch, half width, half height, gloss)
        self.L = [((-2.4, 2.2, -1.6), .16, (24, 19, 12.5), None, -1), ((3, 3, 3), 1., (.5, .7, 1.1), None, -1)]
        self.C = [[(0, 2.1, 1.5), (0, 0, .05)], [(0, 2.0, 1.4), (0, 0, .05)]]
        self.fov, self.ap, self.lamp = 40, .018, a.get("lamp", (.93, .12))
        getattr(self, "set_" + self.m)()
        if self.eye: self.C = self.eye                               # another place to stand
        if "wood" in a: self.wd = tuple(a["wood"])
        if "tint" in a: self.look["tint"] = tuple(a["tint"])
        t = {"s%d" % i: (s[0] if s else np.zeros((2, 2, 4), "u1")) for i, s in enumerate(self.S)}
        t["gob"] = getattr(self, "gobo", np.zeros((2, 2), "u1")); t["h0"] = getattr(self, "relief", np.zeros((2, 2), "f4"))
        self.s = gl.Scene(SRC, w, h, t); self.pose = [list(s[1]) if s else [0] * 4 for s in self.S]; self.size = [list(s[2]) if s else [0, 0, 0, -1] for s in self.S]

    def cam(self, t):
        k = float(ease(t / self.a["dur"])) * .5 + .5 * t / self.a["dur"]; (p0, a0), (p1, a1) = self.C; m = lambda x, y: np.array(x, float) * (1 - k) + np.array(y, float) * k
        p, q = m(p0, p1) + drift(t, .005, 12), m(a0, a1)
        return dict(pos=p, at=q, fov=self.fov, focus=float(np.linalg.norm(p - q)), ap=self.ap, roll=self.a.get("roll", .015))

    def pool(self, x, z, power=1., y=1.7, c=.86, rgb=(30, 23, 14.5), side=-.5):
        """a lamp hanging over one place"""
        return ((x + side, y, z - .7), .09, tuple(v * power for v in rgb), (-side, -y, .7), c)

    def frame(self, t, dt, spp, n):
        f = getattr(self, "do_" + self.m, None)
        on = 1.
        if f:
            on = f(t); on = 1. if on is None else on
        self.s.u("A", [tuple(map(float, p)) for p in self.pose]); self.s.u("B", [tuple(map(float, p)) for p in self.size]); self.s.u("G", tuple(map(float, self.G))); self.s.u("K", tuple(map(float, self.K))); self.s.u("Wd", self.wd)
        x = self.s.render(self.cam, t, dt, spp, self.L, seed=n)
        return gl.lamp_at(x, self.cam(t), *self.lamp, 0, (.8 + .2 * np.cos(2 * np.pi * t / 2.4)) * (1 if self.lamp[0] > 0 else 0))

    # ---------------------------------------------------------------- the title, pressed into black paper with no ink
    def set_title(self):
        W, H = 2400, 1350
        m = typeset.mask(W, H, [("PART TWO", "print", 250, W // 2, 560, "mm"), ("THE PAGE", "book", 92, W // 2, 800, "mm")]); self.relief = cv2.GaussianBlur(m, (0, 0), 1.6)
        self.S[0] = sheet(W, H, (.085, .09, .10), seed=3), (0, .01, 0, 0), (0, 2.1, 1.18, 0); self.K[3] = 1.5
        self.C = [[(0, 2.5, .7), (0, 0, .02)], [(0, 2.36, .62), (0, 0, .02)]]; self.fov = 42; self.look.update(exposure=2.0, tint=(.98, 1., 1.03), vignette=.35)

    def do_title(self, t):
        k = t / self.a["dur"]; e = float(np.clip(t / 1.8, 0, 1) * np.clip((self.a["dur"] - t) / .7, 0, 1))
        self.L = [((-4.6 + 3.0 * k, .55, -1.9 + .5 * k), .12, (74 * e, 78 * e, 84 * e), None, -1)]

    # ---------------------------------------------------------------- a pad; the top page is used and comes off
    def set_pad(self):
        def page(o, seed):
            L = Layer(1000, 1300)
            for j in range(13):
                for i in range(4): L.text(PAGE[(o + j * 20 + i * 5) % 380:][:5], "typed", 52, 135 + i * 188, 175 + j * 66, "mm")
            L.text(str(seed), "typed", 40, 720, 70, "mm")
            return sheet(1000, 1300, PAD, [("black", soft(L, seed))], seed)
        self.K[0] = .34; self.S[0] = page(0, 41), (0, .352, 0, .10), (0, .72, .94, 0); self.S[1] = page(123, 42), (0, .345, 0, .10), (0, .72, .94, 0)
        self.C = [[(1.55, 1.95, 2.1), (.05, .18, .05)], [(1.15, 1.95, 1.95), (.0, .25, -.02)]]; self.fov = 40; self.ap = .03
        self.L = [((-2.6, 1.9, -1.2), .14, (24, 18, 11), None, -1), ((2.6, 1.2, 3.2), .6, (4.0, 3.6, 3.2), None, -1)]
        if self.a.get("cold"): self.L = [((2.4, 1.9, -1.8), .14, (13, 18, 21), None, -1), ((-1.5, 1.2, 3.4), .6, (3.0, 3.0, 3.0), None, -1)]; self.C = [[(-1.45, 1.75, 2.15), (0, .2, .05)], [(-1.2, 1.9, 1.95), (0, .22, 0)]]; self.look["tint"] = (.95, 1., 1.03)

    def do_pad(self, t):
        q = float(ease((t - self.a.get("tear", 99)) / 1.5)); self.size[0][0] = 1.15 * q; k = float(ease((t - self.a.get("tear", 99) - .9) / 1.1)); self.pose[0][1] = .352 + 1.3 * k; self.pose[0][2] = -1.7 * k; self.pose[0][0] = -.9 * k

    # ---------------------------------------------------------------- a message into numbers, a page added. args letters, nums, page, sum
    def set_words(self):
        self.S[0] = self.words(0), (0, .01, 0, -.02), (0, 1.62, .911, 0); self.C = [[(-.12, 2.30, 1.20), (-.04, 0, -.06)], [(.10, 2.24, 1.12), (.06, 0, -.05)]]; self.fov = 48

    def words(self, t):
        a = self.a; H, Y, R, N = (Layer(1920, 1080) for _ in range(4)); m = "COMEHOME"; d = digits(m); p = PAGE[40:56]; s = plus(d, p); n = lambda t0, r: int(max(0, (t - t0) * r)); X, D = 455, 84
        for i, c in enumerate(m[:n(a["letters"], 9)]): H.text(c, "hand", 120, X + (2 * i + .5) * D, 260, "mm")
        row(H, d, "hand", 96, X, D, 420, n(a["nums"], 14)); row(Y, p, "typed", 100, X, D, 565, n(a["page"], 14)); row(R, s, "typed", 100, X, D, 760, n(a["sum"], 14))
        for w, y, t0, L, f in (("message", 420, a["nums"], H, "hand"), ("page", 565, a["page"], Y, "typed"), ("send", 760, a["sum"], R, "typed")):
            if t > t0: L.text(w, f, 66, 390, y, "rm")
        if t > a["sum"]: R.line([(210, 655), (1790, 655)], 4)
        if t > a["sum"] + 1.0: N.text("3 + 7 is 10: keep the 0", "hand", 64, 520, 880, "lm").line([(570, 850), (556, 812)], 4)
        return sheet(1920, 1080, BONE, [("ink", soft(H, 4, .2, 1.)), ("black", soft(Y)), ("black", soft(R, 5)), ("ink", N)], 7)

    def do_words(self, t):
        self.s.set_tex("s0", self.words(t))

    # ---------------------------------------------------------------- 5 + 3 = 8 under a lamp that moves along. args at = [..three times]
    def set_sum(self):
        self.wd = (.045, .030, .020); c = self.a.get("back"); g = (("8", "typed", GRAM, "black"), ("3", "typed", PAD, "black"), ("5", "hand", BONE, "ink")) if c else (("5", "hand", BONE, "ink"), ("3", "typed", PAD, "black"), ("8", "typed", GRAM, "black"))
        for i, (s, f, b, k) in enumerate(g): self.S[i] = card(s, f, b, k, 11 + i, 900 if f == "hand" else 760), (-1.32 + 1.32 * i, .01, 0, (.03, -.025, .02)[i]), (0, .42, .525, 0)
        for i, s in enumerate(("\u2212" if c else "+", "=")):
            L = Layer(300, 300); q = 540
            if s != "=": L.rect(q - 330, q - 40, 660, 80)
            if s == "+": L.rect(q - 40, q - 330, 80, 660)
            if s == "=": L.rect(q - 330, q - 170, 660, 80).rect(q - 330, q + 90, 660, 80)
            self.S[3 + i] = sheet(300, 300, (.55, .50, .40), alpha=L.f(), seed=9), (-.66 + 1.32 * i, .004, 0, 0), (0, .11, .11, 0)
        self.C = [[(-.16, 2.75, 1.55), (-.06, 0, .06)], [(.10, 2.62, 1.45), (.04, 0, .06)]]; self.fov = 42
        if c: self.look["tint"] = (.94, 1., 1.04); self.wd = (.030, .036, .038)

    def do_sum(self, t):
        rgb = (15, 21, 24) if self.a.get("back") else (30, 23, 14.5); sd = .5 if self.a.get("back") else -.5
        self.L = [self.pool(-1.32 + 1.32 * i, 0, .03 + .37 * float(ease((t - q) / .35)) if t > q - .01 else .012, rgb=rgb, side=sd, c=.90) for i, q in enumerate(self.a["at"])]
        for i in range(3): self.size[i][3] = 0
        if t < self.a["at"][2]: self.size[2][3] = -1
        if self.a.get("back"):                                     # the page is taken away
            k = float(ease((t - self.a["away"]) / .9)); self.pose[1][2] = 1.7 * k; self.pose[1][0] = .5 * k; self.pose[1][3] = -.025 + .4 * k

    # ---------------------------------------------------------------- the stolen number
    def set_steal(self):
        self.S[0] = card("8", "typed", GRAM, "black", 13, 760), (0, .01, 0, -.06), (0, .62, .775, 0); self.C = [[(-.9, 1.25, 1.35), (.02, 0, .02)], [(-.55, 1.15, 1.10), (.02, 0, .0)]]; self.ap = .04; self.wd = (.02, .02, .022)
        self.look["tint"] = (.96, 1., 1.02); self.L = [((1.9, .9, -1.5), .08, (13, 14, 13), None, -1)]

    # ---------------------------------------------------------------- a black card with windows: whatever slides behind, it still says 8. args stops = [[time, digit], ..]
    def set_windows(self):
        L = Layer(2000, 1125); X = (430, 960, 1490); h = Layer(2000, 1125)
        for x in X[:2]: h.rect(x - 165, 290, 330, 420, 10)
        L.rect(690 - 58, 488, 116, 24).rect(690 - 12, 442, 24, 116).rect(1225 - 58, 460, 116, 22).rect(1225 - 58, 518, 116, 22)
        L.text("9 + 9 is 18: keep the 8", "hand", 92, 860, 905, "mm") if self.a.get("note") else None; L.text("secret", "book", 58, X[0], 800, "mm").text("page", "book", 58, X[1], 800, "mm").text("sent", "book", 58, X[2], 800, "mm").text("8", "typed", 470, X[2], 500, "mm")
        self.S[2] = sheet(2000, 1125, (.030, .031, .034), [("white", soft(L, 3, .2, .8) * .85)], 17, alpha=1 - h.f()), (0, .10, 0, 0), (0, 1.6, .9, 1)
        for i, (f, b, k) in enumerate((("hand", BONE, "ink"), ("typed", PAD, "black"))):
            q = Layer(330, 4200); u = 1080 / 4200
            for d in range(10): q.text(str(d), f, (420 if f == "hand" else 340) * u, 165 * u, (210 + 420 * d) * u, "mm")
            self.S[i] = sheet(330, 4200, b, [(k, soft(q, 4 + i, .2, 1.))], 21 + i), (0, .02, 0, 0), (0, .275, 3.36, 0)
        self.C = [[(-.10, 2.45, .80), (0, 0, .02)], [(.08, 2.10, .62), (.02, 0, -.02)]]; self.fov = 42; self.ap = .012; self.wd = (.02, .02, .02); self.K[1] = 2
        self.L = [((-1.7, 2.6, -1.7), .10, (34, 28, 19), None, -1), ((2.5, 2.4, 2.4), .8, (1.6, 1.9, 2.4), None, -1)]

    def do_windows(self, t):
        st = self.a["stops"]; d = [s[1] for s in st]; i = max(0, sum(t >= s[0] for s in st) - 1); e = float(ease((t - st[i][0]) / .26)); p = d[max(i - 1, 0)]
        for j, f in enumerate((lambda x: x, lambda x: (8 - x) % 10)):
            v = f(p) + (f(d[i]) - f(p)) * e; self.pose[j][0] = (-.883, 0.)[j]; self.pose[j][2] = (500 - 562.5) / 1125 * 1.8 + 3.36 - (210 + 420 * v) / 4200 * 6.72; self.pose[j][1] = .03

    # ---------------------------------------------------------------- the same telegram, six pages, six messages. args turns = [times]
    def set_fits(self):
        self.S[0] = self.fits(0), (0, .01, 0, .015), (0, 1.62, .911, 0); self.C = [[(.12, 2.28, 1.16), (.03, 0, -.04)], [(-.06, 2.20, 1.10), (.02, 0, -.02)]]; self.fov = 48

    def fits(self, i):
        T, Y, H = (Layer(1920, 1080) for _ in range(3)); s = plus(digits(A_), PAGE[80:100]); m = FITS[i]; X, D = 440, 74
        row(T, s, "typed", 92, X, D, 290); T.text("sent", "typed", 66, 370, 290, "rm").line([(180, 390), (1880, 390)], 3)
        row(Y, minus(s, digits(m)), "typed", 92, X, D, 500); Y.text("page", "typed", 66, 370, 500, "rm"); H.text("secret", "hand", 70, 380, 715, "rm")
        for j, c in enumerate(m): H.text(c, "hand", 140, X + (2 * j + .5) * D, 715, "mm")
        return sheet(1920, 1080, GRAM, [("black", soft(T)), ("black", soft(Y, 8 + i)), ("ink", soft(H, 4, .2, 1.))], 27)

    def do_fits(self, t):
        i = max(0, sum(t >= q for q in self.a["turns"]) - 1)
        if i != getattr(self, "last", 0): self.s.set_tex("s0", self.fits(i % 6)); self.last = i

    # ---------------------------------------------------------------- every message of ten letters, none of them marked
    def set_many(self):
        L = Layer(2200, 2200); r = np.random.default_rng(5)
        for j in range(22):
            for i in range(3): L.text(MANY[(j * 3 + i * 7 + j // 5) % len(MANY)], "hand", 34, 190 + i * 350 + r.normal(0, 3), 45 + j * 47.5 + r.normal(0, 1.5), "mm", r.normal(0, .8))
        self.S[0] = sheet(2200, 2200, BONE, [("ink", soft(L, 4, .2, .9, 2.))], 31), (0, .01, 0, .12), (0, 1.9, 1.9, 0); self.C = [[(-.85, .95, 1.15), (-.45, 0, .25)], [(.35, 1.0, .75), (.45, 0, -.15)]]; self.fov = 40; self.ap = .02

    def do_many(self, t):
        k = t / self.a["dur"]; self.L = [self.pool(-.5 + 1.2 * k, .25 - .45 * k, .14, y=1.1, c=.80), ((3, 3, 3), 1., (.35, .5, .9), None, -1)]

    # ---------------------------------------------------------------- used once, and burned. args at
    def set_burn(self):
        L = Layer(1100, 1400)
        for j in range(13):
            for i in range(4): L.text(PAGE[(j * 20 + i * 5) % 380:][:5], "typed", 52, 130 + i * 196, 170 + j * 66, "mm")
        self.ink_ = soft(L, 41); self.nz = typeset.noise(1400, 1100, 90, 3) * .10 + typeset.noise(1400, 1100, 22, 4) * .035 + typeset.noise(1400, 1100, 5, 5) * .012; y, x = np.mgrid[0:1400, 0:1100].astype("f4"); self.d = np.hypot((x - 1040) / 1100, (y - 1300) / 1100) + self.nz
        self.S[0] = self.burnt(-1), (0, .03, 0, -.08), (0, .74, .942, 0); self.C = [[(.35, 2.0, 1.30), (.05, 0, .06)], [(.20, 1.85, 1.15), (.0, 0, .02)]]; self.fov = 42; self.wd = (.018, .017, .016); self.K[1] = 1

    def burnt(self, r):
        x = sheet(1100, 1400, PAD, [("black", self.ink_)], 41); e = self.d - r; c = np.clip(e / .13, 0, 1)[..., None] ** .7; x[..., :3] = (x[..., :3] * (.10 + .90 * c)).astype("u1")
        x[..., 3] = np.where(e > .012, 255, np.where(e > 0, 100 + 45 * np.clip(e / .012, 0, 1), 0)).astype("u1"); return x

    def do_burn(self, t):
        q = max(0, t - self.a["at"]); r = -.25 + .27 * q + .035 * q * q; self.s.set_tex("s0", self.burnt(r)); f = .8 + .12 * np.sin(t * 17) + .10 * np.sin(t * 29 + 1); g = min(1., q / 1.2); e = float(np.clip(1.5 - r, 0, 1)) ** 1.5
        self.L = [((-2.4, 2.0, -1.7), .16, (7, 5.8, 4), None, -1), ((.70 - .9 * min(r, 1), .28, .8 - .9 * min(r, 1)), .07, (1.0 * f * g * e, .38 * f * g * e, .08 * f * g * e), None, -1)]

    # ---------------------------------------------------------------- the press: a page, and the same page. args drops
    def set_twice(self):
        def page():
            L = Layer(1100, 1400)
            for j in range(12):
                for i in range(4): L.text(PAGE[(200 + j * 20 + i * 5) % 380:][:5], "typed", 54, 130 + i * 196, 210 + j * 68, "mm")
            return L.text("0417", "typed", 50, 740, 90, "mm")
        L = page()
        for i in range(2): self.S[i] = sheet(1100, 1400, (.76, .70, .57), [("black", soft(L, 3 + i, .3, 1.3, 2.))], 51 + i), (-.80 + 1.60 * i, .01, 0, (.015, -.01)[i]), (0, .74, .942, 0)
        self.S[2] = sheet(64, 64, (.02, .02, .022)), (0, 1.6, 0, 0), (0, .86, 1.05, 0)
        self.C = [[(-.55, 2.75, 1.15), (-.35, 0, .02)], [(.22, 2.60, 1.05), (.16, 0, .02)]]; self.fov = 42; self.wd = (.026, .028, .030); self.L = [((-3.2, 1.9, .9), .18, (29, 25, 19), None, -1), ((3, 2.5, -2), .8, (2.2, 2.6, 3.4), None, -1)]

    def do_twice(self, t):
        self.size[2][3] = -1
        for i, q in enumerate(self.a["drops"]):                    # an iron plate comes down and goes up again: that is all a press is
            self.size[i][3] = 0 if t >= q else -1; e = abs(t - q) / .55
            if e < 1: self.size[2][3] = 0; self.pose[2][:3] = [-.80 + 1.60 * i, .03 + 1.9 * float(ease(e)) ** 1.6, -2.6 * float(ease(e)) ** 1.6]

    # ---------------------------------------------------------------- white on black, a photostat: the page cancels. args one, two, less, gone
    def set_cancel(self):
        self.S[0] = self.cancel(0), (0, .01, 0, 0), (0, 1.62, .911, 1); self.photostat()

    def photostat(self):
        self.C = [[(-.10, 2.12, .92), (0, 0, -.02)], [(.06, 1.92, .80), (.0, 0, .02)]]; self.fov = 44; self.wd = (.010, .010, .011); self.look.update(tint=(.97, 1., 1.02), exposure=1.5); self.L = [((-3.4, 1.6, 1.8), .22, (32, 33, 32), None, -1), ((2.6, 2.6, 1.5), .6, (6, 6.6, 7), None, -1)]

    def cancel(self, t):
        a = self.a; W, D, g = Layer(1920, 1080), Layer(1920, 1080), float(ease((t - a["gone"]) / 1.6)); X = (700, 960, 1330)
        for j, (s, c, t0) in enumerate((("5", "8", a["one"]), ("1", "4", a["two"]))):
            y = 285 + 215 * j
            if t > t0: W.text(s, "hand", 220, X[0], y, "mm"); D.text("3", "typed", 170, X[1], y, "mm"); D.text("+", "book", 110, 830, y, "mm"); W.text("=", "book", 110, 1145, y, "mm").text(c, "typed", 170, X[2], y, "mm"); W.text(("first", "second")[j], "book", 66, 510, y, "rm")
        if t > a["less"]: W.line([(560, 615), (1460, 615)], 4).text("\u2212", "book", 130, 590, 500, "mm").text("4", "typed", 170, X[2], 735, "mm")
        if t > a["gone"] + 1.2: W.text("5 \u2212 1", "hand", 190, 740, 740, "mm").text("=", "book", 110, 1145, 735, "mm")
        return sheet(1920, 1080, NIGHT, [("white", soft(D, 5, .2, .9) * (1 - g)), ("white", soft(W, 4, .2, .9))], 61, .3)

    def do_cancel(self, t):
        self.s.set_tex("s0", self.cancel(t))

    # ---------------------------------------------------------------- two whole messages, one guess at a time. args diff, guess = [[time, word], ..]
    def set_guess(self):
        self.S[0] = self.guess(0), (0, .01, 0, 0), (0, 1.62, .911, 1); self.photostat(); self.C = [[(.08, 2.42, 1.00), (0, 0, -.05)], [(-.05, 2.34, .94), (.0, 0, -.05)]]; self.fov = 46

    def guess(self, t):
        a = self.a; W, M, X, D = Layer(1920, 1080), Layer(1920, 1080), 440, 74; d = minus(digits(A_), digits(B_))
        W.text("first", "book", 62, 370, 180, "rm").text("less second", "book", 62, 370, 246, "rm"); row(W, d, "typed", 92, X, D, 215)
        g = [x for x in a["guess"] if t >= x[0]]
        if g:
            t0, w = g[-1]; o = letters(minus(digits(w), d)); k = int((t - t0) * 24); M.text("try", "hand", 74, 370, 460, "rm")
            for j, c in enumerate(w[:k]): M.text(c, "hand", 140, X + (2 * j + .5) * D, 460, "mm")
            if t > t0 + .55:
                W.text("so the", "book", 62, 370, 667, "rm").text("second is", "book", 62, 370, 733, "rm")
                for j, c in enumerate(o[:int((t - t0 - .55) * 30)]): W.text(c, "typed", 116, X + (2 * j + .5) * D, 700, "mm")
        return sheet(1920, 1080, (.028, .075, .19), [("white", soft(W, 4, .2, .9)), ("white", soft(M, 5, .2, .9))], 61, .3)

    def do_guess(self, t):
        self.s.set_tex("s0", self.guess(t))

    # ---------------------------------------------------------------- the same table, other light in the window. args season
    def set_season(self):
        r = np.random.default_rng(77); sn = self.a["season"]
        for q in range(4):
            L, P = Layer(1100, 1400), Layer(1100, 1400)
            for j in range(15):
                for i in range(4): L.text("".join(map(str, r.integers(0, 10, 5))), "typed", 46, 130 + i * 196, 120 + j * 62, "mm")
                if r.random() < .30 + .2 * sn: P.disc(130 + r.integers(4) * 196, 120 + j * 62, 88, ry=30, w=4, ang=r.normal(0, 4))
                if r.random() < .15 + .2 * sn: y = 120 + j * 62; P.line([(50 + 196 * r.integers(3), y + 8), (260 + 196 * r.integers(3), y - 6)], 4)
            self.S[q] = sheet(1100, 1400, ((.78, .73, .60), (.74, .71, .62), (.78, .70, .54), (.70, .69, .62))[(q + sn) % 4], [("black", soft(L, 3 + q)), ("pencil", P)], 71 + q), ((-1.25, .1, 1.35, .35)[q] + .1 * r.normal(), .01 + .006 * q, (-.1, .35, -.2, -1.2)[q] + .1 * r.normal(), (.12, -.2, .06, .4)[q] + .1 * r.normal()), (0, .74, .942, 0)
        g = Layer(1024, 1024).rect(0, 0, 1080, 1080)
        for i in range(2):
            for j in range(3): g.rect(190 + i * 355, 130 + j * 275, 325, 250, 0, 0)
        def twig(x, y, an, l, w):
            if l < 14: return
            x1, y1 = x + l * np.cos(an), y + l * np.sin(an); g.line([(x, y), (x1, y1)], w)
            if sn == 0 and l < 60:
                for _ in range(1): g.disc(x1 + r.normal(0, 20), y1 + r.normal(0, 20), r.uniform(8, 17), ry=r.uniform(5, 9), ang=r.uniform(0, 180))
            for _ in range(3): twig(x1, y1, an + r.normal(0, .55), l * r.uniform(.6, .8), max(2, w * .6))
        if sn != 2: twig(860, 1000, -2.2, 190, 16)
        self.gobo = g.a.copy(); self.G = [1.02, .95, 1, .42]; self.fl = r.uniform(0, 1, (170, 4))
        self.C = [[(.25, 2.45, 1.75), (.05, 0, .06)], [(.15, 2.38, 1.68), (.05, 0, .05)]]; self.fov = 42; self.wd = (.05, .034, .024)
        c = ((30, 26, 16), (26, 17, 9), (15, 19, 26))[sn]; self.L = [((-3.6, 6.6, -3.4), .10, tuple(8. * v for v in c), None, -1), ((3, 3, 3), 1.2, ((1.0, 1.1, 1.0), (.8, .8, .9), (1.0, 1.3, 1.8))[sn], None, -1)]; self.look["tint"] = ((1.02, 1., .93), (1.05, 1., .88), (.94, 1., 1.05))[sn]

    def do_season(self, t):
        self.G[0] = 1.02 + (.004 * np.sin(t * 1.7) if self.a["season"] < 2 else 0)
        if self.a["season"] == 2:                                  # snow going past the glass
            g = self.gobo.copy()
            for x, y, s, p in self.fl: cv2.circle(g, (int((x + .02 * np.sin(t * 2 + 6 * p)) * 1024), int(((y + t * (.10 + .10 * s)) % 1) * 1024)), int(3 + 5 * s), 255, -1)
            self.s.set_tex("gob", g)

    # ---------------------------------------------------------------- a date, typed through a carbon. args text, at
    def set_carbon(self):
        self.S[0] = self.carbon(0), (0, .01, 0, .05), (0, 1.62, .911, 1); self.C = [[(-.22, 1.75, 1.45), (-.05, 0, .02)], [(.05, 1.68, 1.32), (.03, 0, .0)]]; self.fov = 44; self.ap = .02; self.wd = (.02, .018, .016)
        self.look.update(exposure=1.6, tint=(.95, .98, 1.06)); self.L = [((3.4, 1.1, .6), .2, (62, 62, 62), None, -1), ((-3, 3, 2), 1., (.8, .9, 1.4), None, -1)]

    def carbon(self, t):
        n = int(max(0, (t - self.a["at"]) * 8.5)); L = Layer(1920, 1080); s = self.a["text"]; r = np.random.default_rng(3); x0 = 960 - (len(s) - 1) * 43
        for i, c in enumerate(s[:n]): L.text(c, "typed", 132, x0 + i * 86, 540 + r.normal(0, 3), "mm", r.normal(0, .8))
        return sheet(1920, 1080, (.030, .034, .075), [("white", soft(L, 6, .45, 1.2) * .80)], 81, .8)

    def do_carbon(self, t):
        self.s.set_tex("s0", self.carbon(t))

    # ---------------------------------------------------------------- the real telegram, New York 1699. args look = wide | names | gap, shade
    def set_doc(self):
        g = cv2.imread("data/ven1699-377.png", 0).astype("f4") / 255; g = g[int(.150 * 4629):int(.90 * 4629), int(.145 * 3579):int(.90 * 3579)]; k = 3000 / g.shape[0]; self.asp = g.shape[1] / g.shape[0]
        m = 1 - cv2.resize(g, (int(3000 * self.asp), 3000), interpolation=cv2.INTER_AREA); self.S[0] = sheet(m.shape[1], 3000, (.75, .70, .58), [("black", typeset.ink(np.clip(cv2.GaussianBlur(m, (0, 0), 1.1) * 1.5, 0, 1), 3, .25, .8, 1.4))], 91, .8), (0, .01, 0, 0), (0, 1.5 * self.asp, 1.5, 0)
        y = lambda v: (v - .15) / .75 * 3 - 1.5; x = lambda v: ((v - .145) / .755 - .5) * 3 * self.asp
        if self.a["look"] == "wide": self.C = [[(-.55, 1.30, y(.36) + .95), (x(.40), 0, y(.36))], [(.05, 1.10, y(.44) + .75), (x(.46), 0, y(.44))]]
        if self.a["look"] == "names": self.C = [[(x(.42), .80, y(.50) + .42), (x(.43), 0, y(.497))], [(x(.56), .76, y(.50) + .38), (x(.55), 0, y(.500))]]; self.L = [((-2.0, 1.2, -1.8), .14, (15, 12, 8), None, -1), ((3, 3, 3), 1., (.4, .5, .8), None, -1)]
        if self.a["look"] == "gap": self.C = [[(x(.50), 1.45, y(.50) + .75), (x(.50), 0, y(.49))], [(x(.52), .50, y(.528) + .26), (x(.52), 0, y(.527))]]
        self.fov = 40; self.ap = .016; self.y = y; self.x = x

    def do_doc(self, t):
        if self.a["look"] == "gap":
            k = float(ease(t / self.a["dur"])); off = 1 - float(np.clip((t - self.a["off"]) / .10, 0, 1)); self.L = [self.pool(self.x(.52), self.y(.527), .20 * off, y=1.6 - .3 * k, c=.80 + .165 * k), ((3, 3, 3), 1., (.30 * off + .015, .4 * off + .02, .6 * off + .03), None, -1)]

    # ---------------------------------------------------------------- his worksheet, and somebody's shadow. args come
    def set_shadow(self):
        L, H = Layer(1920, 1440), Layer(1920, 1440)
        for j in range(9):
            for i in range(6): L.text(PAGE[(j * 30 + i * 5) % 380:][:5], "typed", 44, 190 + i * 212, 170 + j * 92, "mm")
        for x, y, w in ((190, 214, "sent"), (614, 398, "names"), (1040, 582, "BOHR"), (1250, 582, "FERMI"), (402, 766, "BETHE")): H.text(w if self.a.get("notes", True) else "", "hand", 48, x, y, "mm")
        self.typed_ = soft(L)
        self.S[0] = sheet(1920, 1440, (.74, .69, .57), [("black", soft(L)), ("ink", soft(H, 4, .2, 1.))], 95), (0, .01, 0, -.05), (0, 1.55, 1.1625, 0)
        g = Layer(1024, 1024)                                      # a head half turned, one shoulder nearer the lamp
        g.disc(560, 392, 80, ry=112, ang=9).disc(592, 440, 58, ry=72, ang=20).disc(478, 412, 15, ry=30, ang=-8).poly([(500, 440), (618, 470), (628, 575), (488, 575)])
        g.poly([(150, 1500), (196, 850), (238, 724), (330, 650), (470, 588), (505, 548), (618, 548), (668, 606), (770, 690), (838, 800), (870, 960), (890, 1500)])
        self.gobo = (cv2.GaussianBlur(g.a, (0, 0), 11) > 127).astype("u1") * 255
        self.C = [[(.10, 1.90, 1.45), (.0, 0, .08)], [(.02, 1.78, 1.35), (.0, 0, .05)]]; self.fov = 42
        if not self.a.get('notes', True): self.C = [[(-.95, 1.05, 1.15), (-.45, 0, .05)], [(-.35, 1.0, 1.0), (.0, 0, .0)]]
        self.L = [((.2, 6.4, 3.6), .13, (105, 80, 48), None, -1), ((-2.5, 1.6, -2.4), .5, (.9, 1.1, 1.6), None, -1)]

    def do_shadow(self, t):
        if not self.a.get("notes", True):                          # the pen at work
            H = Layer(1920, 1440)
            for x, y, w, t0 in ((402, 398, "to", 1.4), (826, 490, "names", 2.2), (1040, 582, "?", 4.4), (614, 674, "sent", 5.0)): H.text(w[:int(max(0, (t - t0) * 7))], "hand", 62, x, y, "mm")
            self.s.set_tex("s0", sheet(1920, 1440, (.74, .69, .57), [("black", self.typed_), ("ink", soft(H, 4, .2, 1.))], 95))
        k = float(ease((t - self.a["come"]) / 3.2)); self.G = [.52 - .008 * np.sin(t * .6), -.50 + .40 * k + .005 * np.sin(t * .9), 1 if k > 0 else 0, .42]

    # ---------------------------------------------------------------- an empty sheet under a bare bulb. args text, at
    def set_bulb(self):
        self.S[0] = self.blank(0), (0, .01, 0, .04), (0, 1.0, 1.25, 0); L = Layer(60, 900); L.rect(0, 0, 1080, 1080); self.S[1] = sheet(60, 900, (.03, .03, .035)), (1.25, .03, .15, .35), (0, .028, .55, 1)
        self.C = [[(-.35, 2.35, 1.95), (.10, 0, .0)], [(-.15, 2.05, 1.65), (.08, 0, -.08)]]; self.fov = 42; self.wd = (.052, .047, .040); self.look["tint"] = (1.0, 1., .90)

        if "chair" in self.a:                                      # the back of a chair, thrown across the table as it is drawn out
            g = Layer(1024, 1024).rect(250, 330, 560, 70, 20).rect(250, 330, 52, 800).rect(758, 330, 52, 800)
            for i in range(4): g.rect(372 + i * 92, 380, 34, 520)
            self.gobo = g.rect(250, 860, 560, 60).a.copy(); self.C = [[(.55, 2.1, 1.75), (.0, 0, .0)], [(.40, 2.0, 1.65), (.0, 0, .0)]]

    def blank(self, t):
        n = int(max(0, (t - self.a["at"]) * 9)); L = Layer(1440, 1800); s = self.a["text"]; [L.text(c, "typed", 92, 432 - (len(s) - 1) * 28 + i * 56, 330, "mm") for i, c in enumerate(s[:n])]
        return sheet(1440, 1800, (.78, .76, .68), [("black", soft(L, 6))], 99, .3)

    def do_bulb(self, t):
        self.s.set_tex("s0", self.blank(t)); s = .55 * np.exp(-t / 9) * np.sin(t * 1.9 + .8); self.L = [((s, 2.7, -.75 + .1 * s), .05, (15, 13, 8.8), None, -1)]
        if "chair" in self.a:
            q = self.a["chair"]; k = float(ease((t - q) / .7)) * .62 + float(ease((t - q - .95) / .6)) * .38; self.L = [((.4 * s - .6, 6.0, 3.0), .05, (82, 71, 48), None, -1)]; self.G = [.60, .42 - .62 * k, 1, .42]

    # ---------------------------------------------------------------- pages to the edge of the light, every one there twice. args dim
    def set_field(self):
        T, P = Layer(3600, 3600), Layer(3600, 3600); r = np.random.default_rng(35)
        for j in range(6):
            for i in range(4):
                g = ["".join(map(str, r.integers(0, 10, 5))) for _ in range(27)]
                for k in range(2):
                    x, y = 12 + i * 270 + k * 128, 12 + j * 180 + r.normal(0, 3); P.rect(x, y, 120, 160)
                    for q, c in enumerate(g): T.text(c, "typed", 12.5, x + 24 + 36 * (q % 3), y + 20 + 15 * (q // 3), "mm")
        self.S[0] = sheet(3600, 3600, PAD, [("black", np.clip(T.f() * 1.7, 0, 1))], 35, .3, alpha=P.f()), (0, .01, -1.2, .10), (0, 3.6, 3.6, 0); self.C = [[(-.9, 1.15, 1.9), (-.45, 0, .55)], [(.5, 1.30, 1.2), (.65, 0, -.25)]]; self.fov = 46; self.ap = .015; self.wd = (.022, .020, .018)

    def do_field(self, t):
        k = t / self.a["dur"]; f = 1 - .93 * float(ease((t - self.a["dim"]) / 1.8)); self.L = [self.pool(-.4 + 1.1 * k, .3 - .6 * k, .62 * f, y=2.6, c=.70), ((3, 3, 3), 1., (.5 * f, .7 * f, 1.1 * f), None, -1)]
