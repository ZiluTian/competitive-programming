#!/usr/bin/env python3
"""Stress test: the ten cited CSES solutions against independent
oracles (tests/oracles.py).

p15_1  Nim Game I        : brute-force game search (small) + XOR rule
                           (scale pass; the rule itself is brute-
                           verified in fixture generation)
p15_2  Nim Game II       : brute-force game search, bounded move set
p15_3  Stair Game        : brute-force game search over real moves
p15_4  Stick Game        : memoized mex recursion (orc.stick_g)
p15_5  Another Game      : brute-force game search over subsets
p15_6  Counting Numbers  : naive range enumeration
p15_7  Dice Probability  : exact integer count DP / 6^n (Fraction)
p15_8  Candy Lottery     : exact tail-sum Fraction + k^n brute force
                           when k^n <= 500
p15_9  Inversion Prob.   : exact linearity Fraction + full-array
                           enumeration when small
p15_10 Moving Robots     : exact integer-scaled walk DP (12^k scale)

Double outputs are compared with |program - oracle| <= 1e-6 (the
program rounds to six decimals; the oracle is exact).

Usage: python3 stress_cited.py [iterations]   (default 100)
"""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "tests"))
from stress_lib import build, run, dump_failure  # noqa: E402
import oracles as orc  # noqa: E402

ITERS = int(sys.argv[1]) if len(sys.argv) > 1 else 100
rng = random.Random(151515)  # cited stress seed


def close_enough(prog_out, exact_frac):
    """Program prints six decimals; oracle is an exact Fraction."""
    got = float(prog_out.strip())
    return abs(got - float(exact_frac)) <= 1e-6


# ------------------------------------------------------------------
def stress_p15_1():
    exe = build("p15_1_nim_i")
    for it in range(ITERS):
        # small: brute-force game search is the oracle
        t = rng.randint(1, 3)
        cases = [tuple(rng.randint(1, 8)
                       for _ in range(rng.randint(1, 4)))
                 for _ in range(t)]
        inp = f"{t}\n" + "".join(
            f"{len(h)}\n{' '.join(map(str, h))}\n" for h in cases)
        want = "".join(
            "first\n" if orc.brute_win(h, orc.nim_succ) else "second\n"
            for h in cases)
        if run(exe, inp) != want:
            dump_failure(f"p15_1_it{it}", inp, run(exe, inp), want)
    # scale pass: many tests, XOR rule (brute-verified at small scale)
    t = 2000
    cases = [tuple(rng.randint(1, 10**9)
                   for _ in range(rng.randint(1, 5)))
             for _ in range(t)]
    inp = f"{t}\n" + "".join(
        f"{len(h)}\n{' '.join(map(str, h))}\n" for h in cases)
    want = "".join(orc.nim_rule(h) + "\n" for h in cases)
    if run(exe, inp) != want:
        dump_failure("p15_1_scale", inp, run(exe, inp), want)


def stress_p15_2():
    exe = build("p15_2_nim_ii")
    for it in range(ITERS):
        t = rng.randint(1, 3)
        cases = [tuple(rng.randint(1, 12)
                       for _ in range(rng.randint(1, 4)))
                 for _ in range(t)]
        inp = f"{t}\n" + "".join(
            f"{len(h)}\n{' '.join(map(str, h))}\n" for h in cases)
        want = "".join(
            "first\n" if orc.brute_win(h, orc.bounded_nim_succ)
            else "second\n" for h in cases)
        got = run(exe, inp)
        if got != want:
            dump_failure(f"p15_2_it{it}", inp, got, want)


def stress_p15_3():
    exe = build("p15_3_stair_game")
    for it in range(ITERS):
        t = rng.randint(1, 3)
        cases = [tuple(rng.randint(0, 5)
                       for _ in range(rng.randint(1, 5)))
                 for _ in range(t)]
        inp = f"{t}\n" + "".join(
            f"{len(p)}\n{' '.join(map(str, p))}\n" for p in cases)
        want = "".join(
            "first\n" if orc.brute_win(p, orc.stair_succ) else "second\n"
            for p in cases)
        got = run(exe, inp)
        if got != want:
            dump_failure(f"p15_3_it{it}", inp, got, want)
    # scale pass: zero-heavy and huge-ball cases through the rule
    cases = [(0,) * 5, (10**9,) * 4, (0, 10**9, 0, 0), (7, 0, 3, 0, 9)]
    inp = f"{len(cases)}\n" + "".join(
        f"{len(p)}\n{' '.join(map(str, p))}\n" for p in cases)
    want = "".join(orc.stair_rule(p) + "\n" for p in cases)
    got = run(exe, inp)
    if got != want:
        dump_failure("p15_3_scale", inp, got, want)


def stress_p15_4():
    exe = build("p15_4_stick_game")
    for it in range(ITERS):
        n = rng.randint(1, 300)
        k = rng.randint(1, min(10, n))
        moves = sorted(rng.sample(range(1, n + 1), k))
        inp = f"{n} {k}\n" + " ".join(map(str, moves)) + "\n"
        want = "".join("W" if orc.stick_g(moves, i) else "L"
                       for i in range(1, n + 1)) + "\n"
        got = run(exe, inp)
        if got != want:
            dump_failure(f"p15_4_it{it}", inp, got, want)


def stress_p15_5():
    exe = build("p15_5_another_game")
    for it in range(ITERS):
        t = rng.randint(1, 3)
        cases = [tuple(rng.randint(1, 9)
                       for _ in range(rng.randint(1, 4)))
                 for _ in range(t)]
        inp = f"{t}\n" + "".join(
            f"{len(p)}\n{' '.join(map(str, p))}\n" for p in cases)
        want = "".join(
            "first\n" if orc.brute_win(p, orc.another_succ) else "second\n"
            for p in cases)
        got = run(exe, inp)
        if got != want:
            dump_failure(f"p15_5_it{it}", inp, got, want)
    # scale pass: the all-even rule at large values
    cases = [(2 * 10**9,) * 3, (10**9 - 1, 4, 6), (0, 0, 1)]
    inp = f"{len(cases)}\n" + "".join(
        f"{len(p)}\n{' '.join(map(str, p))}\n" for p in cases)
    want = "".join(orc.another_rule(p) + "\n" for p in cases)
    got = run(exe, inp)
    if got != want:
        dump_failure("p15_5_scale", inp, got, want)


def stress_p15_6():
    exe = build("p15_6_counting_numbers")
    for it in range(ITERS):
        a = rng.randint(0, 2000)
        b = rng.randint(a, min(a + 40000, 200000))
        inp = f"{a} {b}\n"
        got = run(exe, inp).strip()
        if got != str(orc.counting_brute(a, b)):
            dump_failure(f"p15_6_it{it}", inp, got,
                         str(orc.counting_brute(a, b)))


def stress_p15_7():
    exe = build("p15_7_dice_probability")
    for it in range(ITERS):
        n = rng.randint(1, 30)
        a = rng.randint(1, max(1, 6 * n - 5))
        b = rng.randint(a, min(6 * n, a + 5 * n))
        inp = f"{n} {a} {b}\n"
        exact = orc.dice_exact(n, a, b)
        if not close_enough(run(exe, inp), exact):
            dump_failure(f"p15_7_it{it}", inp, run(exe, inp),
                         f"{float(exact):.9f}")


def stress_p15_8():
    exe = build("p15_8_candy_lottery")
    for it in range(ITERS):
        n = rng.randint(1, 30)
        k = rng.randint(1, 30)
        inp = f"{n} {k}\n"
        exact = orc.candy_exact(n, k)
        if k ** n <= 500:
            assert exact == orc.candy_brute(n, k)
        if not close_enough(run(exe, inp), exact):
            dump_failure(f"p15_8_it{it}", inp, run(exe, inp),
                         f"{float(exact):.9f}")


def stress_p15_9():
    exe = build("p15_9_inversion_probability")
    for it in range(ITERS):
        n = rng.randint(1, 12)
        r = [rng.randint(1, 40) for _ in range(n)]
        inp = f"{n}\n" + " ".join(map(str, r)) + "\n"
        exact = orc.inv_exact(n, r)
        if n <= 3 and max(r) <= 6:
            assert exact == orc.inv_brute(n, r)
        if not close_enough(run(exe, inp), exact):
            dump_failure(f"p15_9_it{it}", inp, run(exe, inp),
                         f"{float(exact):.9f}")


_ROBOTS_CACHE = {}


def robots_cached(k):
    if k not in _ROBOTS_CACHE:
        _ROBOTS_CACHE[k] = orc.robots_exact(k)
    return _ROBOTS_CACHE[k]


def stress_p15_10():
    exe = build("p15_10_moving_robots")
    ks = [rng.randint(1, 25) for _ in range(ITERS)]
    ks += [40, 60, 100]  # a few deep-walk checks
    for k in ks:
        inp = f"{k}\n"
        if not close_enough(run(exe, inp), robots_cached(k)):
            dump_failure(f"p15_10_k{k}", inp, run(exe, inp),
                         f"{float(robots_cached(k)):.9f}")


for fn in (stress_p15_1, stress_p15_2, stress_p15_3, stress_p15_4,
           stress_p15_5, stress_p15_6, stress_p15_7, stress_p15_8,
           stress_p15_9, stress_p15_10):
    fn()
    print(f"{fn.__name__}: ok")
print("ALL CITED STRESS PASSED")