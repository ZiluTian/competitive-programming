#!/usr/bin/env python3
"""Independent oracles for the Ch. 1 harness — Python mechanisms that
share no code with the C++ programs (the book's stress-test discipline).

brute_pairs  : literal O(n^2) double loop — no sort, no two pointers
bisect_pairs : sort, then a per-element binary search (bisect_right) —
               a third mechanism again, used where n is too big for the
               double loop
streak_gaps  : runs are delimited by the drops (t[i] <= t[i-1]); the
               answer is the largest gap between consecutive run starts
               — set arithmetic, not a running counter
"""
from bisect import bisect_right


def brute_pairs(a, X):
    """OP 1.1 oracle: count (i < j) with a[i] + a[j] <= X, literally."""
    n = len(a)
    return sum(1 for i in range(n) for j in range(i + 1, n)
               if a[i] + a[j] <= X)


def bisect_pairs(a, X):
    """OP 1.1 scale oracle: after sorting, index i's valid partners are
    exactly i < j < bisect_right(s, X - s[i]); count per element."""
    s = sorted(a)
    n = len(s)
    cnt = 0
    for i in range(n):
        idx = bisect_right(s, X - s[i])
        if idx > i + 1:
            cnt += idx - i - 1
    return cnt


def streak_gaps(t):
    """OP 1.2 oracle: the longest strictly-increasing run.  A run ends
    at every drop or plateau (t[i] <= t[i-1]); runs start at 0 and at
    every such position, so the answer is the largest gap between
    consecutive starts — INCLUDING the final run, which ends at the
    array's end (a first draft of this oracle dropped that gap and
    answered 1 on [9, 8, 1, 2, 3, 4], where 4 is due)."""
    n = len(t)
    starts = [0] + [i for i in range(1, n) if t[i] <= t[i - 1]]
    gaps = [b - a for a, b in zip(starts, starts[1:])]
    gaps.append(n - starts[-1])       # the final run
    return max(gaps)
