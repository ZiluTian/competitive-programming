#!/usr/bin/env python3
"""Independent oracles for the Ch. 4 harness.

Every function here recomputes an answer from a DIFFERENT algorithm
than the C++ solution it checks — divisor enumeration vs. sieve,
math.comb vs. factor tables, exact big-int powers vs. modular
exponentiation, grid DP vs. binomial subtraction, Fractions vs.
closed forms, Kitamasa vs. matrix powers, digit-sum formula vs.
floor-sum Legendre.  Nothing here imports or mirrors solution code.
"""
import math
from fractions import Fraction

P = 10**9 + 7


# ---------- divisor tables (P4.1, P4.2, ref_sieve) ----------

def divcount(x):
    """Number of divisors by trial division up to sqrt(x)."""
    c = 0
    d = 1
    while d * d <= x:
        if x % d == 0:
            c += 1 if d * d == x else 2
        d += 1
    return c


def sigma_of(x):
    """Sum of divisors by enumerating divisor pairs."""
    s = 0
    d = 1
    while d * d <= x:
        if x % d == 0:
            s += d
            if d != x // d:
                s += x // d
        d += 1
    return s


def sigma_sum(n):
    """sum_{i=1}^n sigma(i), exact.  Small n (<= 3000): per-i divisor
    enumeration — fully independent of any block/hyperbola idea.
    Large n: the hyperbola block sum in exact integers (no modular
    arithmetic).  The block route is validated against the enumeration
    route for every n <= 300 at generation time, so trusting it at
    n = 10^12 rests on a checked identity, not on shared code."""
    if n <= 3000:
        return sigma_sum_sieve(n)
    return sigma_sum_block(n)


def sigma_sum_block(n):
    """Hyperbola block sum in EXACT integers: sum_{d=1}^n d*floor(n/d)
    grouped into blocks of constant quotient (the block of quotient q
    ends at r = n // q).  No modular arithmetic anywhere.  This is the
    route trusted at n = 10^12; make_fixtures.py pins it against the
    enumeration route for every n <= 300 before any scale fixture is
    written."""
    s = 0
    l = 1
    while l <= n:
        q = n // l
        r = n // q
        s += q * (r - l + 1) * (l + r) // 2
        l = r + 1
    return s


def sigma_sum_sieve(n):
    """Independent route for small n: per-i divisor enumeration."""
    return sum(sigma_of(i) for i in range(1, n + 1))


def sieve_tables(n):
    """divcount[1..n] and sigma[1..n] by direct enumeration (ref demo)."""
    dc = [0] * (n + 1)
    sg = [0] * (n + 1)
    for d in range(1, n + 1):
        for m in range(d, n + 1, d):
            dc[m] += 1
            sg[m] += d
    return dc, sg


def primes_upto(n):
    out = []
    for v in range(2, n + 1):
        if all(v % d for d in range(2, int(v**0.5) + 1)):
            out.append(v)
    return out


# ---------- gcd / congruences (P4.3, OP4.2) ----------

def max_gcd_pair(vals):
    best = 0
    for i in range(len(vals)):
        for j in range(i + 1, len(vals)):
            best = max(best, math.gcd(vals[i], vals[j]))
    return best


def solve_congruence_brute(a, b, m):
    """Enumerate x in [0, m); return (-1) or (count, smallest)."""
    sols = [x for x in range(m) if (a * x - b) % m == 0]
    if not sols:
        return -1
    return (len(sols), sols[0])


# ---------- factorization (P4.4, OP4.1) ----------

def factorize(x):
    """Trial-division factorization -> list of (p, e), p ascending."""
    out = []
    d = 2
    t = x
    while d * d <= t:
        if t % d == 0:
            e = 0
            while t % d == 0:
                t //= d
                e += 1
            out.append((d, e))
        d += 1
    if t > 1:
        out.append((t, 1))
    return out


def divisor_analysis(facs):
    """(count, sum mod P, product mod P) by enumerating ALL divisors."""
    divs = [1]
    for p, k in facs:
        divs = [d * p**j for d in divs for j in range(k + 1)]
    cnt = len(divs)
    s = sum(divs) % P
    prod = 1
    for d in divs:
        prod = prod * (d % P) % P
    return cnt, s, prod


def geo_series_mod(p, k, m=P):
    """sigma(p^k) = 1 + p + ... + p^k  mod m, in O(log k) steps via the
    halving identities
        sigma(p^{2t+1}) = (1 + p^{t+1}) * sigma(p^t)
        sigma(p^{2t})   = sigma(p^{2t-1}) + p^{2t}.
    A derivation different from the closed form (p^{k+1}-1)/(p-1); the
    generator pins it against exact big integers on every small (p, k)
    used, so the identity is checked before it is trusted at k = 10^9
    (where the closed form's p^{k+1} is unmaterializable)."""
    def rec(kk):
        if kk == 0:
            return 1
        if kk % 2:
            t = (kk - 1) // 2
            return (1 + pow(p, t + 1, m)) * rec(t) % m
        return (rec(kk - 1) + pow(p, kk, m)) % m
    return rec(k)


def divisor_analysis_formula(facs):
    """(count, sum, product) mod P by the closed-form theorems.
        count = dN = prod (k+1)                    (exact big int)
        sum   = prod sigma(p^k)                    (halving identity)
        prod  = prod p^{dN*k/2}                    (EXACT big-int
                  exponent dN*k//2, always even)
    d(N)*k is always even (d(N) odd <=> every k even).  The product
    exponent is computed EXACTLY here, vs. the solution's reduction mod
    2*(P-1); agreement at k = 10^9 validates that trick.  The whole
    triple is pinned against divisor enumeration on every small
    factorization by the generator."""
    dN = 1
    for p, k in facs:
        dN *= (k + 1)
    cnt = dN % P
    s = 1
    for p, k in facs:
        s = s * geo_series_mod(p, k) % P
    prod = 1
    for p, k in facs:
        prod = prod * pow(p, dN * k // 2, P) % P
    return cnt, s, prod


# ---------- modular arithmetic (P4.5, P4.6, ref_mod) ----------

def powmod(a, b, m=P):
    return pow(a, b, m)


def tower_exact_oracle(a, b, c):
    """a^(b^c) mod P.  Exact route (pow(a, b^c, P)) while b^c is small;
    otherwise the generalized-Euler route a^((b^c mod phi) + phi) (valid
    for every a since P is prime and the shifted exponent is >= 1).
    The exact route NEVER materializes a huge b^c: c * bit_length(b) is
    bounded first, so the oracle cannot hang on scale instances.  The
    theorem route is the ground truth structure the solution must match;
    the exact route pins the theorem on every small instance."""
    if b == 0 and c > 0:
        return 1
    exact = False
    e = 1
    if c == 0:
        exact = True                          # b^0 = 1 (incl. 0^0 = 1)
    elif c * b.bit_length() <= 30:
        e = b ** c
        exact = e <= 10 ** 7
    if not exact:
        return pow(a, pow(b, c, P - 1) + (P - 1), P)
    return pow(a, e, P)


def mulmod(a, b, m):
    return (a * b) % m          # Python ints never overflow


def inv_or_none(a, m):
    g = math.gcd(a, m)
    if g != 1:
        return -1
    return pow(a, -1, m)


def comb_mod(a, b, m=P):
    return math.comb(a, b) % m


# ---------- inclusion-exclusion (P4.7, OP4.4) ----------

def prime_multiples_brute(n, primes):
    """Count x in [1, n] divisible by some prime — direct loop."""
    return sum(1 for x in range(1, n + 1) if any(x % p == 0 for p in primes))


def prime_multiples_ie(n, primes):
    """Inclusion-exclusion by full subset enumeration (small k only)."""
    k = len(primes)
    total = 0
    for mask in range(1, 1 << k):
        prod = 1
        bits = 0
        for i in range(k):
            if mask >> i & 1:
                prod *= primes[i]
                bits += 1
        if prod > n:
            continue
        total += (1 if bits % 2 else -1) * (n // prod)
    return total


def prime_multiples_ie_pruned(n, primes):
    """Inclusion-exclusion with product pruning — the route for the
    k = 20, n = 10^18 fixture.  Semantics are pinned by the brute-force
    route on every small random instance (the pruning only ever cuts
    subsets whose floor term is 0)."""
    k = len(primes)
    total = 0

    def dfs(i, prod, parity):
        nonlocal total
        if i == k:
            if prod > 1:
                total += (n // prod) if parity else -(n // prod)
            return
        dfs(i + 1, prod, parity)
        if prod <= n // primes[i]:
            dfs(i + 1, prod * primes[i], parity ^ 1)

    dfs(0, 1, 0)
    return total


def coprime_count_brute(n, m):
    return sum(1 for x in range(1, n + 1) if math.gcd(x, m) == 1)


def coprime_count_ie(n, m):
    """Factor m, then inclusion-exclusion over distinct primes."""
    primes = [p for p, _ in factorize(m)]
    total = n                       # empty subset
    k = len(primes)
    for mask in range(1, 1 << k):
        prod = 1
        bits = 0
        for i in range(k):
            if mask >> i & 1:
                prod *= primes[i]
                bits += 1
        if prod > n:
            continue
        total += (-1 if bits % 2 else 1) * (n // prod)
    return total


# ---------- lattice paths (OP4.3) ----------

def grid_paths_avoid_dp(n, m, fx, fy):
    """Count monotone paths (0,0)->(n,m) avoiding (fx,fy) by grid DP."""
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    dp[0][0] = 1 if (fx, fy) != (0, 0) else 0
    for i in range(n + 1):
        for j in range(m + 1):
            if (i, j) == (fx, fy):
                dp[i][j] = 0
                continue
            if i == 0 and j == 0:
                continue
            v = 0
            if i > 0:
                v += dp[i - 1][j]
            if j > 0:
                v += dp[i][j - 1]
            dp[i][j] = v % P
    return dp[n][m]


# ---------- recurrences (P4.10, OP4.5) ----------

def fib_mod(n, m=P):
    """Fast doubling (verified against naive DP for small n)."""
    def fd(k):
        if k == 0:
            return (0, 1)
        a, b = fd(k >> 1)
        c = (a * ((2 * b - a) % m)) % m
        d = (a * a + b * b) % m
        return (c, d) if k % 2 == 0 else (d, (c + d) % m)
    return fd(n)[0]


def recurrence_naive(k, c, a, n):
    """Direct DP up to n (only for n up to ~10^5)."""
    seq = list(a)
    for i in range(k, n + 1):
        seq.append(sum(c[j] * seq[i - 1 - j] for j in range(k)) % P)
    return seq[n]


def recurrence_kitamasa(k, c, a, n):
    """a_n via polynomial exponentiation: x^n mod f(x), f the
    characteristic polynomial x^k - c1 x^{k-1} - ... - ck.
    An algorithm completely different from matrix powers."""
    def polymul(A, B):
        R = [0] * (len(A) + len(B) - 1)
        for i, x in enumerate(A):
            if x:
                for j, y in enumerate(B):
                    if y:
                        R[i + j] = (R[i + j] + x * y) % P
        return R

    def polymod(A):
        # reduce A mod f, f = x^k - c1 x^{k-1} - ... - ck
        A = list(A)
        for d in range(len(A) - 1, k - 1, -1):
            coef = A[d]
            if coef:
                A[d] = 0
                for j in range(k):
                    A[d - 1 - j] = (A[d - 1 - j] + coef * c[j]) % P
        return A[:k] + [0] * max(0, k - len(A[:k]))

    # x^n mod f by square-and-multiply on polynomials
    result = [1] + [0] * (k - 1)          # polynomial "1"
    base = [0, 1] + [0] * (k - 1)         # polynomial "x" (k >= 2; k==1 handled below)
    if k == 1:
        # f = x - c1 -> x ≡ c1, so x^n ≡ c1^n
        q = [pow(c[0], n, P)]
    else:
        e = n
        while e > 0:
            if e & 1:
                result = polymod(polymul(result, base))
            base = polymod(polymul(base, base))
            e >>= 1
        q = result
    return sum(q[i] * a[i] for i in range(k)) % P


# ---------- expectation (OP4.6) ----------

def heads_expectation_linear(k):
    """E_0 by exact-rational Gaussian elimination on
    E_j = 1 + (E_{j+1} + E_0)/2 (j < k), E_k = 0."""
    N = k + 1
    A = [[Fraction(0)] * (N + 1) for _ in range(N)]
    for j in range(k):
        A[j][j] += Fraction(1)
        A[j][0] -= Fraction(1, 2)
        A[j][j + 1] -= Fraction(1, 2)
        A[j][N] = Fraction(1)
    A[k][k] = Fraction(1)
    for col in range(N):
        piv = next(r for r in range(col, N) if A[r][col] != 0)
        A[col], A[piv] = A[piv], A[col]
        for r in range(N):
            if r != col and A[r][col] != 0:
                f = A[r][col] / A[col][col]
                for cc in range(col, N + 1):
                    A[r][cc] -= f * A[col][cc]
    return A[0][N] / A[0][0]


def heads_expectation_closed(k):
    return 2 ** (k + 1) - 2


# ---------- Legendre (OP4.7) ----------

def legendre_floor(n, p):
    """Floor-sum Legendre (same formula the solution uses — kept for
    small-n cross-checks against the factorization route below)."""
    e = 0
    pw = p
    while pw <= n:
        e += n // pw
        if pw > n // p:
            break
        pw *= p
    return e


def legendre_factorial(n, p):
    """Ground truth for small n: factor every i <= n and count p."""
    e = 0
    for i in range(1, n + 1):
        t = i
        while t % p == 0:
            t //= p
            e += 1
    return e


def legendre_digitsum(n, p):
    """Alternative identity v_p(n!) = (n - s_p(n)) / (p - 1), s_p the
    base-p digit sum — independent of the floor-sum computation."""
    s = 0
    t = n
    while t:
        s += t % p
        t //= p
    return (n - s) // (p - 1)


# ---------- Catalan (P4.9) ----------

def catn_mod(n, m=P):
    if n % 2:
        return 0
    return (math.comb(n, n // 2) - math.comb(n, n // 2 + 1)) % m


def catn_dp(n):
    """Ground truth for small n: DP over (length, balance)."""
    if n % 2:
        return 0
    states = {0: 1}
    for _ in range(n):
        nxt = {}
        for b, cnt in states.items():
            if b + 1 <= n // 2:
                nxt[b + 1] = nxt.get(b + 1, 0) + cnt
            if b - 1 >= 0:
                nxt[b - 1] = nxt.get(b - 1, 0) + cnt
        states = nxt
    return states.get(0, 0)


# ---------- ref demo lines ----------

def ref_sieve_demo_lines():
    lines = []
    lines.append("primes<=50: " + " ".join(str(v) for v in primes_upto(50)))
    dc, sg = sieve_tables(20)
    lines.append("divcount 1..20: " + " ".join(str(dc[v]) for v in range(1, 21)))
    lines.append("sigma 1..20: " + " ".join(str(sg[v]) for v in range(1, 21)))
    for v in (12, 360, 997, 1000):
        facs = factorize(v)
        body = " ".join(f"{p} {e}" for p, e in facs) if facs else "1"
        lines.append(f"factor {v}: {body}")
    return "\n".join(lines) + "\n"


def ref_mod_demo_lines():
    lines = []
    lines.append(f"pow 2^10 mod {P} = {pow(2, 10, P)}")
    lines.append(f"pow 0^0 mod {P} = {pow(0, 0, P)}")
    lines.append(f"pow 3^0 mod {P} = {pow(3, 0, P)}")
    lines.append(f"pow 123^123 mod {P} = {pow(123, 123, P)}")
    lines.append(f"fermat 2^100 mod 101 = {pow(2, 100, 101)}")
    lines.append("mulmod (4*10^9)^2 mod (10^18+7) = "
                 f"{mulmod(4 * 10**9, 4 * 10**9, 10**18 + 7)}")
    lines.append(f"inv 3 mod {P} = {inv_or_none(3, P)}")
    lines.append(f"inv 6 mod 35 = {inv_or_none(6, 35)}")
    lines.append(f"inv 2 mod 4 = {inv_or_none(2, 4)}")
    lines.append(f"fermat inv 3 mod {P} = {pow(3, P - 2, P)}")
    lines.append(f"comb C(5,3) = {comb_mod(5, 3)}")
    lines.append(f"comb C(8,1) = {comb_mod(8, 1)}")
    lines.append(f"comb C(9,5) = {comb_mod(9, 5)}")
    lines.append(f"comb C(100,50) mod {P} = {comb_mod(100, 50)}")
    return "\n".join(lines) + "\n"