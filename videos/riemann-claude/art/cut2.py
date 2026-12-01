#!/usr/bin/env python3
"""Every number cut 2 of riemann-claude says or draws that is arithmetic, recomputed from scratch.
Run from the repo root: python3 -I videos/riemann-claude/art/cut2.py > videos/riemann-claude/art/cut2.json
Standard library only (fractions, math), so anyone can rerun it. sources.md, *Computed*, cites each key."""
import json
import math
from fractions import Fraction


def factor(n):
    n = abs(n)
    out, p = {}, 2
    while p * p <= n:
        while n % p == 0:
            out[p] = out.get(p, 0) + 1
            n //= p
        p += 1
    if n > 1:
        out[n] = out.get(n, 0) + 1
    return out


def vp(n, p):
    k = 0
    while n % p == 0:
        n //= p
        k += 1
    return k


def is_prime(n):
    return n > 1 and all(n % d for d in range(2, int(n ** 0.5) + 1))


res = {}

# 07c: Erdős's version of Chebyshev's argument at n = 10.
c = math.comb(20, 10)
res["binom_20_10"] = c
res["binom_factors"] = factor(c)
res["primes_10_to_20"] = [p for p in range(11, 21) if is_prime(p)]
res["product_10_to_20"] = math.prod(res["primes_10_to_20"])
res["binom_over_product"] = c / res["product_10_to_20"]
res["four_to_ten"] = 4 ** 10
res["binom_le_4_to_n"] = c <= 4 ** 10

# 07c: Legendre's formula, the rounding slivers. Exponent of p in a! is sum floor(a/p^k); the smooth value is a/(p-1).
def legendre(a, p):
    terms, q = [], p
    while q <= a:
        terms.append({"p^k": q, "a/p^k": a / q, "floor": a // q, "sliver": a / q - a // q})
        q *= p
    return terms

leg = legendre(100, 3)
res["legendre_100_3"] = {
    "terms": leg,
    "exponent": sum(t["floor"] for t in leg),
    "smooth": 100 / 2,
    "sum_of_slivers_shown": sum(t["sliver"] for t in leg),
}

# 07d: the lemniscate sine. sl'' = -2 sl^3, sl(0) = 0, sl'(0) = 1; Taylor coefficients by recursion, exact.
N = 21
a = [Fraction(0)] * (N + 3)
a[1] = Fraction(1)
for n in range(0, N):
    # [z^n] of sl^3
    cube = Fraction(0)
    for i in range(n + 1):
        for j in range(n + 1 - i):
            k = n - i - j
            cube += a[i] * a[j] * a[k]
    a[n + 2] = -2 * cube / ((n + 2) * (n + 1))
derivs = {k: a[k] * math.factorial(k) for k in range(1, N + 1)}
assert all(d.denominator == 1 for d in derivs.values())
res["lemniscate_derivatives_at_0"] = {str(k): int(v) for k, v in derivs.items() if v != 0}
A17 = int(derivs[17])
res["A17"] = A17
res["A17_digits"] = len(str(abs(A17)))
res["A17_factors"] = factor(A17)
pred = {}
for p in [3, 5, 7, 11, 13, 17, 19, 23]:
    pred[str(p)] = {
        "p mod 4": p % 4,
        "predicted floor(17p/(p^2-1)) (for p = 3 mod 4)": (17 * p) // (p * p - 1) if p % 4 == 3 else None,
        "17p/(p^2-1)": 17 * p / (p * p - 1),
        "actual exponent in A17": vp(A17, p),
    }
res["A17_predictions"] = pred
res["p_over_p2_minus_1_equals_odd_powers"] = {
    str(p): [p / (p * p - 1), sum(p ** -(2 * k + 1) for k in range(30))] for p in [3, 7, 11]
}

# 07a and 07f: the balance. f(m) = Q/m + m is least at m = sqrt(Q), where both terms equal sqrt(Q).
def argmin(Q):
    best = min(range(1, 4 * int(Q ** 0.5) + 10), key=lambda m: Q / m + m)
    return best, Q / best + best

res["balance_q_over_m_plus_m"] = {str(Q): {"argmin_m": argmin(Q)[0], "min": argmin(Q)[1], "sqrt": Q ** 0.5, "2sqrt": 2 * Q ** 0.5} for Q in [100, 10000, 1000000]}
# ZG p. 21's counterfactual: x/m + m^2 balances at m = x^(1/3).
x = 10 ** 6
m3 = min(range(1, 2000), key=lambda m: x / m + m * m)
res["balance_x_over_m_plus_m2"] = {"x": x, "argmin_m": m3, "x^(1/3)": x ** (1 / 3)}

# 04a: Robin's criterion at 5040 and just above.
gamma = 0.5772156649015329
def sigma(n):
    return sum(d for d in range(1, n + 1) if n % d == 0)
def robin(n):
    return {"sigma": sigma(n), "bound e^gamma n loglog n": math.exp(gamma) * n * math.log(math.log(n))}
res["robin"] = {str(n): robin(n) for n in [5040, 5041, 10080, 55440]}
res["robin"]["5040_violates"] = sigma(5040) >= math.exp(gamma) * 5040 * math.log(math.log(5040))

# 04a: Miller's test under GRH checks every base up to 2 (ln n)^2 (Bach's constant): a 100-digit number.
res["miller_bases_100_digits"] = 2 * math.log(10 ** 100) ** 2

# 02: the 113 to 127 gap: thirteen composites in a row.
res["gap_113_127"] = {"composites": [n for n in range(114, 127)], "count": 127 - 113 - 1, "all_composite": all(not is_prime(n) for n in range(114, 127))}

# 07-model: y^2 = x^3 + 1 over F_q, point counts (affine plus the point at infinity) against q + 1 and 2 sqrt(q). An illustration.
def count_curve(q):
    squares = {}
    for y in range(q):
        squares[y * y % q] = squares.get(y * y % q, 0) + 1
    affine = sum(squares.get((x ** 3 + 1) % q, 0) for x in range(q))
    return affine + 1

curve = []
for q in [p for p in range(5, 400) if is_prime(p)]:
    N_ = count_curve(q)
    curve.append({"q": q, "N": N_, "N-(q+1)": N_ - (q + 1), "2sqrt(q)": 2 * q ** 0.5, "within": abs(N_ - (q + 1)) <= 2 * q ** 0.5})
res["curve_y2_x3_plus_1"] = curve
res["curve_all_within_hasse"] = all(c_["within"] for c_ in curve)

print(json.dumps(res, indent=1, default=str))
