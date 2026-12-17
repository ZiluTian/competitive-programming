#!/usr/bin/env python3
"""Stress test: the five original problems against independent oracles
(tests/oracles.py).  Every oracle is a Python mechanism that shares no
code with its C++ counterpart — bigints instead of __int128 with
cutoffs, Python's bit_length instead of __builtin_clzll, etc.

op3_1 ladder          : oracle ladder_rows — Python bigints, no cutoffs
op3_2 fit verdict     : oracle verdict — exact big-int nanoseconds
op3_3 memory budget   : oracle memory_verdict — Python ints
op3_4 doubling bill   : oracle doubling — geometric-sum closed form
                        (the literal-loop simulation lives in
                        stress_scales.py, where n is big enough to make
                        the two mechanisms disagree visibly if one is
                        wrong)
op3_5 two algorithms  : oracle two_algos — bigints, bands per statement

Seed 303030 (ops stress).  Usage: python3 stress_ops.py [iterations]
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
rng = random.Random(303030)  # ops stress seed


def sp(*xs):
    return " ".join(str(x) for x in xs)


def ladder_text(n):
    """OP 3.1 expected output for one n, from the oracle."""
    lines = []
    fits = 0
    for name, ops, verd in orc.ladder_rows(n):
        if ops is None:
            lines.append(f"{name} OVER")
        else:
            if verd == "FITS":
                fits += 1
            lines.append(f"{name} {ops} {verd}")
    lines.append(f"fits: {fits}")
    return "\n".join(lines) + "\n"


def two_text(n, a, b, c, q, cost, tl_ms):
    """OP 3.5 expected output for one instance, from the oracle."""
    lines, pick = orc.two_algos(n, a, b, c, q, cost, tl_ms)
    return "\n".join(lines) + f"\nPICK {pick}\n"


# ------------------------------------------------------------------
def stress_op3_1():
    exe = build("op3_1_ladder")
    for it in range(ITERS):
        q = rng.randint(1, 20)
        # mix of small n (all tiers computed) and huge n (cutoffs engaged)
        ns = [rng.choice([rng.randint(1, 60), rng.randint(1, 10**6),
                          rng.randint(1, 10**18)]) for _ in range(q)]
        inp = f"{q}\n" + "\n".join(str(n) for n in ns) + "\n"
        want = "".join(ladder_text(n) for n in ns)
        got = run(exe, inp)
        if got != want:
            dump_failure(f"op3_1_it{it}", inp, got, want)
    print(f"op3_1 OK ({ITERS} iters)")


def stress_op3_2():
    exe = build("op3_2_fit_verdict")
    for it in range(ITERS):
        q = rng.randint(1, 20)
        rows = [(rng.randint(1, 10**9), rng.randint(1, 5),
                 rng.randint(1, 10**4), rng.randint(1, 10**4))
                for _ in range(q)]
        inp = f"{q}\n" + "\n".join(sp(*r) for r in rows) + "\n"
        want = "\n".join(orc.verdict(*r) for r in rows) + "\n"
        got = run(exe, inp)
        if got != want:
            dump_failure(f"op3_2_it{it}", inp, got, want)
    print(f"op3_2 OK ({ITERS} iters)")


def stress_op3_3():
    exe = build("op3_3_memory_budget")
    for it in range(ITERS):
        ml_mb = rng.randint(1, 4096)
        q = rng.randint(1, 20)
        rows = [(rng.randint(1, 10**9), rng.randint(1, 8),
                 rng.randint(1, 64)) for _ in range(q)]
        inp = sp(ml_mb, q) + "\n" + "\n".join(sp(*r) for r in rows) + "\n"
        want = "\n".join(orc.memory_verdict(*r, ml_mb) for r in rows) + "\n"
        got = run(exe, inp)
        if got != want:
            dump_failure(f"op3_3_it{it}", inp, got, want)
    print(f"op3_3 OK ({ITERS} iters)")


def stress_op3_4():
    exe = build("op3_4_doubling_bill")
    for it in range(ITERS):
        q = rng.randint(1, 20)
        # n across the whole range: small, mid, and up to the 2^60 max
        ns = [rng.choice([rng.randint(1, 100), rng.randint(1, 10**9),
                          rng.randint(1, 2**60)]) for _ in range(q)]
        inp = f"{q}\n" + "\n".join(str(n) for n in ns) + "\n"
        want = "\n".join(sp(*orc.doubling(n)) for n in ns) + "\n"
        got = run(exe, inp)
        if got != want:
            dump_failure(f"op3_4_it{it}", inp, got, want)
    print(f"op3_4 OK ({ITERS} iters)")


def stress_op3_5():
    exe = build("op3_5_two_algorithms")
    for it in range(ITERS):
        # two regimes: random-at-scale, and TINY constants where exact
        # ties between plans are common (the tie-break must be exercised)
        if it % 2 == 0:
            n = rng.randint(1, 10**9)
            q = rng.randint(1, 10**9)
            a, b, c = (rng.randint(1, 10**6) for _ in range(3))
        else:
            n = rng.randint(1, 40)
            q = rng.randint(1, 40)
            a, b, c = (rng.randint(1, 6) for _ in range(3))
        cost = rng.randint(1, 10**4)
        tl_ms = rng.randint(1, 10**4)
        inp = sp(n, a, b, c, q, cost, tl_ms) + "\n"
        want = two_text(n, a, b, c, q, cost, tl_ms)
        got = run(exe, inp)
        if got != want:
            dump_failure(f"op3_5_it{it}", inp, got, want)
    print(f"op3_5 OK ({ITERS} iters)")


def main():
    stress_op3_1()
    stress_op3_2()
    stress_op3_3()
    stress_op3_4()
    stress_op3_5()
    print(f"stress_ops: all five OPs OK, seed 303030, {ITERS} iters each")


if __name__ == "__main__":
    main()
