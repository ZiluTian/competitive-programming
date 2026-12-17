#!/usr/bin/env python3
"""Stress test: the seven original problems against independent oracles
(tests/oracles.py), plus the two reference components.

op5_1 First/last occurrence : Python bisect module
op5_2 Range count           : Python bisect module
op5_3 Aggressive cows       : exhaustive candidate-distance scan
op5_4 Min ship capacity     : linear capacity scan with greedy day count
op5_5 Leaderboard           : Python tuple sort
op5_6 k-th pair sum         : enumerate every pair sum, sort, index
op5_7 Rotated search        : linear scan
ref_bounds / ref_binary_search: fixed demos, pinned by fixtures; here
                             re-checked on the same fixed inputs only
                             (they take no input by design).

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


def sp(*xs):
    return " ".join(str(x) for x in xs)


# ------------------------------------------------------------------
def stress_op5_1():
    exe = build("op5_1_first_last_occurrence")
    for it in range(ITERS):
        n = rng.randint(1, 80)
        a = sorted(rng.randint(1, 30) for _ in range(n))
        q = rng.randint(1, 10)
        qs = [rng.randint(1, 35) for _ in range(q)]
        inp = f"{n} {q}\n{sp(*a)}\n" + "\n".join(map(str, qs)) + "\n"
        want = "\n".join(sp(*orc.first_last(a, x)) for x in qs)
        got = run(exe, inp).strip()
        if got != want:
            dump_failure(f"op5_1_it{it}", inp, got, want)
    print(f"op5_1 OK ({ITERS} iters)")


def stress_op5_2():
    exe = build("op5_2_range_count")
    for it in range(ITERS):
        n = rng.randint(1, 80)
        a = sorted(rng.randint(1, 30) for _ in range(n))
        q = rng.randint(1, 10)
        qs = [(min(rng.randint(1, 35), rng.randint(1, 35)),
               max(rng.randint(1, 35), rng.randint(1, 35))) for _ in range(q)]
        inp = (f"{n} {q}\n{sp(*a)}\n"
               + "\n".join(sp(L, R) for L, R in qs) + "\n")
        want = "\n".join(str(orc.range_count(a, L, R)) for L, R in qs)
        got = run(exe, inp).strip()
        if got != want:
            dump_failure(f"op5_2_it{it}", inp, got, want)
    print(f"op5_2 OK ({ITERS} iters)")


def stress_op5_3():
    exe = build("op5_3_aggressive_cows")
    for it in range(ITERS):
        n = rng.randint(2, 40)
        c = rng.randint(2, n)
        pos = rng.sample(range(0, 300), n)
        inp = f"{n} {c}\n{sp(*pos)}\n"
        got = run(exe, inp).strip()
        want = str(orc.cows_brute(pos, c))
        if got != want:
            dump_failure(f"op5_3_it{it}", inp, got, want)
    print(f"op5_3 OK ({ITERS} iters)")


def stress_op5_4():
    exe = build("op5_4_min_ship_capacity")
    for it in range(ITERS):
        n = rng.randint(1, 30)
        D = rng.randint(1, n)
        w = [rng.randint(1, 30) for _ in range(n)]
        inp = f"{n} {D}\n{sp(*w)}\n"
        got = run(exe, inp).strip()
        want = str(orc.min_ship_brute(w, D))
        if got != want:
            dump_failure(f"op5_4_it{it}", inp, got, want)
    print(f"op5_4 OK ({ITERS} iters)")


def stress_op5_5():
    exe = build("op5_5_leaderboard")
    for it in range(ITERS):
        n = rng.randint(1, 30)
        names = rng.sample([f"p{i}" for i in range(40)], n)
        recs = [(names[i], rng.randint(0, 10), rng.randint(0, 200),
                 rng.randint(0, 20)) for i in range(n)]
        inp = str(n) + "\n" + "\n".join(sp(nm, s, t, p)
                                        for nm, s, t, p in recs) + "\n"
        want = "\n".join(orc.leaderboard_sort(recs))
        got = run(exe, inp).strip()
        if got != want:
            dump_failure(f"op5_5_it{it}", inp, got, want)
    print(f"op5_5 OK ({ITERS} iters)")


def stress_op5_6():
    exe = build("op5_6_kth_pair_sum")
    for it in range(ITERS):
        n = rng.randint(2, 60)  # O(n^2) enumeration oracle
        a = [rng.randint(1, 60) for _ in range(n)]
        k = rng.randint(1, n * (n - 1) // 2)
        inp = f"{n} {k}\n{sp(*a)}\n"
        got = run(exe, inp).strip()
        want = str(orc.kth_pair_sum(a, k))
        if got != want:
            dump_failure(f"op5_6_it{it}", inp, got, want)
    print(f"op5_6 OK ({ITERS} iters)")


def stress_op5_7():
    exe = build("op5_7_rotated_search")
    for it in range(ITERS):
        n = rng.randint(1, 60)
        base = list(range(1, n + 1))
        rot = rng.randint(0, n - 1)
        a = base[rot:] + base[:rot]
        if rng.random() < 0.7:
            x = rng.choice(a)
        else:
            x = rng.randint(1, n + 5)
        inp = f"{n}\n{sp(*a)}\n{x}\n"
        got = run(exe, inp).strip()
        want = str(orc.rotated_find(a, x))
        if got != want:
            dump_failure(f"op5_7_it{it}", inp, got, want)
    print(f"op5_7 OK ({ITERS} iters)")


def stress_refs():
    """The reference components take no input by design; re-run them and
    check their fixed output.  ref_binary_search is recomputed from the
    oracle (math.isqrt); ref_bounds' program self-asserts hand-rolled ==
    STL agreement on every printed line (a disagreement would crash it,
    which run() reports), so here it is only compared against its pinned
    fixture."""
    for name in ("ref_bounds", "ref_binary_search"):
        exe = build(name)
        r = run(exe, "")
        if name == "ref_binary_search":
            lines = []
            for N in (0, 1, 2, 3, 8, 9, 10, 15, 16, 17, 10 ** 18):
                lines.append(f"{N} {orc.ref_ceil_sqrt(N)}")
            want = "\n".join(lines) + "\n"
        else:
            fx = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              "..", "tests", name + "_demo.out")
            with open(fx) as f:
                want = f.read()
        if r != want:
            dump_failure(name, "", r, want)
            return
        print(f"{name} OK")


if __name__ == "__main__":
    stress_op5_1()
    stress_op5_2()
    stress_op5_3()
    stress_op5_4()
    stress_op5_5()
    stress_op5_6()
    stress_op5_7()
    stress_refs()
    print("ALL OPS STRESS PASSED")
