#!/usr/bin/env python3
"""Stress test: OP 19.1 against the independent oracle
(tests/oracles.py — a Python big-integer sum, correct by construction
because Python's ints cannot overflow; any C++ type mistake shows up
as a mismatch).

Two value regimes per iteration: wide (0..3*10^6, the constraint
maximum — the products and sums live in the int64-only regime) and
narrow (0..1000, the regime where int32 WOULD have sufficed — the
program's answer must be the same either way, which calibrates the
chapter's claim that the type follows from the bound, not from reflex).

Also runs the committed boundary-case list: the empty input, all zeros,
the single max product, the sum-overflow shape, one-sided maxes, and
alternating zero/max pairs.

Seed 191919 (ops stress).  Usage: python3 stress_ops.py [iterations]
(default 100)
"""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "tests"))
from stress_lib import build, run, dump_failure  # noqa: E402
import oracles as orc  # noqa: E402

ITERS = int(sys.argv[1]) if len(sys.argv) > 1 else 100
rng = random.Random(191919)  # ops stress seed


def render(pairs):
    return f"{len(pairs)}\n" + "".join(f"{a} {b}\n" for a, b in pairs)


def stress():
    exe = build("op19_1_overflow")
    for it in range(ITERS):
        n = rng.randint(0, 50)
        hi = 3_000_000 if it % 2 else 1000
        pairs = [(rng.randint(0, hi), rng.randint(0, hi))
                 for _ in range(n)]
        inp = render(pairs)
        want = orc.format_sum(pairs)
        got = run(exe, inp)
        if got != want:
            dump_failure(f"op19_1_it{it}", inp, got, want)
    # boundary cases — each pins one regime of §19.4
    cases = {
        "empty": [],
        "zeros": [(0, 0), (0, 3_000_000), (0, 0)],
        "single_max_product": [(3_000_000, 3_000_000)],
        "sum_overflow_shape": [(2000, 500_000)] * 3,
        "one_sided_maxes": [(3_000_000, 1), (1, 3_000_000)],
        "alternating": [(0, 3_000_000), (3_000_000, 0)] * 10,
        "int32_safe_regime": [(1000, 1000)] * 10,   # sum 10^7: int32 OK
        "near_int32_edge": [(46340, 46341)] * 1,    # 2,147,441,940 < INT32_MAX
    }
    for name, pairs in cases.items():
        inp = render(pairs)
        want = orc.format_sum(pairs)
        got = run(exe, inp)
        if got != want:
            dump_failure(f"op19_1_boundary_{name}", inp, got, want)
    print(f"op19_1 OK ({ITERS} iters + {len(cases)} boundary cases)")


if __name__ == "__main__":
    stress()
    print(f"stress_ops: OP 19.1 OK, seed 191919, {ITERS} iters")
