#!/usr/bin/env python3
"""Stress test: OP 20.1 against the independent oracle
(tests/oracles.py — two-pass mechanism: graduation scan, then
list-based replay; the C++ makes one chronological pass with counter
state).

Every random instance is a LEGAL log: strictly increasing days, each
technique's LEARN first, letters A-Z, m <= 300, days <= 10^6.  The
generator builds per-technique event sequences (LEARN then a random
mix of OK/MISSED), then distributes sorted unique days across them —
each technique's own days are a subsequence of the sorted list, so
chronology holds by construction.

D spans three regimes: at the last day, a bit past it (things due and
overdue), and random below (things not yet due).

Seed 202020 (ops stress).  Usage: python3 stress_ops.py [iterations]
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
rng = random.Random(202020)  # ops stress seed


def gen_log(rng, max_m=60):
    """A legal log: (entries, D).  Per-technique event sequences, then
    sorted unique days distributed across them (chronology by
    construction)."""
    t = rng.randint(1, 8)
    letters = rng.sample([chr(ord('A') + i) for i in range(26)], t)
    seqs = {}
    for x in letters:
        evs = [("LEARN")]
        for _ in range(rng.randint(0, 7)):
            evs.append("REVIEW_OK" if rng.random() < 0.65
                       else "REVIEW_MISSED")
        seqs[x] = evs
    total = sum(len(s) for s in seqs.values())
    total = min(total, max_m)
    # trim sequences to fit max_m (drop trailing events of random techs)
    while sum(len(s) for s in seqs.values()) > total:
        x = rng.choice(letters)
        if len(seqs[x]) > 1:
            seqs[x].pop()
    n = sum(len(s) for s in seqs.values())
    days = sorted(rng.sample(range(0, 1_000_001), n))
    entries = []
    pos = {x: 0 for x in letters}
    remaining = {x: len(seqs[x]) for x in letters}
    for d in days:
        candidates = [x for x in letters if pos[x] < remaining[x]]
        x = rng.choice(candidates)
        entries.append((x, d, seqs[x][pos[x]]))
        pos[x] += 1
    last = days[-1] if days else 0
    regime = rng.random()
    if regime < 0.4:
        D = last + rng.randint(0, 60)      # past: due and overdue
    elif regime < 0.7:
        D = last                            # at the last event's day
    else:
        D = rng.randint(0, 1_000_000)       # random: maybe not due
    return entries, D


def render(entries, D):
    return f"{len(entries)} {D}\n" + \
        "".join(f"{x} {d} {ev}\n" for x, d, ev in entries)


def stress():
    exe = build("op20_1_review_scheduler")
    for it in range(ITERS):
        entries, D = gen_log(rng)
        inp = render(entries, D)
        want = orc.schedule(entries, D)
        got = run(exe, inp)
        if got != want:
            dump_failure(f"op20_1_it{it}", inp, got, want)
    # boundary cases — each pins one rule of §20.4
    cases = {
        "empty": ([], 5),
        "graduation_absorbing": (
            [("A", 1, "LEARN"), ("A", 2, "REVIEW_OK"), ("A", 3, "REVIEW_OK"),
             ("A", 4, "REVIEW_OK"), ("A", 5, "REVIEW_OK"),
             ("A", 6, "REVIEW_OK"), ("A", 7, "REVIEW_MISSED"),
             ("A", 8, "REVIEW_OK")], 10),
        "demote_then_graduate": (
            [("A", 1, "LEARN"), ("A", 2, "REVIEW_OK"),
             ("A", 3, "REVIEW_MISSED"), ("A", 4, "REVIEW_OK"),
             ("A", 5, "REVIEW_OK"), ("A", 6, "REVIEW_OK"),
             ("A", 7, "REVIEW_OK"), ("A", 8, "REVIEW_OK")], 10),
        "learn_today_not_due": ([("A", 40, "LEARN")], 40),
        "all_26_due": (
            [(chr(ord('A') + i), i + 1, "LEARN") for i in range(26)],
            100),
        "not_due_at_all": (
            [("A", 900, "LEARN"), ("B", 901, "LEARN")], 10),
        "queue_tie_three": (
            [("A", 1, "LEARN"), ("A", 2, "REVIEW_OK"), ("B", 3, "LEARN"),
             ("C", 4, "LEARN")], 6),
    }
    for name, (entries, D) in cases.items():
        inp = render(entries, D)
        want = orc.schedule(entries, D)
        got = run(exe, inp)
        if got != want:
            dump_failure(f"op20_1_boundary_{name}", inp, got, want)
    print(f"op20_1 OK ({ITERS} iters + {len(cases)} boundary cases)")


if __name__ == "__main__":
    stress()
    print(f"stress_ops: OP 20.1 OK, seed 202020, {ITERS} iters")
