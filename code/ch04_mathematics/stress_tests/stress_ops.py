#!/usr/bin/env python3
"""Stress test: the seven original problems against independent
oracles (tests/oracles.py).

op4_1 SPF factorization   : trial-division factorization (independent
                             of the smallest-prime-factor sieve)
op4_2 linear congruence   : brute-force enumeration of x in [0, m)
op4_3 grid paths avoid    : O(n*m) grid DP (independent of the
                             binomial-subtraction formula)
op4_4 coprime count       : brute gcd count + subset inclusion-
                             exclusion cross-check; IE route at the
                             n = 10^18, m = product-of-11-primes scale
op4_5 recurrence matrix   : naive DP == Kitamasa polynomial power on
                             small instances; Kitamasa alone at the
                             k = 10, n = 10^18 scale
op4_6 heads run           : exact-rational Gauss elimination on the
                             state system for k <= 8 (closed form
                             2^{k+1}-2 cross-checked there), closed
                             form for k <= 60
op4_7 Legendre            : base-p digit-sum identity (n - s_p(n))/(p-1),
                             independent of the floor-sum loop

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

_PRIMES100 = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47,
              53, 59, 61, 67, 71, 73, 79, 83, 89, 97]
# first 11 primes: largest primorial <= 10^12, i.e. the most distinct
# prime factors any in-constraint m can have (12 primes exceed 10^12)
_M11 = 200560490130


# ------------------------------------------------------------------
def stress_op4_1():
    exe = build("op4_1_spf_factorize")
    for it in range(ITERS):
        q = rng.randint(1, 10)
        xs = [rng.randint(1, 10 ** 7) for _ in range(q)]
        inp = f"{q}\n" + "".join(f"{x}\n" for x in xs)
        outs = []
        for x in xs:
            facs = orc.factorize(x)
            outs.append(" ".join(f"{p} {e}" for p, e in facs) + "\n")
        want = "".join(outs)
        if run(exe, inp) != want:
            dump_failure(f"op4_1_it{it}", inp, run(exe, inp), want)


def stress_op4_2():
    exe = build("op4_2_linear_congruence")
    for it in range(ITERS):
        a = rng.choice([0, rng.randint(0, 10 ** 6)])
        b = rng.randint(0, 10 ** 6)
        m = rng.choice([1, rng.randint(2, 3 * 10 ** 4)])
        inp = f"{a} {b} {m}\n"
        r = orc.solve_congruence_brute(a, b, m)
        want = "-1\n" if r == -1 else f"{r[0]} {r[1]}\n"
        if run(exe, inp) != want:
            dump_failure(f"op4_2_it{it}", inp, run(exe, inp), want)


def stress_op4_3():
    exe = build("op4_3_grid_path_avoid")
    for it in range(ITERS):
        n = rng.randint(0, 30)
        m = rng.randint(0, 30)
        fx = rng.randint(0, n)
        fy = rng.randint(0, m)
        inp = f"{n} {m} {fx} {fy}\n"
        want = f"{orc.grid_paths_avoid_dp(n, m, fx, fy)}\n"
        if run(exe, inp) != want:
            dump_failure(f"op4_3_it{it}", inp, run(exe, inp), want)


def stress_op4_4():
    exe = build("op4_4_coprime_count")
    for it in range(ITERS):
        n = rng.randint(1, 100000)
        m = rng.randint(1, 2000)
        inp = f"{n} {m}\n"
        brute = orc.coprime_count_brute(n, m)
        ie = orc.coprime_count_ie(n, m)
        assert brute == ie, (n, m)
        if run(exe, inp) != f"{brute}\n":
            dump_failure(f"op4_4_it{it}", inp, run(exe, inp), f"{brute}\n")
    # scale pass: n = 10^18, m = product of the first 11 primes
    for j in range(2):
        n = rng.choice([10 ** 18, rng.randint(10 ** 15, 10 ** 18)])
        inp = f"{n} {_M11}\n"
        want = f"{orc.coprime_count_ie(n, _M11)}\n"
        if run(exe, inp) != want:
            dump_failure(f"op4_4_scale{j}", inp, run(exe, inp), want)


def stress_op4_5():
    exe = build("op4_5_recurrence_matrix")
    for it in range(ITERS):
        k = rng.randint(1, 6)
        c = [rng.randint(0, 9) for _ in range(k)]
        a = [rng.randint(0, 9) for _ in range(k)]
        n = rng.randint(k, 300)
        inp = (f"{k}\n" + " ".join(map(str, c)) + "\n"
               + " ".join(map(str, a)) + f"\n{n}\n")
        naive = orc.recurrence_naive(k, c, a, n)
        kita = orc.recurrence_kitamasa(k, c, a, n)
        assert naive == kita, (k, c, a, n)
        if run(exe, inp) != f"{naive}\n":
            dump_failure(f"op4_5_it{it}", inp, run(exe, inp), f"{naive}\n")
    # scale pass: k = 10, n = 10^18 — Kitamasa polynomial power
    c = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    a = [1, 1, 2, 3, 5, 8, 13, 21, 34, 55]
    inp = ("10\n" + " ".join(map(str, c)) + "\n"
           + " ".join(map(str, a)) + "\n1000000000000000000\n")
    want = f"{orc.recurrence_kitamasa(10, c, a, 10 ** 18)}\n"
    if run(exe, inp) != want:
        dump_failure("op4_5_scale", inp, run(exe, inp), want)


def stress_op4_6():
    exe = build("op4_6_heads_run")
    # exact-rational Gauss elimination pins the closed form for k <= 8
    for k in range(1, 9):
        assert orc.heads_expectation_linear(k) == \
            orc.heads_expectation_closed(k), k
    for it in range(ITERS):
        k = rng.randint(1, 60)
        inp = f"{k}\n"
        want = f"{orc.heads_expectation_closed(k)}\n"
        if run(exe, inp) != want:
            dump_failure(f"op4_6_it{it}", inp, run(exe, inp), want)
    for k in (1, 60):                      # the two extremes
        inp = f"{k}\n"
        want = f"{orc.heads_expectation_closed(k)}\n"
        if run(exe, inp) != want:
            dump_failure(f"op4_6_extreme{k}", inp, run(exe, inp), want)


def stress_op4_7():
    exe = build("op4_7_trailing_zeros_legendre")
    for it in range(ITERS):
        n = rng.randint(1, 10 ** 7)
        p = rng.choice(_PRIMES100)
        inp = f"{n} {p}\n"
        want = f"{orc.legendre_digitsum(n, p)}\n"
        if run(exe, inp) != want:
            dump_failure(f"op4_7_it{it}", inp, run(exe, inp), want)
    # scale corner: n = 10^18, p = 2
    inp = "1000000000000000000 2\n"
    want = f"{orc.legendre_digitsum(10 ** 18, 2)}\n"
    if run(exe, inp) != want:
        dump_failure("op4_7_scale", inp, run(exe, inp), want)


for fn in (stress_op4_1, stress_op4_2, stress_op4_3, stress_op4_4,
           stress_op4_5, stress_op4_6, stress_op4_7):
    fn()
    print(f"{fn.__name__}: ok")
print("ALL OPS STRESS PASSED")