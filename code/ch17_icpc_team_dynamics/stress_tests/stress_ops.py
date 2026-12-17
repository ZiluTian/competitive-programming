#!/usr/bin/env python3
"""Stress test: OP 17.1 against the independent oracle
(tests/oracles.py — group-by-problem with min/filter, no chronological
pass; the C++ makes one chronological pass with per-problem state).

Also runs the committed boundary-case list: the empty log, all-WA logs,
WAs after the first AC, double ACs (the second ignored), interleaved
WA/AC runs, a many-WA solve, and full 26-problem logs.

Every generated log is chronological by construction (minutes are a
sorted sample of distinct minutes), matching the stated input contract.

Seed 171717 (ops stress).  Usage: python3 stress_ops.py [iterations]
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
rng = random.Random(171717)  # ops stress seed


def gen_log(rng, k, max_minute=300):
    """A legal log: k distinct minutes from 1..max_minute, sorted
    (chronological), random problems, random verdicts (40% AC)."""
    minutes = sorted(rng.sample(range(1, max_minute + 1), k))
    subs = [(rng.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ"), m,
             "AC" if rng.random() < 0.4 else "WA") for m in minutes]
    return f"{k}\n" + "".join(f"{x} {m} {v}\n" for x, m, v in subs), subs


def stress():
    exe = build("op17_1_penalty")
    for it in range(ITERS):
        k = rng.randint(0, 60)
        inp, subs = gen_log(rng, k)
        want = orc.format_replay(subs)
        got = run(exe, inp)
        if got != want:
            dump_failure(f"op17_1_it{it}", inp, got, want)
    # boundary cases — each pins one rule of §17.5
    cases = {
        "empty": ("0\n", []),
        "all_wa_one_problem": ("3\nA 10 WA\nA 40 WA\nA 90 WA\n",
                               [("A", 10, "WA"), ("A", 40, "WA"),
                                ("A", 90, "WA")]),
        "wa_after_ac": ("4\nA 10 WA\nA 20 AC\nA 30 WA\nA 40 WA\n",
                        [("A", 10, "WA"), ("A", 20, "AC"), ("A", 30, "WA"),
                         ("A", 40, "WA")]),
        "double_ac": ("2\nA 10 AC\nA 20 AC\n",
                      [("A", 10, "AC"), ("A", 20, "AC")]),
        "interleaved": ("5\nA 10 WA\nA 20 AC\nA 30 WA\nA 40 AC\nA 50 WA\n",
                        [("A", 10, "WA"), ("A", 20, "AC"), ("A", 30, "WA"),
                         ("A", 40, "AC"), ("A", 50, "WA")]),
        "many_wa_solve": ("12\n" + "".join(
            f"A {m} WA\n" for m in range(1, 11)) + "A 110 AC\nA 120 WA\n",
            [("A", m, "WA") for m in range(1, 11)] +
            [("A", 110, "AC"), ("A", 120, "WA")]),
    }
    # all 26 problems, alternating verdicts: letter i appears at minutes
    # i+1 and i+27; even minutes are ACs, so every letter whose two
    # minutes are both odd ends unsolved (13 solved, 13 not)
    full_subs = []
    for i, m in enumerate(range(1, 53)):
        x = chr(ord('A') + i % 26)
        full_subs.append((x, m, "AC" if m % 2 == 0 else "WA"))
    cases["alternating_52"] = (
        f"{len(full_subs)}\n" + "".join(f"{x} {m} {v}\n"
                                        for x, m, v in full_subs),
        full_subs)
    # 26 problems, half solved: odd letters AC-only, even letters WA-only
    half_subs = []
    for i in range(26):
        x = chr(ord('A') + i)
        m = 10 + i * 10
        half_subs.append((x, m, "AC" if i % 2 == 0 else "WA"))
        if i % 2 == 0:
            half_subs.append((x, m + 5, "WA"))  # WA after the AC: ignored
    cases["half_solved"] = (
        f"{len(half_subs)}\n" + "".join(f"{x} {m} {v}\n"
                                        for x, m, v in half_subs),
        half_subs)
    for name, (inp, subs) in cases.items():
        want = orc.format_replay(subs)
        got = run(exe, inp)
        if got != want:
            dump_failure(f"op17_1_boundary_{name}", inp, got, want)
    print(f"op17_1 OK ({ITERS} iters + {len(cases)} boundary cases)")


if __name__ == "__main__":
    stress()
    print(f"stress_ops: OP 17.1 OK, seed 171717, {ITERS} iters")
