CUT1, CUT2, T = 4.4, 8.0, 11.2
def shot(t): return 0 if t < CUT1 else 1 if t < CUT2 else 2
def ease(t, a, b): u = min(1, max(0, (t - a) / (b - a))); return u * u * (3 - 2 * u)
