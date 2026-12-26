"""Everything that is written: pixels on a panel, ink on paper, paint in engraved metal. Returned as arrays for the tracer."""
import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = {"print": "OldStandard-Bold", "book": "OldStandard-Regular", "typed": "CutiveMono-Regular", "screen": "IBMPlexMono-Regular", "wheel": "BarlowSemiCondensed-Medium", "line": "CourierPrime-Regular", "hand": "CedarvilleCursive-Regular"}


def font(name, size):
    return ImageFont.truetype(os.path.join(HERE, "..", "fonts", FONT[name] + ".ttf"), size)


def noise(h, w, s, seed=0):
    r = np.random.default_rng(seed)
    a = cv2.resize(r.standard_normal((max(2, int(h / s) + 2), max(2, int(w / s) + 2))).astype("f4"), (w, h), interpolation=cv2.INTER_CUBIC)
    return a / (a.std() + 1e-6)


def mask(w, h, items):
    """items: (text, font, size, x, y, anchor)"""
    im = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(im)
    for s, f, z, x, y, a in items:
        d.text((x, y), s, 255, font(f, z), anchor=a)
    return np.asarray(im, "f4") / 255


def typed(w, h, rows, size, x0, y0, lead, seed=0, face="typed", pitch=None, wear=1.):
    """A typewriter: every letter struck on its own, a little off, some heavier than others."""
    r = np.random.default_rng(seed)
    F = font(face, size)
    pitch = pitch or F.getlength("0")
    out = np.zeros((h, w), "f4")
    glyph = {}
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            if c == " ":
                continue
            if c not in glyph:
                im = Image.new("L", (size * 2, size * 2), 0)
                ImageDraw.Draw(im).text((size, size * 1.4), c, 255, F, anchor="ms")
                glyph[c] = np.asarray(im, "f4") / 255
            x, y = x0 + i * pitch + r.normal() * size * .012 * wear, y0 + j * lead + (hash(c) % 5 - 2) * size * .006 * wear + r.normal() * size * .010 * wear
            xi, yi = int(x), int(y)
            M = np.float32([[1, r.normal() * .008 * wear, x - xi], [r.normal() * .008 * wear, 1, y - yi]])
            g = cv2.warpAffine(glyph[c], M, (size * 2, size * 2)) * np.clip(r.normal(.86, .10 * wear), .45, 1)
            a, b = yi - int(size * 1.4), xi - size // 2
            y1, y2, x1, x2 = max(a, 0), min(a + size * 2, h), max(b, 0), min(b + size * 2, w)
            if y2 > y1 and x2 > x1:
                out[y1:y2, x1:x2] = np.maximum(out[y1:y2, x1:x2], g[y1 - a:y2 - a, x1 - b:x2 - b])
    return out


def ink(m, seed=0, bite=.5, spread=1., gain=1.):
    """Ink takes to the paper's high points and creeps along the fibre."""
    h, w = m.shape
    m = np.clip(cv2.GaussianBlur(m, (0, 0), spread) * gain, 0, 1)
    n = .55 * noise(h, w, 2.2, seed) + .35 * noise(h, w, 9, seed + 1) + .3 * noise(h, w, 60, seed + 2)
    a = np.clip((m - .42 - .09 * n) / .22, 0, 1)
    return a * np.clip(1 - bite * np.clip(.35 * noise(h, w, 3, seed + 3) + .4 * noise(h, w, 80, seed + 4) + .1, 0, 1), 0, 1)


def paper(h, w, seed=0, base=(.80, .74, .62), age=1.):
    """RGB albedo and a height map: fibre, foxing, handling."""
    f = .5 * noise(h, w, 1.6, seed) + .5 * noise(h, w, 4, seed + 1)
    r = np.random.default_rng(seed)
    fib = np.zeros((h, w), "u1")
    for _ in range(int(h * w / 9000)):
        x, y = r.integers(0, w), r.integers(0, h)
        a = r.uniform(0, 6.28)
        l = r.uniform(8, 34)
        cv2.ellipse(fib, (int(x), int(y)), (int(l), int(l * .35)), np.degrees(a), 0, 70, 255, 1, cv2.LINE_AA)
    fib = cv2.GaussianBlur(fib.astype("f4") / 255, (0, 0), .8)
    st = np.clip(noise(h, w, 240, seed + 5) * .5 + noise(h, w, 90, seed + 6) * .3 - .35, 0, 2)
    al = np.array(base, "f4") * (1 + .022 * f - .05 * fib)[..., None] * (1 - age * st[..., None] * np.array([.05, .10, .19], "f4"))
    return np.clip(al, 0, 1).astype("f4"), (.5 * f + 1.6 * fib + .8 * noise(h, w, 30, seed + 7)).astype("f4")


def subpixels(items, w, h):
    """Text the way an LCD draws it: three stripes a pixel, each lit on its own."""
    m = mask(w * 3, h * 3, [(s, f, z * 3, x * 3, y * 3, a) for s, f, z, x, y, a in items])
    m = cv2.resize(m, (w * 3, h), interpolation=cv2.INTER_AREA)
    m = cv2.filter2D(m, -1, np.array([[1, 2, 3, 2, 1]], "f4") / 9)
    return np.stack([m[:, 0::3], m[:, 1::3], m[:, 2::3]], 2)
