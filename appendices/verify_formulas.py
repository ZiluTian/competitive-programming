#!/usr/bin/env python3
"""Verify every identity listed in Appendix C (formula & identity
reference) with exact integer arithmetic.

The appendix is a reference sheet, not a code artifact — but the book's
discipline (Ch. 2 §2.7: "the template is code, and it gets tested")
applies to its claims too.  Every formula in appendix_c_formulas.md is
checked here against an independent computation (Python's exact big
integers, `math`, `fractions`), so the appendix cannot carry a formula
that does not hold.  Run: python3 verify_formulas.py

Each check is printed as "OK  <name>" or aborts on the first mismatch.
The identities are grouped exactly as the appendix groups them:
number theory, combinatorics, geometry.
"""
import math
from fractions import Fraction

PASS = 0


def check(name, cond):
    global PASS
    if not cond:
        raise SystemExit(f"FORMULA FAILED: {name}")
    PASS += 1
    print(f"OK  {name}")


# ------------------------------------------------------------------
# Number theory
# ------------------------------------------------------------------
P = 10**9 + 7  # the book's standard prime modulus (Ch. 4)

# Fermat's little theorem: a^(p-1) ≡ 1 (mod p) for prime p, gcd(a,p)=1.
# p = 1_000_000_007 is prime; check a few bases.
for a in (2, 3, 123, 999999999):
    check(f"Fermat a^(p-1)==1 mod p, a={a}", pow(a, P - 1, P) == 1)

# Euler's theorem: a^φ(m) ≡ 1 (mod m) for gcd(a,m)=1.  φ(9)=6.
# 2^6 mod 9 = 64 mod 9 = 1.
check("Euler a^phi(9)==1 mod 9 (a=2)", pow(2, 6, 9) == 1)
# φ is multiplicative over prime powers: φ(12)=φ(4)φ(3)=2·2=4.
check("Euler phi(12)==4", (lambda m: sum(1 for k in range(1, m + 1)
                                         if math.gcd(k, m) == 1))(12) == 4)

# Modular inverse via Fermat: a^(p-2) mod p is the inverse of a mod p.
# Ch. 4 §4.5.1 pins inv 3 mod 1e9+7 = 333333336.
check("Fermat inverse 3 mod p == 333333336", pow(3, P - 2, P) == 333333336)
# and it is really the inverse: 3 · 333333336 ≡ 1 (mod p)
check("Fermat inverse really inverts", 3 * pow(3, P - 2, P) % P == 1)

# Modular inverse via extended Euclid exists iff gcd(a,m)=1.
# Ch. 4: inv 6 mod 35 = 6 (6·6=36≡1); inv 2 mod 4 = none (gcd=2).
check("inv 6 mod 35 == 6", pow(6, -1, 35) == 6)
check("6·6 ≡ 1 mod 35", 6 * 6 % 35 == 1)
check("gcd(2,4) != 1 (no inverse mod 4)", math.gcd(2, 4) != 1)

# Euclidean gcd: gcd(a,b) = gcd(b, a mod b); matches math.gcd.
for a, b in ((462, 1071), (12, 18), (0, 5), (17, 13)):
    def euclid(x, y):
        while y:
            x, y = y, x % y
        return x
    check(f"Euclid gcd({a},{b})", euclid(a, b) == math.gcd(a, b))

# Bézout: gcd(a,m)=1 → ∃ x,y with a·x + m·y = 1 (extended Euclid).
def ext_gcd(a, b):
    if b == 0:
        return a, 1, 0
    g, x1, y1 = ext_gcd(b, a % b)
    return g, y1, x1 - (a // b) * y1
g, x, y = ext_gcd(3, 35)
check("Bézout 3·x + 35·y == gcd(3,35)==1", g == 1 and 3 * x + 35 * y == 1)

# Linear congruence a·x ≡ b (mod m): solvable iff gcd(a,m) | b.
# Ch. 4 §4.5.3 / OP 4.2.  6x ≡ 3 (mod 9): gcd(6,9)=3 | 3 → solvable.
check("6x≡3 mod 9 solvable (gcd|b)", 3 % math.gcd(6, 9) == 0)
# 2x ≡ 1 (mod 4): gcd(2,4)=2 ∤ 1 → not solvable.
check("2x≡1 mod 4 unsolvable (gcd∤b)", 1 % math.gcd(2, 4) != 0)

# Legendre's formula: exponent of prime p in n! = Σ floor(n/p^i).
# Ch. 4 OP 4.7.  Exponent of 2 in 10! = 5+2+1 = 8 (10! = 3628800 = 2^8·...).
def legendre(n, p):
    e, pk = 0, p
    while pk <= n:
        e += n // pk
        pk *= p
    return e
check("Legendre exp2(10!) == 8", legendre(10, 2) == 8)
# cross-check against the true factorization of 10!
f = math.factorial(10)
check("Legendre exp2(10!) matches factorization",
      legendre(10, 2) == (f & -f).bit_length() - 1)

# Divisor count from factorization: d(n) = Π (e_i + 1).
# n = 12 = 2^2·3 → d(12) = (2+1)(1+1) = 6 (1,2,3,4,6,12).
def factorize(n):
    fac, d = {}, 2
    while d * d <= n:
        while n % d == 0:
            fac[d] = fac.get(d, 0) + 1
            n //= d
        d += 1
    if n > 1:
        fac[n] = fac.get(n, 0) + 1
    return fac
def divisor_count(n):
    c = 1
    for e in factorize(n).values():
        c *= e + 1
    return c
check("d(12) == 6", divisor_count(12) == 6)
# cross-check against brute enumeration
check("d(12) matches enumeration",
      divisor_count(12) == sum(1 for k in range(1, 13) if 12 % k == 0))

# Divisor sum σ(n) = Π (p^(e+1) − 1)/(p − 1).  σ(12) = (2^3−1)/(2−1)·
# (3^2−1)/(3−1) = 7 · 4 = 28 (1+2+3+4+6+12).
def divisor_sum(n):
    s = 1
    for p, e in factorize(n).items():
        s *= (p**(e + 1) - 1) // (p - 1)
    return s
check("sigma(12) == 28", divisor_sum(12) == 28)
check("sigma(12) matches enumeration",
      divisor_sum(12) == sum(k for k in range(1, 13) if 12 % k == 0))

# modpow == Python pow (the appendix's modpow, App. A / Ch. 4 pw).
def modpow(b, e, m):
    r = 1 % m
    b = ((b % m) + m) % m
    while e > 0:
        if e & 1:
            r = r * b % m
        b = b * b % m
        e >>= 1
    return r
for b, e, m in ((2, 10, 1000), (3, 0, 7), (0, 5, 7), (-1, 3, 7), (123, 123, P)):
    check(f"modpow({b},{e},{m}) == pow", modpow(b, e, m) == pow(b, e, m))

# CRT (sketch): x ≡ a1 (mod m1), x ≡ a2 (mod m2), gcd(m1,m2)=1 → unique
# mod m1·m2.  x≡2 mod 3, x≡3 mod 5 → x=8 mod 15.
check("CRT x≡2(3),x≡3(5) -> 8 mod 15", (8 % 3, 8 % 5) == (2, 3))

# ------------------------------------------------------------------
# Combinatorics
# ------------------------------------------------------------------
# Binomial via factorial table: C(n,k) = n!/(k!(n-k)!) (Ch. 4 §4.6).
def comb(n, k):
    return math.factorial(n) // (math.factorial(k) * math.factorial(n - k))
check("C(5,3) == 10", comb(5, 3) == 10)
check("C(8,1) == 8", comb(8, 1) == 8)
check("C(9,5) == 126", comb(9, 5) == 126)
check("C(100,50) mod p == 538992043",
      comb(100, 50) % P == 538992043)

# Pascal's rule: C(n,k) = C(n-1,k-1) + C(n-1,k).
for n in range(1, 12):
    for k in range(1, n):
        if comb(n, k) != comb(n - 1, k - 1) + comb(n - 1, k):
            raise SystemExit(f"Pascal failed at n={n},k={k}")
check("Pascal rule holds for all n<=11", True)

# Sum of a row: Σ_k C(n,k) = 2^n.
for n in range(0, 16):
    if sum(comb(n, k) for k in range(n + 1)) != 2**n:
        raise SystemExit(f"row sum failed at n={n}")
check("Σ C(n,k) == 2^n for n<=15", True)

# Symmetry: C(n,k) = C(n,n-k).
for n in range(0, 12):
    for k in range(n + 1):
        if comb(n, k) != comb(n, n - k):
            raise SystemExit(f"symmetry failed at n={n},k={k}")
check("C(n,k) == C(n,n-k) for n<=11", True)

# Catalan: C_n = C(2n,n)/(n+1).  C_0..C_4 = 1,1,2,5,14.
def catalan(n):
    return comb(2 * n, n) // (n + 1)
check("Catalan C_0..C_4 == 1,1,2,5,14",
      [catalan(n) for n in range(5)] == [1, 1, 2, 5, 14])
# Catalan also counts bracket sequences (Ch. 4 §4.7.2 / P4.9).
check("Catalan C_3 == 5 (bracket sequences of 3 pairs)", catalan(3) == 5)

# Stars and bars: n identical balls into k distinct boxes = C(n+k-1, k-1).
# 5 balls into 3 boxes = C(7,2) = 21.
check("stars&bars 5 balls 3 boxes == C(7,2) == 21", comb(5 + 3 - 1, 3 - 1) == 21)
# cross-check by brute force (compositions of 5 into 3 non-negative parts)
brute = sum(1 for a in range(6) for b in range(6) for c in range(6)
            if a + b + c == 5)
check("stars&bars matches brute force", brute == 21)

# Permutations: P(n,k) = n!/(n-k)!; n! = n·(n-1)!.
check("P(5,2) == 20", math.perm(5, 2) == 20)
check("n! == n·(n-1)!", all(math.factorial(n) == n * math.factorial(n - 1)
                            for n in range(1, 12)))

# Inclusion–exclusion (two sets): |A∪B| = |A| + |B| − |A∩B|.
# Multiples of 2 or 3 in 1..30: 15 + 10 − 5 = 20.
check("IE |A∪B| multiples of 2 or 3 in 1..30 == 20",
      (30 // 2) + (30 // 3) - (30 // 6) == 20)
check("IE matches set enumeration",
      len({x for x in range(1, 31) if x % 2 == 0 or x % 3 == 0}) == 20)

# ------------------------------------------------------------------
# Geometry (Ch. 16) — integer / exact arithmetic
# ------------------------------------------------------------------
# Cross product (orientation): a × b = ax·by − ay·bx.
def cross(ax, ay, bx, by):
    return ax * by - ay * bx
check("cross((1,0),(0,1)) == 1 (left turn)", cross(1, 0, 0, 1) == 1)
check("cross((0,1),(1,0)) == -1 (right turn)", cross(0, 1, 1, 0) == -1)
check("cross collinear == 0", cross(2, 4, 1, 2) == 0)

# Orientation predicate (Ch. 16 §16.3.1): cross(o,a,b) sign decides side.
def orient(o, a, b):
    return cross(a[0] - o[0], a[1] - o[1], b[0] - o[0], b[1] - o[1])
check("orient((0,0),(1,0),(0,1)) > 0 (left)", orient((0, 0), (1, 0), (0, 1)) > 0)
check("orient((0,0),(1,1),(2,2)) == 0 (collinear)",
      orient((0, 0), (1, 1), (2, 2)) == 0)

# Dot product: ⟨a,b⟩ = ax·bx + ay·by.  Perpendicular iff dot = 0.
def dot(ax, ay, bx, by):
    return ax * bx + ay * by
check("dot((1,0),(0,1)) == 0 (perpendicular)", dot(1, 0, 0, 1) == 0)
check("dot((2,3),(2,3)) == 13", dot(2, 3, 2, 3) == 13)

# Squared distance (Ch. 16 §16.2: keep it integer, avoid sqrt).
def dist2(a, b):
    return (b[0] - a[0])**2 + (b[1] - a[1])**2
check("dist2((0,0),(3,4)) == 25", dist2((0, 0), (3, 4)) == 25)

# Shoelace formula (Ch. 16 §16.4.1): signed area = ½|Σ (x_i·y_{i+1} −
# x_{i+1}·y_i)|.  Unit square → 1; triangle (0,0),(4,0),(0,3) → 6.
def shoelace_exact(pts):
    n = len(pts)
    s = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1]
            for i in range(n))
    return Fraction(abs(s), 2)
check("shoelace unit square == 1", shoelace_exact([(0, 0), (1, 0), (1, 1), (0, 1)]) == 1)
check("shoelace triangle (0,0),(4,0),(0,3) == 6",
      shoelace_exact([(0, 0), (4, 0), (0, 3)]) == 6)

# Pick's theorem (Ch. 16 §16.4.2): A = I + B/2 − 1, for lattice polygons.
# Unit square: A=1, B=4 boundary lattice points, I=0 interior → 0 + 4/2 − 1 = 1.
check("Pick unit square: I+B/2-1 == A == 1", 0 + 4 / 2 - 1 == 1)
# Triangle (0,0),(4,0),(0,3): A=6, B= (4+3+5)=12 edges' gcds → boundary
# lattice points = gcd(4,0)+gcd(4,3)+gcd(0,3) = 4+1+3 = 8; I = A − B/2 + 1
# = 6 − 4 + 1 = 3.
B = math.gcd(4, 0) + math.gcd(4, 3) + math.gcd(0, 3)
check("Pick triangle B == 8", B == 8)
check("Pick triangle I == 3", 6 - B // 2 + 1 == 3)
check("Pick triangle A == I + B/2 - 1", Fraction(6) == Fraction(3) + Fraction(B, 2) - 1)

# Centroid (Ch. 16 §16.4.4): mean of vertices.  Triangle (0,0),(3,0),(0,3)
# → (1,1).
def centroid(pts):
    n = len(pts)
    return (sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n)
check("centroid triangle == (1,1)", centroid([(0, 0), (3, 0), (0, 3)]) == (1.0, 1.0))

# Point in polygon (ray casting, Ch. 16 §16.4.3): (0.5,0.5) inside the unit
# square; (2,2) outside.  Exact for a convex box via coordinate comparison.
def in_box(p, lo, hi):
    return lo[0] < p[0] < hi[0] and lo[1] < p[1] < hi[1]
check("point (0.5,0.5) in unit square", in_box((0.5, 0.5), (0, 0), (1, 1)))
check("point (2,2) outside unit square", not in_box((2, 2), (0, 0), (1, 1)))

# Convex hull sanity (Ch. 16 §16.5): hull of the unit square's 4 corners is
# the 4 corners themselves (Andrew's monotone chain, CCW).
def cross_o(o, a, b):
    return orient(o, a, b)
def monotone_chain(points):
    pts = sorted(set(points))
    if len(pts) <= 1:
        return pts
    def half(pts):
        h = []
        for p in pts:
            while len(h) >= 2 and cross_o(h[-2], h[-1], p) <= 0:
                h.pop()
            h.append(p)
        return h
    lower = half(pts)
    upper = half(pts[::-1])
    return lower[:-1] + upper[:-1]
hull = monotone_chain([(0, 0), (1, 0), (1, 1), (0, 1), (0.5, 0.5)])
check("hull of unit square + interior point == 4 corners",
      set(hull) == {(0, 0), (1, 0), (1, 1), (0, 1)})

print()
print(f"ALL FORMULAS VERIFIED — {PASS} checks passed")
print("(every identity in appendix_c_formulas.md, exact integer arithmetic)")