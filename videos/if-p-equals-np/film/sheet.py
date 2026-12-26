"""python3 sheet.py film.mp4 [t0 t1] [fps] [cols] [width] -> cache/sheet.jpg ; or: sheet.py film.mp4 cuts -> last two and first two frames over every cut"""
import sys, cv2, numpy as np
from kit.cut import Cut
v = cv2.VideoCapture(sys.argv[1]); F = 30
def grab(ns):
    o = {}; n = 0; ns = set(ns)
    while True:
        ok, f = v.read()
        if not ok: break
        if n in ns: o[n] = f
        n += 1
    return o
if sys.argv[2] == "cuts":
    c = Cut(); W = 320; cs = [s["f0"] for s in c.shots[1:]]; g = grab([x + d for x in cs for d in (-2, -1, 0, 1)])
    r = [np.hstack([cv2.resize(g[x + d], (W, W * 9 // 16)) for d in (-2, -1, 0, 1)]) for x in cs]
    r = [np.hstack(r[i:i + 2]) if i + 1 < len(r) else np.hstack([r[i], r[i] * 0]) for i in range(0, len(r), 2)]
    cv2.imwrite("cache/sheet.jpg", np.vstack(r))
else:
    a, b, f, k, W = (float(x) for x in (sys.argv[2:7] + ["0", "100", "2", "8", "240"][len(sys.argv) - 2:])); k, W = int(k), int(W)
    ns = [int(round(t * F)) for t in np.arange(a, b, 1 / f)]; g = grab(ns); ns = [n for n in ns if n in g]; o = []
    for n in ns:
        x = cv2.resize(g[n], (W, W * 9 // 16), interpolation=cv2.INTER_AREA); cv2.putText(x, f"{n / F:.1f}", (4, 12), 0, .38, (90, 220, 255), 1, cv2.LINE_AA); o.append(x)
    while len(o) % k: o.append(o[0] * 0)
    cv2.imwrite("cache/sheet.jpg", np.vstack([np.hstack(o[i:i + k]) for i in range(0, len(o), k)]))
