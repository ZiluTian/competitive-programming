#!/usr/bin/env python3
"""Independent oracles for the Ch. 15 harness.

Design rule (same as Ch. 13/14): every oracle shares NO algorithm with
the solution it checks. For the game programs the oracles are (a)
BRUTE-FORCE game-tree search over actual moves (win/lose, no Grundy
values, no theorems) and (b) the closed-form rule, cross-checked
against (a) on small instances. For the probability programs the
oracles are EXACT RATIONAL arithmetic (fractions.Fraction), so the
program's floating point is checked, not mirrored. For the counting
programs the oracles are naive enumeration (loop over the range,
itertools.permutations, O(n^2) pairwise dominance).

Rounding: CSES asks for six decimal places, half-to-even. round6_frac
implements that on an exact Fraction.
"""
import itertools
import math
from fractions import Fraction

# ------------------------------------------------------------------
# generic brute-force game search (normal play: mover wins iff some
# successor is losing for the opponent)
# ------------------------------------------------------------------

def brute_win(pos, successors, memo=None):
    """pos: hashable game position. successors: callable pos -> iterable
    of positions. Returns True iff the player to move wins. `memo` may
    be a caller-owned dict shared across calls of the SAME game (never
    across games — position tuples can collide between games)."""
    if memo is None:
        memo = {}

    def w(p):
        if p in memo:
            return memo[p]
        memo[p] = any(not w(q) for q in successors(p))
        return memo[p]

    return w(pos)


def nim_succ(p):
    out = []
    for i in range(len(p)):
        for j in range(1, p[i] + 1):
            q = list(p)
            q[i] -= j
            out.append(tuple(q))
    return out


def stair_succ(p):
    """p: tuple, 1-based stair i is p[i-1]; move any number from stair
    k != 1 down to stair k-1."""
    out = []
    n = len(p)
    for k in range(1, n):  # 0-based: stair k+1 (1-based) -> stair k
        for j in range(1, p[k] + 1):
            q = list(p)
            q[k] -= j
            q[k - 1] += j
            out.append(tuple(q))
    return out


def bounded_nim_succ(p):
    """Nim Game II move set: remove 1, 2, or 3 from one heap."""
    out = []
    for i in range(len(p)):
        for j in (1, 2, 3):
            if j <= p[i]:
                q = list(p)
                q[i] -= j
                out.append(tuple(q))
    return out


def another_succ(p):
    """remove one coin from each heap of a nonempty subset."""
    idx = [i for i in range(len(p)) if p[i] > 0]
    out = []
    for mask in range(1, 1 << len(idx)):
        q = list(p)
        for b in range(len(idx)):
            if mask >> b & 1:
                q[idx[b]] -= 1
        out.append(tuple(q))
    return out


def wythoff_succ(p):
    a, b = p
    out = []
    for j in range(1, a + 1):
        out.append((a - j, b))
    for j in range(1, b + 1):
        out.append((a, b - j))
    for j in range(1, min(a, b) + 1):
        out.append((a - j, b - j))
    return out


# ------------------------------------------------------------------
# closed-form rules (cross-checked against brute_win on small inputs)
# ------------------------------------------------------------------

def nim_rule(h):
    x = 0
    for v in h:
        x ^= v
    return "first" if x else "second"


def nim2_rule(h):
    x = 0
    for v in h:
        x ^= v % 4
    return "first" if x else "second"


def stair_rule(p):
    x = 0
    for i in range(1, len(p) + 1):  # 1-based
        if i % 2 == 0:
            x ^= p[i - 1]
    return "first" if x else "second"


def another_rule(p):
    return "first" if any(v % 2 for v in p) else "second"


# ------------------------------------------------------------------
# subtraction games / Grundy values (memoized recursion — the solutions
# use iterative stamp-array DP)
# ------------------------------------------------------------------

def stick_g(moves, i):
    memo = {0: 0}

    def g(x):
        if x in memo:
            return memo[x]
        seen = set()
        for p in moves:
            if p <= x:
                seen.add(g(x - p))
        m = 0
        while m in seen:
            m += 1
        memo[x] = m
        return m

    return g(i)


def grundy_seq(moves, n):
    return [stick_g(moves, i) for i in range(1, n + 1)]


_WYTHOFF_G_MEMO = {}  # shared across calls — one game, one memo


def wythoff_g(a, b):
    """Top-down memoized mex (the OP builds a shared memo table; the
    oracle re-derives each value recursively and checks the zeros
    against the Beatty/golden-ratio description independently)."""
    memo = _WYTHOFF_G_MEMO

    def g(x, y):
        if x > y:
            x, y = y, x
        if (x, y) in memo:
            return memo[(x, y)]
        seen = set()
        for j in range(1, x + 1):
            seen.add(g(x - j, y))
        for j in range(1, y + 1):
            seen.add(g(x, y - j))
        for j in range(1, x + 1):  # x <= y here
            seen.add(g(x - j, y - j))
        m = 0
        while m in seen:
            m += 1
        memo[(x, y)] = m
        return m

    return g(a, b)


PHI = (1.0 + math.sqrt(5.0)) / 2.0


def wythoff_cold(a, b):
    """True iff (a, b) is a Wythoff pair (floor(m*phi), floor(m*phi)+m)
    for some m >= 0 — the zero positions of the game."""
    lo, hi = sorted((a, b))
    for m in range(0, max(b, 1) + 2):
        if int(m * PHI) == lo and int(m * PHI) + m == hi:
            return True
    return False


# ------------------------------------------------------------------
# digit DP (naive range enumeration)
# ------------------------------------------------------------------

def counting_brute(a, b):
    """count x in [a, b] with no two adjacent equal digits (0 counts:
    a single digit has no adjacent pair)."""
    c = 0
    for x in range(a, b + 1):
        s = str(x)
        if all(s[i] != s[i + 1] for i in range(len(s) - 1)):
            c += 1
    return c


def div11_brute(a, b):
    return sum(1 for x in range(a, b + 1) if x % 11 == 0)


# ------------------------------------------------------------------
# exact-rational probability oracles
# ------------------------------------------------------------------

def round6_frac(fr):
    """Round an exact Fraction to six decimals, half-to-even (CSES
    convention), and format as a string."""
    fr = Fraction(fr)
    scaled = fr * 10**6
    n = scaled.numerator // scaled.denominator  # floor
    rem = scaled - n
    if rem > Fraction(1, 2):
        n += 1
    elif rem == Fraction(1, 2) and n % 2 == 1:
        n += 1
    sign = "-" if n < 0 else ""
    n = abs(n)
    return f"{sign}{n // 10**6}.{n % 10**6:06d}"


def dice_exact(n, a, b):
    """Exact probability that n dice sum into [a, b]. Integer way-count
    DP (no floats anywhere): P = (sum of counts in range) / 6^n."""
    dp = [0] * (6 * n + 1)
    dp[0] = 1
    for _ in range(n):
        nd = [0] * (6 * n + 1)
        for s in range(6 * n + 1):
            if dp[s]:
                for d in range(1, 7):
                    nd[s + d] += dp[s]
        dp = nd
    return Fraction(sum(dp[a:b + 1]), 6 ** n)


def candy_exact(n, k):
    """Exact E[max] via the tail-sum formula, integer numerator:
    E = k - sum_{j=0}^{k-1} (j/k)^n = (k^{n+1} - sum j^n) / k^n."""
    num = k ** (n + 1) - sum(j ** n for j in range(k))
    return Fraction(num, k ** n)


def candy_brute(n, k):
    """Enumerate all k^n assignments (small only)."""
    tot = 0
    cnt = 0
    for tup in itertools.product(range(1, k + 1), repeat=n):
        tot += max(tup)
        cnt += 1
    return Fraction(tot, cnt)


def inv_exact(n, r):
    """Exact expected inversions via linearity over pairs (Fractions)."""
    total = Fraction(0)
    for a in range(n):
        for b in range(a + 1, n):
            cnt = 0
            for u in range(1, r[a] + 1):
                cnt += min(u - 1, r[b])
            total += Fraction(cnt, r[a] * r[b])
    return total


def inv_brute(n, r):
    """Enumerate all arrays (small only)."""
    tot = 0
    cnt = 0
    for arr in itertools.product(*(range(1, ri + 1) for ri in r)):
        inv = sum(1 for i in range(n) for j in range(i + 1, n)
                  if arr[i] > arr[j])
        tot += inv
        cnt += 1
    return Fraction(tot, cnt)


def robots_exact(k):
    """Exact E[empty squares] after k steps. Integer-scaled walk DP:
    every probability is an integer multiple of 1/12^k (degrees are
    2, 3, 4, all dividing 12), so the distributions are exact integer
    vectors; the complement product is then exact big-integer
    arithmetic. The solution uses doubles — this checks them."""
    adj = []
    deg = []
    for r in range(8):
        for c in range(8):
            nb = []
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < 8 and 0 <= nc < 8:
                    nb.append(nr * 8 + nc)
            adj.append(nb)
            deg.append(len(nb))
    # d[v] represents d[v] / 12^step after `step` steps
    dist = []
    for s in range(64):
        d = [0] * 64
        d[s] = 1  # 1 / 12^0
        for _ in range(k):
            q = [0] * 64
            for v in range(64):
                if d[v]:
                    share = d[v] * (12 // deg[v])  # scale 12^step -> 12^(step+1)
                    for w in adj[v]:
                        q[w] += share
            d = q
        dist.append(d)
    scale = 12 ** k
    num = 0
    for t in range(64):
        prod = 1
        for s in range(64):
            prod *= (scale - dist[s][t])
        num += prod
    return Fraction(num, scale ** 64)


def coin_exact(k):
    """Closed form E = 2^(k+1) - 2 (expected flips until k heads in a
    row, fair coin)."""
    return 2 ** (k + 1) - 2


def coin_linear(k):
    """Independent method: solve the linear system
    E[j] = 1 + (E[j+1] + E[0])/2  (E[k] = 0)  by exact Fraction Gauss
    elimination on E[0..k-1]."""
    m = k  # unknowns E[0..k-1]
    # equation j: E[j] - (1/2)E[j+1] - (1/2)E[0] = 1, with E[k] = 0
    A = [[Fraction(0)] * (m + 1) for _ in range(m)]
    for j in range(m):
        A[j][j] += 1
        if j + 1 < m:
            A[j][j + 1] -= Fraction(1, 2)
        A[j][0] -= Fraction(1, 2)  # the (1/2)E[0] term (j=0: cancels diag)
        A[j][m] = 1
    # Gauss
    for col in range(m):
        piv = next(r for r in range(col, m) if A[r][col] != 0)
        A[col], A[piv] = A[piv], A[col]
        pv = A[col][col]
        A[col] = [v / pv for v in A[col]]
        for r in range(m):
            if r != col and A[r][col] != 0:
                f = A[r][col]
                A[r] = [a - f * b for a, b in zip(A[r], A[col])]
    return A[0][m]  # E[0]


# ------------------------------------------------------------------
# counting / dominance
# ------------------------------------------------------------------

def cdq_brute(points):
    """O(n^2) count of unordered pairs where one point dominates the
    other in all three coordinates (x distinct is guaranteed)."""
    c = 0
    n = len(points)
    for i in range(n):
        for j in range(i + 1, n):
            xi, yi, zi = points[i]
            xj, yj, zj = points[j]
            if (xi <= xj and yi <= yj and zi <= zj) or \
               (xj <= xi and yj <= yi and zj <= zi):
                c += 1
    return c


def mahonian_brute(n, k):
    """Enumerate all n! permutations (small only)."""
    c = 0
    for p in itertools.permutations(range(1, n + 1)):
        inv = sum(1 for i in range(n) for j in range(i + 1, n)
                  if p[i] > p[j])
        if inv == k:
            c += 1
    return c


# ------------------------------------------------------------------
# fence paint: exact rational candidate enumeration
# ------------------------------------------------------------------

def fence_exact(h, k):
    """t* = max{ t : sum_i max(0, t - h_i) <= k }. On segment j (the j
    smallest planks below t) cost(t) = j*t - P_j, so t* = (k + P_j)/j
    for the unique j whose segment contains t*. Exact via Fractions."""
    hs = sorted(h)
    n = len(hs)
    prefix = [0] * (n + 1)
    for i in range(n):
        prefix[i + 1] = prefix[i] + hs[i]
    cands = []
    for j in range(1, n + 1):
        t = Fraction(k + prefix[j], j)
        lo_ok = t >= hs[j - 1]
        hi_ok = (j == n) or (t < hs[j])
        if lo_ok and hi_ok:
            cands.append(t)
    assert len(cands) == 1, f"expected unique candidate, got {cands}"
    return cands[0]


# ------------------------------------------------------------------
# reference components
# ------------------------------------------------------------------

def ref_sg_expected():
    """Expected output of ref_sg.cpp, computed by the oracles above."""
    lines = []
    g1 = [stick_g([1, 2, 3], i) for i in range(13)]
    lines.append("subtraction {1,2,3}: " + " ".join(map(str, g1)))
    g2 = [stick_g([1, 3, 4], i) for i in range(21)]
    lines.append("subtraction {1,3,4}: " + " ".join(map(str, g2)))
    lines.append("wythoff:")
    for a in range(11):
        row = [wythoff_g(a, b) for b in range(11)]
        lines.append(" ".join(map(str, row)))
    return "\n".join(lines) + "\n"


def ref_num_expected():
    """Expected output of ref_numerical.cpp: closed forms + a Newton
    root, all rounded to six decimals."""
    # root of x^3 + x - 100 = 0 by Newton (float, converges fast)
    x = 4.5
    for _ in range(80):
        f = x ** 3 + x - 100.0
        x -= f / (3.0 * x * x + 1.0)
    # convex min: x^2 - 4x + 7 -> (2, 3); unimodal max: x e^{-x} -> (1, 1/e)
    out = []
    out.append(f"root {x:.6f}")
    out.append(f"min {2.0:.6f} {2.0 * 2.0 - 4.0 * 2.0 + 7.0:.6f}")
    out.append(f"max {1.0:.6f} {1.0 * math.exp(-1.0):.6f}")
    return "\n".join(out) + "\n"
