"""Timing of the mining hall."""
import numpy as np, math
T = 9.4; CUT1, CUT2, OFF = 2.7, 4.9, 6.95
PITCH, LEV, NY, GAP = .34, 5, 118, 9.0
ROWS = [(-7.2 + 2.4 * k) for k in range(-3, 10)]
def ease(t, a, b): x = min(1, max(0, (t - a) / (b - a))); return x * x * (3 - 2 * x)
def machines():
    """Centre of each machine's face, and which way it faces (+1 or -1 in x)."""
    y = np.arange(NY) * PITCH + 1.0; y = y[np.abs((y % GAP) - GAP / 2) > .62]; z = .38 + np.arange(LEV) * .47
    P = [(r + s * .43, yy, zz, s) for r in ROWS for s in (-1, 1) for yy in y for zz in z]; return np.array(P, np.float32)
M = machines(); _g = np.random.default_rng(4); _p = _g.uniform(.22, 1.5, len(M)); _o = _g.random(len(M)); _d = _g.uniform(.35, .8, len(M))
LED = np.stack([M[:, 0] + M[:, 3] * .012, M[:, 1] + .088, M[:, 2] + .112], 1)
LAST = int(np.argmin(np.abs(M[:, 0] - (ROWS[6] + .43)) * 9 + np.abs(M[:, 1] - 16.2) + np.abs(M[:, 2] - (.38 + .47 * 4)) * 5))
HERO = int(np.argmin(np.abs(M[:, 0] - (ROWS[5] + .43)) * 9 + np.abs(M[:, 1] - 20.4) + np.abs(M[:, 2] - (.38 + .47 * 2)) * 5))
def lit(t):
    """How bright each machine's red light is."""
    on = (((t / _p + _o) % 1) < _d).astype(np.float32)
    if CUT1 <= t < CUT2 and t > 4.35: on[HERO] = 1
    if t >= CUT2:
        d = np.hypot(LED[:, 0] - LED[LAST, 0], LED[:, 1] - LED[LAST, 1]); stop = OFF + (42 - np.minimum(d, 42)) / 42 * .55      # the dark runs in from the edges
        on = np.where(t > stop, 0, on)
        on[LAST] = 1 if t < 7.75 or ((t - 7.75) % 1.1) < .55 else 0
    return on
def shot(t): return 0 if t < CUT1 else 1 if t < CUT2 else 2
