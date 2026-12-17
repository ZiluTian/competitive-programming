#!/usr/bin/env python3
"""Scale stress: both OPs at their stated maximum (n = 2*10^5), three
rounds each, seed 101111.  Correctness at scale against the oracles
that CAN run at scale — bisect_pairs (sort + per-element binary search)
where the O(n^2) double loop cannot, and the run-start-gap oracle for
OP 1.2 — plus wall-clock timing of every max-scale run (the colophon's
"max-constraint timing" claim is a captured number from this script).

op1_1 cases per round: full-range random (a, X up to 10^9); all-ones
with X = 2 (the maximum possible answer, C(n,2) = 19,999,900,000, the
long-long pin); all-ones with X = 1 (the zero answer).
op1_2 cases per round: full-range random; strictly increasing 1..n;
all-equal; alternating 1 2 (the plateau-blind and reset-blind readings
both fail here).

Usage: python3 stress_scales.py [rounds]   (default 3)
"""
import math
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
N_MAX = 200000
rng = random.Random(101111)  # scales stress seed
slowest = (0.0, "")


def timed_run(exe, inp):
    """Run and return (stdout, wall_seconds) — the timing the
    colophon quotes is captured here."""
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


def scale_op1_1():
    exe = build("op1_1_pairs")
    for rd in range(ROUNDS):
        a = [rng.randint(1, 10**9) for _ in range(N_MAX)]
        X = rng.randint(1, 10**9)
        cases = [(a, X, orc.bisect_pairs(a, X))]
        cases.append(([1] * N_MAX, 2, math.comb(N_MAX, 2)))
        cases.append(([1] * N_MAX, 1, 0))
        for arr, x, want in cases:
            inp = f"{N_MAX} {x}\n" + " ".join(map(str, arr)) + "\n"
            got, dt = timed_run(exe, inp)
            if got != f"{want}\n":
                dump_failure(f"op1_1_scale_rd{rd}", inp,
                             got, f"{want}\n")
    print(f"op1_1 OK at scale ({ROUNDS} rounds x 3 cases, n = {N_MAX})")


def scale_op1_2():
    exe = build("op1_2_warm_streak")
    for rd in range(ROUNDS):
        t = [rng.randint(1, 10**9) for _ in range(N_MAX)]
        cases = [(t, orc.streak_gaps(t)),
                 (list(range(1, N_MAX + 1)), N_MAX),
                 ([7] * N_MAX, 1),
                 ([1, 2] * (N_MAX // 2), 2)]
        for arr, want in cases:
            inp = f"{N_MAX}\n" + " ".join(map(str, arr)) + "\n"
            got, dt = timed_run(exe, inp)
            if got != f"{want}\n":
                dump_failure(f"op1_2_scale_rd{rd}", inp,
                             got, f"{want}\n")
    print(f"op1_2 OK at scale ({ROUNDS} rounds x 4 cases, n = {N_MAX})")


def main():
    scale_op1_1()
    scale_op1_2()
    print(f"stress_scales: both OPs OK at max scale, seed 101111, "
          f"{ROUNDS} rounds each")
    print(f"slowest max-scale run: {slowest[0]:.3f} s ({slowest[1]})")


if __name__ == "__main__":
    main()
