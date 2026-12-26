"""The burnt part of the page is not there: give those pixels to the dark behind it."""
import numpy as np, cv2, json, sys, glob
P = sys.argv[1]; ob = {v['name']: int(k) for k, v in json.load(open(P + '/scene.json'))['objects'].items()}; pg, dk = ob['Page'], ob['Dark']
for f in sorted(glob.glob(P + '/data/*.npz')):
    d = np.load(f)
    if 'lo' not in d.files: continue
    i, q, lo, hi = d['id'], d['rest'], d['lo'], d['hi']; R = q.astype(np.float32) / 65535 * (hi - lo)[i] + lo[i]; h, w = i.shape; c = cv2.imread(f.replace('/data/', '/color/').replace('.npz', '.png'), -1).astype(np.float32) / 65535; c = cv2.resize(c, (w, h)).max(-1)
    m = (i == pg) & (c < .035); m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((7, 7))) > 0; y, x = np.nonzero(i == dk); k = slice(None, None, max(1, len(y) // 20000)); A = np.c_[x[k], y[k], np.ones(len(y[k]))]; S = np.linalg.lstsq(A, R[y[k], x[k]], rcond=None)[0]; y, x = np.nonzero(m); R[m] = np.c_[x, y, np.ones(len(y))] @ S; i = i.copy(); i[m] = dk; np.savez(f, id=i, rest=R.astype(np.float32))
