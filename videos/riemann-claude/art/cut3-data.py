import math
from math import comb, factorial

def primes(n):
    return [p for p in range(2, n + 1) if all(p % d for d in range(2, int(p**0.5) + 1))]

def pts(f, q):
    return [(x, y) for x in range(q) for y in range(q) if (y * y - f(x)) % q == 0]

curves = {
    "x^3+1": lambda x: x**3 + 1,
    "x^3-x+1": lambda x: x**3 - x + 1,
    "x^3+x+1": lambda x: x**3 + x + 1,
}
for name, f in curves.items():
    print("==", name)
    for q in primes(110):
        if q < 5:
            continue
        n = len(pts(f, q))
        print(q, n, n - q, round(2 * math.sqrt(q), 2), "OK" if abs(n - q) <= 2 * math.sqrt(q) else "VIOLATES")
    for q in (7, 11, 13):
        print(" points mod", q, pts(f, q))

print("fermat mod 7:", [(x, pow(x, 7, 7)) for x in range(7)], [x**7 for x in range(7)])
print("3^7", 3**7, divmod(3**7, 7))
print("squares mod 7", sorted({y * y % 7 for y in range(7)}))
print("C(20,10)", comb(20, 10), 11 * 13 * 17 * 19, 4**10)
print("legendre 100!,3:", [100 // 3**k for k in range(1, 5)], sum(100 // 3**k for k in range(1, 5)))
# exponent check
n = factorial(100); e = 0
while n % 3 == 0:
    n //= 3; e += 1
print("v3(100!)", e)
# two squares
for p in primes(40):
    reps = [(a, b) for a in range(1, 7) for b in range(a, 7) if a * a + b * b == p]
    print(p, p % 4, reps)
# pi(x), li
def li(x, steps=200000):
    # integral from 2 to x of dt/ln t plus li(2)=1.04516
    h = (x - 2) / steps
    s = 0.5 * (1 / math.log(2) + 1 / math.log(x))
    for i in range(1, steps):
        s += 1 / math.log(2 + i * h)
    return s * h + 1.04516378
for x in (1000, 10**6):
    print("pi", x, len(primes(x)) if x <= 10**6 else None, round(li(x), 1))
# q/m+m table
for q in (100, 101, 10007):
    print(q, [(m, round(q / m + m, 1)) for m in (1, 2, 5, 10, 20, 50, 100)])
# sl derivatives: sl'' = -2 sl^3 ; series via ODE sl'^2 = 1 - sl^4
N = 18
# power series coefficients c[k] of sl(z)
from fractions import Fraction
c = [Fraction(0)] * (N + 1)
c[1] = Fraction(1)
def mul(a, b):
    r = [Fraction(0)] * (N + 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                if y and i + j <= N:
                    r[i + j] += x * y
    return r
for it in range(N):
    cube = mul(mul(c, c), c)
    new = [Fraction(0)] * (N + 1)
    new[1] = Fraction(1)
    for k in range(0, N - 1):
        # c[k+2]*(k+2)(k+1) = -2 cube[k]
        new[k + 2] = -2 * cube[k] / ((k + 2) * (k + 1))
    new[0] = 0; new[1] = Fraction(1)
    c = new
for a in (1, 5, 9, 13, 17):
    A = c[a] * factorial(a)
    n = abs(int(A)); fac = {}
    d = 2
    while d * d <= n:
        while n % d == 0:
            fac[d] = fac.get(d, 0) + 1; n //= d
        d += 1
    if n > 1:
        fac[n] = fac.get(n, 0) + 1
    print("A_%d" % a, A, fac)
for p in (3, 7, 11, 19, 23):
    print("pred", p, 17 * p / (p * p - 1))
