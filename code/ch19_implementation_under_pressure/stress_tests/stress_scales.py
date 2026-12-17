#!/usr/bin/env python3
"""Scale stress: OP 19.1 at its stated maximum (n = 1,000,000 pairs —
the longest legal input, ~14 MB of data), three rounds each, seed
192020.  Every run is checked against the big-integer oracle AND timed
— the colophon's "max-scale timing" claim is a captured number from
this script.  The worst-case round IS the chapter's punchline: all
pairs at the constraint maximum, sum = 9*10^18, verified against the
bignum oracle and against the LLONG_MAX bound audit.

Cases per round:
  random_max  — n = 10^6, values uniform in 0..3*10^6 (the expected
                sum lands far below the worst case: E[sum] = n * E[a] *
                E[b] = 10^6 * 1.5*10^6 * 1.5*10^6 = 2.25*10^18)
  worst       — n = 10^6, every pair (3*10^6, 3*10^6): sum = 9*10^18,
                under 2.5% headroom to LLONG_MAX (the TIGHT band,
                applied to types)
  sparse_max  — n = 10^6, one pair at the maximum and the rest zero
                (the max fixture's shape at scale: 9*10^12)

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
rng = random.Random(192020)  # scales stress seed
slowest = (0.0, "")


def timed_run(exe, inp):
    global slowest
    t0 = time.perf_counter()
    r = subprocess.run([exe], input=inp, capture_output=True, text=True,
                       timeout=300)
    dt = time.perf_counter() - t0
    if r.returncode != 0:
        sys.exit(f"{exe} exited {r.returncode}\nstderr: {r.stderr}")
    if dt > slowest[0]:
        slowest = (dt, os.path.basename(exe))
    return r.stdout, dt


def main():
    exe = build("op19_1_overflow")
    audit = orc.bound_audit()
    assert audit["sum_fits_llong"]
    for rd in range(ROUNDS):
        # random_max: the expected-case regime
        pairs_r = [(rng.randint(0, 3_000_000), rng.randint(0, 3_000_000))
                   for _ in range(1_000_000)]
        # worst: every pair at the constraint maximum
        pairs_w = [(3_000_000, 3_000_000)] * 1_000_000
        # sparse_max: one max pair, the rest zero
        pairs_s = [(0, 0)] * 999_999 + [(3_000_000, 3_000_000)]
        for name, pairs in [("random_max", pairs_r), ("worst", pairs_w),
                            ("sparse_max", pairs_s)]:
            inp = f"{len(pairs)}\n" + "".join(f"{a} {b}\n"
                                              for a, b in pairs)
            want = orc.format_sum(pairs)
            got, dt = timed_run(exe, inp)
            if got != want:
                dump_failure(f"op19_1_scale_{name}_rd{rd}", inp, got, want)
            if name == "worst":
                # the chapter's punchline, checked: the worst-case sum
                # equals 9*10^18 and fits LLONG_MAX with the audited
                # headroom
                assert int(got) == 9_000_000_000_000_000_000, got
                assert orc.LLONG_MAX - int(got) > 0
    print(f"op19_1 OK at scale ({ROUNDS} rounds x 3 cases, n = 1,000,000)")
    print(f"slowest max-scale run: {slowest[0]:.3f} s ({slowest[1]})")


if __name__ == "__main__":
    main()
