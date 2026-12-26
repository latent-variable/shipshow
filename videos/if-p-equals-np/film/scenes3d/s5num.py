"""Timing of the racks: one light, a row, the building."""
import math, numpy as np
T = 10.4; CUT1, CUT2 = 3.7, 6.6; ONE = 2.7; NR, W_, AIS = 96, .61, 1.55
ROWX = [AIS / 2 + .55 + k * (AIS + 1.10) for k in range(-9, 9)]          # middle of each bank of racks
def ease(t, a, b): x = min(1, max(0, (t - a) / (b - a))); return x * x * (3 - 2 * x)
