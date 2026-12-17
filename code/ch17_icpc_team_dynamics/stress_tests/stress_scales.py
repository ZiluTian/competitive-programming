#!/usr/bin/env python3
"""Scale stress: OP 17.1 at its stated maximum (k = 300 submissions, the
longest legal chronological log), three rounds each, seed 171818.  Every
run is checked against the oracle AND timed — the colophon's "max-scale
timing" claim is a captured number from this script.

Cases per round:
  random   — minutes 1..300 all used (strictly increasing by necessity),
             random problems, 50% AC
  worst    — the max fixture's shape: 299 WAs on A then the AC at 300
             (the penalty ceiling 6,280)
  spread   — 26 problems round-robin, every submission a WA except one AC
             per letter late in the log (26 solves, big per-problem WA
             counts)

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
rng = random.Random(171818)  # scales stress seed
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


def render(subs):
    return f"{len(subs)}\n" + "".join(f"{x} {m} {v}\n" for x, m, v in subs)


def main():
    exe = build("op17_1_penalty")
    for rd in range(ROUNDS):
        # random: minutes 1..300 in order, random problems/verdicts
        random_subs = [(rng.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ"), m,
                        "AC" if rng.random() < 0.5 else "WA")
                       for m in range(1, 301)]
        # worst: the penalty ceiling
        worst_subs = [("A", m, "WA") for m in range(1, 300)] + \
                     [("A", 300, "AC")]
        # spread: 26 letters round-robin over minutes 1..300; the last
        # 26 minutes are the ACs (one per letter), the rest WAs
        spread_subs = []
        for i, m in enumerate(range(1, 275)):
            spread_subs.append((chr(ord('A') + i % 26), m, "WA"))
        for i in range(26):
            spread_subs.append((chr(ord('A') + i), 275 + i, "AC"))
        for name, subs in [("random", random_subs), ("worst", worst_subs),
                           ("spread", spread_subs)]:
            inp = render(subs)
            want = orc.format_replay(subs)
            got, dt = timed_run(exe, inp)
            if got != want:
                dump_failure(f"op17_1_scale_{name}_rd{rd}", inp, got, want)
    print(f"op17_1 OK at scale ({ROUNDS} rounds x 3 cases, k = 300)")
    print(f"slowest max-scale run: {slowest[0]:.3f} s ({slowest[1]})")


if __name__ == "__main__":
    main()
