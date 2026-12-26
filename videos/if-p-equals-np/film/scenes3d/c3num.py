"""Timing of the car."""
import math
T = 9.0; WIPES = (1.15, 7.35); SW = .42; A0, A1 = -62.0, 58.0; PIV = (.30, -.62)
def ease(t, a, b): x = min(1, max(0, (t - a) / (b - a))); return x * x * (3 - 2 * x)
def wiper(t):
    for t0 in WIPES:
        u = (t - t0) / SW
        if 0 <= u < 2: k = u if u < 1 else 2 - u; return A0 + (A1 - A0) * (k * k * (3 - 2 * k))
    return A0
def slit(t):
    """Where the bar of light falls: across her, then onto him, where it stays while the car waits, then off."""
    a, b, c = (-.52, .44, 1.02), (.33, .385, 1.178), (.95, .30, 1.36); k = ease(t, 2.35, 3.95); m = ease(t, 6.55, 7.5); p = [a[i] + (b[i] - a[i]) * k for i in range(3)]; return [p[i] + (c[i] - p[i]) * m for i in range(3)]
def bright(t): return ease(t, 2.3, 2.7) * (1 - ease(t, 7.0, 7.5))
def wide(t): return .037
def READ(t): return [0, 5, 9, 2][int(t * .9) % 4] - 3
