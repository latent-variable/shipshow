"""Three-ink printing. Every ink is a mask; masks go down on paper one over another, a hair out of register, with the
roller's mottle in them. Shapes are placed in a 1920 x 1080 page whatever the size drawn."""
import cv2
import numpy as np
from kit import typeset
from kit.look import ease, grain  # noqa: F401  (ease is re-exported to the shots)

INK = dict(black=(32, 28, 34), blue=(22, 78, 148), teal=(0, 122, 128), yellow=(255, 190, 38), ochre=(196, 122, 44), sand=(232, 206, 160), green=(20, 104, 78), night=(20, 26, 48), brown=(92, 54, 34))
PAPER = dict(cream=(242, 233, 211), grey=(214, 216, 210), buff=(228, 206, 160), white=(244, 242, 234))
_c = {}


class Layer:
    def __init__(self, w, h):
        self.a, self.u = np.zeros((h, w), "u1"), h / 1080

    def p(self, q):
        return np.round((np.asarray(q, float) * self.u) * 16).astype("i4")

    def poly(self, pts, v=255):
        cv2.fillPoly(self.a, [self.p(pts)], v, cv2.LINE_AA, 4); return self

    def line(self, pts, w, v=255, closed=False):
        cv2.polylines(self.a, [self.p(pts)], closed, v, max(1, int(round(w * self.u))), cv2.LINE_AA, 4); return self

    def disc(self, x, y, r, v=255, ry=None, ang=0, w=-1):
        t = -1 if w < 0 else max(1, int(round(w * self.u)))
        cv2.ellipse(self.a, tuple(map(int, self.p((x, y)))), tuple(map(int, self.p((max(r, .1), max(r if ry is None else ry, .1))))), ang, 0, 360, v, t, cv2.LINE_AA, 4); return self

    def rect(self, x, y, w, h, r=0, v=255):
        if r <= 0:
            return self.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], v)
        r = min(r, w / 2, h / 2); q = np.linspace(0, np.pi / 2, 9)
        c = [(x + w - r, y + h - r, 0), (x + r, y + h - r, 1), (x + r, y + r, 2), (x + w - r, y + r, 3)]
        return self.poly([(a + r * np.cos(z + k * np.pi / 2), b + r * np.sin(z + k * np.pi / 2)) for a, b, k in c for z in q], v)

    def text(self, s, face, size, x, y, anchor="mm", ang=0, v=1., sx=1., sy=1.):
        """v > 0 inks the words; v < 0 knocks them out of what is already there."""
        if not s or abs(sx) < .02 or abs(sy) < .02:
            return self
        z = max(8, int(np.ceil(size * self.u * max(1, abs(sy)))))
        k = (s, face, z)
        if k not in _c:
            f = typeset.font(face, z); L = f.getlength(s); W, H = int(L + z), int(z * 1.8)
            _c[k] = typeset.mask(W, H, [(s, face, z, W / 2, H * .62, "ms")]), L, f.getbbox("H", anchor="ls")[1]
            if len(_c) > 900:
                _c.pop(next(iter(_c)))
        m, L, cap = _c[k]
        q = size * self.u / z
        ax = {"l": -L / 2, "m": 0, "r": L / 2}[anchor[0]]
        ay = {"m": cap / 2, "s": 0, "a": cap}[anchor[1]]
        c, d = np.cos(np.radians(ang)), np.sin(np.radians(ang))
        A = np.array([[c * q * sx, -d * q * sy], [d * q * sx, c * q * sy]])
        o = np.array([x, y]) * self.u - A @ np.array([m.shape[1] / 2 + ax, m.shape[0] * .62 + ay])
        cs = np.array([A @ np.array(e) + o for e in ((0, 0), (m.shape[1], 0), (0, m.shape[0]), m.shape[::-1])])
        x0, y0 = np.maximum(np.floor(cs.min(0)).astype(int), 0); x1, y1 = np.minimum(np.ceil(cs.max(0)).astype(int) + 1, self.a.shape[::-1])
        if x1 <= x0 or y1 <= y0:
            return self
        g = cv2.warpAffine(m, np.float32([[A[0, 0], A[0, 1], o[0] - x0], [A[1, 0], A[1, 1], o[1] - y0]]), (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_LINEAR)
        r = self.a[y0:y1, x0:x1]
        r[:] = np.maximum(r, g * 255 * v) if v > 0 else r * (1 + g * v)
        return self

    def f(self):
        return self.a.astype("f4") / 255


def screen(h, w, cell, ang):
    k = ("s", h, w, cell, ang)
    if k not in _c:
        y, x = np.mgrid[0:h, 0:w].astype("f4"); c, s = np.cos(np.radians(ang)), np.sin(np.radians(ang)); q = 2 * np.pi / (cell * h / 1080)
        _c[k] = ((np.cos((x * c + y * s) * q) + np.cos((y * c - x * s) * q)) / 4 + .5).astype("f4")
    return _c[k]


def halftone(tone, cell=9, ang=22):
    """tone 0..1 of ink -> dots"""
    s = screen(*tone.shape, cell, ang); k = max(1.6, cell * tone.shape[0] / 1080 * .55)
    return np.clip((tone - (1 - s)) * k + .5, 0, 1) * (tone > .015)


class Press:
    def __init__(self, w, h, paper="cream", seed=1, light=(.42, .30), slip=1.):
        self.w, self.h, self.slip = w, h, slip
        al, ht = typeset.paper(h, w, seed, tuple(v / 255 for v in PAPER[paper]), .35)
        y, x = np.mgrid[0:h, 0:w].astype("f4"); d = ((x / w - light[0]) ** 2 + ((y / h - light[1]) * .7) ** 2)
        self.lit = (1.03 - .34 * d + .010 * cv2.GaussianBlur(ht, (0, 0), 1))[..., None]          # a sheet under one lamp, not a screen
        self.al = al
        r = np.random.default_rng(seed)
        self.off = {}
        self.r = r
        self.m = [np.clip(1 - .055 * typeset.noise(h, w, 2.2, seed + i) - .05 * typeset.noise(h, w, 70, seed + 9 + i), .55, 1.04) * (1 - .8 * np.clip(typeset.noise(h, w, 1.7, seed + 20 + i) - 2.55, 0, 1)) for i in range(3)]

    def pull(self, layers, n, lamp=None, on=1.):
        """layers: (ink name, mask 0..1). Returns the finished 8 bit frame."""
        x = self.al
        for i, (name, m) in enumerate(layers):
            if name not in self.off:
                self.off[name] = self.r.uniform(-1.7, 1.7, 2) * self.h / 1080 * self.slip
            m = m.f() if isinstance(m, Layer) else m
            if self.slip:
                m = cv2.warpAffine(m, np.float32([[1, 0, self.off[name][0]], [0, 1, self.off[name][1]]]), (self.w, self.h), borderMode=cv2.BORDER_REPLICATE)
            k = m * np.roll(self.m[i % 3], ((n // 3) % 5 * 13, (n // 3) % 7 * 17), (0, 1))
            x = x * (1 - k[..., None] * (1 - np.array(INK[name], "f4") / 255))
        x = x * self.lit
        if lamp is not None:
            red(x, *lamp, self.h / 1080, on)
        x = x + grain(self.h, self.w, .8, n)[..., None] * .013
        return (np.clip(x, 0, 1) * 255 + .5).astype("u1")


def red(x, px, py, u, on=1., r=6.5):
    """The lamp, on paper: one pinpoint, the only red thing in the print."""
    h, w = x.shape[:2]; cx, cy, b = px * u, py * u, int(70 * u)
    x0, x1, y0, y1 = max(0, int(cx) - b), min(w, int(cx) + b), max(0, int(cy) - b), min(h, int(cy) + b)
    if x1 <= x0 or y1 <= y0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype("f4"); d = np.hypot(xx - cx, yy - cy)
    k = np.clip(r * u + .5 - d, 0, 1)[..., None]; g = (np.clip(1 - d / (62 * u), 0, 1) ** 2.4 * .55 * on)[..., None]
    z = x[y0:y1, x0:x1]; z = z * (1 - g * np.array([.05, .8, .85], "f4")) + g * np.array([.30, 0, 0], "f4")
    hot = np.clip(1 - d / (r * u * .8), 0, 1)[..., None]
    x[y0:y1, x0:x1] = z * (1 - k) + k * (np.array([.93, .10, .07], "f4") * (.62 + .38 * on) + hot * np.array([.07, .5, .35], "f4") * on)


def breathe(t):
    return .5 + .5 * np.cos(2 * np.pi * t / 2.4)


def spring(t, d=.16, f=3.2):
    """0 to 1 with one small overshoot: something with weight arriving."""
    return 0. if t <= 0 else float(1 - np.exp(-t / d) * np.cos(2 * np.pi * f * t))


BITS = "1011001110"                                              # ten flips. An example, not anybody's key.


def coin(fill, tone, line, x, y, r, phi, ang=0.):
    """A coin with a 1 and a 0 on it, phi round its own width."""
    c, s = np.cos(phi), np.sin(phi); q = abs(c); face = "1" if c > 0 else "0"; e = r * .13 * abs(s)
    fill.disc(x, y + e, r, ry=max(r * q, 2)); fill.disc(x, y - e, r, ry=max(r * q, 2))
    if e > 1:
        fill.rect(x - r, y - e, 2 * r, 2 * e)
        tone.disc(x, y + e, r, 190, ry=max(r * q, 2)); tone.rect(x - r, y - e, 2 * r, 2 * e, 0, 190); tone.disc(x, y - e, r, 0, ry=max(r * q, 2))
        for a in np.linspace(0, np.pi, 34)[1:-1]:
            line.line([(x + r * np.cos(a), y - e + r * q * np.sin(a)), (x + r * np.cos(a), y + e + r * q * np.sin(a))], 2.5)
        line.disc(x, y + e, r, ry=max(r * q, 2), w=4)
        if q > .05:
            cv2.ellipse(line.a, tuple(map(int, line.p((x, y - e)))), tuple(map(int, line.p((r - 3, r * q - 3 * q)))), 0, 0, 360, 0, -1, cv2.LINE_AA, 4)
    line.disc(x, y - e, r, ry=max(r * q, 2), w=5)
    if q > .06:
        line.disc(x, y - e, r * .84, ry=r * .84 * q, w=2.5)
        for a in np.linspace(0, 2 * np.pi, 73)[:-1]:
            line.line([(x + r * k * np.cos(a), y - e + r * k * q * np.sin(a)) for k in (.875, .95)], 2.5)
        line.text(face, "print", r * 1.25, x, y - e, "mm", 0, 1., 1., q)
        g = Layer(tone.a.shape[1], tone.a.shape[0]); g.disc(x, y - e, r * .97, 120, ry=r * .97 * q); g.disc(x - r * .17, y - e - r * .17 * q, r * .92, 0, ry=r * .92 * q)
        np.maximum(tone.a, g.a, out=tone.a)
