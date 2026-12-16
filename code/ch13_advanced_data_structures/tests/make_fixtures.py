#!/usr/bin/env python3
"""Fixture generator for the Ch. 13 harness.

Creates tests/<name>*.in (+ .out).  Every official CSES example is a
committed fixture, and every oracle in oracles.py is FIRST self-tested
against the official outputs: if an oracle cannot reproduce an
official example, fixture generation aborts rather than shipping wrong
expectations.

Naming: <sol>_official.in/.out  (official / hand-made example),
        <sol>_g<k>.in/.out      (random generated case, seeded).
The runner keys everything by SOLUTION name.
"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oracles as orc

HERE = os.path.dirname(os.path.abspath(__file__))
SEED = 20261216  # reproducible fixtures


def w(name, content):
    with open(os.path.join(HERE, name), "w") as f:
        f.write(content)


def die(msg):
    print(f"ABORT: {msg}")
    sys.exit(1)


def expect(cond, msg):
    if not cond:
        die(msg)


def lines_out(vals):
    return "".join(str(v) + "\n" for v in vals)


# ======================================================================
# 1. Self-test every oracle against the OFFICIAL CSES examples.
# ======================================================================
expect(orc.range_xor(8, [3, 2, 4, 5, 1, 1, 5, 3],
                     [(2, 4), (5, 6), (1, 8), (3, 3)]) == [3, 0, 6, 4],
       "1650 oracle != official")
expect(orc.pizzeria(6, [8, 6, 4, 5, 7, 5],
                    [(2, 2), (1, 5, 1), (2, 2)]) == [5, 4],
       "2206 oracle != official")
expect(orc.hotel(8, [3, 2, 4, 1, 5, 5, 2, 6], [4, 4, 7, 1, 1])
       == [3, 5, 0, 1, 1], "1143 oracle != official")
expect(orc.polynomial(5, [4, 2, 3, 1, 7],
                      [(2, 1, 5), (1, 1, 5), (2, 1, 5)]) == [17, 32],
       "1736 oracle != official")
expect(orc.salary(5, [3, 7, 2, 2, 5],
                  [(2, 2, 3), (1, 3, 6), (2, 2, 3)]) == [3, 2],
       "1144 oracle != official")
expect(orc.subtree_queries(5, [(1, 2), (1, 3), (3, 4), (3, 5)],
                           [4, 2, 5, 2, 1], [(2, 3), (1, 5, 3), (2, 3)])
       == [8, 10], "1137 oracle != official")
expect(orc.path_queries(5, [(1, 2), (1, 3), (3, 4), (3, 5)],
                        [4, 2, 5, 2, 1], [(2, 4), (1, 3, 2), (2, 4)])
       == [11, 8], "1138 oracle != official")
expect(orc.counting_paths(5, [(1, 2), (1, 3), (3, 4), (3, 5)],
                          [(1, 3), (2, 5), (1, 4)]) == [3, 1, 3, 1, 1],
       "1136 oracle != official")
expect(orc.path_queries_ii(5, [(1, 2), (1, 3), (2, 4), (2, 5)],
                           [2, 4, 1, 3, 3],
                           [(2, 3, 5), (1, 2, 2), (2, 3, 5)]) == [4, 3],
       "2134 oracle != official")
expect(orc.range_copies(5, [2, 3, 1, 2, 5],
                        [(3, 1), (2, 1, 1, 5), (2, 2, 1, 5),
                         (1, 2, 2, 5), (2, 1, 1, 5), (2, 2, 1, 5)])
       == [13, 13, 13, 15], "1737 oracle != official")
expect(orc.distinct_substrings("abaa") == 8, "2105 oracle != official")
print("oracles self-tested against all 11 official examples: OK")

# ======================================================================
# 2. Official examples as fixtures.
# ======================================================================
OFFICIAL = {
    "p13_1_range_xor": ("8 4\n3 2 4 5 1 1 5 3\n2 4\n5 6\n1 8\n3 3\n",
                        "3\n0\n6\n4\n"),
    "p13_2_pizzeria": ("6 3\n8 6 4 5 7 5\n2 2\n1 5 1\n2 2\n", "5\n4\n"),
    "p13_3_hotel": ("8 5\n3 2 4 1 5 5 2 6\n4 4 7 1 1\n",
                    "3\n5\n0\n1\n1\n"),
    "p13_4_polynomial": ("5 3\n4 2 3 1 7\n2 1 5\n1 1 5\n2 1 5\n",
                         "17\n32\n"),
    "p13_5_salary": ("5 3\n3 7 2 2 5\n? 2 3\n! 3 6\n? 2 3\n", "3\n2\n"),
    "p13_6_subtree": ("5 3\n4 2 5 2 1\n1 2\n1 3\n3 4\n3 5\n2 3\n1 5 3\n2 3\n",
                      "8\n10\n"),
    "p13_7_path": ("5 3\n4 2 5 2 1\n1 2\n1 3\n3 4\n3 5\n2 4\n1 3 2\n2 4\n",
                   "11\n8\n"),
    "p13_8_counting_paths": ("5 3\n1 2\n1 3\n3 4\n3 5\n1 3\n2 5\n1 4\n",
                             "3 1 3 1 1\n"),
    "p13_9_path_queries_ii":
        ("5 3\n2 4 1 3 3\n1 2\n1 3\n2 4\n2 5\n2 3 5\n1 2 2\n2 3 5\n",
         "4\n3\n"),
    "p13_10_range_copies":
        ("5 6\n2 3 1 2 5\n3 1\n2 1 1 5\n2 2 1 5\n1 2 2 5\n2 1 1 5\n2 2 1 5\n",
         "13\n13\n13\n15\n"),
    "p13_11_distinct_substrings": ("abaa\n", "8\n"),
}
for sol, (inp, out) in OFFICIAL.items():
    w(sol + "_official.in", inp)
    w(sol + "_official.out", out)

# ======================================================================
# 3. Random generated fixtures (seeded; oracle-checked).
# ======================================================================
rng = random.Random(SEED)
NGEN = 5  # generated fixtures per program


def gen_case(fn):
    for _ in range(200):
        inp, out = fn()
        if inp is not None:
            return inp, out
    die("generator kept producing degenerate cases")


# --- p13_1 Range Xor --------------------------------------------------
def g_range_xor():
    n = rng.randint(1, 30)
    a = [rng.randint(0, 2**31 - 1) for _ in range(n)]
    q = rng.randint(1, 10)
    qs = []
    for _ in range(q):
        l = rng.randint(1, n)
        r = rng.randint(l, n)
        qs.append((l, r))
    inp = f"{n} {q}\n" + " ".join(map(str, a)) + "\n"
    inp += "".join(f"{l} {r}\n" for l, r in qs)
    return inp, lines_out(orc.range_xor(n, a, qs))


# --- p13_2 Pizzeria ----------------------------------------------------
def g_pizzeria():
    n = rng.randint(1, 20)
    p = [rng.randint(1, 100) for _ in range(n)]
    q = rng.randint(1, 10)
    qs = []
    for _ in range(q):
        if rng.random() < 0.4:
            qs.append((1, rng.randint(1, n), rng.randint(1, 100)))
        else:
            qs.append((2, rng.randint(1, n)))
    inp = f"{n} {q}\n" + " ".join(map(str, p)) + "\n"
    for op in qs:
        inp += " ".join(map(str, op)) + "\n"
    return inp, lines_out(orc.pizzeria(n, p, qs))


# --- p13_3 Hotel -------------------------------------------------------
def g_hotel():
    n = rng.randint(1, 20)
    h = [rng.randint(0, 50) for _ in range(n)]
    m = rng.randint(1, 15)
    rs = [rng.randint(0, 60) for _ in range(m)]  # incl. r > max (-> 0)
    inp = f"{n} {m}\n" + " ".join(map(str, h)) + "\n" + " ".join(map(str, rs)) + "\n"
    return inp, lines_out(orc.hotel(n, h, rs))


# --- p13_4 Polynomial --------------------------------------------------
def g_polynomial():
    n = rng.randint(1, 25)
    a = [rng.randint(1, 100) for _ in range(n)]
    q = rng.randint(1, 10)
    qs = []
    for _ in range(q):
        l = rng.randint(1, n)
        r = rng.randint(l, n)
        qs.append((rng.randint(1, 2), l, r))
    inp = f"{n} {q}\n" + " ".join(map(str, a)) + "\n"
    inp += "".join(f"{t} {l} {r}\n" for t, l, r in qs)
    return inp, lines_out(orc.polynomial(n, a, qs))


# --- p13_5 Salary ------------------------------------------------------
def g_salary():
    n = rng.randint(1, 20)
    sal = [rng.randint(1, 50) for _ in range(n)]
    q = rng.randint(1, 10)
    qs = []
    for _ in range(q):
        if rng.random() < 0.4:
            qs.append((1, rng.randint(1, n), rng.randint(1, 60)))
        else:
            x = rng.randint(1, 50)
            y = rng.randint(1, 50)
            qs.append((2, min(x, y), max(x, y)))
    inp = f"{n} {q}\n" + " ".join(map(str, sal)) + "\n"
    for t, x, y in qs:
        inp += ("! " if t == 1 else "? ") + f"{x} {y}\n"
    return inp, lines_out(orc.salary(n, sal, qs))


# --- tree-shaped problem helpers ---------------------------------------
def g_subtree():
    n = rng.randint(1, 15)
    edges = orc.random_tree(n, rng)
    vals = [rng.randint(1, 100) for _ in range(n)]
    q = rng.randint(1, 8)
    qs = []
    for _ in range(q):
        if rng.random() < 0.4:
            qs.append((1, rng.randint(1, n), rng.randint(1, 100)))
        else:
            qs.append((2, rng.randint(1, n)))
    inp = f"{n} {q}\n" + " ".join(map(str, vals)) + "\n"
    inp += "".join(f"{u} {v}\n" for u, v in edges)
    inp += "".join(" ".join(map(str, op)) + "\n" for op in qs)
    return inp, lines_out(orc.subtree_queries(n, edges, vals, qs))


def g_path():
    n = rng.randint(1, 15)
    edges = orc.random_tree(n, rng)
    vals = [rng.randint(1, 100) for _ in range(n)]
    q = rng.randint(1, 8)
    qs = []
    for _ in range(q):
        if rng.random() < 0.4:
            qs.append((1, rng.randint(1, n), rng.randint(1, 100)))
        else:
            qs.append((2, rng.randint(1, n)))
    inp = f"{n} {q}\n" + " ".join(map(str, vals)) + "\n"
    inp += "".join(f"{u} {v}\n" for u, v in edges)
    inp += "".join(" ".join(map(str, op)) + "\n" for op in qs)
    return inp, lines_out(orc.path_queries(n, edges, vals, qs))


def g_counting():
    n = rng.randint(1, 15)
    edges = orc.random_tree(n, rng)
    m = rng.randint(1, 8)
    paths = [(rng.randint(1, n), rng.randint(1, n)) for _ in range(m)]
    inp = f"{n} {m}\n" + "".join(f"{u} {v}\n" for u, v in edges)
    inp += "".join(f"{a} {b}\n" for a, b in paths)
    return inp, " ".join(map(str, orc.counting_paths(n, edges, paths))) + "\n"


def g_path_queries_ii():
    n = rng.randint(1, 15)
    edges = orc.random_tree(n, rng)
    vals = [rng.randint(1, 100) for _ in range(n)]
    q = rng.randint(1, 8)
    qs = []
    for _ in range(q):
        if rng.random() < 0.4:
            qs.append((1, rng.randint(1, n), rng.randint(1, 100)))
        else:
            qs.append((2, rng.randint(1, n), rng.randint(1, n)))
    inp = f"{n} {q}\n" + " ".join(map(str, vals)) + "\n"
    inp += "".join(f"{u} {v}\n" for u, v in edges)
    inp += "".join(" ".join(map(str, op)) + "\n" for op in qs)
    return inp, lines_out(orc.path_queries_ii(n, edges, vals, qs))


# --- p13_10 Range Queries and Copies -----------------------------------
def g_range_copies():
    n = rng.randint(1, 15)
    a = [rng.randint(1, 20) for _ in range(n)]
    q = rng.randint(1, 10)
    qs = []
    nver = 1
    for _ in range(q):
        r = rng.random()
        if r < 0.2:
            k = rng.randint(1, nver)
            qs.append((3, k))
            nver += 1
        elif r < 0.6:
            k = rng.randint(1, nver)
            qs.append((1, k, rng.randint(1, n), rng.randint(1, 30)))
        else:
            k = rng.randint(1, nver)
            l = rng.randint(1, n)
            rr = rng.randint(l, n)
            qs.append((2, k, l, rr))
    inp = f"{n} {q}\n" + " ".join(map(str, a)) + "\n"
    for op in qs:
        inp += " ".join(map(str, op)) + "\n"
    return inp, lines_out(orc.range_copies(n, a, qs))


# --- p13_11 Distinct Substrings ----------------------------------------
def g_distinct():
    s = "".join(rng.choice("ab") for _ in range(rng.randint(1, 12)))
    return f"{s}\n", f"{orc.distinct_substrings(s)}\n"


CITED_GENS = [
    ("p13_1_range_xor", g_range_xor),
    ("p13_2_pizzeria", g_pizzeria),
    ("p13_3_hotel", g_hotel),
    ("p13_4_polynomial", g_polynomial),
    ("p13_5_salary", g_salary),
    ("p13_6_subtree", g_subtree),
    ("p13_7_path", g_path),
    ("p13_8_counting_paths", g_counting),
    ("p13_9_path_queries_ii", g_path_queries_ii),
    ("p13_10_range_copies", g_range_copies),
    ("p13_11_distinct_substrings", g_distinct),
]
for sol, gen in CITED_GENS:
    for k in range(NGEN):
        inp, out = gen_case(gen)
        w(f"{sol}_g{k}.in", inp)
        w(f"{sol}_g{k}.out", out)

# ======================================================================
# 4. OP fixtures: hand-made examples (these become the chapter's
# statement examples) + random cases.
# ======================================================================
OP_OFFICIAL = {
    # OP 13.1 max subarray with updates
    "op13_1_max_subarray_updates": (
        "7 6\n3 -2 5 -1 4 -3 2\n2 1 7\n1 2 6\n2 1 7\n2 3 5\n1 5 10\n2 1 7\n",
        "9\n17\n8\n23\n"),
    # OP 13.2 range assign + range sum
    "op13_2_assign_sum": (
        "6 5\n1 2 3 4 5 6\n1 2 4 10\n2 1 6\n1 1 3 0\n2 1 6\n2 2 5\n",
        "42\n21\n15\n"),
    # OP 13.3 sqrt loads: range add + range max
    "op13_3_sqrt_loads": (
        "8 5\n3 1 4 1 5 9 2 6\n1 2 5 3\n2 1 8\n2 3 5\n1 6 6 -10\n2 1 8\n",
        "9\n8\n8\n"),
    # OP 13.4 GCD
    "op13_4_gcd": (
        "6 6\n12 18 24 36 48 60\n2 1 3\n1 2 30\n2 1 3\n2 2 6\n1 3 5\n2 1 6\n",
        "6\n6\n6\n1\n"),
    # OP 13.5 persistent append
    "op13_5_persistent_append": (
        "4 7\n5 3 8 1\n2 1 1 4\n3 1 7\n2 2 2 5\n1 2 3 100\n2 3 3 5\n3 3 2\n2 4 1 6\n",
        "17\n19\n108\n118\n"),
    # OP 13.6 merge sort tree counts
    "op13_6_mergesort_tree": (
        "8 4\n4 1 7 2 8 3 5 6\n2 1 8 5\n2 3 6 3\n2 2 7 100\n2 1 4 0\n",
        "5\n2\n6\n0\n"),
    # OP 13.7 longest repeated substring
    "op13_7_longest_repeat": ("banana\n", "3\n"),
}
# cross-check every hand-made example against its oracle
expect(orc.max_subarray(7, [3, -2, 5, -1, 4, -3, 2],
                        [(2, 1, 7), (1, 2, 6), (2, 1, 7), (2, 3, 5),
                         (1, 5, 10), (2, 1, 7)]) == [9, 17, 8, 23],
       "OP 13.1 example mismatch")
expect(orc.assign_sum(6, [1, 2, 3, 4, 5, 6],
                      [(1, 2, 4, 10), (2, 1, 6), (1, 1, 3, 0),
                       (2, 1, 6), (2, 2, 5)]) == [42, 21, 15],
       "OP 13.2 example mismatch")
expect(orc.sqrt_loads(8, [3, 1, 4, 1, 5, 9, 2, 6],
                      [(1, 2, 5, 3), (2, 1, 8), (2, 3, 5),
                       (1, 6, 6, -10), (2, 1, 8)]) == [9, 8, 8],
       "OP 13.3 example mismatch")
expect(orc.gcd_queries(6, [12, 18, 24, 36, 48, 60],
                       [(2, 1, 3), (1, 2, 30), (2, 1, 3), (2, 2, 6),
                        (1, 3, 5), (2, 1, 6)]) == [6, 6, 6, 1],
       "OP 13.4 example mismatch")
expect(orc.persistent_append(4, [5, 3, 8, 1],
                             [(2, 1, 1, 4), (3, 1, 7), (2, 2, 2, 5),
                              (1, 2, 3, 100), (2, 3, 3, 5), (3, 3, 2),
                              (2, 4, 1, 6)]) == [17, 19, 108, 118],
       "OP 13.5 example mismatch")
expect(orc.count_le(8, [4, 1, 7, 2, 8, 3, 5, 6],
                    [(1, 8, 5), (3, 6, 3), (2, 7, 100), (1, 4, 0)])
       == [5, 2, 6, 0], "OP 13.6 example mismatch")
expect(orc.longest_repeat("banana") == 3, "OP 13.7 example mismatch")
for sol, (inp, out) in OP_OFFICIAL.items():
    w(sol + "_official.in", inp)
    w(sol + "_official.out", out)
# extra hand-made cases for OP 13.7
w("op13_7_longest_repeat_official2.in", "abab\n")
w("op13_7_longest_repeat_official2.out", "2\n")
w("op13_7_longest_repeat_official3.in", "abcabc\n")
w("op13_7_longest_repeat_official3.out", "3\n")


# --- OP random cases ---------------------------------------------------
def g_max_subarray():
    n = rng.randint(1, 20)
    p = [rng.randint(-10, 10) for _ in range(n)]
    q = rng.randint(1, 8)
    qs = []
    for _ in range(q):
        if rng.random() < 0.4:
            qs.append((1, rng.randint(1, n), rng.randint(-10, 10)))
        else:
            a = rng.randint(1, n)
            b = rng.randint(a, n)
            qs.append((2, a, b))
    inp = f"{n} {q}\n" + " ".join(map(str, p)) + "\n"
    inp += "".join(" ".join(map(str, op)) + "\n" for op in qs)
    return inp, lines_out(orc.max_subarray(n, p, qs))


def g_assign_sum():
    n = rng.randint(1, 20)
    w_ = [rng.randint(1, 20) for _ in range(n)]
    q = rng.randint(1, 8)
    qs = []
    for _ in range(q):
        a = rng.randint(1, n)
        b = rng.randint(a, n)
        if rng.random() < 0.5:
            qs.append((1, a, b, rng.randint(0, 30)))
        else:
            qs.append((2, a, b))
    inp = f"{n} {q}\n" + " ".join(map(str, w_)) + "\n"
    inp += "".join(" ".join(map(str, op)) + "\n" for op in qs)
    return inp, lines_out(orc.assign_sum(n, w_, qs))


def g_sqrt_loads():
    n = rng.randint(1, 25)
    s = [rng.randint(1, 20) for _ in range(n)]
    q = rng.randint(1, 8)
    qs = []
    for _ in range(q):
        a = rng.randint(1, n)
        b = rng.randint(a, n)
        if rng.random() < 0.5:
            qs.append((1, a, b, rng.randint(-5, 5)))
        else:
            qs.append((2, a, b))
    inp = f"{n} {q}\n" + " ".join(map(str, s)) + "\n"
    inp += "".join(" ".join(map(str, op)) + "\n" for op in qs)
    return inp, lines_out(orc.sqrt_loads(n, s, qs))


def g_gcd():
    n = rng.randint(1, 20)
    a = [rng.randint(1, 200) for _ in range(n)]
    q = rng.randint(1, 8)
    qs = []
    for _ in range(q):
        if rng.random() < 0.4:
            qs.append((1, rng.randint(1, n), rng.randint(1, 200)))
        else:
            l = rng.randint(1, n)
            r = rng.randint(l, n)
            qs.append((2, l, r))
    inp = f"{n} {q}\n" + " ".join(map(str, a)) + "\n"
    inp += "".join(" ".join(map(str, op)) + "\n" for op in qs)
    return inp, lines_out(orc.gcd_queries(n, a, qs))


def g_persistent_append():
    n = rng.randint(1, 10)
    a = [rng.randint(1, 20) for _ in range(n)]
    q = rng.randint(1, 10)
    qs = []
    nver = 1
    for _ in range(q):
        r = rng.random()
        if r < 0.25:
            k = rng.randint(1, nver)
            qs.append((3, k, rng.randint(1, 30)))
            nver += 1
        elif r < 0.55:
            k = rng.randint(1, nver)
            qs.append((1, k, rng.randint(1, n), rng.randint(1, 30)))
            nver += 1
        else:
            k = rng.randint(1, nver)
            l = rng.randint(1, n)
            rr = rng.randint(l, n)
            qs.append((2, k, l, rr))
    inp = f"{n} {q}\n" + " ".join(map(str, a)) + "\n"
    inp += "".join(" ".join(map(str, op)) + "\n" for op in qs)
    return inp, lines_out(orc.persistent_append(n, a, qs))


def g_count_le():
    n = rng.randint(1, 20)
    a = [rng.randint(1, 30) for _ in range(n)]
    q = rng.randint(1, 8)
    qs = []
    for _ in range(q):
        l = rng.randint(1, n)
        r = rng.randint(l, n)
        qs.append((l, r, rng.randint(0, 35)))
    inp = f"{n} {q}\n" + " ".join(map(str, a)) + "\n"
    inp += "".join(f"2 {l} {r} {v}\n" for l, r, v in qs)
    return inp, lines_out(orc.count_le(n, a, qs))


def g_longest_repeat():
    s = "".join(rng.choice("ab") for _ in range(rng.randint(1, 14)))
    return f"{s}\n", f"{orc.longest_repeat(s)}\n"


OP_GENS = [
    ("op13_1_max_subarray_updates", g_max_subarray),
    ("op13_2_assign_sum", g_assign_sum),
    ("op13_3_sqrt_loads", g_sqrt_loads),
    ("op13_4_gcd", g_gcd),
    ("op13_5_persistent_append", g_persistent_append),
    ("op13_6_mergesort_tree", g_count_le),
    ("op13_7_longest_repeat", g_longest_repeat),
]
for sol, gen in OP_GENS:
    for k in range(NGEN):
        inp, out = gen_case(gen)
        w(f"{sol}_g{k}.in", inp)
        w(f"{sol}_g{k}.out", out)

# ======================================================================
# 5. Reference-component fixtures.
# ======================================================================
def g_ref_point_range():
    n = rng.randint(1, 20)
    a = [rng.randint(1, 50) for _ in range(n)]
    q = rng.randint(1, 8)
    qs = []
    for _ in range(q):
        if rng.random() < 0.4:
            qs.append((1, rng.randint(1, n), rng.randint(1, 50)))
        else:
            l = rng.randint(1, n)
            r = rng.randint(l, n)
            qs.append((2, l, r))
    inp = f"{n} {q}\n" + " ".join(map(str, a)) + "\n"
    inp += "".join(" ".join(map(str, op)) + "\n" for op in qs)
    return inp, lines_out(orc.ref_point_range(n, a, qs))


def g_ref_add_sum():
    n = rng.randint(1, 20)
    a = [rng.randint(1, 20) for _ in range(n)]
    q = rng.randint(1, 8)
    qs = []
    for _ in range(q):
        l = rng.randint(1, n)
        r = rng.randint(l, n)
        if rng.random() < 0.5:
            qs.append((1, l, r, rng.randint(-5, 5)))
        else:
            qs.append((2, l, r))
    inp = f"{n} {q}\n" + " ".join(map(str, a)) + "\n"
    inp += "".join(" ".join(map(str, op)) + "\n" for op in qs)
    return inp, lines_out(orc.ref_add_sum(n, a, qs))


REF_GENS = [
    ("ref_segtree", g_ref_point_range),
    ("ref_lazy", g_ref_add_sum),
    ("ref_euler_fenwick", g_subtree),
]
for sol, gen in REF_GENS:
    for k in range(4):
        inp, out = gen_case(gen)
        w(f"{sol}_g{k}.in", inp)
        w(f"{sol}_g{k}.out", out)

print("fixtures written.")