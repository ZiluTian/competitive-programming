#!/usr/bin/env python3
"""Scale + boundary stress: every OP at its stated maximum scale and on
exact integer boundaries (LLONG_MIN/MAX, 2^63, 10^36 products).  This is
the suite that catches what small random instances cannot: an accumulator
that is fine at n=80 and overflows at n=200000, a comparator that never
sees a tie at small ranges, a bracket string that never nests 50000 deep.

Seed 232323 (scales stress).  Fewer iterations than stress_ops.py — each
instance here is big.  Usage: python3 stress_scales.py [rounds]
(default 3)
"""
import os
import random
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "tests"))
from stress_lib import build, run, dump_failure  # noqa: E402
import oracles as orc  # noqa: E402

ROUNDS = int(sys.argv[1]) if len(sys.argv) > 1 else 3
rng = random.Random(232323)  # scales stress seed
LL_MIN, LL_MAX = -(2**63), 2**63 - 1


def sp(*xs):
    return " ".join(str(x) for x in xs)


def scale_op2_1():
    """n = 2*10^5, values +/-10^9: sum reaches 2*10^14 — needs int64."""
    exe = build("op2_1_read_until_eof")
    for rd in range(ROUNDS):
        n = 200000
        vals = [rng.randint(-10**9, 10**9) for _ in range(n)]
        inp = sp(*vals) + "\n"
        want = sp(*orc.eof_stats(vals)) + "\n"
        got = run(exe, inp)
        if got != want:
            dump_failure(f"op2_1_scale{rd}", inp[:200] + "...", got, want)
        # boundary round: every value LL_MIN or LL_MAX alternating
        vals = [LL_MIN if i % 2 == 0 else LL_MAX for i in range(n)]
        inp = sp(*vals) + "\n"
        want = sp(*orc.eof_stats(vals)) + "\n"
        got = run(exe, inp)
        if got != want:
            dump_failure(f"op2_1_bounds{rd}", "", got, want)
    print(f"op2_1 scale OK ({ROUNDS} rounds x 2 instances, n=2*10^5)")


def scale_op2_2():
    """n = 2*10^5 with an adversarial tie at the very top: two values share
    the maximum count exactly; the smaller one must win (n even, so the
    counts are exactly equal)."""
    exe = build("op2_2_frequency_counter")
    for rd in range(ROUNDS):
        n = 200000
        big = rng.randint(2, 10**6)
        small = big - 1
        vals = [big] * (n // 2) + [small] * (n - n // 2)
        # exact tie: n//2 each -> oracle's winner is min(big, small) = small
        v, c = orc.freq_best(vals)
        if v != small or c != n // 2:
            sys.exit(f"scale_op2_2 construction broken: oracle says "
                     f"{v} {c}")
        inp = f"{n}\n{sp(*vals)}\n"
        want = f"{small} {n // 2}\n"
        got = run(exe, inp)
        if got != want:
            dump_failure(f"op2_2_scale{rd}", "", got, want)
    print(f"op2_2 scale OK ({ROUNDS} rounds, n=2*10^5, adversarial tie)")


def scale_op2_3():
    """q = 2*10^5: random 64-bit products (almost all OVERFLOWS) plus the
    four exact int64 boundaries every round."""
    exe = build("op2_3_overflow_tripwire")
    boundary_rows = [
        (LL_MAX, 1, 0),      # LL_MAX*1 = LL_MAX                       FITS
        (LL_MAX, 1, 1),      # LL_MAX+1 = 2^63                         OVERFLOWS
        (LL_MIN, 1, 0),      # LL_MIN                                   FITS
        (LL_MIN, 1, -1),     # LL_MIN-1                                 OVERFLOWS
        (2**62, 2, 0),       # 2^63                                     OVERFLOWS
        (2**62 - 1, 2, 1),   # 2^63-1                                   FITS
        (-(2**62), 2, 0),    # -2^63 = LL_MIN                            FITS
        (-(2**62), 2, -1),   # -2^63-1                                  OVERFLOWS
        (10**9, 10**9, 0),   # 10^18                                    FITS
        (10**9 + 1, 10**9, 0),  # past 10^18, still fits                FITS
        (4 * 10**9, 4 * 10**9, 0),  # 1.6*10^19                         OVERFLOWS
        (0, 0, LL_MIN),      # exact LL_MIN via c                       FITS
    ]
    for rd in range(ROUNDS):
        rows = list(boundary_rows)
        q = 200000 - len(rows)
        rows += [(rng.randint(LL_MIN, LL_MAX), rng.randint(LL_MIN, LL_MAX),
                  rng.randint(LL_MIN, LL_MAX)) for _ in range(q)]
        inp = f"{len(rows)}\n" + "\n".join(sp(a, b, c)
                                           for a, b, c in rows) + "\n"
        want = "\n".join(orc.tripwire(a, b, c) for a, b, c in rows) + "\n"
        got = run(exe, inp)
        if got != want:
            dump_failure(f"op2_3_scale{rd}", inp[:300] + "...", got, want)
    print(f"op2_3 scale OK ({ROUNDS} rounds x 2*10^5 queries incl. 12 "
          f"boundary rows)")


def scale_op2_4():
    """n = 2*10^5, k = 10^5, scores from {0,1,2,3}: every kept slot is a
    tie — the comparator's name rule and the eviction loop are all that
    stand between this and a wrong leaderboard."""
    exe = build("op2_4_heap_top_k")
    names = [f"p{i:06d}" for i in range(2000)]
    for rd in range(ROUNDS):
        n = 200000
        k = 100000
        recs = [(rng.choice(names), rng.randint(0, 3)) for _ in range(n)]
        inp = f"{n} {k}\n" + "\n".join(f"{nm} {sc}" for nm, sc in recs) + "\n"
        want = orc.topk(recs, k) + "\n"
        got = run(exe, inp)
        if got != want:
            dump_failure(f"op2_4_scale{rd}", "", got, want)
    print(f"op2_4 scale OK ({ROUNDS} rounds, n=2*10^5 k=10^5, score range 4)")


def scale_op2_5():
    """n = 10^5 universe, m = 200 sets of 1000-5000 elements each (total
    between 2*10^5 and 10^6, always within the stated bound), q = 10^5
    queries — the stated maximum of the problem.  NOTE: exactly m set
    lines are written; a generator that writes MORE lines than m declares
    makes the program parse set rows as queries and read out-of-bounds
    indices (this script's first version did exactly that and died of
    SIGSEGV — the program was right, the generator was wrong)."""
    exe = build("op2_5_bitset_algebra")
    n, m, q = 100000, 200, 100000
    sets = []
    lines = [f"{n} {m} {q}"]
    for _ in range(m):                     # exactly m sets, never more
        s = set(rng.sample(range(n), rng.randint(1000, 5000)))
        sets.append(s)
        els = sorted(s)
        lines.append(str(len(els)) +
                     ("".join(f" {x}" for x in els) if els else ""))
    queries = []
    for _ in range(q):
        op = rng.choice(["cnt", "inter", "uni", "diff", "test"])
        i = rng.randrange(m)
        if op == "cnt":
            queries.append((op, (i,)))
            lines.append(f"cnt {i}")
        elif op == "test":
            x = rng.randrange(n)
            queries.append((op, (i, x)))
            lines.append(f"test {i} {x}")
        else:
            j = rng.randrange(m)
            queries.append((op, (i, j)))
            lines.append(f"{op} {i} {j}")
    inp = "\n".join(lines) + "\n"
    want = "\n".join(orc.bitset_answer(op, sets, args)
                     for op, args in queries) + "\n"
    t0 = time.time()
    got = run(exe, inp)
    dt = time.time() - t0
    if got != want:
        dump_failure("op2_5_scale", "", got, want)
    print(f"op2_5 scale OK (n=10^5 m=200 q=10^5; C++ run took {dt:.2f}s)")

def scale_op2_6():
    """Depth 5*10^4 nesting, 10^5-char random strings, and a 10^5-char
    wall of openers (unclosed at the end)."""
    exe = build("op2_6_bracket_balance")
    for rd in range(ROUNDS):
        deep = "([{" * 16666 + "}])" * 16666   # depth 3*16666 = 49998
        want_deep = orc.bracket_balance(deep)
        got = run(exe, deep + "\n")
        if got != want_deep + "\n":
            dump_failure(f"op2_6_deep{rd}", "", got, want_deep)
        if want_deep != "YES 49998":
            sys.exit(f"op2_6 depth construction changed: {want_deep}")
        rnd = "".join(rng.choice("()[]{}") for _ in range(100000))
        got = run(exe, rnd + "\n")
        if got != orc.bracket_balance(rnd) + "\n":
            dump_failure(f"op2_6_rand{rd}", "", got, orc.bracket_balance(rnd))
        wall = "(" * 100000
        got = run(exe, wall + "\n")
        if got != "NO\n":
            dump_failure(f"op2_6_wall{rd}", "", got, "NO\n")
    print(f"op2_6 scale OK ({ROUNDS} rounds: depth 49998, 10^5 random, "
          f"10^5 wall)")


if __name__ == "__main__":
    scale_op2_1()
    scale_op2_2()
    scale_op2_3()
    scale_op2_4()
    scale_op2_5()
    scale_op2_6()
    print("ALL SCALES STRESS PASSED")