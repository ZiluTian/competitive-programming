#!/usr/bin/env python3
"""Stress test: the six original problems against independent oracles
(tests/oracles.py), plus the three reference components and the template
smoke test (fixed outputs, re-checked against their committed fixtures).

op2_1 read until EOF    : Python len/sum/max/min
op2_2 frequency counter : collections.Counter + (count, -value) ordering
op2_3 overflow tripwire : Python big-int arithmetic + range test
op2_4 heap top-k        : plain sort by (-score, name)
op2_5 bitset algebra    : Python set operations
op2_6 bracket balance   : adjacent-pair stripping + interval containment
                          (no stack — the C++ uses one)

Seed 212121 (ops stress).  Usage: python3 stress_ops.py [iterations]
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
rng = random.Random(212121)  # ops stress seed


def sp(*xs):
    return " ".join(str(x) for x in xs)


# ------------------------------------------------------------------
def stress_op2_1():
    exe = build("op2_1_read_until_eof")
    for it in range(ITERS):
        n = rng.randint(1, 80)
        vals = [rng.randint(-10**9, 10**9) for _ in range(n)]
        inp = sp(*vals) + "\n"          # whitespace layout is irrelevant
        want = sp(*orc.eof_stats(vals)) + "\n"
        got = run(exe, inp)
        if got != want:
            dump_failure(f"op2_1_it{it}", inp, got, want)
    print(f"op2_1 OK ({ITERS} iters)")


def stress_op2_2():
    exe = build("op2_2_frequency_counter")
    for it in range(ITERS):
        n = rng.randint(1, 80)
        # values from a SMALL range: ties are the point of this problem
        vals = [rng.randint(1, 12) for _ in range(n)]
        inp = f"{n}\n{sp(*vals)}\n"
        v, c = orc.freq_best(vals)
        want = f"{v} {c}\n"
        got = run(exe, inp)
        if got != want:
            dump_failure(f"op2_2_it{it}", inp, got, want)
    print(f"op2_2 OK ({ITERS} iters)")


def stress_op2_3():
    exe = build("op2_3_overflow_tripwire")
    for it in range(ITERS):
        q = rng.randint(1, 20)
        rows = [(rng.randint(-10**18, 10**18), rng.randint(-10**18, 10**18),
                 rng.randint(-10**18, 10**18)) for _ in range(q)]
        inp = f"{q}\n" + "\n".join(sp(a, b, c) for a, b, c in rows) + "\n"
        want = "\n".join(orc.tripwire(a, b, c) for a, b, c in rows) + "\n"
        got = run(exe, inp)
        if got != want:
            dump_failure(f"op2_3_it{it}", inp, got, want)
    print(f"op2_3 OK ({ITERS} iters)")


def stress_op2_4():
    exe = build("op2_4_heap_top_k")
    names = ["alice", "bob", "carol", "dave", "eve", "fran"]
    for it in range(ITERS):
        n = rng.randint(1, 60)
        k = rng.randint(1, n)
        # small score range + small name pool: comparator ties galore
        recs = [(rng.choice(names), rng.randint(0, 6)) for _ in range(n)]
        inp = f"{n} {k}\n" + "\n".join(f"{nm} {sc}" for nm, sc in recs) + "\n"
        want = orc.topk(recs, k) + "\n"
        got = run(exe, inp)
        if got != want:
            dump_failure(f"op2_4_it{it}", inp, got, want)
    print(f"op2_4 OK ({ITERS} iters)")


def stress_op2_5():
    exe = build("op2_5_bitset_algebra")
    for it in range(ITERS):
        n = rng.randint(1, 40)
        m = rng.randint(1, 6)
        q = rng.randint(1, 20)
        sets = [set(rng.sample(range(n), rng.randint(0, n))) for _ in range(m)]
        lines = [f"{n} {m} {q}"]
        for s in sets:
            els = sorted(s)
            lines.append(f"{len(els)}" + ("".join(" " + str(x) for x in els)
                                          if els else ""))
        queries = []
        for _ in range(q):
            op = rng.choice(["cnt", "inter", "uni", "diff", "test"])
            i = rng.randrange(m)
            if op == "cnt":
                queries.append(("cnt", (i,)))
                lines.append(f"cnt {i}")
            elif op == "test":
                x = rng.randrange(n)          # ONE draw, used in both places
                queries.append(("test", (i, x)))
                lines.append(f"test {i} {x}")
            else:
                j = rng.randrange(m)
                queries.append((op, (i, j)))
                lines.append(f"{op} {i} {j}")
        inp = "\n".join(lines) + "\n"
        want = "\n".join(orc.bitset_answer(op, sets, args)
                         for op, args in queries) + "\n"
        got = run(exe, inp)
        if got != want:
            dump_failure(f"op2_5_it{it}", inp, got, want)
    print(f"op2_5 OK ({ITERS} iters)")


def stress_op2_6():
    exe = build("op2_6_bracket_balance")
    alphabet = "()[]{}"
    for it in range(ITERS):
        r = rng.random()
        if r < 0.15:
            s = ""                                   # empty line: valid
        elif r < 0.5:
            # random string over the 6 brackets: mostly unbalanced
            s = "".join(rng.choice(alphabet)
                        for _ in range(rng.randint(1, 40)))
        else:
            # balanced-by-construction: random well-nested string
            s = ""
            openers = "([{"
            close_for = {"(": ")", "[": "]", "{": "}"}
            stack = []
            for _ in range(rng.randint(1, 20)):
                if stack and rng.random() < 0.5:
                    s += close_for[stack.pop()]
                else:
                    o = rng.choice(openers)
                    s += o
                    stack.append(o)
            while stack:
                s += close_for[stack.pop()]
        inp = s + "\n"
        want = orc.bracket_balance(s) + "\n"
        got = run(exe, inp)
        if got != want:
            dump_failure(f"op2_6_it{it}", inp, got, want)
    print(f"op2_6 OK ({ITERS} iters)")


def stress_refs():
    """The fixed-output components: run each on its committed fixture input
    and compare to its committed fixture output."""
    tests = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "..", "tests")
    for name in ("ref_stl_demo", "ref_io_demo", "ref_overflow_demo",
                 "template_smoke"):
        exe = build(name)
        fx_in = os.path.join(tests, name + "_demo.in")
        fx_out = os.path.join(tests, name + "_demo.out")
        with open(fx_in) as f:
            inp = f.read()
        with open(fx_out) as f:
            want = f.read()
        got = run(exe, inp)
        if got != want:
            dump_failure(name, inp, got, want)
            return
        print(f"{name} OK")


if __name__ == "__main__":
    stress_op2_1()
    stress_op2_2()
    stress_op2_3()
    stress_op2_4()
    stress_op2_5()
    stress_op2_6()
    stress_refs()
    print("ALL OPS STRESS PASSED")