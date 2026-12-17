#!/usr/bin/env python3
"""Stress test: OP 22.1 against the independent oracle
(tests/oracles.py — different mechanism: weeks formed by index // 7,
and a max-heap incremental largest-extraction per week instead of the
C++'s sort-once-then-scan).

Every random instance is a LEGAL season: 1 <= n <= 365, 0 <= L <= 70,
0 <= d[i] <= 10.

Seed 222222 (ops stress).  Usage: python3 stress_ops.py [iterations]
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
rng = random.Random(222222)  # ops stress seed


def gen_season(rng, max_n=60):
    """A legal season: (n, L, d)."""
    n = rng.randint(1, max_n)
    L = rng.randint(0, 70)
    d = [rng.randint(0, 10) for _ in range(n)]
    return n, L, d


def render(n, L, d):
    return f"{n} {L}\n" + " ".join(map(str, d)) + "\n"


def stress():
    exe = build("op22_1_sustainable")
    for it in range(ITERS):
        n, L, d = gen_season(rng)
        inp = render(n, L, d)
        want = orc.sustainable_routine(n, L, d)
        got = run(exe, inp)
        if got != want:
            dump_failure(f"op22_1_it{it}", inp, got, want)
    # boundary cases — each pins one rule of §22.4
    cases = {
        "single_day": (1, 5, [10]),
        "zero_threshold": (7, 0, [3, 0, 2, 0, 0, 0, 0]),
        "week_exactly_at_L": (7, 20, [5, 5, 5, 5, 0, 0, 0]),
        "week_one_over_L": (7, 20, [5, 5, 5, 5, 1, 0, 0]),
        "partial_week_needs_rest": (10, 10, [3] * 7 + [8, 8, 8]),
        "all_zeros": (10, 0, [0] * 10),
        "max_load_low_L": (14, 5, [10] * 14),
    }
    for name, (n, L, d) in cases.items():
        inp = render(n, L, d)
        want = orc.sustainable_routine(n, L, d)
        got = run(exe, inp)
        if got != want:
            dump_failure(f"op22_1_boundary_{name}", inp, got, want)
    print(f"op22_1 OK ({ITERS} iters + {len(cases)} boundary cases)")


if __name__ == "__main__":
    stress()
    print(f"stress_ops: OP 22.1 OK, seed 222222, {ITERS} iters")