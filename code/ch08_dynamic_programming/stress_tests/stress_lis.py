#!/usr/bin/env python3
"""Stress: lis vs O(n^2) DP and brute-force subsequence enumeration."""
import os
import random
import sys
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from stress_lib import build, run, dump_failure  # noqa: E402

ITERS = 300


def dp_lis(a):
    n = len(a)
    best = [1] * n
    for i in range(n):
        for j in range(i):
            if a[j] < a[i]:
                best[i] = max(best[i], best[j] + 1)
    return max(best)


def brute_lis(a):
    n = len(a)
    best = 1
    for k in range(2, n + 1):
        for idx in combinations(range(n), k):
            if all(a[idx[i]] < a[idx[i + 1]] for i in range(k - 1)):
                best = max(best, k)
    return best


def main():
    rng = random.Random(4242)
    b = build("lis")
    for it in range(ITERS):
        n = rng.randint(1, 11)
        a = [rng.randint(0, 6) for _ in range(n)]  # duplicates on purpose
        inp = f"{n}\n{' '.join(map(str, a))}\n"
        got = int(run(b, inp).strip())
        e1, e2 = dp_lis(a), brute_lis(a)
        if not (got == e1 == e2):
            dump_failure("lis", inp, str(got), f"dp={e1}, brute={e2}")
    print(f"stress_lis: {ITERS} iterations OK")


if __name__ == "__main__":
    main()
