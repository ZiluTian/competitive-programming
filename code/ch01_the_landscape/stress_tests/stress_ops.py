#!/usr/bin/env python3
"""Stress test: the two original problems against independent oracles
(tests/oracles.py).  Every oracle is a Python mechanism that shares no
code with its C++ counterpart — a literal O(n^2) double loop where the
C++ sorts and moves two pointers; run-start gap arithmetic where the
C++ keeps a running counter.

op1_1 pairs       : oracle brute_pairs — literal double loop, no sort
                    (plus the committed bisect_pairs as a third
                    mechanism on the boundary cases)
op1_2 warm streak : oracle streak_gaps — drops delimit runs, the answer
                    is the largest gap between consecutive run starts

Also runs a fixed boundary-case list per problem (n = 1, the exact
sum-equality boundary, the plateau-blind and reset-blind readings).

Seed 101010 (ops stress).  Usage: python3 stress_ops.py [iterations]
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
rng = random.Random(101010)  # ops stress seed


def stress_op1_1():
    exe = build("op1_1_pairs")
    for it in range(ITERS):
        n = rng.randint(1, 300)
        if it % 2:
            # small values: ties and exact sum-equality everywhere
            a = [rng.randint(1, 10) for _ in range(n)]
            X = rng.randint(1, 20)
        else:
            # full-range values
            a = [rng.randint(1, 10**9) for _ in range(n)]
            X = rng.randint(1, 10**9)
        inp = f"{n} {X}\n" + " ".join(map(str, a)) + "\n"
        want = str(orc.brute_pairs(a, X)) + "\n"
        got = run(exe, inp)
        if got != want:
            dump_failure(f"op1_1_it{it}", inp, got, want)
    # boundary cases
    cases = [
        (1, 5, [7]),                  # n = 1: no pairs
        (2, 2, [1, 1]),               # exact equality: 1+1 = 2 = X
        (2, 1, [1, 1]),               # one below: nothing fits
        (3, 2, [1, 1, 1]),            # all pairs at the boundary
        (3, 1, [1, 1, 1]),            # none fit
        (4, 7, [1, 2, 3, 4]),         # all fit (max sum 3+4 = 7)
        (4, 6, [1, 2, 3, 4]),         # (3,4) = 7 > 6: C(4,2)-1 = 5
        (5, 5, [3, 1, 4, 1, 5]),      # the chapter's worked example
    ]
    for n, X, a in cases:
        inp = f"{n} {X}\n" + " ".join(map(str, a)) + "\n"
        want = str(orc.brute_pairs(a, X)) + "\n"
        if orc.bisect_pairs(a, X) != orc.brute_pairs(a, X):
            dump_failure("op1_1_oracle", inp,
                         str(orc.bisect_pairs(a, X)),
                         str(orc.brute_pairs(a, X)))
        got = run(exe, inp)
        if got != want:
            dump_failure("op1_1_boundary", inp, got, want)
    print(f"op1_1 OK ({ITERS} iters + {len(cases)} boundary cases)")


def stress_op1_2():
    exe = build("op1_2_warm_streak")
    for it in range(ITERS):
        n = rng.randint(1, 300)
        # small value range: plateaus and drops everywhere
        t = [rng.randint(1, 10) for _ in range(n)]
        inp = f"{n}\n" + " ".join(map(str, t)) + "\n"
        want = str(orc.streak_gaps(t)) + "\n"
        got = run(exe, inp)
        if got != want:
            dump_failure(f"op1_2_it{it}", inp, got, want)
    # boundary cases
    cases = [
        [5],                          # n = 1
        [4, 4, 4, 4],                 # plateau: never strictly warmer
        [1, 2, 3, 4, 5],              # one run the whole way
        [5, 4, 3, 2, 1],              # every day breaks the run
        [1, 1, 2, 3],                 # the plateau-blind reading fails
        [1, 5, 2, 3, 4],              # the reset-blind reading fails
        [3, 1, 2, 3, 9, 8],           # drop in the middle, tail run
        [9, 8, 1, 2, 3, 4],           # the oracle's own first-draft bug:
                                      # the FINAL run must count
    ]
    for t in cases:
        inp = f"{len(t)}\n" + " ".join(map(str, t)) + "\n"
        want = str(orc.streak_gaps(t)) + "\n"
        got = run(exe, inp)
        if got != want:
            dump_failure("op1_2_boundary", inp, got, want)
    print(f"op1_2 OK ({ITERS} iters + {len(cases)} boundary cases)")


def main():
    stress_op1_1()
    stress_op1_2()
    print(f"stress_ops: both OPs OK, seed 101010, {ITERS} iters each")


if __name__ == "__main__":
    main()
