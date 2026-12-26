"""A caption that belongs to the picture: the subtitles' face, smaller, at the head of the frame (or the foot, or a height of its own). In the master too.
Light ink on a dark ground; dark ink and no shadow on a light one. The ground is looked at once, when the words arrive."""
import cv2
import numpy as np
from kit import typeset


class Caption:
    def __init__(self, w, h, caps, foot=False):
        self.c = []; s = h / 1080
        for text, a, b, *at in caps:                       # at: a height of its own, and a size of its own
            ls = text.split("\n"); z = at[1] if len(at) > 1 else 43; g = z * 52 / 43; hh = int((150 + g * len(ls)) * s); m = typeset.mask(w, hh, [(l, "book", int(z * s), w // 2, int((75 + g / 2 + g * i) * s), "mm") for i, l in enumerate(ls)]); m = np.maximum(m, .55 * cv2.GaussianBlur(m, (0, 0), s))
            sh = np.clip(cv2.GaussianBlur(np.clip(cv2.GaussianBlur(m, (0, 0), 13 * s) * 5, 0, 1), (0, 0), 12 * s) * 1.1 + cv2.GaussianBlur(m, (0, 0), 4 * s) * .8, 0, 1); y0 = int(at[0] * h - hh / 2) if at else int(h - hh + 28 * s) if foot else int(-14 * s); self.c.append([a, b, y0, m[..., None], sh[..., None], None])

    def on(self, x, t):
        for c in self.c:
            a, b, y0, m, sh, dark = c; k = float(np.clip((t - a) / .35, 0, 1) * np.clip((b - t) / .35, 0, 1))
            if k <= 0: continue
            o = max(0, -y0); y1 = min(len(x), y0 + len(m)); m, sh = m[o:y1 - y0], sh[o:y1 - y0]; x = x.copy(); z = x[y0 + o:y1].astype("f4")
            if dark is None: dark = c[5] = light(z, sh)
            x[y0 + o:y1] = put(z, m, sh * k, k, dark)
        return x


def light(z, sh):
    return float((z.mean(2) * sh[..., 0]).sum() / max(sh.sum(), 1)) > 112


def put(z, m, r, k, dark):
    """The words over a strip of picture. On paper they are only ink; in the dark the picture goes a little darker behind them."""
    if dark: return z * (1 - m * k * .94) + m * k * .94 * np.array([26, 21, 18], "f4")
    z = z * (1 - .72 * r); return z * (1 - m * k * .95) + m * k * .95 * np.array([238, 233, 220], "f4")
