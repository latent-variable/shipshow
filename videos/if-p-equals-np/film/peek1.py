"""python3 peek1.py out.jpg cols shot '{json args}' t t ...  : one shot, several times, before it is in a cut list"""
import importlib, json, os, sys
import cv2, numpy as np
from kit.look import finish
k = float(os.environ.get("SCALE", .5)); w, h = int(1920 * k), int(1080 * k); o = []
a = json.loads(os.path.expandvars(sys.argv[4])); S = importlib.import_module("shots." + sys.argv[3]).Shot(w, h, a)
for t in map(float, sys.argv[5:]):
    y = S.frame(t, 1 / 30, int(os.environ.get("SPP", 48)), int(t * 30)); o.append(y if y.dtype == np.uint8 else finish(y, int(t * 30), **S.look))
c = int(sys.argv[2])
while len(o) % c: o.append(o[0] * 0)
cv2.imwrite(sys.argv[1], np.vstack([np.hstack(o[i:i + c]) for i in range(0, len(o), c)])[..., ::-1], [1, 90])
