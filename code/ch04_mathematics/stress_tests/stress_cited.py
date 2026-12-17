#!/usr/bin/env python3
"""Stress test: the ten cited CSES solutions against independent
oracles (tests/oracles.py).

p4_1  Counting Divisors   : trial-division divisor count (independent
                             of the vote sieve)
p4_2  Sum of Divisors     : per-i divisor enumeration for n <= 3000;
                             exact big-integer block sum at n ~ 10^12
                             (block route pinned against enumeration on
                             every small n inside the oracle dispatch)
p4_3  Common Divisors     : O(n^2) pairwise gcd brute force
p4_4  Divisor Analysis    : full divisor enumeration vs the formula
                             route (halving-identity geometric series +
                             exact big-int product exponent); the scale
                             pass runs the formula route at k = 10^9
p4_5  Exponentiation      : Python pow
p4_6  Exponentiation II   : exact route while b^c <= 10^7, generalized
                             Euler route at scale; the 0^0 corners are
                             re-checked every iteration batch
p4_7  Prime Multiples     : direct count for x in [1, n] (n <= 300) +
                             subset inclusion-exclusion cross-check;
                             pruned IE at k = 20, n = 10^18
p4_8  Binomial Coefficients : math.comb (exact big ints)
p4_9  Bracket Sequences I : math.comb reflection formula + balance DP
                             cross-check for n <= 60
p4_10 Fibonacci Numbers   : fast doubling, cross-checked against naive
                             DP for n <= 200 and at the n = 10^18 scale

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

_P20 = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59,
        61, 67, 71]


# ------------------------------------------------------------------
def stress_p4_1():
    exe = build("p4_1_divisor_count")
    for it in range(ITERS):
        t = rng.randint(1, 5)
        xs = [rng.randint(1, 10 ** 6) for _ in range(t)]
        inp = f"{t}\n" + "".join(f"{x}\n" for x in xs)
        want = "".join(f"{orc.divcount(x)}\n" for x in xs)
        if run(exe, inp) != want:
            dump_failure(f"p4_1_it{it}", inp, run(exe, inp), want)
    # scale pass: 500 queries, same independent oracle
    xs = [rng.randint(1, 10 ** 6) for _ in range(500)]
    inp = f"500\n" + "".join(f"{x}\n" for x in xs)
    want = "".join(f"{orc.divcount(x)}\n" for x in xs)
    if run(exe, inp) != want:
        dump_failure("p4_1_scale", inp, run(exe, inp), want)


def stress_p4_2():
    exe = build("p4_2_divisor_sum")
    for it in range(ITERS):
        n = rng.randint(1, 3000)
        inp = f"{n}\n"
        want = f"{orc.sigma_sum(n) % orc.P}\n"
        if run(exe, inp) != want:
            dump_failure(f"p4_2_it{it}", inp, run(exe, inp), want)
    # scale pass: n ~ 10^12, exact big-integer block route
    for j in range(2):
        n = rng.randint(10 ** 11, 10 ** 12)
        inp = f"{n}\n"
        want = f"{orc.sigma_sum(n) % orc.P}\n"
        if run(exe, inp) != want:
            dump_failure(f"p4_2_scale{j}", inp, run(exe, inp), want)


def stress_p4_3():
    exe = build("p4_3_max_gcd_pair")
    for it in range(ITERS):
        n = rng.randint(2, 40)
        vals = [rng.randint(1, 2000) for _ in range(n)]
        inp = f"{n}\n" + " ".join(map(str, vals)) + "\n"
        want = f"{orc.max_gcd_pair(vals)}\n"
        if run(exe, inp) != want:
            dump_failure(f"p4_3_it{it}", inp, run(exe, inp), want)
    # scale pass: full-size array, pairwise brute force is the oracle
    n = 2000
    vals = [rng.randint(1, 10 ** 6) for _ in range(n)]
    inp = f"{n}\n" + " ".join(map(str, vals)) + "\n"
    want = f"{orc.max_gcd_pair(vals)}\n"
    if run(exe, inp) != want:
        dump_failure("p4_3_scale", inp, run(exe, inp), want)


def stress_p4_4():
    exe = build("p4_4_divisor_analysis")
    for it in range(ITERS):
        n = rng.randint(1, 3)
        primes = rng.sample(range(2, 50), n)
        facs = [(p, rng.randint(1, 20)) for p in primes]
        inp = f"{n}\n" + "".join(f"{p} {k}\n" for p, k in facs)
        enum = orc.divisor_analysis(facs)
        form = orc.divisor_analysis_formula(facs)
        assert enum == form, (facs, enum, form)
        want = f"{form[0]} {form[1]} {form[2]}\n"
        if run(exe, inp) != want:
            dump_failure(f"p4_4_it{it}", inp, run(exe, inp), want)
    # scale pass: k = 10^9 — formula route only (enumeration impossible;
    # the formula is pinned against enumeration on every small instance)
    for j in range(3):
        facs = [(rng.choice([999983, 99991]), 10 ** 9)]
        if j == 2:
            facs = [(999983, 10 ** 9), (99991, 999999999)]
        inp = f"{len(facs)}\n" + "".join(f"{p} {k}\n" for p, k in facs)
        r = orc.divisor_analysis_formula(facs)
        want = f"{r[0]} {r[1]} {r[2]}\n"
        if run(exe, inp) != want:
            dump_failure(f"p4_4_scale{j}", inp, run(exe, inp), want)


def stress_p4_5():
    exe = build("p4_5_exponentiation")
    for it in range(ITERS):
        t = rng.randint(1, 5)
        qs = []
        for _ in range(t):
            a = rng.choice([0, 1, rng.randint(0, 10 ** 9)])
            b = rng.choice([0, rng.randint(0, 10 ** 9)])
            qs.append((a, b))
        inp = f"{t}\n" + "".join(f"{a} {b}\n" for a, b in qs)
        want = "".join(f"{orc.powmod(a, b)}\n" for a, b in qs)
        if run(exe, inp) != want:
            dump_failure(f"p4_5_it{it}", inp, run(exe, inp), want)


def stress_p4_6():
    exe = build("p4_6_exponentiation_tower")
    # 0^0 corners, re-checked every batch
    corners = [(0, 0, 0), (0, 0, 5), (5, 0, 3), (0, 3, 2), (0, 5, 0)]
    for it in range(ITERS):
        qs = list(corners)
        for _ in range(rng.randint(1, 4)):
            a = rng.randint(0, 10 ** 6)
            b = rng.randint(0, 12)
            c = rng.randint(0, 6)
            if b ** c > 10 ** 7:
                c = 0
            qs.append((a, b, c))
        inp = f"{len(qs)}\n" + "".join(f"{a} {b} {c}\n"
                                       for a, b, c in qs)
        want = "".join(f"{orc.tower_exact_oracle(a, b, c)}\n"
                       for a, b, c in qs)
        if run(exe, inp) != want:
            dump_failure(f"p4_6_it{it}", inp, run(exe, inp), want)
    # scale pass: b^c astronomically large — generalized-Euler route
    for j in range(2):
        qs = [(rng.randint(1, 10 ** 9), rng.randint(2, 10 ** 9),
               rng.randint(2, 10 ** 9)) for _ in range(4)]
        inp = f"{len(qs)}\n" + "".join(f"{a} {b} {c}\n"
                                       for a, b, c in qs)
        want = "".join(f"{orc.tower_exact_oracle(a, b, c)}\n"
                       for a, b, c in qs)
        if run(exe, inp) != want:
            dump_failure(f"p4_6_scale{j}", inp, run(exe, inp), want)


def stress_p4_7():
    exe = build("p4_7_prime_multiples")
    pool = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]
    for it in range(ITERS):
        n = rng.randint(1, 300)
        k = rng.randint(1, 4)
        primes = rng.sample(pool, k)
        inp = f"{n} {k}\n" + " ".join(map(str, primes)) + "\n"
        brute = orc.prime_multiples_brute(n, primes)
        ie = orc.prime_multiples_ie(n, primes)
        assert brute == ie, (n, primes)
        if run(exe, inp) != f"{brute}\n":
            dump_failure(f"p4_7_it{it}", inp, run(exe, inp), f"{brute}\n")
    # scale pass: k = 20, n = 10^18 — pruned IE (brute force verified
    # at small scale on every iteration above)
    for j in range(2):
        n = rng.choice([10 ** 18, rng.randint(10 ** 15, 10 ** 18)])
        inp = f"{n} 20\n" + " ".join(map(str, _P20)) + "\n"
        want = f"{orc.prime_multiples_ie_pruned(n, _P20)}\n"
        if run(exe, inp) != want:
            dump_failure(f"p4_7_scale{j}", inp, run(exe, inp), want)


def stress_p4_8():
    exe = build("p4_8_binomial_coefficients")
    for it in range(ITERS):
        t = rng.randint(1, 5)
        qs = []
        for _ in range(t):
            a = rng.randint(0, 10 ** 6)
            b = rng.randint(0, a)
            qs.append((a, b))
        inp = f"{t}\n" + "".join(f"{a} {b}\n" for a, b in qs)
        want = "".join(f"{orc.comb_mod(a, b)}\n" for a, b in qs)
        if run(exe, inp) != want:
            dump_failure(f"p4_8_it{it}", inp, run(exe, inp), want)


def stress_p4_9():
    exe = build("p4_9_bracket_sequences")
    for it in range(ITERS):
        for _ in range(rng.randint(1, 3)):
            n = rng.randint(1, 10 ** 6)
            if n <= 60:
                assert orc.catn_dp(n) % orc.P == orc.catn_mod(n), n
            want = f"{orc.catn_mod(n)}\n"
            got = run(exe, f"{n}\n")
            if got != want:
                dump_failure(f"p4_9_it{it}_n{n}", f"{n}\n", got, want)


def stress_p4_10():
    exe = build("p4_10_fibonacci")
    for it in range(ITERS):
        n = rng.choice([rng.randint(0, 200), rng.randint(0, 10 ** 18)])
        if n <= 200:
            assert orc.fib_mod(n) == \
                orc.recurrence_naive(2, [1, 1], [0, 1], n), n
        want = f"{orc.fib_mod(n)}\n"
        got = run(exe, f"{n}\n")
        if got != want:
            dump_failure(f"p4_10_it{it}", f"{n}\n", got, want)
    # scale corner: n = 10^18 (fast doubling; DP-pinned for n <= 200)
    want = f"{orc.fib_mod(10 ** 18)}\n"
    got = run(exe, "1000000000000000000\n")
    if got != want:
        dump_failure("p4_10_scale", "1000000000000000000\n", got, want)


for fn in (stress_p4_1, stress_p4_2, stress_p4_3, stress_p4_4,
           stress_p4_5, stress_p4_6, stress_p4_7, stress_p4_8,
           stress_p4_9, stress_p4_10):
    fn()
    print(f"{fn.__name__}: ok")
print("ALL CITED STRESS PASSED")