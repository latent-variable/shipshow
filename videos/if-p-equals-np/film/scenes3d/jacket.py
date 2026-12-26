"""A man's zipped jacket with its collar up, worn bust; same place as body.STAND."""
from body import *
def jacket(p):
    J = STAND; C, N_ = np.array(J['chest'], float), np.array(J['neck'], float)
    d = ell(p, C + (0, 1, 2), (18.5, 12.5, 22)); d = smin(d, cap(p, (-19, 0, 139.5), (19, 0, 139.5), 6.2), 6)
    d = smin(d, cap(p, N_ + (0, 3, -4), C + (0, 5, 4), 8, 10), 5)
    for i in (0, 1):
        s = (-1, 1)[i]; d = smin(d, cap(p, (s * 20, 0, 138), (s * 27, 2, 112), 7.2, 6.4), 4)
        d = d - 1.0 * gauss(length(p - V(s * 17, -6, 134)) , 7) * (vnoise(np.stack([p[:, 0] * .5 * s + p[:, 2] * .35, p[:, 2] * .1], 1), 4))
    n = 1 - np.abs(vnoise(p * V(.10, .12, .16), 1)); d = d - 1.1 * (n - .6)
    q = p - V(*(N_ + (0, 2.6, 0))); r = length(q * V(1, .90, 0)); a = np.arctan2(np.abs(q[:, 0]), -q[:, 1])
    top = 5.6 + 1.2 * np.cos(a * 1 + np.pi) + .5 * vnoise(p * .3, 7); fl = 7.6 + .16 * np.clip(q[:, 2] + 3, 0, 12) + .4 * vnoise(np.stack([a * 2, q[:, 2] * .2], 1), 3)
    co = smax(np.abs(r - fl) - .45, np.maximum(q[:, 2] - top, np.maximum(-7 - q[:, 2], (.30 - a) * 7)), .3)
    d = smin(d, co, .8)
    d = np.maximum(d, -np.maximum(r - 7.2, -5 - q[:, 2]))
    d = d + .5 * gauss(p[:, 0], .5) * (p[:, 1] < 0)
    for i in (-1, 1): d = d - .35 * gauss(p[:, 0] - i * .9, .35) * (p[:, 1] < 0) * (q[:, 2] < -5)
    return d
v, f = mesh(jacket, (-36, -20, 100), (36, 20, 158), .3); np.savez('mesh/jacket.npz', v=v, f=f); print(len(v))
