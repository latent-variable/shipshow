#!/usr/bin/env python3
"""Paint a rendered shot in oils, with strokes that stay on the surfaces they were put on.

    python3 paint.py PASSES OUT [--size 1920x1080] [--frames 1-240] [--workers 6] [--tags tags.json] [--fps 30]

PASSES is a folder made by blender_passes.py (format in README.md). OUT is a .mp4 file or a folder for PNG frames.
Needs numpy, scipy, OpenCV, a C compiler (cc) and, for mp4, ffmpeg.
"""
import argparse
import ctypes
import hashlib
import json
import os
import resource
import shutil
import subprocess
import tempfile
import time
from multiprocessing import Pool

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import cv2
import numpy as np
from scipy.ndimage import gaussian_filter1d, median_filter
from scipy.spatial import cKDTree

cv2.setNumThreads(1)
HERE = os.path.dirname(os.path.abspath(__file__))

# Every length is a fraction of the picture's height, so a stroke covers the same part of the picture at any size.
# layers: (space between strokes, length, width, only where the picture has detail)
# tone: how far a stroke's colour strays; relief: how much the paint stands up; soften: blur of the colour a stroke picks;
# keep: share of the rendered picture left showing through; punch: contrast and colour push; edge: dark outline
TAGS = {
    "ground":  dict(order=0, flow="sweep", layers=[(.026, .135, .046, False), (.050, .085, .030, False)], tone=.036, relief=.48, soften=.018, keep=0.0, punch=0.88, edge=0.0),
    "set":     dict(order=1, flow="form", layers=[(.0125, .056, .018, False), (.010, .026, .0085, True)], tone=.075, relief=.75, soften=.0045, keep=0.0, punch=1.0, edge=.35),
    "subject": dict(order=3, flow="form", layers=[(.0068, .024, .0085, False), (.0050, .012, .0042, True)], tone=.075, relief=.90, soften=.0014, keep=.28, punch=1.14, edge=.55),
    "read":    dict(order=4, flow="form", layers=[(.0058, .016, .0060, False)], tone=.060, relief=.55, soften=.0016, keep=.72, punch=1.04, edge=.20),
    "skin":    dict(order=2, flow="form", layers=[(.0075, .026, .0105, False), (.0055, .013, .0050, True)], tone=.032, relief=.45, soften=.0025, keep=.22, punch=1.05, edge=.30),
    "cloth":   dict(order=2, flow="form", layers=[(.0085, .034, .0110, False), (.0070, .018, .0055, True)], tone=.070, relief=.80, soften=.0030, keep=.08, punch=1.03, edge=.40),
    "hair":    dict(order=2, flow="along:z", layers=[(.0055, .040, .0048, False), (.0060, .022, .0030, False)], tone=.130, relief=.95, soften=.0020, keep=.10, punch=1.05, edge=.25),
}
DEFAULT_TAG = "set"
KEY_EVERY = 6          # frames between the looks at which new strokes are planted
EASE = 1.6             # frames (standard deviation) over which a stroke's colour and presence change
TRACK_WIDTH = 900      # the data pass is thinned to about this width to follow strokes
STAMPS = 8
SW, SH = 64, 24


# ---------------------------------------------------------------- the compiled brush

def brush():
    src = os.path.join(HERE, "splat.c")
    tag = hashlib.sha256(open(src, "rb").read()).hexdigest()[:12]
    lib = os.path.join(tempfile.gettempdir(), f"oilpaint-{os.getuid()}-{tag}.so")
    if not os.path.exists(lib):
        cc = shutil.which("cc") or shutil.which("clang") or shutil.which("gcc")
        if not cc:
            raise SystemExit("paint.py needs a C compiler (cc)")
        part = f"{lib}.{os.getpid()}"
        subprocess.run([cc, "-O3", "-ffast-math", "-shared", "-fPIC", src, "-o", part, "-lm"], check=True)
        os.replace(part, lib)
    return ctypes.CDLL(lib)


def ptr(a, t=ctypes.c_float):
    return a.ctypes.data_as(ctypes.POINTER(t))


def stamps():
    """Brush marks: coverage, height of paint, bristle tone. Bristles run the length of the mark."""
    g = np.random.default_rng(5)
    out = []
    v = ((np.arange(SH) - (SH - 1) / 2) / ((SH - 3) / 2))[:, None] * np.ones((1, SW))
    t = ((np.arange(SW) - (SW - 1) / 2) / ((SW - 3) / 2))[None] * np.ones((SH, 1))
    for _ in range(STAMPS):
        br = cv2.GaussianBlur(g.random((SH, SW)).astype(np.float32), (0, 0), sigmaX=9, sigmaY=0.9)
        br = (br - br.min()) / (br.max() - br.min())
        ragged = 0.80 + 0.22 * cv2.GaussianBlur(g.random((SH, 1)).astype(np.float32), (1, 7), 0, sigmaY=1.2)
        a = smooth(1.02, 0.66, np.abs(v)) * smooth(1.0, 0.82, np.maximum(t / ragged, -t / 0.97))
        a = a * (1 - 0.6 * smooth(0.0, 1.0, t) * (br < 0.40))
        height = a * (0.45 + 0.55 * br) + 0.30 * a * smooth(0.45, 0.9, np.abs(v))
        out.append(np.dstack([a, height, br]))
    return np.ascontiguousarray(np.stack(out), np.float32)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def smooth_where(x, a, b):
    """smooth(), worked out only where the answer is not plainly zero."""
    out = np.zeros_like(x)
    at = np.nonzero(x > a)
    out[at] = smooth(a, b, x[at])
    return out


# ---------------------------------------------------------------- the passes

class Shot:
    def __init__(self, folder, size, overrides=None):
        self.folder = folder
        self.info = json.load(open(os.path.join(folder, "scene.json")))
        self.keys = {"id": "id", "rest": "rest", **self.info.get("data_keys", {})}
        objects = {int(k): v for k, v in self.info["objects"].items()}
        n = max(objects, default=0) + 1
        over = overrides or {}
        styles = {k: dict(v) for k, v in TAGS.items()}
        for name, change in over.get("styles", {}).items():
            styles.setdefault(name, dict(styles[DEFAULT_TAG])).update(change)
        self.styles = [None] * n
        self.flow = [""] * n
        self.box = np.zeros((n, 2, 3), np.float32)
        self.box[:, 1] = 1
        for k, o in objects.items():
            mine = over.get("objects", {}).get(o.get("name", ""), {})
            tag = mine.get("tag") or o.get("tag") or DEFAULT_TAG
            if tag not in styles:
                raise SystemExit(f"object {o.get('name', k)!r} has unknown tag {tag!r}; known: {', '.join(styles)}")
            self.styles[k] = styles[tag]
            self.flow[k] = mine.get("flow") or o.get("flow") or styles[tag]["flow"]
            if "box" in o:
                self.box[k] = o["box"]
        default = styles[DEFAULT_TAG]
        self.styles = [s or default for s in self.styles]
        self.flow = [f or default["flow"] for f in self.flow]
        self.W, self.H = size

    def table(self, key, extra=0.0):
        """One value per object number; number 0 is the empty background."""
        t = np.array([s[key] for s in self.styles], np.float32)
        t[0] = extra
        return t

    def color(self, f):
        for name in (f"color/{f:04d}.png", f"color/{f:04d}.jpg"):
            path = os.path.join(self.folder, name)
            if os.path.exists(path):
                im = cv2.imread(path, cv2.IMREAD_UNCHANGED)
                return im[..., 2::-1].astype(np.float32) / np.iinfo(im.dtype).max
        raise SystemExit(f"no colour pass for frame {f} in {self.folder}/color")

    def data(self, f):
        """(object numbers, rest coordinates as stored, the boxes they were packed in if the frame carries its own)"""
        with np.load(os.path.join(self.folder, "data", f"{f:04d}.npz")) as d:
            box = (d["lo"], d["hi"]) if "lo" in d.files else None
            return d[self.keys["id"]].astype(np.uint16), d[self.keys["rest"]], box

    def rest(self, ids, raw, box=None):
        """Rest-pose coordinates in the object's own units."""
        if raw.dtype != np.uint16:
            return raw.astype(np.float32)
        lo, hi = (box[0][ids], box[1][ids]) if box else (self.box[ids, 0], self.box[ids, 1])
        return raw.astype(np.float32) / 65535 * (hi - lo) + lo


class Track:
    """One frame thinned to a grid, with how fast the rest coordinates change across it. It answers where on the screen
    a point of a surface has gone."""

    def __init__(self, shot, f):
        ids, raw, box = shot.data(f)
        h, w = ids.shape
        s = max(1, round(w / TRACK_WIDTH))
        o = s // 2
        self.ids = ids[o::s, o::s]
        self.rest = shot.rest(self.ids, raw[o::s, o::s], box)
        self.scale = np.array([shot.W / w, shot.H / h], np.float32)
        self.origin = (o + 0.5) * self.scale              # output position of grid point (0, 0)
        self.step = s * self.scale                        # output pixels between grid points
        self.J = np.stack([self._diff(1), self._diff(0)], -1)       # (h, w, 3 coords, 2 screen axes), per grid step
        self.trees = {}

    def _diff(self, axis):
        r, i = self.rest, self.ids
        d = np.diff(r, axis=axis)
        same = np.diff(i.astype(np.int32), axis=axis) == 0
        pad = [(0, 0), (0, 0)]
        fwd, back = pad[:], pad[:]
        fwd[axis], back[axis] = (0, 1), (1, 0)
        sf, sb = np.pad(same, fwd), np.pad(same, back)
        df = np.pad(d, fwd + [(0, 0)]) * sf[..., None]
        db = np.pad(d, back + [(0, 0)]) * sb[..., None]
        # the smaller of the two one-sided steps: a fold or a step in depth inside one object is not a slope
        use_f = sf & (~sb | (np.abs(df).sum(-1) <= np.abs(db).sum(-1)))
        return np.where(use_f[..., None], df, db)

    def inverse(self, J):
        """Pseudo-inverse of (n, 3, 2): from a change in rest coordinates to a change on the grid."""
        a = (J[:, :, 0] ** 2).sum(1)
        b = (J[:, :, 0] * J[:, :, 1]).sum(1)
        c = (J[:, :, 1] ** 2).sum(1)
        det = a * c - b * b
        ok = det > 1e-6 * (a * c) + 1e-30
        inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
        M = np.stack([np.stack([c, -b], 1), np.stack([-b, a], 1)], 1) * inv[:, None, None]
        return M @ J.transpose(0, 2, 1)

    def tree(self, k):
        if k not in self.trees:
            yx = np.flatnonzero(self.ids.ravel() == k)
            self.trees[k] = (cKDTree(self.rest.reshape(-1, 3)[yx], balanced_tree=False, compact_nodes=False), yx) if len(yx) else None
        return self.trees[k]

    def find(self, ids, a, t):
        """For strokes on objects `ids` at rest points `a` with tangent `t`: found, position (output px), direction,
        and how long the tangent is on screen now compared with when it was planted."""
        n = len(ids)
        found = np.zeros(n, bool)
        pos = np.zeros((n, 2), np.float32)
        vec = np.zeros((n, 2), np.float32)
        order = np.argsort(ids, kind="stable")
        starts = np.flatnonzero(np.r_[True, np.diff(ids[order]) != 0])
        gw = self.ids.shape[1]
        flatJ, flatR = self.J.reshape(-1, 3, 2), self.rest.reshape(-1, 3)
        for lo, hi in zip(starts, np.r_[starts[1:], n]):
            who = order[lo:hi]
            tree = self.tree(int(ids[who[0]]))
            if tree is None:
                continue
            K = min(4, len(tree[1]))
            _, near = tree[0].query(a[who], k=K)
            px = tree[1][near.reshape(len(who), K)]
            J = flatJ[px]
            miss = a[who][:, None] - flatR[px]
            inv = self.inverse(J.reshape(-1, 3, 2)).reshape(len(who), K, 2, 3)
            delta = np.einsum("nkij,nkj->nki", inv, miss)
            left = np.linalg.norm(miss - np.einsum("nkij,nkj->nki", J, delta), axis=2)
            foot = np.sqrt((J ** 2).sum((2, 3)) / 2) + 1e-9
            score = np.linalg.norm(delta, axis=2) + left / foot
            best = np.argmin(score, 1)
            r = np.arange(len(who))
            d = delta[r, best]
            p = px[r, best]
            found[who] = (np.abs(d).max(1) < 1.6) & (left[r, best] < 1.6 * foot[r, best])
            d = np.clip(d, -1.6, 1.6)
            pos[who] = np.stack([p % gw, p // gw], 1) * self.step + self.origin + d * self.step
            vec[who] = np.einsum("nij,nj->ni", inv[r, best], t[who]) * self.step
        return found, pos, np.arctan2(vec[:, 1], vec[:, 0]), np.hypot(vec[:, 0], vec[:, 1])


def object_blur(img, ids, sigma_of):
    """Blur each object's colour within itself, by its own amount (sigma_of[id], in pixels of img)."""
    from scipy.ndimage import find_objects
    out = img.copy()
    for k, sl in enumerate(find_objects(ids.astype(np.int32)), 1):
        if sl is None or sigma_of[k] < 0.4:
            continue
        s = float(sigma_of[k])
        shrink = max(1, int(s / 2))
        part = ids[sl] == k
        m = part.astype(np.float32)
        a = img[sl] * m[..., None]
        if shrink > 1:
            size = (max(1, m.shape[1] // shrink), max(1, m.shape[0] // shrink))
            a, m = cv2.resize(a, size, interpolation=cv2.INTER_AREA), cv2.resize(m, size, interpolation=cv2.INTER_AREA)
        a, m = cv2.GaussianBlur(a, (0, 0), s / shrink), cv2.GaussianBlur(m, (0, 0), s / shrink)
        if a.ndim == 2:
            a = a[..., None]
        b = a / np.maximum(m, 1e-4)[..., None]
        if shrink > 1:
            b = cv2.resize(b, (part.shape[1], part.shape[0]), interpolation=cv2.INTER_LINEAR)
            if b.ndim == 2:
                b = b[..., None]
        out[sl][part] = b[part]
    return out


# ---------------------------------------------------------------- planting

def wobble(p, seed):
    """A smooth, repeatable turn (radians) that varies over rest space."""
    g = np.random.default_rng(seed)
    out = np.zeros(len(p))
    for amp in (1.0, 0.6):
        k = g.normal(size=3)
        out += amp * np.sin(p @ k * (2.0 if amp < 1 else 1.0) + g.random() * 6.28)
    return out


def directions(shot, tr, color, gy, gx, ids):
    """Screen direction (unit, on the track grid) of new strokes at grid points (gy, gx)."""
    n = len(gy)
    J = tr.J[gy, gx]
    inv = tr.inverse(J)
    rest = tr.rest[gy, gx]
    normal = np.cross(J[:, :, 0], J[:, :, 1])
    normal /= np.linalg.norm(normal, axis=1, keepdims=True) + 1e-12
    d = np.tile(np.float32([0.94, -0.34]), (n, 1))
    for k in np.unique(ids):
        m = ids == k
        kind, _, ax = shot.flow[k].partition(":")
        axis = np.zeros(3)
        axis["xyz".index(ax or "z")] = 1
        span = max(float(np.linalg.norm(shot.box[k, 1] - shot.box[k, 0])), 1e-3)
        if kind == "along":
            t = np.tile(axis, (m.sum(), 1))
        elif kind == "around":
            t = np.cross(axis, rest[m])
        else:                                              # "form" and "sweep": level lines across the up axis
            t = np.cross(axis, normal[m])
            flat = np.linalg.norm(t, axis=1) < 0.3
            t[flat] = (1, 0, 0)
        t -= normal[m] * (t * normal[m]).sum(1, keepdims=True)
        v = np.einsum("nij,nj->ni", inv[m], t)
        length = np.linalg.norm(v, axis=1, keepdims=True)
        v = np.where(length > 1e-9, v / np.maximum(length, 1e-9), d[m])
        turn = wobble(rest[m] / span * (9 if kind == "sweep" else 6), 100 + int(k)) * {"sweep": 0.55, "form": 0.22}.get(kind, 0.05)
        c, s = np.cos(turn), np.sin(turn)
        d[m] = np.stack([v[:, 0] * c - v[:, 1] * s, v[:, 0] * s + v[:, 1] * c], 1)
    # where the picture has a clear grain (an edge, a moulding, a fold), follow it
    lum = color @ np.float32([0.3, 0.59, 0.11])
    ix, iy = cv2.Sobel(lum, cv2.CV_32F, 1, 0), cv2.Sobel(lum, cv2.CV_32F, 0, 1)
    jxx, jyy, jxy = (cv2.GaussianBlur(a, (0, 0), 2.5)[gy, gx] for a in (ix * ix, iy * iy, ix * iy))
    spread = np.hypot(jxx - jyy, 2 * jxy)
    coherent = spread / (jxx + jyy + 1e-9)
    along = 0.5 * np.arctan2(2 * jxy, jxx - jyy) + np.pi / 2
    use = (coherent > 0.55) & (np.sqrt(jxx + jyy) > 0.12) & (shot.table("order")[ids] > 0)
    d[use] = np.stack([np.cos(along[use]), np.sin(along[use])], 1)
    return d


def plant(shot, frames, seed):
    """Strokes for one shot: seeded on surfaces as each comes into view, at every KEY_EVERY-th frame."""
    g = np.random.default_rng(seed)
    keys = sorted(set(frames[::KEY_EVERY]) | {frames[-1]})
    keys.sort(key=lambda f: (f not in (frames[0], frames[-1]), f))      # the ends first, then what appears between
    S = None
    H = shot.H
    order = shot.table("order")
    for f in keys:
        tr = Track(shot, f)
        gh, gw = tr.ids.shape
        color = cv2.resize(shot.color(f), (gw, gh), interpolation=cv2.INTER_AREA)
        lum = color @ np.float32([0.3, 0.59, 0.11])
        busy = cv2.dilate(np.hypot(cv2.Sobel(lum, cv2.CV_32F, 1, 0), cv2.Sobel(lum, cv2.CV_32F, 0, 1)), np.ones((3, 3))) > 0.22
        area = np.bincount(tr.ids.ravel(), minlength=len(shot.styles)) * float(tr.step[0] * tr.step[1])
        if S is not None:
            found, pos, *_ = tr.find(S["id"], S["a"], S["t"])
        new = []
        for layer in range(max(len(s["layers"]) for s in shot.styles)):
            gaps = np.array([s["layers"][layer][0] if layer < len(s["layers"]) else 0 for s in shot.styles])
            gaps[0] = 0
            for gap_f in sorted(set(gaps[gaps > 0])):
                gap = gap_f * H
                yy, xx = np.mgrid[0:shot.H:gap, 0:shot.W:gap].astype(np.float32)
                xx = np.clip(xx.ravel() + g.random(xx.size) * gap, 0, shot.W - 1)
                yy = np.clip(yy.ravel() + g.random(yy.size) * gap, 0, shot.H - 1)
                gx = np.clip(np.rint((xx - tr.origin[0]) / tr.step[0]), 0, gw - 1).astype(int)
                gy = np.clip(np.rint((yy - tr.origin[1]) / tr.step[1]), 0, gh - 1).astype(int)
                ids = tr.ids[gy, gx].astype(int)
                ok = gaps[ids] == gap_f
                detail = np.array([layer < len(s["layers"]) and s["layers"][layer][3] for s in shot.styles])
                ok &= ~detail[ids] | busy[gy, gx]
                if S is not None:
                    mine = found & (S["layer"] == layer) & (np.abs(gaps[S["id"]] - gap_f) < 1e-9)
                    free = np.ones((shot.H, shot.W), np.uint8)
                    at = np.clip(np.rint(pos[mine]).astype(int), 0, [shot.W - 1, shot.H - 1])
                    free[at[:, 1], at[:, 0]] = 0
                    far = cv2.distanceTransform(free, cv2.DIST_L2, 3)
                    ok &= far[yy.astype(int), xx.astype(int)] > max(1.0, gap * 0.80)
                gx, gy, ids = gx[ok], gy[ok], ids[ok]
                if len(ids):
                    new.append((layer, gx, gy, ids))
        # every object in view gets at least one stroke per first layer, however small it is
        have = set() if S is None else set(np.unique(S["id"][found]).tolist())
        have |= {int(k) for _, _, _, ids in new for k in np.unique(ids)}
        for k in np.unique(tr.ids):
            if k and int(k) not in have:
                ys, xs = np.nonzero(tr.ids == k)
                pick = g.permutation(len(ys))[:4]
                new.append((0, xs[pick], ys[pick], np.full(len(pick), k)))
        if not new:
            continue
        layer = np.concatenate([np.full(len(x), l) for l, x, _, _ in new])
        gx = np.concatenate([x for _, x, _, _ in new])
        gy = np.concatenate([y for _, _, y, _ in new])
        ids = np.concatenate([i for _, _, _, i in new]).astype(int)
        d = directions(shot, tr, color, gy, gx, ids)
        t = np.einsum("nij,nj->ni", tr.J[gy, gx], d / tr.step * np.sqrt(tr.step.prod()))
        sizes = np.array([[l[1:3] for l in (s["layers"] + [s["layers"][-1]] * 3)[:3]] for s in shot.styles])
        length, width = (sizes[ids, layer] * H).T
        small = np.clip(np.sqrt(area[ids]) / (2.6 * width), 0.3, 1.0)      # a small thing gets a small brush
        add = dict(id=ids.astype(np.int32), layer=layer.astype(np.int32), a=tr.rest[gy, gx], t=t.astype(np.float32),
                   length=(length * small).astype(np.float32), width=(width * small).astype(np.float32))
        S = add if S is None else {k: np.concatenate([S[k], add[k]]) for k in S}
    n = len(S["id"])
    rnd = g.random((n, 6)).astype(np.float32)
    # painting order: far-off kinds first, broad before fine, and otherwise a fixed shuffle
    seq = np.lexsort((rnd[:, 0], S["layer"], order[S["id"]]))
    S = {k: v[seq] for k, v in S.items()}
    S["rnd"] = rnd[seq]
    return S


# ---------------------------------------------------------------- following (in workers)

_W = {}
COLS = 8      # found, x, y, angle, stretch, r, g, b


def _init(shot, extra):
    _W.clear()
    _W["shot"] = shot
    _W.update(extra)


def _follow(job):
    i, f = job
    shot, S = _W["shot"], _W["S"]
    tr = Track(shot, f)
    found, pos, ang, stretch = tr.find(S["id"], S["a"], S["t"])
    ref = np.sqrt(tr.step.prod())
    gh, gw = tr.ids.shape
    color = cv2.resize(shot.color(f), (gw, gh), interpolation=cv2.INTER_AREA)
    sig = shot.table("soften") * shot.H / tr.step[0]
    soft = object_blur(color, tr.ids, sig)
    gx = np.clip(np.rint((pos[:, 0] - tr.origin[0]) / tr.step[0]), 0, gw - 1).astype(int)
    gy = np.clip(np.rint((pos[:, 1] - tr.origin[1]) / tr.step[1]), 0, gh - 1).astype(int)
    found &= tr.ids[gy, gx] == S["id"]
    row = np.lib.format.open_memmap(_W["tracks"], mode="r+")
    row[i] = np.column_stack([found, pos, ang, stretch / ref, soft[gy, gx]]).astype(np.float32)
    row.flush()


def settle(path):
    """Ease each stroke's presence, colour, direction and size over time, and hold it where it was while hidden."""
    t = np.lib.format.open_memmap(path, mode="r+")
    F, n, _ = t.shape
    for lo in range(0, n, 4000):
        a = np.array(t[:, lo:lo + 4000])
        seen = a[..., 0] > 0.5
        idx = np.arange(F)[:, None]
        last = np.maximum.accumulate(np.where(seen, idx, -1), 0)
        nxt = np.minimum.accumulate(np.where(seen, idx, F)[::-1], 0)[::-1]
        use = np.where(last >= 0, last, np.minimum(nxt, F - 1))
        a[..., 1:3] = np.take_along_axis(a[..., 1:3], use[..., None].repeat(2, 2), 0)
        # a median takes out single-frame jumps and leaves steady movement exactly where it is
        a[..., 1:3] = median_filter(a[..., 1:3], size=(5, 1, 1), mode="nearest")
        w = gaussian_filter1d(a[..., 0], EASE, axis=0, mode="nearest")

        def ease(v):
            return gaussian_filter1d(v * seen[..., None], EASE, axis=0, mode="nearest") / np.maximum(w, 1e-4)[..., None]
        turn = ease(np.stack([np.cos(a[..., 3]), np.sin(a[..., 3])], -1))
        a[..., 3] = np.arctan2(turn[..., 1], turn[..., 0])
        a[..., 4:] = ease(a[..., 4:])
        # column 0 becomes how much of the stroke shows; keep whether it was really seen in the sign
        a[..., 0] = smooth(0.2, 0.85, w)
        t[:, lo:lo + 4000] = a
    t.flush()


# ---------------------------------------------------------------- painting (in workers)

def grade(lib, c, punch):
    """A painter's light (see splat.c) for an array of colours and a punch for each."""
    c = np.ascontiguousarray(c, np.float32)
    punch = np.ascontiguousarray(np.broadcast_to(punch, c.shape[:-1]), np.float32)
    out = np.empty_like(c)
    lib.grade(ptr(c), ptr(out), ptr(punch), ctypes.c_long(punch.size))
    return out


def coverage(ids, W, H):
    """Which one or two objects each output pixel holds, and how much of it the first has, from 2x2 samples."""
    h, w = ids.shape
    ys = ((np.arange(2 * H) + 0.5) * h / (2 * H)).astype(int)
    xs = ((np.arange(2 * W) + 0.5) * w / (2 * W)).astype(int)
    q = [ids[np.ix_(ys[j::2], xs[i::2])] for j in (0, 1) for i in (0, 1)]
    a = q[0].copy()
    n = sum((x == a).astype(np.uint8) for x in q)
    b = a.copy()
    for x in q[1:]:
        b = np.where((b == a) & (x != a), x, b)
    return a, b, (n / 4).astype(np.float32), q


def velocities(tracks, i, shot, ids, S):
    """Screen velocity (px a frame) at every pixel, from the strokes each object carries. None if nothing moves fast."""
    F = tracks.shape[0]
    a, b = max(0, i - 1), min(F - 1, i + 1)
    if a == b:
        return None
    v = (tracks[b, :, 1:3] - tracks[a, :, 1:3]) / (b - a)
    here = tracks[i, :, 0] > 0.6
    fast = here & (np.hypot(v[:, 0], v[:, 1]) > 0.0022 * shot.H)
    if fast.sum() < 4:
        return None
    step = 6
    low = ids[step // 2::step, step // 2::step]
    out = np.zeros((shot.H, shot.W, 2), np.float32)
    for k in np.unique(S["id"][fast]):
        mine = here & (S["id"] == k)
        ys, xs = np.nonzero(low == k)
        if not len(ys):
            continue
        # work out the velocity coarsely over the object's box, then give it to the object's own pixels, edge for edge
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        gy, gx = np.mgrid[y0:y1, x0:x1]
        kk = min(6, int(mine.sum()))
        _, near = cKDTree(tracks[i, mine, 1:3]).query(np.stack([gx.ravel(), gy.ravel()], 1) * step + step // 2, k=kk)
        coarse = np.median(v[mine][near.reshape(-1, kk)], 1).reshape(y1 - y0, x1 - x0, 2).astype(np.float32)
        Y0, Y1, X0, X1 = max(0, y0 * step - step), min(shot.H, y1 * step + step), max(0, x0 * step - step), min(shot.W, x1 * step + step)
        yy, xx = np.mgrid[Y0:Y1, X0:X1].astype(np.float32)
        full = cv2.remap(coarse, (xx + 0.5) / step - 0.5 - int(x0), (yy + 0.5) / step - 0.5 - int(y0), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        part = ids[Y0:Y1, X0:X1] == k
        out[Y0:Y1, X0:X1][part] = full[part]
    # blur comes in gradually with speed, so it never switches on between one frame and the next
    speed = np.hypot(out[..., 0], out[..., 1])
    return out * smooth_where(speed, 0.0015 * shot.H, 0.0040 * shot.H)[..., None]


def motion_blur(img, v, H, shutter=0.5):
    """Smear only what is moving fast, over what is behind it."""
    speed = np.hypot(v[..., 0], v[..., 1])
    core = speed > 0.0015 * H
    if core.sum() < 16:
        return img
    reach = int(np.percentile(speed[core], 99) * shutter) + 6
    taps = int(np.clip(reach, 9, 33)) | 1            # enough that a fast thing smears rather than repeats
    ys, xs = np.nonzero(core)
    y0, y1 = max(0, ys.min() - 2 * reach), min(img.shape[0], ys.max() + 2 * reach + 1)
    x0, x1 = max(0, xs.min() - 2 * reach), min(img.shape[1], xs.max() + 2 * reach + 1)
    im, c = img[y0:y1, x0:x1], core[y0:y1, x0:x1]
    fg = cv2.dilate(c.astype(np.uint8), np.ones((5, 5))) > 0
    near, labels = cv2.distanceTransformWithLabels((~c).astype(np.uint8), cv2.DIST_L2, 3, labelType=cv2.DIST_LABEL_PIXEL)
    lut = np.zeros((int(labels.max()) + 1, 2), np.float32)
    lut[labels[c]] = v[y0:y1, x0:x1][c]
    vv = lut[labels]
    m = fg.astype(np.float32)
    yy, xx = np.mgrid[0:m.shape[0], 0:m.shape[1]].astype(np.float32)
    acc, am = np.zeros_like(im), np.zeros_like(m)
    pm = im * m[..., None]
    for t in (np.linspace(-0.5, 0.5, taps) * shutter).tolist():
        mx, my = xx - vv[..., 0] * t, yy - vv[..., 1] * t
        acc += cv2.remap(pm, mx, my, cv2.INTER_LINEAR)
        am += cv2.remap(m, mx, my, cv2.INTER_LINEAR)
    acc, am = acc / taps, am / taps
    hole = 1 - m
    s = max(2.0, reach / 2)
    bg = cv2.GaussianBlur(im * hole[..., None], (0, 0), s) / np.maximum(1e-3, cv2.GaussianBlur(hole, (0, 0), s))[..., None]
    bg = np.where(fg[..., None], bg, im)
    out = img.copy()
    out[y0:y1, x0:x1] = np.where((near < reach)[..., None], acc + (1 - am[..., None]) * bg, im)
    return out


def _paint(job):
    i, f = job
    shot, S, lib = _W["shot"], _W["S"], _W.get("lib")
    if lib is None:
        lib = _W["lib"] = brush()
        _W["stamps"] = stamps()
        _W["tr"] = np.load(_W["tracks"], mmap_mode="r")
    W, H = shot.W, shot.H
    ids_full = shot.data(f)[0]
    a, b, cov, quad = coverage(ids_full, W, H)
    color = shot.color(f)
    if color.shape[:2] != (H, W):
        up = color.shape[1] < W
        color = cv2.resize(color, (W, H), interpolation=cv2.INTER_CUBIC if up else cv2.INTER_AREA)
        if up:
            color = color + 0.35 * (color - cv2.GaussianBlur(color, (0, 0), 1.0))
        color = np.clip(color, 0, 1)

    def per_pixel(key, extra=0.0):
        t = shot.table(key, extra)
        return cov * t[a] + (1 - cov) * t[b]

    punch = np.ascontiguousarray(per_pixel("punch", 1.0), np.float32)
    # the underpainting only shows between strokes, so half size is enough
    half = (W // 2, H // 2)
    low = object_blur(cv2.resize(color, half, interpolation=cv2.INTER_AREA), cv2.resize(a, half, interpolation=cv2.INTER_NEAREST),
                      np.maximum(shot.table("soften"), .0012) * half[1])
    under = grade(lib, cv2.resize(low, (W, H), interpolation=cv2.INTER_LINEAR), punch)
    canvas = np.ascontiguousarray(under, np.float32)
    height = np.full((H, W), 0.30, np.float32)

    t = _W["tr"][i]
    vis = t[:, 0]
    who = np.flatnonzero(vis > 0.02)
    rnd = S["rnd"][who]
    ids = S["id"][who]
    tone = shot.table("tone")[ids]
    rgb = t[who, 5:8].copy()
    rgb *= (1 + tone * 2 * (rnd[:, 1] - 0.5))[:, None]
    rgb += (tone * 0.22 * (rnd[:, 2] - 0.5))[:, None] * np.float32([1, 0.1, -1])
    rgb = grade(lib, rgb, shot.table("punch", 1.0)[ids])
    stretch = np.clip(t[who, 4], 0.65, 1.4) ** 0.8
    size = 0.82 + 0.36 * rnd[:, 3]
    x, y = (np.ascontiguousarray(t[who, k]) for k in (1, 2))
    ang = np.ascontiguousarray(t[who, 3] + (rnd[:, 4] - 0.5) * 0.30, np.float32)
    length = np.ascontiguousarray(S["length"][who] * size * stretch, np.float32)
    width = np.ascontiguousarray(S["width"][who] * size * np.sqrt(stretch), np.float32)
    mark = np.ascontiguousarray((rnd[:, 5] * STAMPS).astype(np.int32) % STAMPS)
    alpha = np.ascontiguousarray(vis[who] * 0.94, np.float32)
    ids = np.ascontiguousarray(ids, np.int32)
    lib.splat(ptr(canvas), ptr(height), W, H, ptr(a, ctypes.c_uint16), ptr(b, ctypes.c_uint16), ptr(cov),
              ptr(_W["stamps"]), SW, SH, len(who), ptr(x), ptr(y), ptr(ang), ptr(length), ptr(width),
              ptr(mark, ctypes.c_int32), ptr(ids, ctypes.c_int32), ptr(rgb), ptr(alpha))

    k = H / 720
    hh = cv2.GaussianBlur(height, (0, 0), 0.9 * k)
    # a dark, broken line where one thing stands in front of another
    edge_of = shot.table("edge")
    q0, q1, q2, q3 = quad
    line = np.zeros((H, W), np.float32)
    ys, xs = np.nonzero((q0 != q3) | (q1 != q2))
    line[ys, xs] = np.maximum.reduce([edge_of[q[ys, xs]] for q in quad])
    line = smooth_where(cv2.GaussianBlur(line, (0, 0), 0.7 * k), 0.05, 0.55)
    keep = np.ascontiguousarray(per_pixel("keep"), np.float32)
    relief = np.ascontiguousarray(per_pixel("relief"), np.float32)
    color = np.ascontiguousarray(color, np.float32)
    # the paint stands up and takes the light; where it has to be read, the render shows through
    lib.finish(ptr(canvas), ptr(hh), ptr(color), ptr(punch), ptr(keep), ptr(relief), ptr(line), W, H)

    v = velocities(_W["tr"], i, shot, a, S)
    if v is not None:
        canvas = motion_blur(canvas.astype(np.float32), v, H)
    out = (np.clip(canvas, 0, 1)[..., ::-1] * 255 + 0.5).astype(np.uint8)
    ext = _W.get("ext", "png")
    cv2.imwrite(os.path.join(_W["out"], f"{f:04d}.{ext}"), out, [cv2.IMWRITE_PNG_COMPRESSION, 1] if ext == "png" else [])


# ---------------------------------------------------------------- shots and the command

def cuts(shot, frames):
    """Split into shots: at the frames scene.json names, and wherever picture and objects both change wholesale."""
    named = set(shot.info.get("cuts", []))
    shots, prev = [[frames[0]]], None
    for n, f in enumerate(frames):
        ids = shot.data(f)[0]
        ids = ids[::16, ::16]
        small = cv2.resize(shot.color(f), (64, 36), interpolation=cv2.INTER_AREA)
        if n:
            jump = np.mean(ids != prev[0]) > 0.35 and np.abs(small - prev[1]).mean() > 0.06
            if f in named or jump or f != frames[n - 1] + 1:
                shots.append([f])
            else:
                shots[-1].append(f)
        prev = (ids, small)
    return shots


def parse_frames(text, folder):
    if not text:
        return sorted(int(n[:-4]) for n in os.listdir(os.path.join(folder, "data")) if n.endswith(".npz") and n[:-4].isdigit())
    out = []
    for p in text.split(","):
        a, _, b = p.partition("-")
        out += range(int(a), int(b or a) + 1)
    return out


def render(passes, out, size=(1920, 1080), frames=None, workers=6, overrides=None, fps=None):
    shot = Shot(passes, size, overrides)
    frames = parse_frames(frames, passes)
    mp4 = out.lower().endswith(".mp4")
    work = tempfile.mkdtemp(prefix="oilpaint-")
    pngs = os.path.join(work, "frames") if mp4 else out
    os.makedirs(pngs, exist_ok=True)
    brush()
    t0 = time.time()
    try:
        for s, fs in enumerate(cuts(shot, frames)):
            S = plant(shot, fs, seed=3 + fs[0])
            tracks = os.path.join(work, f"tracks-{s}.npy")
            np.lib.format.open_memmap(tracks, mode="w+", dtype=np.float32, shape=(len(fs), len(S["id"]), COLS)).flush()
            t1 = time.time()
            with Pool(min(workers, len(fs)), _init, (shot, dict(S=S, tracks=tracks))) as pool:
                pool.map(_follow, list(enumerate(fs)), chunksize=1)
                pool.close()
                pool.join()
            settle(tracks)
            t2 = time.time()
            with Pool(min(workers, len(fs)), _init, (shot, dict(S=S, tracks=tracks, out=pngs, ext="bmp" if mp4 else "png"))) as pool:
                pool.map(_paint, list(enumerate(fs)), chunksize=1)
                pool.close()
                pool.join()
            print(f"shot {s + 1}: frames {fs[0]}-{fs[-1]}, {len(S['id'])} strokes, planted {t1 - t0:.0f}s, followed {t2 - t1:.0f}s, painted {time.time() - t2:.0f}s", flush=True)
            os.remove(tracks)
        if mp4:
            encode(pngs, frames, out, fps or shot.info.get("fps", 30))
    finally:
        shutil.rmtree(work, ignore_errors=True)
    me, kids = resource.getrusage(resource.RUSAGE_SELF), resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu = me.ru_utime + me.ru_stime + kids.ru_utime + kids.ru_stime
    rate = fps or shot.info.get("fps", 30)
    print(f"{len(frames)} frames at {size[0]}x{size[1]}: {time.time() - t0:.0f}s wall, {cpu:.0f} CPU s, "
          f"{cpu / len(frames):.2f} CPU s a frame, {cpu / len(frames) * rate:.0f} a second of video")


def encode(folder, frames, out, fps):
    listing = os.path.join(folder, "list.txt")
    with open(listing, "w") as fh:
        for f in frames:
            fh.write(f"file '{f:04d}.bmp'\nduration {1 / fps:.8f}\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-r", str(fps), "-f", "concat", "-safe", "0", "-i", listing,
                    "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-r", str(fps), "-frames:v", str(len(frames)),
                    "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-color_primaries", "bt709",
                    "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", "-an", "-threads", "6", out], check=True)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("passes")
    p.add_argument("out")
    p.add_argument("--size", default="1920x1080")
    p.add_argument("--frames")
    p.add_argument("--workers", type=int, default=min(6, os.cpu_count() or 1))
    p.add_argument("--tags", help="JSON: {'styles': {tag: {...}}, 'objects': {name: {'tag':..,'flow':..}}}")
    p.add_argument("--fps", type=int)
    a = p.parse_args()
    render(a.passes, a.out, tuple(int(v) for v in a.size.split("x")), a.frames, a.workers,
           json.load(open(a.tags)) if a.tags else None, a.fps)


if __name__ == "__main__":
    main()
