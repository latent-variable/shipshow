"""Every number the video computes itself, and the drawing data for its prime charts.

Run with a Python that has mpmath (the system python3 on the builder's Mac, mpmath 1.3.0):
    python3 -I videos/riemann-claude/art/numbers.py > videos/riemann-claude/art/numbers.json
sources.md, *Computed*, cites the output. Nothing here is a claim about the new proof: it is the background arithmetic
(prime counts, the smooth curve, Riemann's waves, Chebyshev's coefficient) that the scenes draw.
"""
import json
import math
from mpmath import mp, li, zetazero, ei, mpf, log as mlog, mpc

mp.dps = 20
N = 1_000_000
sieve = bytearray([1]) * (N + 1)
sieve[0] = sieve[1] = 0
for i in range(2, int(N ** 0.5) + 1):
    if sieve[i]:
        sieve[i * i :: i] = bytearray(len(sieve[i * i :: i]))
primes = [i for i in range(N + 1) if sieve[i]]


def pi(x):
    lo, hi = 0, len(primes)
    while lo < hi:
        mid = (lo + hi) // 2
        if primes[mid] <= x:
            lo = mid + 1
        else:
            hi = mid
    return lo


out = {}
out["first_primes"] = primes[:40]
out["gaps_first"] = [primes[i + 1] - primes[i] for i in range(25)]
out["pi"] = {str(x): pi(x) for x in (10, 100, 1000, 10_000, 100_000, 1_000_000)}
out["li"] = {str(x): float(li(x)) for x in (100, 1000, 10_000, 100_000, 1_000_000)}
out["li_minus_pi"] = {k: round(out["li"][k] - out["pi"][k], 1) for k in out["li"]}
out["sqrt"] = {str(x): round(math.sqrt(x), 1) for x in (100, 1000, 1_000_000)}
out["density_one_in"] = {str(x): round(math.log(x), 1) for x in (1000, 1_000_000, 1_000_000_000)}
lanes = {d: 0 for d in (1, 3, 7, 9)}
for p in primes:
    if p % 10 in lanes:
        lanes[p % 10] += 1
out["last_digit_lanes_to_1e6"] = lanes
# Largest gap below 200, for the "no pattern" line.
gaps = [(primes[i + 1] - primes[i], primes[i], primes[i + 1]) for i in range(len(primes) - 1) if primes[i + 1] < 200]
out["largest_gap_below_200"] = max(gaps)
out["twins_near_100"] = [(p, p + 2) for p in primes if 90 < p < 200 and sieve[p + 2]]

# Chebyshev's coefficient (Rubinstein's outline, section "Chebyshev's principle"): every prime n < p <= 2n divides C(2n, n).
n = 10
c = math.comb(2 * n, n)
ps = [p for p in primes if n < p <= 2 * n]
prod = math.prod(ps)
f, m, fac = c, 2, {}
while f > 1:
    while f % m == 0:
        fac[m] = fac.get(m, 0) + 1
        f //= m
    m += 1
out["chebyshev"] = {"n": n, "C": c, "primes": ps, "product": prod, "C_over_product": c // prod, "factors": fac, "four_to_n": 4 ** n}

# Riemann-von Mangoldt: zeros up to height T, about (T/2pi) log(T/2pi e) + 7/8.
T = 3.0001753328e12
out["zeros_below_platt_trudgian_height"] = (T / (2 * math.pi)) * math.log(T / (2 * math.pi * math.e)) + 7 / 8

# The first zeros' heights.
K = 100
zs = [zetazero(k) for k in range(1, K + 1)]
out["zero_heights_first10"] = [round(float(z.imag), 3) for z in zs[:10]]

# Riemann's formula for the prime count, smoothed by the first k zeros (the classic picture):
# pi(x) ~ R(x) - sum_rho R(x^rho) - 1/log x + arctan(pi/log x)/pi, R(y) = sum mu(n)/n li(y^(1/n)).
MU = [0, 1, -1, -1, 0, -1, 1, -1, 0, 0, 1]


def R_of_logs(L):
    # R evaluated at y = exp(L) for complex L, via li(y^(1/n)) = Ei(L/n).
    s = mpc(0)
    for k in range(1, 11):
        if MU[k]:
            s += MU[k] / mpf(k) * ei(L / k)
    return s


def approx(x, kz):
    L = mlog(x)
    total = R_of_logs(mpc(L))
    for z in zs[:kz]:
        total -= 2 * R_of_logs(z * L).real
    total += -1 / L + mp.atan(mp.pi / L) / mp.pi
    return float(total.real)


XMAX = 60
xs = [2 + i * (XMAX - 2) / 580 for i in range(581)]
curves = {}
for kz in (0, 3, 10, 30, 100):
    curves[str(kz)] = [round(approx(x, kz), 3) for x in xs]
out["wave_xs"] = [round(x, 3) for x in xs]
out["wave_curves"] = curves
out["staircase_to_60"] = [p for p in primes if p <= XMAX]
out["li_curve_to_100"] = [[x, round(float(li(x)) - float(li(2)), 3)] for x in range(2, 101)]
out["staircase_to_1000"] = [pi(x) for x in range(0, 1001, 5)]
out["li_to_1000"] = [round(float(li(x)), 2) if x >= 2 else 0 for x in range(0, 1001, 5)]
print(json.dumps(out))
