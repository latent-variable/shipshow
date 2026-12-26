"""What crosses a cut. Four keys a shot can have in the cut list, all of them light or framing, none of them a wipe:
rise = [seconds, x, y, lamp x, lamp y ...]    the light in the picture grows out of a place in it (a window, a lamp, a screen); the red lamp is already on
fall = [seconds, x, y, lamp x, lamp y ...]    and sinks back into one at the end
land = [seconds, x, y, u, v, scale]    the first frame has its own point u, v standing at x, y, scale times nearer; it settles to the real framing
leave = [seconds, x, y, u, v, scale]   the same at the end: it goes to that framing"""
import cv2
import numpy as np

KEYS = ("rise", "fall", "land", "leave")
soft = lambda k: float(np.clip(k, 0, 1) ** 2 * (3 - 2 * np.clip(k, 0, 1)))


def light(x, k, px, py, *lamps):
    """k = 0 only the lamps, k = 1 the whole picture. The light falls away smoothly from its place, so it never has an edge."""
    h, w = x.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype("f4"); d = np.hypot((xx / w - px) * 16 / 9, yy / h - py)
    g = k ** .8 * np.exp(-(d / (.28 + 3.5 * k * k)) ** 2); g = g + (1 - g) * k ** 5; z = x.astype("f4"); y = z * g[..., None] ** (1 / 2.2)
    for lx, ly in zip(lamps[::2], lamps[1::2]):              # it drifts: look for the reddest point near the place given
        r = int(.05 * h); u, v = int(lx * w), int(ly * h); q = z[max(0, v - r):v + r, max(0, u - r):u + r]; e = cv2.GaussianBlur(q[..., 0] - .6 * q[..., 1:].max(2) + .4 * q.max(2), (0, 0), 3 * h / 1080)
        j, i = np.unravel_index(e.argmax(), e.shape); o = np.hypot(xx - max(0, u - r) - i, yy - max(0, v - r) - j) * 1080 / h; y = np.maximum(y, (1 - g[..., None]) * (np.exp(-(o / 5) ** 2)[..., None] * np.array([255, 70, 45], "f4") + np.exp(-o / 14)[..., None] * np.array([120, 8, 3], "f4")))
    return np.clip(y, 0, 255).astype("u1")


def frame(x, q, a):
    """q = 1 the borrowed framing, q = 0 the shot's own."""
    _, px, py, u, v, s = a; h, w = x.shape[:2]; z = 1 + (s - 1) * q; tx, ty = u + (px - u) * q, v + (py - v) * q
    ox, oy = np.clip(tx * w - u * w * z, w - w * z, 0), np.clip(ty * h - v * h * z, h - h * z, 0)          # never past the edge of the picture
    return cv2.warpAffine(x, np.float32([[z, 0, ox], [0, z, oy]]), (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def cross(x, s, t, d):
    """s: the shot's table. t: seconds in. d: how long it is."""
    if "land" in s and t < s["land"][0]: x = frame(x, (1 - soft(t / s["land"][0])) , s["land"])
    if "leave" in s and t > d - s["leave"][0]: x = frame(x, soft((t - d) / s["leave"][0] + 1), s["leave"])
    if "rise" in s and t < s["rise"][0]: x = light(x, soft((t + 1 / 30) / s["rise"][0]), *s["rise"][1:])
    if "fall" in s and t > d - s["fall"][0]: x = light(x, soft((d - t) / s["fall"][0]), *s["fall"][1:])
    return x
