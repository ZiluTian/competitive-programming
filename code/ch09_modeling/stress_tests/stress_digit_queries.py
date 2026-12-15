#!/usr/bin/env python3
"""Stress test: P9.1 Digit Queries (CSES 2431) vs two oracles.

Phase 1: k up to ~90k against the literal string "1234567891011..."
         (Python bignums — no overflow to worry about).
Phase 2: bucket boundaries 10^d +/- small offsets for d = 1..18 (the
         __int128 comparison path) plus random k up to 10^18 against an
         independent Python bucket implementation.
"""
import random
import sys

from stress_lib import build, run, dump_failure

ITERS = int(sys.argv[1]) if len(sys.argv) > 1 else 300


def digit_bucket(k):
    """Independent oracle: walk digit-count buckets, locate the number."""
    d, count, start = 1, 9, 1
    while k > count * d:
        k -= count * d
        d += 1
        count *= 10
        start *= 10
    num = start + (k - 1) // d
    return str(num)[(k - 1) % d]


def main():
    exe = build("p9_1_digit_queries")
    rng = random.Random(2431)

    # phase 1: literal string, small k
    ref = "".join(str(i) for i in range(1, 30000))
    ks = list(range(1, 1501)) + [rng.randint(1, len(ref)) for _ in range(100)]
    inp = f"{len(ks)}\n" + "\n".join(map(str, ks)) + "\n"
    got = run(exe, inp).split()
    assert len(got) == len(ks), f"expected {len(ks)} answers, got {len(got)}"
    for k, g in zip(ks, got):
        if g != ref[k - 1]:
            dump_failure("digit_string", inp, g, ref[k - 1])
    print("phase 1 ok (literal string, k <= 90k digits)")

    # phase 2: bucket boundaries + random huge k
    ks = []
    for d in range(1, 19):
        p = 10 ** d
        ks += [p - 2, p - 1, p, p + 1, p + 2]
    ks = [k for k in ks if 1 <= k <= 10 ** 18]
    ks += [rng.randint(1, 10 ** 18) for _ in range(ITERS)]
    inp = f"{len(ks)}\n" + "\n".join(map(str, ks)) + "\n"
    got = run(exe, inp).split()
    assert len(got) == len(ks), f"expected {len(ks)} answers, got {len(got)}"
    for k, g in zip(ks, got):
        if g != digit_bucket(k):
            dump_failure("digit_bucket", inp, g, digit_bucket(k))
    print(f"phase 2 ok (boundaries 10^d +/- 2 and {ITERS} random k <= 10^18)")


if __name__ == "__main__":
    main()