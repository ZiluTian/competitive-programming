#!/usr/bin/env python3
"""Scale stress: OP 20.1 at its stated maximum (m = 300 log entries —
the longest legal log; 26 techniques; days up to 1,000,000), three
rounds each, seed 202121.  Every run is checked against the two-pass
oracle AND timed — the colophon's "max-scale timing" claim is a captured
number from this script.

Cases per round:
  dense_due    — 26 techniques, most entries REVIEW_OKs, D past the
                 last day: the big queue (near-26 due entries)
  sparse       — 3 techniques, few entries, D random below: small queue
  wide_span    — 26 techniques, days spread across 0..1,000,000,
                 D = 1,000,000: the bound regime (overdue up to ~10^6,
                 the int-margin case of the header's bound check)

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
rng = random.Random(202121)  # scales stress seed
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


def gen_entries(rng, n_techs, ok_bias, max_events=300):
    letters = [chr(ord('A') + i) for i in range(26)][:n_techs]
    seqs = {x: ["LEARN"] for x in letters}
    total = n_techs
    while total < max_events:
        x = rng.choice(letters)
        if len(seqs[x]) >= 12:
            # cap 12: 26 techs x 12 = 312 >= 300, so the loop always
            # reaches max_events (cap 9 would not: 26 x 9 = 234 < 300)
            continue
        ev = "REVIEW_OK" if rng.random() < ok_bias else "REVIEW_MISSED"
        seqs[x].append(ev)
        total += 1
    # distribute sorted unique days
    n = total
    days = sorted(rng.sample(range(0, 1_000_001), n))
    pos = {x: 0 for x in letters}
    entries = []
    for d in days:
        cands = [x for x in letters if pos[x] < len(seqs[x])]
        x = rng.choice(cands)
        entries.append((x, d, seqs[x][pos[x]]))
        pos[x] += 1
    return entries


def render(entries, D):
    return f"{len(entries)} {D}\n" + \
        "".join(f"{x} {d} {ev}\n" for x, d, ev in entries)


def main():
    exe = build("op20_1_review_scheduler")
    for rd in range(ROUNDS):
        # dense_due: 26 techs, mostly OKs, D past the last day
        e1 = gen_entries(rng, 26, 0.9)
        D1 = e1[-1][1] + rng.randint(1, 60)
        # sparse: 3 techs, few events, D random below
        e2 = gen_entries(rng, 3, 0.6, max_events=12)
        D2 = rng.randint(0, e2[-1][1])
        # wide_span: 26 techs, days across the full range, D = max
        e3 = gen_entries(rng, 26, 0.75)
        D3 = 1_000_000
        for name, entries, D in [("dense_due", e1, D1), ("sparse", e2, D2),
                                 ("wide_span", e3, D3)]:
            inp = render(entries, D)
            want = orc.schedule(entries, D)
            got, dt = timed_run(exe, inp)
            if got != want:
                dump_failure(f"op20_1_scale_{name}_rd{rd}", inp, got, want)
    print(f"op20_1 OK at scale ({ROUNDS} rounds x 3 cases, m up to 300)")
    print(f"slowest max-scale run: {slowest[0]:.3f} s ({slowest[1]})")


if __name__ == "__main__":
    main()
