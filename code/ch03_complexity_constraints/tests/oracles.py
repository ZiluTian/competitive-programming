#!/usr/bin/env python3
"""Independent oracles for the Ch. 3 harness — Python mechanisms that share
no code with the C++ programs (the book's stress-test discipline).

Every function here is derived from the PROBLEM STATEMENT, not from the
C++: bigints instead of __int128 with cutoffs, Python's bit_length instead
of __builtin_clzll, a simulation loop instead of a closed form, ...
"""
from math import isqrt

BUDGET = 10**8


def ceil_log2(n: int) -> int:
    """ceil(log2 n), n = 1 -> 0.  Python: bit_length of n-1."""
    return (n - 1).bit_length() if n >= 1 else 0


def tier_ops(n: int, tier: int):
    """Exact operation count of a tier at n — Python bigints, NO cutoffs
    (the C++ needs cutoffs for representability; Python never does).
    tier: 1=n, 2=n*ceil(log2 n), 3=n*floor(sqrt n), 4=n^2, 5=n^3."""
    if tier == 1:
        return n
    if tier == 2:
        return n * ceil_log2(n)
    if tier == 3:
        return n * isqrt(n)
    if tier == 4:
        return n * n
    if tier == 5:
        return n ** 3
    raise ValueError(f"bad tier {tier}")


def ladder_rows(n: int):
    """OP 3.1 / ref_budget: [(name, ops_or_None, verdict)] for the nine
    tiers.  ops is None when the tier is cutoff (uncountable AND over
    budget — the same sound cutoffs the C++ documents, derived here from
    the budget inequality alone)."""
    lg = ceil_log2(n)
    sq = isqrt(n)
    rows = [
        ("c", 1),
        ("logn", lg),
        ("sqrtn", sq),
        ("n", n),
        ("nlogn", n * lg),
        ("nsqrtn", n * sq),
        ("n2", n * n),
    ]
    out = [(name, ops, "FITS" if ops <= BUDGET else "OVER")
           for name, ops in rows]
    # n3: cutoff at n > 10^6 — (10^6+1)^3 > 10^18 > BUDGET, and beyond
    # ~5*10^12 the count is not representable anyway.
    if n <= 10**6:
        ops = n ** 3
        out.append(("n3", ops, "FITS" if ops <= BUDGET else "OVER"))
    else:
        out.append(("n3", None, "OVER"))
    # exp2: cutoff at n >= 27 — 2^27 = 134217728 > BUDGET, monotone.
    if n <= 26:
        ops = 2 ** n
        out.append(("exp2", ops, "FITS" if ops <= BUDGET else "OVER"))
    else:
        out.append(("exp2", None, "OVER"))
    return out


def verdict(n: int, tier: int, cost_ns: int, tl_ms: int) -> str:
    """OP 3.2: FITS / TIGHT / OVER, exact big-int nanoseconds, no cutoff
    needed (Python computes n^3 at n = 10^9 without asking)."""
    est = tier_ops(n, tier) * cost_ns
    tl = tl_ms * 10**6
    if 2 * est <= tl:
        return "FITS"
    if est <= tl:
        return "TIGHT"
    return "OVER"


def memory_verdict(n: int, elems: int, count: int, ml_mb: int) -> str:
    """OP 3.3: FITS when count*n*elems <= ml_mb*2^20 (equality fits)."""
    return "FITS" if count * n * elems <= ml_mb * 2**20 else "OVER"


def doubling(n: int):
    """OP 3.4: (total_work, largest_single_push).  Two independent
    mechanisms: the geometric-sum closed form (Python's bit_length) and —
    for the simulation cross-check the stress suite runs separately — a
    literal loop.  Closed form here: W = 2^m - 1 with m = bit_length(n),
    L = 2^(m-1)."""
    m = n.bit_length()          # smallest m with 2^m > n
    return 2**m - 1, 2**(m - 1)


def doubling_sim(n: int):
    """OP 3.4 oracle cross-check: literal simulation of the doubling
    buffer (the mechanism the C++ refuses to run at scale)."""
    cap, size, work, largest = 1, 0, 0, 0
    for _ in range(n):
        size += 1
        if size == cap:
            work += cap
            largest = max(largest, cap)
            cap *= 2
    return work, largest


def two_algos(n, a, b, c, q, cost_ns, tl_ms):
    """OP 3.5: returns (lines, pick) where lines are the A/B lines and
    pick the PICK operand.  Exact bigints, bands per the statement."""
    L = ceil_log2(n)
    total_a = a * n + b * q
    total_b = c * q * L
    tl = tl_ms * 10**6

    def rank(est):
        if 2 * est <= tl:
            return 0
        if est <= tl:
            return 1
        return 2

    est_a, est_b = total_a * cost_ns, total_b * cost_ns
    ra, rb = rank(est_a), rank(est_b)
    names = ["FITS", "TIGHT", "OVER"]
    lines = [f"A {total_a} {names[ra]}", f"B {total_b} {names[rb]}"]
    if ra == 2 and rb == 2:
        pick = "NEITHER"
    elif ra < rb or (ra == rb and est_a <= est_b):
        pick = "A"
    else:
        pick = "B"
    return lines, pick
