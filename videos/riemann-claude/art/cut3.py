#!/usr/bin/env python3
"""Cut 3 of riemann-claude: every chart path the new scenes draw from a formula or a simulation, and the numbers behind them.

Run from the repo root:  python3 -I videos/riemann-claude/art/cut3.py
It writes art/cut3.json (the numbers sources.md cites under *Computed*) and fills every <path data-fill="KEY" d="...">
in scenes.html whose key it owns (the same mechanism as art/fill.py, which owns the cut 1 and cut 2 keys).
Needs mpmath (for zeta on the critical line); everything else is the standard library. The plot boxes are in each SVG's
own units, written next to each block below; change one here and in scenes.html together.
"""
import cmath
import json
import math
import random
import re
from pathlib import Path

import mpmath

HERE = Path(__file__).resolve().parent
VIDEO = HERE.parent
mpmath.mp.dps = 30
out, fills = {}, {}


def path(points):
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points)


# 02c: five seeded random walks, heads minus n/2 over a million fair coin flips, sampled every 2,500 flips.
# Box: svg 760 x 440; n 0..1e6 -> x 60..740; y = 220 - v * 195 / 1600.
N, STEP = 1_000_000, 2_500
cx = lambda n: 60 + n / N * 680
cy = lambda v: 220 - v * 195 / 1600
finals = []
for seed in range(1, 6):
    rng, heads, pts = random.Random(seed), 0, [(cx(0), cy(0))]
    for k in range(1, N // STEP + 1):
        heads += bin(rng.getrandbits(STEP)).count("1")
        pts.append((cx(k * STEP), cy(heads - k * STEP / 2)))
    fills[f"walk{seed}"] = path(pts)
    finals.append(heads - N // 2)
fills["coin+"] = path([(cx(n), cy(0.5 * math.sqrt(n))) for n in range(0, N + 1, STEP)])
fills["coin-"] = path([(cx(n), cy(-0.5 * math.sqrt(n))) for n in range(0, N + 1, STEP)])
out["coins"] = {"flips": N, "seeds": [1, 2, 3, 4, 5], "heads_minus_half_at_end": finals,
                "typical_miss_half_sqrt_n": 0.5 * math.sqrt(N), "sd_of_heads": math.sqrt(N * 0.25)}

# 03c: |zeta(1/2 + it)| for t from 0 to 30, every 0.05. Box: svg 1100 x 560; t -> x 70 + t * 33.0; y = 470 - |z| * 105.
ts = [i * 0.05 for i in range(0, 601)]
mags = [float(abs(mpmath.zeta(mpmath.mpc(0.5, t)))) for t in ts]
fills["nulls"] = path([(70 + t * 33.0, 470 - m * 105) for t, m in zip(ts, mags)])
zeros = [float(mpmath.zetazero(k).imag) for k in (1, 2, 3)]
out["zeta_on_line"] = {
    "abs_zeta_half": float(abs(mpmath.zeta(0.5))),
    "max_abs_t_0_30": max(mags), "t_of_max": ts[mags.index(max(mags))],
    "first_zero_heights": zeros,
    "abs_zeta_at_zero_heights": [float(abs(mpmath.zeta(mpmath.mpc(0.5, g)))) for g in zeros],
}
assert abs(out["zeta_on_line"]["abs_zeta_half"] - 1.4603545) < 1e-6
assert all(v < 1e-12 for v in out["zeta_on_line"]["abs_zeta_at_zero_heights"])

# 03d: the wave from the first zero and its conjugate, 2 x^(1/2) cos(g ln x - arg rho) / |rho|, for x from 2 to 60,
# with its envelope +-2 x^(1/2) / |rho|. Box: svg 1400 x 440; x -> 40 + (x - 2) / 58 * 1320; y = 210 - v * 130.
g = zeros[0]
rho = complex(0.5, g)
wx = lambda x: 40 + (x - 2) / 58 * 1320
wy = lambda v: 210 - v * 130
xs = [2 + i * 0.02 for i in range(0, 2901)]
wave = [2 * math.sqrt(x) * math.cos(g * math.log(x) - cmath.phase(rho)) / abs(rho) for x in xs]
fills["wave1"] = path([(wx(x), wy(v)) for x, v in zip(xs, wave)])
fills["wave1u"] = path([(wx(x), wy(2 * math.sqrt(x) / abs(rho))) for x in xs[::10]])
fills["wave1l"] = path([(wx(x), wy(-2 * math.sqrt(x) / abs(rho))) for x in xs[::10]])
# Check the closed form against 2 Re(x^rho / rho) at one point.
x0 = 17.0
assert abs(2 * (x0 ** rho / rho).real - (2 * math.sqrt(x0) * math.cos(g * math.log(x0) - cmath.phase(rho)) / abs(rho))) < 1e-12
out["one_wave"] = {"rho": [0.5, g], "abs_rho": abs(rho), "arg_rho": cmath.phase(rho), "amplitude_at_60": 2 * math.sqrt(60) / abs(rho),
                   "oscillations_from_2_to_60": g * (math.log(60) - math.log(2)) / (2 * math.pi)}

# 03b: the arrows n^(-s) and their running total, for the s the scene moves through (the page computes the same sums;
# this only records the extent, so the plot box can hold every frame). s = 1.5 + 6i is the first.
def partial(s, n):
    z, pts = 0j, [0j]
    for k in range(1, n + 1):
        z += k ** (-s)
        pts.append(z)
    return pts


ext = [0, 0, 0, 0]
for i in range(0, 201):
    u = i / 200
    s = complex(1.75 - 0.25 * math.cos(2 * math.pi * u), 6 + 4 * math.sin(math.pi * u))
    for z in partial(s, 60):
        ext = [min(ext[0], z.real), max(ext[1], z.real), min(ext[2], z.imag), max(ext[3], z.imag)]
s0 = complex(1.5, 6)
out["arrows"] = {"s0": [1.5, 6], "first_terms": [[abs(k ** (-s0)), cmath.phase(k ** (-s0))] for k in range(1, 5)],
                 "total_60_terms_s0": [partial(s0, 60)[-1].real, partial(s0, 60)[-1].imag],
                 "zeta_s0": [float(mpmath.zeta(mpmath.mpc(1.5, 6)).real), float(mpmath.zeta(mpmath.mpc(1.5, 6)).imag)],
                 "extent_re_lo_hi_im_lo_hi": ext}

# 03-riemann: zeta(2) partial sums.
ps, z2 = [], 0.0
for n in range(1, 401):
    z2 += 1 / n ** 2
    ps.append(z2)
out["zeta2_partial"] = {"n1_to_6": [round(v, 4) for v in ps[:6]], "n400": ps[-1], "pi2_over_6": math.pi ** 2 / 6}

# 07b, 07c, 07e: y^2 = x^3 - x + 1 on the clock of 7, and the counts for each prime q from 5 to 109 (23 left out: the
# discriminant is -23, so the curve is singular mod 23).
f = lambda x: x ** 3 - x + 1
sols7 = [(x, y) for x in range(7) for y in range(7) if (y * y - f(x)) % 7 == 0]
out["mod7"] = {"solutions": sols7, "right_side_by_x": [f(x) for x in range(7)], "right_side_mod7": [f(x) % 7 for x in range(7)],
               "squares_mod7": sorted({y * y % 7 for y in range(7)}), "check_3_2": [2 * 2 % 7, f(3), f(3) % 7, divmod(25, 7)]}
assert len(sols7) == 11


def is_prime(n):
    return n > 1 and all(n % d for d in range(2, int(n ** 0.5) + 1))


counts = {}
for q in range(5, 110):
    if is_prime(q) and q != 23:
        counts[q] = sum(1 for x in range(q) for y in range(q) if (y * y - f(x)) % q == 0)
assert all(abs(n - q) <= 2 * math.sqrt(q) for q, n in counts.items())
out["counts_by_q"] = counts
out["discriminant"] = -4 * (-1) ** 3 - 27 * 1 ** 2

# 07e: Fermat's little theorem on the clock of 7, every row of the table.
out["fermat7"] = [[x, x ** 7, divmod(x ** 7, 7)] for x in range(7)]
# 07a: division on the clock of 7: the x with x * 5 = 3 (mod 7).
out["div_3_by_5_mod7"] = [x for x in range(7) if x * 5 % 7 == 3]

# 07j, 07k: sums of two squares; which primes are inert in Q(sqrt(-7)) (p inert iff -7 is not a square mod p).
out["two_squares"] = {p: [(a, b) for a in range(1, 7) for b in range(a, 7) if a * a + b * b == p] for p in range(3, 40) if is_prime(p)}
out["inert_in_Q_sqrt_minus_7"] = [p for p in range(3, 40) if is_prime(p) and p != 7 and all((y * y + 7) % p for y in range(p))]

# 07l: the 21 terms of (1 + 1)^20.
out["binom20"] = [math.comb(20, k) for k in range(21)]
assert sum(out["binom20"]) == 2 ** 20

# 07m: Chebyshev's psi(x) up to 200 (the page draws it the same way).
def psi(x):
    s = 0.0
    for p in range(2, x + 1):
        if is_prime(p):
            q = p
            while q <= x:
                s += math.log(p)
                q *= p
    return s


out["psi"] = {x: round(psi(x), 2) for x in (50, 100, 150, 200)}
ratios = [psi(x) / x for x in range(20, 201)]
out["psi_over_x_20_to_200"] = [round(min(ratios), 3), round(max(ratios), 3)]
assert 0.85 < min(ratios) and max(ratios) < 1.15  # the two illustrative lines, 0.85x and 1.15x, hold it from x = 20

# 07p: the box.
a, b = (6, 3), (2, 4)
out["box"] = {"det": a[0] * b[1] - a[1] * b[0], "len_a": math.hypot(*a), "len_b": math.hypot(*b), "ceiling": math.hypot(*a) * math.hypot(*b),
              "after_dividing": {"a": (2, 1), "det": 2 * 4 - 1 * 2, "ceiling": math.hypot(2, 1) * math.hypot(*b)}}

# 03g, 07s: the readouts.
out["readouts"] = {"x08_at_1e6": 1e6 ** 0.8, "sqrt_1e6": 1e3, "ln_1000": math.log(1000), "ln_1e6": math.log(1e6)}

(HERE / "cut3.json").write_text(json.dumps(out, indent=1, default=str) + "\n")
html_path = VIDEO / "scenes.html"
html = html_path.read_text()
missing = []
for key, d in fills.items():
    pat = re.compile(r'(data-fill="' + re.escape(key) + r'" d=")[^"]*(")')
    html, n = pat.subn(lambda m: m.group(1) + d + m.group(2), html)
    if n == 0:
        missing.append(key)
html_path.write_text(html)
print("filled", len(fills) - len(missing), "paths; not in scenes.html:", ", ".join(missing) or "none")
print(json.dumps({k: out[k] for k in ("coins", "zeta_on_line", "one_wave", "arrows", "zeta2_partial", "mod7", "inert_in_Q_sqrt_minus_7", "box", "psi")}, default=str))
