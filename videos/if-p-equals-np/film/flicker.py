"""python3 flicker.py cut.toml film.mp4 [level]    frames that belong to neither neighbour.
An area is a hit when it is brighter or darker than anything within 40 pixels of it in the frame before AND the frame after, so movement does not count."""
import subprocess
import sys
import cv2
import numpy as np
from kit.cut import Cut


def hits(film, level=14.):
    W, H = 192, 108
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-threads", "3", "-i", film, "-vf", f"scale={W}:{H}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    f, out, k, K = [], [], 0, np.ones((9, 9), "u1")
    while len(b := p.stdout.read(W * H * 3)) == W * H * 3:
        x = np.frombuffer(b, "u1").reshape(H, W, 3); f.append((x, cv2.erode(x, K).astype("f4"), cv2.dilate(x, K).astype("f4"))); k += 1
        if len(f) > 3: f.pop(0)
        if len(f) == 3:
            (a, al, ah), (x, _, _), (c, cl, ch) = f; x = x.astype("f4"); hi, lo = x - np.maximum(ah, ch), np.minimum(al, cl) - x; e = cv2.blur(np.maximum(np.maximum(hi, lo), 0).max(2), (5, 5)); m = e > level
            if m.any(): y, z = np.unravel_index(e.argmax(), e.shape); out.append((k - 2, int(m.sum()), int(round(e[y, z])), "dark" if lo[y, z].max() > hi[y, z].max() else "light", (int(z * 10), int(y * 10))))
    return out


if __name__ == "__main__":
    cut = Cut(sys.argv[1]) if sys.argv[1] != "-" else None
    for q, n, d, w, at in hits(sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 14.):
        s = next((s["id"] for s in cut.shots if s["f0"] <= q < s["f1"]), "?") if cut else ""
        print(f"{q / 30:8.2f}s  frame {q:5d}  {s:16s} {w:5s} step {d:3d}  size {n:5d}  at {at}")
