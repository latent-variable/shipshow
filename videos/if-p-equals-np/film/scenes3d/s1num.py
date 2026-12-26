"""Timing of the archive shot, shared by Blender and the film pass."""
import math
def ease(t, a, b): x = min(1, max(0, (t - a) / (b - a))); return x * x * (3 - 2 * x)
def flash(t):
    """Heat lightning: nothing, then a stutter behind the building."""
    v = 0
    for t0, p, d in ((5.90, .55, .09), (6.10, 1.0, .10), (6.32, .35, .06), (6.52, .85, .30), (9.35, .22, .10), (9.55, .30, .25)): v += p * math.exp(-(t - t0) / d) if t >= t0 else 0
    return v
def lamp(t): return .10 + .90 * (0.5 - .5 * math.cos(2 * math.pi * (t - .4) / 3.6)) ** 1.5


