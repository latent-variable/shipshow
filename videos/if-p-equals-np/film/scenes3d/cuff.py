"""Robe sleeve and shirt cuff round the forearm, in hand space."""
from sdf import *
def robe(p):
    x = p[:, 0]; r = length(p[:, 1:] * V(.86, 1.0) - V(0, -.4)); R = 4.3 + .05 * np.clip(-x - 5, 0, 30) + .35 * vnoise(np.stack([np.arctan2(p[:, 1], p[:, 2]) * 1.6, x * .12], 1), 4)
    d = np.abs(r - R) - .38; d = d - .38 * (1 - np.abs(vnoise(p * V(.42, .16, .16), 2))) * smooth(-x, 6.5, 10)
    d = smin(d, np.sqrt((r - R - .1) ** 2 + (x + 5.6) ** 2) - .55, .4)
    return np.maximum(d, np.maximum(x + 5.4, -24.5 - x))
def cuff(p):
    x = p[:, 0]; r = length(p[:, 1:] * V(.84, 1.04)); R = 2.75 + .10 * vnoise(p * .5, 1)
    return smax(np.abs(r - R) - .13, np.maximum(x + 3.4, -12 - x), .1)
def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
for n, f in (('sleeve', robe), ('cuff', cuff)):
    v, t = mesh(f, (-26, -9, -9), (0, 9, 9), .12); np.savez(f'mesh/{n}.npz', v=v, f=t); print(n, len(v))
