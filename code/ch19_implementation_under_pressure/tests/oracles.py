#!/usr/bin/env python3
"""Independent oracles for the Ch. 19 harness — Python mechanisms that
share no code with the C++ program (the book's stress-test discipline).

overflow_sum : the C++ accumulates in a 64-bit long long, licensed by
               the bound arithmetic in the header.  The oracle sums with
               PYTHON BIG INTEGERS, which cannot overflow at any size —
               correct by construction.  Any C++ type mistake (int32
               accumulator, int32 intermediate, truncated read) shows up
               as a mismatch.  Overflow is the one bug class a
               foreign-precision oracle catches for free (Ch. 19 §19.4).

bound_audit  : the type decision itself, recomputed in Python from the
               statement's constraint set: the worst-case sum vs
               LLONG_MAX, and the worst product vs INT32_MAX.  The
               fixtures' "which type survives" claims are checked here,
               not argued.
"""


def overflow_sum(pairs):
    """pairs: list of (a, b).  Returns the exact sum of a*b (bignum)."""
    s = 0
    for a, b in pairs:
        s += a * b
    return s


def format_sum(pairs):
    return f"{overflow_sum(pairs)}\n"


LLONG_MAX = 2**63 - 1          # 9,223,372,036,854,775,807
INT32_MAX = 2**31 - 1          # 2,147,483,647


def bound_audit(n_max=1_000_000, max_ab=3_000_000):
    """Recompute the chapter's type decision from the constraint set.
    Returns a dict of the load-bearing numbers."""
    worst_sum = n_max * max_ab * max_ab          # 9 * 10^18
    worst_product = max_ab * max_ab              # 9 * 10^12
    return {
        "worst_sum": worst_sum,
        "worst_product": worst_product,
        "sum_fits_llong": worst_sum <= LLONG_MAX,
        "sum_headroom_pct": (LLONG_MAX - worst_sum) / worst_sum * 100,
        "product_overflows_int32": worst_product > INT32_MAX,
        "product_vs_int32": worst_product / INT32_MAX,
    }
