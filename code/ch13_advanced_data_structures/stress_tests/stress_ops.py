#!/usr/bin/env python3
"""Stress test: the seven OP solutions and three reference components
against the brute-force oracles in tests/oracles.py.

op13_1 max subarray w/ updates : Kadane on the slice
op13_2 assign + sum            : naive array
op13_3 sqrt loads              : naive array
op13_4 GCD queries             : naive gcd sweep
op13_5 persistent append       : explicit version list with deep copies
op13_6 count <= v in range     : naive count
op13_7 longest repeat          : Counter over all substrings
ref_segtree / ref_lazy         : naive array simulation
ref_euler_fenwick              : ancestor-walk subtree sums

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
rng = random.Random(313131)


def stress_op13_1():
    exe = build("op13_1_max_subarray_updates")
    for it in range(ITERS):
        n = rng.randint(1, 200)
        p = [rng.randint(-10**6, 10**6) for _ in range(n)]
        q = rng.randint(1, 200)
        qs = []
        for _ in range(q):
            if rng.random() < 0.4:
                qs.append((1, rng.randint(1, n),
                           rng.randint(-10**6, 10**6)))
            else:
                a = rng.randint(1, n)
                b = rng.randint(a, n)
                qs.append((2, a, b))
        inp = f"{n} {q}\n" + " ".join(map(str, p)) + "\n"
        inp += "".join(" ".join(map(str, op)) + "\n" for op in qs)
        got = run(exe, inp).split()
        want = [str(x) for x in orc.max_subarray(n, p, qs)]
        if got != want:
            dump_failure(f"op13_1_it{it}", inp, " ".join(got),
                         " ".join(want))


def stress_op13_2():
    exe = build("op13_2_assign_sum")
    for it in range(ITERS):
        n = rng.randint(1, 200)
        w = [rng.randint(-10**6, 10**6) for _ in range(n)]
        q = rng.randint(1, 200)
        qs = []
        for _ in range(q):
            a = rng.randint(1, n)
            b = rng.randint(a, n)
            if rng.random() < 0.5:
                qs.append((1, a, b, rng.randint(-10**6, 10**6)))
            else:
                qs.append((2, a, b))
        inp = f"{n} {q}\n" + " ".join(map(str, w)) + "\n"
        inp += "".join(" ".join(map(str, op)) + "\n" for op in qs)
        got = run(exe, inp).split()
        want = [str(x) for x in orc.assign_sum(n, w, qs)]
        if got != want:
            dump_failure(f"op13_2_it{it}", inp, " ".join(got),
                         " ".join(want))


def stress_op13_3():
    exe = build("op13_3_sqrt_loads")
    for it in range(ITERS):
        n = rng.randint(1, 200)
        s = [rng.randint(-10**6, 10**6) for _ in range(n)]
        q = rng.randint(1, 200)
        qs = []
        for _ in range(q):
            a = rng.randint(1, n)
            b = rng.randint(a, n)
            if rng.random() < 0.5:
                qs.append((1, a, b, rng.randint(-10**6, 10**6)))
            else:
                qs.append((2, a, b))
        inp = f"{n} {q}\n" + " ".join(map(str, s)) + "\n"
        inp += "".join(" ".join(map(str, op)) + "\n" for op in qs)
        got = run(exe, inp).split()
        want = [str(x) for x in orc.sqrt_loads(n, s, qs)]
        if got != want:
            dump_failure(f"op13_3_it{it}", inp, " ".join(got),
                         " ".join(want))


def stress_op13_4():
    exe = build("op13_4_gcd")
    for it in range(ITERS):
        n = rng.randint(1, 200)
        a = [rng.randint(1, 10**9) for _ in range(n)]
        q = rng.randint(1, 200)
        qs = []
        for _ in range(q):
            if rng.random() < 0.4:
                qs.append((1, rng.randint(1, n), rng.randint(1, 10**9)))
            else:
                l = rng.randint(1, n)
                r = rng.randint(l, n)
                qs.append((2, l, r))
        inp = f"{n} {q}\n" + " ".join(map(str, a)) + "\n"
        inp += "".join(" ".join(map(str, op)) + "\n" for op in qs)
        got = run(exe, inp).split()
        want = [str(x) for x in orc.gcd_queries(n, a, qs)]
        if got != want:
            dump_failure(f"op13_4_it{it}", inp, " ".join(got),
                         " ".join(want))


def stress_op13_5():
    exe = build("op13_5_persistent_append")
    for it in range(ITERS):
        n = rng.randint(1, 60)
        a = [rng.randint(1, 10**6) for _ in range(n)]
        q = rng.randint(1, 60)
        qs = []
        nver = 1
        for _ in range(q):
            r = rng.random()
            if r < 0.25:
                k = rng.randint(1, nver)
                qs.append((3, k, rng.randint(1, 10**6)))
                nver += 1
            elif r < 0.55:
                k = rng.randint(1, nver)
                qs.append((1, k, rng.randint(1, n),
                           rng.randint(1, 10**6)))
                nver += 1
            else:
                k = rng.randint(1, nver)
                l = rng.randint(1, n)
                rr = rng.randint(l, n)
                qs.append((2, k, l, rr))
        inp = f"{n} {q}\n" + " ".join(map(str, a)) + "\n"
        inp += "".join(" ".join(map(str, op)) + "\n" for op in qs)
        got = run(exe, inp).split()
        want = [str(x) for x in orc.persistent_append(n, a, qs)]
        if got != want:
            dump_failure(f"op13_5_it{it}", inp, " ".join(got),
                         " ".join(want))


def stress_op13_6():
    exe = build("op13_6_mergesort_tree")
    for it in range(ITERS):
        n = rng.randint(1, 200)
        a = [rng.randint(1, 10**6) for _ in range(n)]
        q = rng.randint(1, 200)
        qs = []
        for _ in range(q):
            l = rng.randint(1, n)
            r = rng.randint(l, n)
            qs.append((l, r, rng.randint(0, 2 * 10**6)))
        inp = f"{n} {q}\n" + " ".join(map(str, a)) + "\n"
        inp += "".join(f"2 {l} {r} {v}\n" for l, r, v in qs)
        got = run(exe, inp).split()
        want = [str(x) for x in orc.count_le(n, a, qs)]
        if got != want:
            dump_failure(f"op13_6_it{it}", inp, " ".join(got),
                         " ".join(want))


def stress_op13_7():
    exe = build("op13_7_longest_repeat")
    for it in range(ITERS):
        alpha = rng.choice(["ab", "abc"])
        s = "".join(rng.choice(alpha)
                    for _ in range(rng.randint(1, 60)))
        inp = f"{s}\n"
        got = run(exe, inp).strip()
        want = str(orc.longest_repeat(s))
        if got != want:
            dump_failure(f"op13_7_it{it}", inp, got, want)


def stress_refs():
    # ref_segtree: point set + range max
    exe = build("ref_segtree")
    for it in range(ITERS):
        n = rng.randint(1, 200)
        a = [rng.randint(1, 10**6) for _ in range(n)]
        q = rng.randint(1, 200)
        qs = []
        for _ in range(q):
            if rng.random() < 0.4:
                qs.append((1, rng.randint(1, n), rng.randint(1, 10**6)))
            else:
                l = rng.randint(1, n)
                r = rng.randint(l, n)
                qs.append((2, l, r))
        inp = f"{n} {q}\n" + " ".join(map(str, a)) + "\n"
        inp += "".join(" ".join(map(str, op)) + "\n" for op in qs)
        got = run(exe, inp).split()
        want = [str(x) for x in orc.ref_point_range(n, a, qs)]
        if got != want:
            dump_failure(f"ref_segtree_it{it}", inp, " ".join(got),
                         " ".join(want))
    # ref_lazy: range add + range sum
    exe = build("ref_lazy")
    for it in range(ITERS):
        n = rng.randint(1, 200)
        a = [rng.randint(1, 10**6) for _ in range(n)]
        q = rng.randint(1, 200)
        qs = []
        for _ in range(q):
            l = rng.randint(1, n)
            r = rng.randint(l, n)
            if rng.random() < 0.5:
                qs.append((1, l, r, rng.randint(-10**6, 10**6)))
            else:
                qs.append((2, l, r))
        inp = f"{n} {q}\n" + " ".join(map(str, a)) + "\n"
        inp += "".join(" ".join(map(str, op)) + "\n" for op in qs)
        got = run(exe, inp).split()
        want = [str(x) for x in orc.ref_add_sum(n, a, qs)]
        if got != want:
            dump_failure(f"ref_lazy_it{it}", inp, " ".join(got),
                         " ".join(want))
    # ref_euler_fenwick: subtree sums
    exe = build("ref_euler_fenwick")
    for it in range(ITERS):
        n = rng.randint(1, 60)
        edges = orc.random_tree(n, rng)
        vals = [rng.randint(1, 10**6) for _ in range(n)]
        q = rng.randint(1, 60)
        qs = []
        for _ in range(q):
            if rng.random() < 0.4:
                qs.append((1, rng.randint(1, n), rng.randint(1, 10**6)))
            else:
                qs.append((2, rng.randint(1, n)))
        inp = f"{n} {q}\n" + " ".join(map(str, vals)) + "\n"
        inp += "".join(f"{u} {v}\n" for u, v in edges)
        inp += "".join(" ".join(map(str, op)) + "\n" for op in qs)
        got = run(exe, inp).split()
        want = [str(x) for x in orc.subtree_queries(n, edges, vals, qs)]
        if got != want:
            dump_failure(f"ref_euler_it{it}", inp, " ".join(got),
                         " ".join(want))


if __name__ == "__main__":
    stress_op13_1()
    print("op13_1 ok")
    stress_op13_2()
    print("op13_2 ok")
    stress_op13_3()
    print("op13_3 ok")
    stress_op13_4()
    print("op13_4 ok")
    stress_op13_5()
    print("op13_5 ok")
    stress_op13_6()
    print("op13_6 ok")
    stress_op13_7()
    print("op13_7 ok")
    stress_refs()
    print("refs ok")
    print("ALL OP/REF STRESS TESTS PASSED")