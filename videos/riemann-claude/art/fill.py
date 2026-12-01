"""Write the charts' SVG paths into scenes.html from art/numbers.json (art/numbers.py made it).

Every <path data-fill="KEY" d="..."> in scenes.html gets its d from here; run after editing a chart:
    python3 -I videos/riemann-claude/art/fill.py
Plot boxes are in the SVG's own units (origin top left, y down). The 03g curves are illustrations, labelled so. Cut 3 keys are art/cut3.py's.
"""
import json
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VIDEO = HERE.parent
D = json.loads((HERE / "numbers.json").read_text())


def path(points):
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points)


def stairs(steps, x0, x1, sx, sy, H):
    """A staircase: count of primes <= x, with a step up at each prime."""
    pts, c = [(0, H)], 0
    for p in steps:
        pts.append((sx(p), sy(c)))
        c += 1
        pts.append((sx(p), sy(c)))
    pts.append((sx(x1), sy(c)))
    return path(pts)


fills = {}

# 02a: the prime count to 1,000 and the smooth curve li(x). Box 900 x 560 (cut 3: narrower, beside Gauss's rule), x 0..1000, y 0..180.
W, H = 900, 560
sx = lambda x: x / 1000 * W
sy = lambda y: H - y / 180 * H
primes1000 = [p for p in D["first_primes"]]  # only the first 40; rebuild from the staircase samples instead
stair = D["staircase_to_1000"]  # pi(x) at x = 0, 5, ..., 1000
pts = [(0, H)]
for i in range(1, len(stair)):
    x = i * 5
    pts.append((sx(x), sy(stair[i - 1])))
    pts.append((sx(x), sy(stair[i])))
fills["stair1000"] = path(pts)
fills["li1000"] = path([(sx(i * 5), sy(v)) for i, v in enumerate(D["li_to_1000"]) if i * 5 >= 10])

# 02a: every prime up to 1,000 as a tick on a number line 1,500 wide (1.5 units per number), from the sieve below.
_s = bytearray([1]) * 1001
_s[0] = _s[1] = 0
for i in range(2, 32):
    if _s[i]:
        _s[i * i :: i] = bytearray(len(_s[i * i :: i]))
fills["ticks1000"] = " ".join(f"M{p * 1.5:.1f},48 V112" for p in range(1001) if _s[p])
assert sum(_s) == 168

# 03a: the staircase to 60 and Riemann's formula with 0, 3, 10, 30 and 100 zeros. Box 1400 x 560, x 2..60, y -1..18.
W, H = 1400, 560
sx = lambda x: (x - 2) / 58 * W
sy = lambda y: H - (max(-1.0, min(19.0, y)) + 1) / 19 * H
fills["stair60"] = stairs(D["staircase_to_60"], 2, 60, sx, sy, sy(0))
xs = D["wave_xs"]
for k, ys in D["wave_curves"].items():
    fills["w" + k] = path([(sx(x), sy(y)) for x, y in zip(xs, ys)])

# 02b: the wobble li(x) - pi(x) for x up to a million against the square root. Box 1300 x 480, y -1100..1100.
# Built from a fresh sieve here (art/numbers.py keeps only the decades), li from the logarithmic integral series.
N = 1_000_000
sieve = bytearray([1]) * (N + 1)
sieve[0] = sieve[1] = 0
for i in range(2, int(N ** 0.5) + 1):
    if sieve[i]:
        sieve[i * i :: i] = bytearray(len(sieve[i * i :: i]))


def li(x):
    # Ramanujan's series for li(x), accurate far beyond what the chart can show.
    g, L = 0.5772156649015329, math.log(x)
    s, term, inner = 0.0, 1.0, 0.0
    for n in range(1, 200):
        term *= L / n
        if (n - 1) % 2 == 0:
            inner += 1 / (2 * ((n - 1) // 2) + 1)
        s += ((-1) ** (n - 1)) * term / (2 ** (n - 1)) * inner
        if abs(term) < 1e-17:
            break
    return g + math.log(L) + math.sqrt(x) * s


W, H = 1300, 480
sx = lambda x: x / N * W
sy = lambda y: H / 2 - y / 1100 * (H / 2)
count, pts, step = 0, [], N // 400
for x in range(2, N + 1):
    count += sieve[x]
    if x % step == 0:
        pts.append((sx(x), sy(li(x) - count)))
fills["wobble"] = path(pts)
fills["root+"] = path([(sx(x), sy(math.sqrt(x))) for x in range(0, N + 1, step)])
fills["root-"] = path([(sx(x), sy(-math.sqrt(x))) for x in range(0, N + 1, step)])
D_check = li(1_000_000) - 78498
assert abs(D_check - 129.5) < 0.5, D_check

# 03g (illustration): a wave whose size grows like x^(1/2) against one growing like x^0.8 (cut 3: real part 0.8). Box 1300 x 440.
W, H = 1300, 440
sx = lambda x: (x - 1) / 399 * W
sy = lambda y: H / 2 - y / 150 * (H / 2)
g = D["zero_heights_first10"][0]
for name, a in (("half", 0.5), ("east", 0.8)):
    fills["env-" + name] = path([(sx(x), sy(x ** a)) for x in range(1, 401, 2)])
    fills["wave-" + name] = path([(sx(1 + i * 0.5), sy((1 + i * 0.5) ** a * math.cos(g * math.log(1 + i * 0.5)))) for i in range(0, 799)])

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
