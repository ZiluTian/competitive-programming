#!/usr/bin/env python3
"""Stress test: the seven original problems against independent
oracles (tests/oracles.py).

op15_1 Grundy sequence    : memoized mex recursion (orc.stick_g)
op15_2 CDQ 3D dominance   : O(n^2) pairwise brute force
op15_3 multiples of 11    : naive range enumeration
op15_4 Mahonian numbers   : itertools.permutations enumeration
op15_5 coin runs          : exact Fraction Gauss elimination on the
                            linear system (independent of the closed
                            form; closed form cross-checked once)
op15_6 Wythoff            : brute-force game search + Beatty-pair
                            cross-check of the losing positions
op15_7 fence paint        : exact Fraction candidate enumeration

Usage: python3 stress_ops.py [iterations]   (default 100)
"""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "tests"))
from stress_lib import build, run, dump_failure  # noqa: E402
import oracles as orc  # noqa: E402

ITERS = int(sys.argv[1]) if len(sys.argv) > 1 else 100
rng = random.Random(353535)  # ops stress seed


def close_enough(prog_out, exact_frac):
    got = float(prog_out.strip())
    return abs(got - float(exact_frac)) <= 1e-6


# ------------------------------------------------------------------
def stress_op15_1():
    exe = build("op15_1_grundy_sequence")
    for it in range(ITERS):
        n = rng.randint(1, 300)
        k = rng.randint(1, min(12, n))
        moves = sorted(rng.sample(range(1, n + 1), k))
        inp = f"{n} {k}\n" + " ".join(map(str, moves)) + "\n"
        want = " ".join(map(str, orc.grundy_seq(moves, n))) + "\n"
        got = run(exe, inp)
        if got != want:
            dump_failure(f"op15_1_it{it}", inp, got, want)


def stress_op15_2():
    exe = build("op15_2_cdq_3d")
    for it in range(ITERS):
        n = rng.randint(2, 60)
        xs = rng.sample(range(1, 500), n)
        pts = [(x, rng.randint(1, 80), rng.randint(1, 80)) for x in xs]
        inp = f"{n}\n" + "".join(f"{x} {y} {z}\n" for x, y, z in pts)
        want = str(orc.cdq_brute(pts)) + "\n"
        got = run(exe, inp)
        if got != want:
            dump_failure(f"op15_2_it{it}", inp, got, want)
    # duplicated y and z (ties exercise the <= boundaries)
    for it in range(20):
        n = rng.randint(2, 30)
        xs = rng.sample(range(1, 100), n)
        pts = [(x, rng.choice([1, 1, 2, 2, 3]), rng.choice([1, 1, 2]))
               for x in xs]
        inp = f"{n}\n" + "".join(f"{x} {y} {z}\n" for x, y, z in pts)
        want = str(orc.cdq_brute(pts)) + "\n"
        got = run(exe, inp)
        if got != want:
            dump_failure(f"op15_2_ties_it{it}", inp, got, want)


def stress_op15_3():
    exe = build("op15_3_div11")
    for it in range(ITERS):
        a = rng.randint(0, 3000)
        b = rng.randint(a, min(a + 40000, 300000))
        inp = f"{a} {b}\n"
        got = run(exe, inp).strip()
        want = str(orc.div11_brute(a, b))
        if got != want:
            dump_failure(f"op15_3_it{it}", inp, got, want)


def stress_op15_4():
    exe = build("op15_4_mahonian")
    for it in range(ITERS):
        n = rng.randint(1, 8)
        max_k = n * (n - 1) // 2
        k = rng.randint(0, max_k)
        inp = f"{n} {k}\n"
        want = str(orc.mahonian_brute(n, k)) + "\n"
        got = run(exe, inp)
        if got != want:
            dump_failure(f"op15_4_it{it}", inp, got, want)
        # out-of-range k must be 0 (statement: k <= n(n-1)/2, but the
        # guard is part of the program's contract)
        if k + 1 <= max_k + 5:
            inp2 = f"{n} {max_k + 1}\n"
            if run(exe, inp2).strip() != "0":
                dump_failure(f"op15_4_toobig_it{it}", inp2,
                             run(exe, inp2), "0\n")


def stress_op15_5():
    exe = build("op15_5_coin_runs")
    for k in range(1, 26):
        assert orc.coin_linear(k) == orc.coin_exact(k), k
    for it in range(ITERS):
        k = rng.randint(1, 30)
        inp = f"{k}\n"
        got = run(exe, inp).strip()
        want = str(orc.coin_linear(k))  # Gauss elimination, independent
        if got != want:
            dump_failure(f"op15_5_it{it}", inp, got, want)


def stress_op15_6():
    exe = build("op15_6_wythoff")
    memo = {}
    for it in range(ITERS):
        t = rng.randint(1, 6)
        pairs = [(rng.randint(0, 40), rng.randint(0, 40))
                 for _ in range(t)]
        inp = f"{t}\n" + "".join(f"{a} {b}\n" for a, b in pairs)
        want = "".join(
            "first\n" if orc.brute_win(p, orc.wythoff_succ, memo)
            else "second\n" for p in pairs)
        got = run(exe, inp)
        if got != want:
            dump_failure(f"op15_6_it{it}", inp, got, want)
        # losing positions must be exactly the Beatty pairs
        for (a, b), verdict in zip(pairs, got.split()):
            cold = orc.wythoff_cold(a, b)
            if (verdict == "second") != cold:
                dump_failure(f"op15_6_beatty_it{it}", inp, got,
                             f"({a},{b}): Beatty-cold={cold}")


def stress_op15_7():
    exe = build("op15_7_fence_paint")
    for it in range(ITERS):
        n = rng.randint(1, 8)
        h = [rng.randint(1, 50) for _ in range(n)]
        k = rng.randint(0, 100)
        inp = f"{n} {k}\n" + " ".join(map(str, h)) + "\n"
        exact = orc.fence_exact(h, k)
        if not close_enough(run(exe, inp), exact):
            dump_failure(f"op15_7_it{it}", inp, run(exe, inp),
                         f"{float(exact):.9f}")
    # k = 0 and one-plank extremes
    for (h, k) in ([[7], 0], [[1, 1, 1, 1, 1], 10**9],
                   [[10**9], 5]):
        inp = f"{len(h)} {k}\n" + " ".join(map(str, h)) + "\n"
        exact = orc.fence_exact(h, k)
        if not close_enough(run(exe, inp), exact):
            dump_failure(f"op15_7_extreme_{h[0]}", inp, run(exe, inp),
                         f"{float(exact):.9f}")


for fn in (stress_op15_1, stress_op15_2, stress_op15_3, stress_op15_4,
           stress_op15_5, stress_op15_6, stress_op15_7):
    fn()
    print(f"{fn.__name__}: ok")
print("ALL OPS STRESS PASSED")