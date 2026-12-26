"""Film for the racks: glow, blown whites, grain. post5.py IN OUT OUTW"""
import sys, os, glob; from ink import *; import s5num as q
def film(c): a = np.maximum(c, 0) * .9; return np.clip((a * (2.51 * a + .03)) / (a * (2.43 * a + .59) + .14), 0, 1) ** (1 / 2.2)
def one(j):
    f, out, ow = j; n = int(os.path.basename(f)[:4]); t = n / 30; d = np.load(f); c = d['rgb'].astype(np.float32); h, w = c.shape[:2]; k = w / 1920; z = np.minimum(d['z'], 200)
    lit = q.ease(t, 4.6, 6.4) if t < q.CUT2 else q.ease(t, 7.2, 9.4); hz = 1 - np.exp(-z / 70); c = mix(c, np.broadcast_to(np.float32([.010, .017, .020]) * (1 + 26 * lit), c.shape), hz * .8)
    hot = np.minimum(np.maximum(c - .6, 0), 14); g = blur(hot, 2.5 * k) * .30 + blur(hot, 11 * k) * .20 + blur(hot, 42 * k) * .16 + blur(hot, 150 * k) * .16
    st = cv2.GaussianBlur(hot, (0, 0), sigmaX=60 * k, sigmaY=1.1 * k) * np.float32([.035, .05, .065]); c = c + g + st
    yy, xx = np.mgrid[-1:1:h * 1j, -1:1:w * 1j].astype(np.float32); c *= (1 - .36 * sm(.4, 1.9, xx * xx + yy * yy) * (1 - .6 * lit))[..., None]
    ex = 1.35 + (3.4 * q.ease(t, 8.7, 10.3) if t >= q.CUT2 else 0); im = film(c * ex); gr = blur(np.random.default_rng(n).normal(0, 1, (h, w)).astype(np.float32), .7 * max(1, k)) * 1.4; im += (gr * .012 * (1.1 - im.mean(2)))[..., None]
    if w != ow: im = cv2.resize(im, (ow, ow * 9 // 16), interpolation=cv2.INTER_AREA)
    cv2.imwrite(f'{out}/{n:04d}.png', (np.clip(im, 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8))
if __name__ == '__main__':
    src, out, ow = sys.argv[1], sys.argv[2], int(sys.argv[3]); os.makedirs(out, exist_ok=True); fs = sorted(glob.glob(src + '/[0-9]*.npz'))
    from multiprocessing import get_context
    with get_context('fork').Pool(6) as p: p.map(one, [(f, out, ow) for f in fs], chunksize=1)
