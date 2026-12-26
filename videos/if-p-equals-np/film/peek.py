"""python3 peek.py id:seconds ...  one frame each from shots in the cut list, two across -> cache/q.jpg   (SCALE=.5 SPP=64)"""
import importlib, os, sys
import cv2, numpy as np
from kit.cut import Cut
from kit.look import finish
c = {s["id"]: s for s in Cut().shots}; k = float(os.environ.get("SCALE", .5)); w, h = int(1920 * k), int(1080 * k); o = []
for q in sys.argv[1:]:
    i, t = q.split(":"); s = [v for n, v in c.items() if n.startswith(i)][0]; a = s.get("args", {}); t = float(t)
    x = importlib.import_module("shots." + s["make"]).Shot(w, h, a)
    y = x.frame(t + (a.get("offset", 0) if s["make"] == "field" else 0), 1 / 30, int(os.environ.get("SPP", 64)), int(t * 30))
    o.append(y if y.dtype == np.uint8 else finish(y, int(t * 30), **x.look))
if len(o) % 2 and len(o) > 1: o.append(o[0] * 0)
o = o if len(o) == 1 else [np.hstack(o[i:i + 2]) for i in range(0, len(o), 2)]
cv2.imwrite("cache/q.jpg", np.vstack(o)[..., ::-1], [1, 90])
