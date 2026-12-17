#!/usr/bin/env python3
"""Scale stress: OP 18.1 at its stated maximum (n = 26 problems, the
full contest roster; T up to 300, the five-hour clock), three rounds
each, seed 181919.  Every run is checked against the binary-search
prefix oracle AND timed — the colophon's "max-scale timing" claim is a
captured number from this script.  Optimality at n = 26 is checked with
the exchange bound (sum of the k cheapest vs the plan), the cheap
mechanism of tests/make_fixtures.py.

Cases per round:
  random_wide — 26 random ids, costs 1..300, T random
  random_narrow — costs 1..20 (ties and tight budgets everywhere)
  triangular — the max fixture's shape: costs 1..26 shuffled, T = 300
               (the plan count must be 24: 24*25/2 = 300 == T, and
               25*26/2 = 325 > T)

Usage: python3 stress_scales.py [rounds]   (default 3)
"""
import os
import random
import subprocess
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "tests"))
from stress_lib import build, dump_failure  # noqa: E402
import oracles as orc  # noqa: E402

ROUNDS = int(sys.argv[1]) if len(sys.argv) > 1 else 3
rng = random.Random(181919)  # scales stress seed
slowest = (0.0, "")


def timed_run(exe, inp):
    global slowest
    t0 = time.perf_counter()
    r = subprocess.run([exe], input=inp, capture_output=True, text=True,
                       timeout=120)
    dt = time.perf_counter() - t0
    if r.returncode != 0:
        sys.exit(f"{exe} exited {r.returncode}\nstderr: {r.stderr}")
    if dt > slowest[0]:
        slowest = (dt, os.path.basename(exe))
    return r.stdout, dt


def check_optimality(problems, T, plan):
    """Exchange bound: sum(k cheapest) <= T < sum(k+1 cheapest)."""
    costs = sorted(c for _, c in problems)
    return (sum(costs[:plan]) <= T
            and (plan == len(costs) or sum(costs[:plan + 1]) > T))


def main():
    exe = build("op18_1_pacing")
    for rd in range(ROUNDS):
        ids = [chr(ord('A') + i) for i in range(26)]
        rng.shuffle(ids)
        cases = [
            ("random_wide", [(x, rng.randint(1, 300)) for x in ids],
             rng.randint(0, 300)),
            ("random_narrow", [(x, rng.randint(1, 20)) for x in ids],
             rng.randint(0, 300)),
            ("triangular", [(x, c) for x, c in zip(ids, range(1, 27))], 300),
        ]
        for name, problems, T in cases:
            inp = f"26 {T}\n" + "".join(f"{i} {c}\n" for i, c in problems)
            want = orc.format_plan(problems, T)
            got, dt = timed_run(exe, inp)
            if got != want:
                dump_failure(f"op18_1_scale_{name}_rd{rd}", inp, got, want)
            plan = int(got.split("plan: ")[1].split("\n")[0])
            if not check_optimality(problems, T, plan):
                dump_failure(f"op18_1_scale_optimality_{name}_rd{rd}", inp,
                             f"plan: {plan}", "exchange bound violated")
            if name == "triangular" and plan != 24:
                dump_failure(f"op18_1_triangular_rd{rd}", inp,
                             f"plan: {plan}", "plan: 24 (300 == T)")
    print(f"op18_1 OK at scale ({ROUNDS} rounds x 3 cases, n = 26)")
    print(f"slowest max-scale run: {slowest[0]:.3f} s ({slowest[1]})")


if __name__ == "__main__":
    main()
