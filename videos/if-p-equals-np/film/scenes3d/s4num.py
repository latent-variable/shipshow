import math
A0, B0, T = 2.5, 7.7, 10.8                                  # the coin; the field doubling; the field without an end
SP = 2.36; TH = .20                                          # coins are 1 in radius
DUR = [.60 * .87 ** k for k in range(15)]; AT = [.35 + sum(DUR[:k]) for k in range(16)]
RED = (31 * SP, 236 * SP, 1.1)
def shot(t): return 0 if t < A0 else 1 if t < B0 else 2
