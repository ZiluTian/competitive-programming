#!/usr/bin/env python3
"""Scale stress: OP 22.1 at its stated maximum (n = 365 days — the
longest legal season, 53 weeks; L up to 70; d[i] up to 10), three rounds
each, seed 222424.  Every run is checked against the max-heap oracle AND
timed — the colophon's "max-scale timing" claim is a captured number
from this script.

Cases per round:
  max_load    — n = 365, every day at the max count (10), L = 0: every
                week is over threshold, the heaviest rest load (the
                bound regime of the header's bound check)
  random_fill — n = 365, random counts and a random L: the general case
  sparse      — n = 365, mostly zeros with a few busy days, L high:
                few rests, the sustainable-routine regime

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
rng = random.Random(222424)  # scales stress seed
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


def render(n, L, d):
    return f"{n} {L}\n" + " ".join(map(str, d)) + "\n"


def main():
    exe = build("op22_1_sustainable")
    for rd in range(ROUNDS):
        # max_load: every day at 10, L = 0 — the heaviest rest load
        n = 365
        d_max = [10] * n
        L_max = 0
        # random_fill: random counts, random L
        d_rand = [rng.randint(0, 10) for _ in range(n)]
        L_rand = rng.randint(0, 70)
        # sparse: mostly zeros, a few busy days, high L
        d_sparse = [10 if rng.random() < 0.1 else 0 for _ in range(n)]
        L_sparse = rng.randint(40, 70)
        for name, (L, d) in [("max_load", (L_max, d_max)),
                             ("random_fill", (L_rand, d_rand)),
                             ("sparse", (L_sparse, d_sparse))]:
            inp = render(n, L, d)
            want = orc.sustainable_routine(n, L, d)
            got, dt = timed_run(exe, inp)
            if got != want:
                dump_failure(f"op22_1_scale_{name}_rd{rd}", inp, got, want)
    print(f"op22_1 OK at scale ({ROUNDS} rounds x 3 cases, n up to 365)")
    print(f"slowest max-scale run: {slowest[0]:.3f} s ({slowest[1]})")


if __name__ == "__main__":
    main()