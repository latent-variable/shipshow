"""Drawn looks from a split scene: shared parts."""
import numpy as np, cv2, os
HERE = os.path.dirname(os.path.abspath(__file__)); W, H = 1920, 1080
def hexc(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return a + (b - a) * (t[..., None] if np.ndim(t) == 2 else t)
def blur(x, s): return cv2.GaussianBlur(np.asarray(x, np.float32), (0, 0), s)
def up(x): return cv2.resize(np.asarray(x, np.float32), (2 * W, 2 * H), interpolation=cv2.INTER_CUBIC)
def half(x): return cv2.resize(x, (W, H), interpolation=cv2.INTER_AREA)
def lum(x): return np.asarray(x, np.float32) @ np.float32([.3, .59, .11])
def noise(shape, cell, seed, ang=0, aspect=1):
    """Smooth noise 0..1; cells `cell` px across, `aspect` times longer along `ang` degrees."""
    h, w = shape; g = np.random.default_rng(seed); n = 256; t = g.random((n, n)).astype(np.float32); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    c, s = np.cos(np.radians(ang)), np.sin(np.radians(ang)); u, v = (c * xx + s * yy) / (cell * aspect), (-s * xx + c * yy) / cell
    return cv2.remap(t, np.mod(u, n).astype(np.float32), np.mod(v, n).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP)
def within(x, m, s):
    """Blur inside a mask only."""
    m = m.astype(np.float32); return blur(x * m, s) / np.maximum(blur(m, s), 1e-3)
class Split:
    def __init__(s, name):
        d = np.load(os.path.join(HERE, 'pass', name, 'split.npz')); s.d = {k: d[k] for k in d.files}
        s.id = s.d['id'].astype(int); s.nrm = s.d['nrm'].astype(np.float32); s.pos = s.d['pos']; s.z = np.minimum(s.d['z'], 1e4); s.names, s.tags = s.d['names'], s.d['tags']; s.tag = s.tags[s.id]
    def L(s, n, sub=None):
        x = lum(s.d['L_' + n]) - (lum(s.d['L_' + sub]) if sub else 0); return up(np.maximum(x, 0))
    def is_(s, *t): return np.isin(s.tag, t)
    def named(s, *t): return np.isin(s.id, [i for i, n in enumerate(s.names) if any(n.startswith(q) for q in t)])
    def edges(s, k=2, gap=.03):
        """Outline (thing against thing, or a step in depth) and creases (0..1)."""
        o = np.zeros(s.id.shape, np.float32); c = o.copy()
        for ax in (0, 1):
            a, b = [slice(None)] * 2, [slice(None)] * 2; a[ax], b[ax] = slice(0, -k), slice(k, None); a, b = tuple(a), tuple(b)
            z0, z1 = s.z[a], s.z[b]; st = np.abs(z0 - z1) / np.minimum(z0, z1) > gap
            o[a] = np.maximum(o[a], ((s.id[a] != s.id[b]) | st)); c[a] = np.maximum(c[a], (1 - (s.nrm[a] * s.nrm[b]).sum(-1)) * (~st))
        return o, c
def save(path, img): cv2.imwrite(os.path.join(HERE, path), (np.clip(img, 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8))
