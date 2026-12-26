"""Small sculpting kit: solids as signed distances, blended like clay, cut into a mesh with extra resolution where asked."""
import numpy as np
F = np.float32


def V(*a): return np.array(a, F)
def length(p): return np.sqrt((p * p).sum(-1))
def ell(p, c, r):
    q = p - V(*c); r = V(*r)
    a = length(q / r); b = length(q / (r * r)) + 1e-6
    return a * (a - 1) / b
def sph(p, c, r): return length(p - V(*c)) - r
def cap(p, a, b, ra, rb=None):
    rb = ra if rb is None else rb
    a, b = V(*a), V(*b); ab = b - a
    t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1)
    return length(p - a - t[:, None] * ab) - (ra + (rb - ra) * t)
def poly(p, pts, rs):
    """A tube through points, radius given at each."""
    pts = np.asarray(pts, F); rs = np.broadcast_to(np.asarray(rs, F), (len(pts),))
    d = np.full(len(p), 1e3, F)
    for i in range(len(pts) - 1):
        d = np.minimum(d, cap(p, pts[i], pts[i + 1], rs[i], rs[i + 1]))
    return d
def spline(pts, n=24):
    pts = np.asarray(pts, float); m = len(pts)
    ext = np.vstack([2 * pts[0] - pts[1], pts, 2 * pts[-1] - pts[-2]])
    out = []
    for t in np.linspace(0, m - 1, n):
        i = min(int(t), m - 2); u = t - i
        a, b, c, d = ext[i:i + 4]
        out.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(out, F)
def smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def gauss(d, w): return np.exp(-(d / w) ** 2)
def line(p, pts, w, n=20):
    """1 on a line drawn through points, falling to 0 within about w."""
    return gauss(np.maximum(poly(p, spline(pts, n), 0.0), 0), w)
def rot(p, c, ax, deg):
    a = np.radians(deg); c = V(*c); q = p - c; co, s = np.cos(a), np.sin(a)
    i, j = [(1, 2), (2, 0), (0, 1)]['xyz'.index(ax)]
    o = q.copy(); o[:, i] = co * q[:, i] - s * q[:, j]; o[:, j] = s * q[:, i] + co * q[:, j]
    return (o + c).astype(F)
def vnoise(p, seed=0):
    """Smooth value noise, about -1..1."""
    p = np.asarray(p, F)
    if p.ndim == 1: p = p[:, None]
    i = np.floor(p).astype(np.int64); f = p - i; f = f * f * (3 - 2 * f)
    n = p.shape[1]; out = np.zeros(len(p), F)
    mul = np.array([73856093, 19349663, 83492791])[:n]
    for c in range(1 << n):
        o = np.array([(c >> k) & 1 for k in range(n)])
        h = (((i + o) * mul).sum(1) + seed * 9176) & 0xffffffff
        h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; h = h ^ (h >> 16)
        w = np.prod(np.where(o, f, 1 - f), 1)
        out += w * ((h % 10007) / 10007.0)
    return out * 2 - 1


def chunked(f, p, n=400000):
    return np.concatenate([f(p[i:i + n]) for i in range(0, len(p), n)]) if len(p) else np.zeros(0, F)


def mesh(f, lo, hi, h, project=2):
    from skimage.measure import marching_cubes
    lo, hi = V(*lo), V(*hi); C = 5; H = h * C
    n = np.ceil((hi - lo) / H).astype(int) + 1
    g = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing='ij'), -1).reshape(-1, 3)
    dc = chunked(f, (lo + g * H).astype(F)).reshape(n)
    fine = (n - 1) * C + 1
    vol = np.repeat(np.repeat(np.repeat(np.sign(dc), C, 0), C, 1), C, 2)[C // 2:, C // 2:, C // 2:]
    vol = np.pad(vol, [(0, max(0, a - b)) for a, b in zip(fine, vol.shape)], mode='edge')[:fine[0], :fine[1], :fine[2]].astype(F)
    near = np.abs(dc) < 2.2 * H
    m = np.repeat(np.repeat(np.repeat(near, C, 0), C, 1), C, 2)[C // 2:, C // 2:, C // 2:]
    m = np.pad(m, [(0, max(0, a - b)) for a, b in zip(fine, m.shape)], mode='edge')[:fine[0], :fine[1], :fine[2]]
    ix = np.argwhere(m)
    vol[m] = chunked(f, (lo + ix * h).astype(F))
    v, t, *_ = marching_cubes(vol, 0.0, spacing=(h,) * 3)
    v = (v + lo).astype(F)
    for _ in range(project):
        e = h * .3; d = chunked(f, v)
        gr = np.stack([chunked(f, v + V(*(e * (k == j) for j in range(3)))) - d for k in range(3)], 1) / e
        gl = np.maximum((gr * gr).sum(1), .2)
        v = v - np.clip(d / gl, -h, h)[:, None] * gr
    return v.astype(F), t[:, ::-1].copy()
def normals(f, v, e=.02):
    g = np.stack([chunked(f, v + V(*(e * (k == j) for j in range(3)))) - chunked(f, v - V(*(e * (k == j) for j in range(3)))) for k in range(3)], 1)
    return g / (length(g)[:, None] + 1e-9)
