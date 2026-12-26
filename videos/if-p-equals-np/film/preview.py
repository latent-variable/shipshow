"""python3 preview.py module '{"json":"args"}' t1,t2,... [scale] [spp]  -> cache/p.jpg, a strip of single frames"""
import importlib, json, sys, time
import cv2, numpy as np
from kit.look import finish
m, a, ts = sys.argv[1], json.loads(sys.argv[2]), [float(x) for x in sys.argv[3].split(",")]
sc, spp = float(sys.argv[4]) if len(sys.argv) > 4 else .5, int(sys.argv[5]) if len(sys.argv) > 5 else 48
w, h = int(1920 * sc), int(1080 * sc)
s = importlib.import_module("shots." + m).Shot(w, h, a)
o = []
for t in ts:
    k = time.time(); x = s.frame(t, 1 / 30, spp, int(t * 30)); q = time.time() - k
    o.append(finish(x, int(t * 30), **s.look) if x.dtype != np.uint8 else x); print(t, round(q, 2), "s", x.mean())
c = 2 if len(o) > 1 else 1
while len(o) % c: o.append(o[-1] * 0)
g = np.vstack([np.hstack(o[i:i + c]) for i in range(0, len(o), c)])
cv2.imwrite("cache/p.jpg", g[..., ::-1], [1, 90])
