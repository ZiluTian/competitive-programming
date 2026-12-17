#!/usr/bin/env python3
"""Stress test: OP 18.1 against two independent oracles
(tests/oracles.py — the binary-search prefix plan for the full output,
and exhaustive subset enumeration for the optimality of the plan count).

Every random instance is small enough for the enumeration (n <= 12, so
at most 4,096 subsets per instance), which means every iteration checks
BOTH the exact output AND the claim the whole chapter rests on: the greedy
prefix maximizes the number of problems attempted within the clock.

Cost ranges alternate between wide (1..300, ties rare) and narrow
(1..20, ties and tight budgets everywhere), and T spans the full
0..300 including the equality boundary.

Seed 181818 (ops stress).  Usage: python3 stress_ops.py [iterations]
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
rng = random.Random(181818)  # ops stress seed


def gen_problems(rng, n, cost_hi):
    ids = rng.sample([chr(ord('A') + i) for i in range(26)], n)
    rng.shuffle(ids)
    return [(x, rng.randint(1, cost_hi)) for x in ids]


def stress():
    exe = build("op18_1_pacing")
    for it in range(ITERS):
        n = rng.randint(1, 12)
        cost_hi = 20 if it % 2 else 300
        problems = gen_problems(rng, n, cost_hi)
        T = rng.choice([0, 300, rng.randint(0, 300)])
        inp = f"{n} {T}\n" + "".join(f"{i} {c}\n" for i, c in problems)
        want = orc.format_plan(problems, T)
        got = run(exe, inp)
        if got != want:
            dump_failure(f"op18_1_it{it}", inp, got, want)
        # the chapter's claim, checked exhaustively every iteration
        brute = orc.brute_max_count(problems, T)
        hand_plan = int(got.split("plan: ")[1].split("\n")[0])
        if brute != hand_plan:
            dump_failure(f"op18_1_optimality_it{it}", inp,
                         f"plan: {hand_plan}", f"brute optimum: {brute}")
    # boundary cases — each pins one rule of §18.4
    cases = {
        "T_zero": ([("A", 5), ("B", 7)], 0),
        "single_over": ([("A", 6)], 5),
        "equality_tail": ([("A", 30), ("B", 20), ("C", 10)], 60),
        "all_ties": ([("A", 10), ("B", 10), ("C", 10)], 20),
        "one_problem": ([("Z", 300)], 300),
        "cost_above_T": ([("A", 300), ("B", 1)], 5),
    }
    for name, (problems, T) in cases.items():
        inp = f"{len(problems)} {T}\n" + "".join(f"{i} {c}\n"
                                                 for i, c in problems)
        want = orc.format_plan(problems, T)
        got = run(exe, inp)
        if got != want:
            dump_failure(f"op18_1_boundary_{name}", inp, got, want)
        brute = orc.brute_max_count(problems, T)
        hand_plan = int(got.split("plan: ")[1].split("\n")[0])
        if brute != hand_plan:
            dump_failure(f"op18_1_boundary_optimality_{name}", inp,
                         f"plan: {hand_plan}", f"brute optimum: {brute}")
    print(f"op18_1 OK ({ITERS} iters + {len(cases)} boundary cases; "
          f"output AND optimality checked every iteration)")


if __name__ == "__main__":
    stress()
    print(f"stress_ops: OP 18.1 OK, seed 181818, {ITERS} iters")
