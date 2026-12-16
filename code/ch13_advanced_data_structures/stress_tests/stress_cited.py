#!/usr/bin/env python3
"""Stress test: the eleven cited CSES solutions against independent
brute-force oracles (tests/oracles.py).

p13_1  Range Xor            : direct xor over the slice
p13_2  Pizzeria Queries     : linear min over j of (p_j + |j-k|)
p13_3  Hotel Queries        : linear first-fit scan
p13_4  Polynomial Queries   : naive array simulation of the
                              arithmetic-progression update
p13_5  Salary Queries       : linear count over a salary list
p13_6  Subtree Queries      : ancestor-walk subtree membership
p13_7  Path Queries         : parent-walk root-path sum
p13_8  Counting Paths       : per-path node walk
p13_9  Path Queries II      : per-query path walk + max
p13_10 Range Queries & Copies: explicit list-of-arrays with deep copies
p13_11 Distinct Substrings  : set of all substrings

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
rng = random.Random(131313)  # stress seed, different from fixture seed


# ------------------------------------------------------------------
def stress_p13_1():
    exe = build("p13_1_range_xor")
    for it in range(ITERS):
        n = rng.randint(1, 300)
        a = [rng.randint(0, 2**31 - 1) for _ in range(n)]
        q = rng.randint(1, 300)
        qs = []
        for _ in range(q):
            l = rng.randint(1, n)
            r = rng.randint(l, n)
            qs.append((l, r))
        inp = f"{n} {q}\n" + " ".join(map(str, a)) + "\n"
        inp += "".join(f"{l} {r}\n" for l, r in qs)
        got = run(exe, inp).split()
        want = [str(x) for x in orc.range_xor(n, a, qs)]
        if got != want:
            dump_failure(f"p13_1_it{it}", inp, " ".join(got), " ".join(want))


def stress_p13_2():
    exe = build("p13_2_pizzeria")
    for it in range(ITERS):
        n = rng.randint(1, 120)
        p = [rng.randint(1, 10**6) for _ in range(n)]
        q = rng.randint(1, 120)
        qs = []
        for _ in range(q):
            if rng.random() < 0.4:
                qs.append((1, rng.randint(1, n), rng.randint(1, 10**6)))
            else:
                qs.append((2, rng.randint(1, n)))
        inp = f"{n} {q}\n" + " ".join(map(str, p)) + "\n"
        inp += "".join(" ".join(map(str, op)) + "\n" for op in qs)
        got = run(exe, inp).split()
        want = [str(x) for x in orc.pizzeria(n, p, qs)]
        if got != want:
            dump_failure(f"p13_2_it{it}", inp, " ".join(got), " ".join(want))


def stress_p13_3():
    exe = build("p13_3_hotel")
    for it in range(ITERS):
        n = rng.randint(1, 200)
        h = [rng.randint(0, 10**6) for _ in range(n)]
        m = rng.randint(1, 200)
        rs = [rng.randint(0, 2 * 10**6) for _ in range(m)]
        inp = (f"{n} {m}\n" + " ".join(map(str, h)) + "\n"
               + " ".join(map(str, rs)) + "\n")
        got = run(exe, inp).split()
        want = [str(x) for x in orc.hotel(n, h, rs)]
        if got != want:
            dump_failure(f"p13_3_it{it}", inp, " ".join(got), " ".join(want))


def stress_p13_4():
    exe = build("p13_4_polynomial")
    for it in range(ITERS):
        n = rng.randint(1, 200)
        a = [rng.randint(1, 10**6) for _ in range(n)]
        q = rng.randint(1, 200)
        qs = []
        for _ in range(q):
            l = rng.randint(1, n)
            r = rng.randint(l, n)
            qs.append((rng.randint(1, 2), l, r))
        inp = f"{n} {q}\n" + " ".join(map(str, a)) + "\n"
        inp += "".join(f"{t} {l} {r}\n" for t, l, r in qs)
        got = run(exe, inp).split()
        want = [str(x) for x in orc.polynomial(n, a, qs)]
        if got != want:
            dump_failure(f"p13_4_it{it}", inp, " ".join(got), " ".join(want))


def stress_p13_5():
    exe = build("p13_5_salary")
    for it in range(ITERS):
        n = rng.randint(1, 120)
        sal = [rng.randint(1, 10**9) for _ in range(n)]
        q = rng.randint(1, 120)
        qs = []
        for _ in range(q):
            if rng.random() < 0.4:
                qs.append((1, rng.randint(1, n), rng.randint(1, 10**9)))
            else:
                x, y = rng.randint(1, 10**9), rng.randint(1, 10**9)
                qs.append((2, min(x, y), max(x, y)))
        inp = f"{n} {q}\n" + " ".join(map(str, sal)) + "\n"
        for t, x, y in qs:
            inp += ("! " if t == 1 else "? ") + f"{x} {y}\n"
        got = run(exe, inp).split()
        want = [str(x) for x in orc.salary(n, sal, qs)]
        if got != want:
            dump_failure(f"p13_5_it{it}", inp, " ".join(got), " ".join(want))


def stress_p13_6():
    exe = build("p13_6_subtree")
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
            dump_failure(f"p13_6_it{it}", inp, " ".join(got), " ".join(want))


def stress_p13_7():
    exe = build("p13_7_path")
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
        want = [str(x) for x in orc.path_queries(n, edges, vals, qs)]
        if got != want:
            dump_failure(f"p13_7_it{it}", inp, " ".join(got), " ".join(want))


def stress_p13_8():
    exe = build("p13_8_counting_paths")
    for it in range(ITERS):
        n = rng.randint(1, 60)
        edges = orc.random_tree(n, rng)
        m = rng.randint(1, 60)
        paths = [(rng.randint(1, n), rng.randint(1, n))
                 for _ in range(m)]
        inp = f"{n} {m}\n" + "".join(f"{u} {v}\n" for u, v in edges)
        inp += "".join(f"{a} {b}\n" for a, b in paths)
        got = run(exe, inp).split()
        want = [str(x) for x in orc.counting_paths(n, edges, paths)]
        if got != want:
            dump_failure(f"p13_8_it{it}", inp, " ".join(got), " ".join(want))


def stress_p13_9():
    exe = build("p13_9_path_queries_ii")
    for it in range(ITERS):
        n = rng.randint(1, 60)
        edges = orc.random_tree(n, rng)
        vals = [rng.randint(1, 10**9) for _ in range(n)]
        q = rng.randint(1, 60)
        qs = []
        for _ in range(q):
            if rng.random() < 0.4:
                qs.append((1, rng.randint(1, n), rng.randint(1, 10**9)))
            else:
                qs.append((2, rng.randint(1, n), rng.randint(1, n)))
        inp = f"{n} {q}\n" + " ".join(map(str, vals)) + "\n"
        inp += "".join(f"{u} {v}\n" for u, v in edges)
        inp += "".join(" ".join(map(str, op)) + "\n" for op in qs)
        got = run(exe, inp).split()
        want = [str(x) for x in orc.path_queries_ii(n, edges, vals, qs)]
        if got != want:
            dump_failure(f"p13_9_it{it}", inp, " ".join(got), " ".join(want))


def stress_p13_10():
    exe = build("p13_10_range_copies")
    for it in range(ITERS):
        n = rng.randint(1, 120)
        a = [rng.randint(1, 10**6) for _ in range(n)]
        q = rng.randint(1, 120)
        qs = []
        nver = 1
        for _ in range(q):
            r = rng.random()
            if r < 0.25:
                k = rng.randint(1, nver)
                qs.append((3, k))
                nver += 1
            elif r < 0.55:
                k = rng.randint(1, nver)
                qs.append((1, k, rng.randint(1, n), rng.randint(1, 10**6)))
            else:
                k = rng.randint(1, nver)
                l = rng.randint(1, n)
                rr = rng.randint(l, n)
                qs.append((2, k, l, rr))
        inp = f"{n} {q}\n" + " ".join(map(str, a)) + "\n"
        inp += "".join(" ".join(map(str, op)) + "\n" for op in qs)
        got = run(exe, inp).split()
        want = [str(x) for x in orc.range_copies(n, a, qs)]
        if got != want:
            dump_failure(f"p13_10_it{it}", inp, " ".join(got),
                         " ".join(want))


def stress_p13_11():
    exe = build("p13_11_distinct_substrings")
    for it in range(ITERS):
        alpha = rng.choice(["ab", "abc", "abcdefgh"])
        s = "".join(rng.choice(alpha)
                    for _ in range(rng.randint(1, 60)))
        inp = f"{s}\n"
        got = run(exe, inp).strip()
        want = str(orc.distinct_substrings(s))
        if got != want:
            dump_failure(f"p13_11_it{it}", inp, got, want)


if __name__ == "__main__":
    stress_p13_1()
    print("p13_1 ok")
    stress_p13_2()
    print("p13_2 ok")
    stress_p13_3()
    print("p13_3 ok")
    stress_p13_4()
    print("p13_4 ok")
    stress_p13_5()
    print("p13_5 ok")
    stress_p13_6()
    print("p13_6 ok")
    stress_p13_7()
    print("p13_7 ok")
    stress_p13_8()
    print("p13_8 ok")
    stress_p13_9()
    print("p13_9 ok")
    stress_p13_10()
    print("p13_10 ok")
    stress_p13_11()
    print("p13_11 ok")
    print("ALL CITED STRESS TESTS PASSED")