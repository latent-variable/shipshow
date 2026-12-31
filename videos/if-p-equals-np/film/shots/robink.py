"""The hand that draws the robbery: ink, three blues, one orange, cut in flat shapes with a dry brush. After noir/inkcar.py, whose palette and noise these are.
Not a shot. shots/robclip.py and shots/robdraw.py draw with it."""
import cv2
import numpy as np

hexc = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], "f4")
INK, NIGHT, DEEP, BLUE, SKYB, ICE = map(hexc, ("#04050B", "#0A1224", "#10254A", "#1C5486", "#3E93BD", "#C6F0F2"))
RUST, AMBER, CREAM, RED = map(hexc, ("#7A2E10", "#F29A1F", "#FFE3A0", "#FF2A1A"))
COOL = ((.030, NIGHT), (.085, DEEP), (.21, BLUE), (.44, SKYB), (.74, ICE)); WARM = ((.10, RUST), (.25, AMBER), (.72, CREAM))
_c = {}


def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return a + (b - a) * (t[..., None] if np.ndim(t) == 2 else t)
def ease(x): x = float(np.clip(x, 0, 1)); return x * x * (3 - 2 * x)


def blur(x, s):
    x = np.asarray(x, "f4"); q = max(1, int(s / 4))
    if q == 1: return cv2.GaussianBlur(x, (0, 0), max(s, .1))
    h, w = x.shape[:2]; y = cv2.resize(x, (max(2, w // q), max(2, h // q)), interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(y, (0, 0), s / q), (w, h), interpolation=cv2.INTER_CUBIC)


def noise(sh, cell, seed, ang=0, aspect=1):
    """Smooth noise 0..1, cells `cell` px across and `aspect` times longer along `ang`. Kept, because the boil only ever uses three of each."""
    k = (sh, round(cell, 3), seed, ang, aspect)
    if k not in _c:
        h, w = sh; t = np.random.default_rng(seed).random((256, 256)).astype("f4"); yy, xx = np.mgrid[0:h, 0:w].astype("f4"); c, s = np.cos(np.radians(ang)), np.sin(np.radians(ang))
        _c[k] = cv2.remap(t, np.mod((c * xx + s * yy) / (cell * aspect), 256).astype("f4"), np.mod((-s * xx + c * yy) / cell, 256).astype("f4"), cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP)
    return _c[k]


def boil(n): return int(n // 3) % 3                                      # ten drawings a second


def brush(x, steps, base, sd, k, f=.5, ang=62, wob=.35):
    """Light into flat shapes: each step is a cut whose edge a dry brush has dragged."""
    sh = x.shape; fe = noise(sh, 3.6 * k, 1 + sd, ang, 14) - .5; wo = noise(sh, 30 * k, 2 + sd) - .5; m = 1 + f * fe + wob * wo
    a = base if base.ndim == 3 else np.broadcast_to(base, sh + (3,)).astype("f4")
    for lv, col in steps: a = mix(a, col, sm(lv * .95, lv * 1.05, x / m))
    return a


def paint(cool, warm, sd, k, f=.5, cools=COOL, warms=WARM, ang=62):
    return brush(warm, warms, brush(cool, cools, INK, sd, k, f, ang), sd, k, f, ang)


def outline(ident, z, nrm, k, gap=.03):
    o = np.zeros(z.shape, "f4"); cr = o.copy(); e = max(1, int(round(1.5 * k)))
    for ax in (0, 1):
        a, b = [slice(None)] * 2, [slice(None)] * 2; a[ax], b[ax] = slice(0, -e), slice(e, None); a, b = tuple(a), tuple(b); st = np.abs(z[a] - z[b]) / np.minimum(z[a], z[b]) > gap
        o[a] = np.maximum(o[a], (ident[a] != ident[b]) | st); cr[a] = np.maximum(cr[a], (1 - (nrm[a] * nrm[b]).sum(-1)) * ~st)
    return o, cr


class Rain:
    """Between us and it. The car clip's own rain: one slant, one speed."""
    def __init__(self, n=230, seed=4):
        g = np.random.default_rng(seed); self.n = n; self.x, self.l, self.w, self.p = g.uniform(-.1, 1, n), g.uniform(.03, .18, n), g.integers(1, 5, n), g.random(n)

    def on(self, a, t, k, amount=.8, col=SKYB, sd=0):
        h, w = a.shape[:2]; L = np.zeros((h, w), "f4"); ph = self.p * 7 + t * (4.2 + 2.5 * self.p); y = (ph % 1.35) - .25; x = (self.x + np.floor(ph / 1.35) * .377) % 1.1 - .05
        for i in range(self.n):
            l = self.l[i] * h * 1.25; x0, y0 = (x[i] + y[i] * .11) * w, y[i] * h; cv2.line(L, (int(x0), int(y0)), (int(x0 + l * .2), int(y0 + l)), 1., max(1, int(self.w[i] * k * .55)), cv2.LINE_AA)
        return mix(a, col, L * amount * (noise((h, w), 15 * k, 6 + sd, 78, 5) > .3))


def lamp(a, x, y, k, on=1.):
    """The one red point, as it is in the car."""
    h, w = a.shape[:2]; cx, cy, b = x * k, y * k, int(26 * k) + 2; x0, x1, y0, y1 = max(0, int(cx) - b), min(w, int(cx) + b), max(0, int(cy) - b), min(h, int(cy) + b)
    if x1 <= x0 or y1 <= y0: return a
    yy, xx = np.mgrid[y0:y1, x0:x1].astype("f4"); d = np.hypot(xx - cx, yy - cy) / k; z = a[y0:y1, x0:x1]
    z = mix(z, hexc("#5C0A12"), sm(11.5, 7.5, d) * on); z = mix(z, RED, sm(5.2, 4., d) * (.5 + .5 * on)); a[y0:y1, x0:x1] = mix(z, hexc("#FFC9A8"), sm(2., 1., d) * on); return a


def paper(a, sd, k):
    sh = a.shape[:2]; return a * (1 + .07 * (noise(sh, max(1.6 * k, .8), 9 + sd) - .5) + .06 * (noise(sh, 120 * k, 10) - .5))[..., None]


def out(a): return (np.clip(a, 0, 1) * 255 + .5).astype("u1")
