"""The camera and the film stock: every made shot goes through here once, so one film looks shot by one crew."""
import cv2
import numpy as np

_g = {}


def blur(a, s):
    k = max(1, int(s / 3))
    if k == 1:
        return cv2.GaussianBlur(a, (0, 0), s)
    h, w = a.shape[:2]
    b = cv2.resize(a, (max(2, w // k), max(2, h // k)), interpolation=cv2.INTER_AREA)
    return cv2.resize(cv2.GaussianBlur(b, (0, 0), s / k), (w, h), interpolation=cv2.INTER_CUBIC)


def grain(h, w, size, n):
    key = (h, w, size)
    if key not in _g:
        r = np.random.default_rng(7)
        _g[key] = [cv2.GaussianBlur(r.standard_normal((h + 64, w + 64)).astype("f4"), (0, 0), size) for _ in range(6)]
        _g[key] = [x / x.std() for x in _g[key]]
    r = np.random.default_rng(n * 7919 + 3)
    y, x = r.integers(0, 64, 2)
    a = _g[key][n % 6][y:y + h, x:x + w]
    return a[:, ::-1] if r.random() < .5 else a


def aces(x):
    return np.clip(x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14), 0, 1)


def finish(x, n, exposure=1., bloom=.05, halation=.05, vignette=.35, grain_=.022, size=.8, tint=(1, 1, 1), lift=(.0025, .003, .0036), sat=1., gamma=2.2, contrast=1.):
    """linear float RGB -> 8 bit RGB"""
    from kit import gl
    h, w = x.shape[:2]
    s = h / 1080
    x = np.maximum(x, 0).astype("f4") * (np.array(tint, "f4") * exposure)
    q = cv2.resize(x, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    hot = cv2.GaussianBlur(np.maximum(q - .7, 0), (0, 0), 3.5 * s)          # light through the film and back up: red
    e = cv2.resize(q, (w // 16, h // 16), interpolation=cv2.INTER_AREA)
    small = dict(b0=cv2.GaussianBlur(q, (0, 0), 1.25 * s), b1=cv2.GaussianBlur(q, (0, 0), 5.5 * s), b2=cv2.GaussianBlur(e, (0, 0), 5.6 * s), hl=hot)
    return gl.post(x, small, dict(blo=(bloom, halation, 0, 0), lift=tuple(lift), vig=vignette, sat=sat, gam=gamma, con=contrast, gr=grain_, gs=size * max(s, .5), fr=int(n)))


def ease(a):
    a = np.clip(a, 0, 1)
    return a * a * (3 - 2 * a)


def keys(t, *ks):
    """keys(t, (time, value), ...): smooth through scalars or tuples."""
    if t <= ks[0][0]:
        return np.array(ks[0][1], float)
    for (a, x), (b, y) in zip(ks, ks[1:]):
        if t < b:
            return np.array(x, float) + (np.array(y, float) - np.array(x, float)) * ease((t - a) / (b - a))
    return np.array(ks[-1][1], float)


def drift(t, amp, seed=0, f=.35):
    """A hand on the tripod: three slow sines, never a loop you can see."""
    r = np.random.default_rng(seed)
    p = r.uniform(0, 6.28, (3, 3))
    return amp * np.array([sum(np.sin(f * k * 2.1 * t * (1 + .17 * i) + p[i, j]) / k for j, k in enumerate((1, 1.9, 3.3))) for i in range(3)]) / 1.8
