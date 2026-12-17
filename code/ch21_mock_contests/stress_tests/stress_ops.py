#!/usr/bin/env python3
"""Stress test: OP 21.1 against the independent oracle
(tests/oracles.py — different mechanism: per-team grouping without the
chronological pass for the score line, O(t^2) count-better ranking
instead of sort-then-walk).

Every random instance is a LEGAL log: 1..26 distinct team letters,
minutes strictly increasing per team, 0..100 submissions per team.

Seed 212121 (ops stress).  Usage: python3 stress_ops.py [iterations]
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
rng = random.Random(212121)  # ops stress seed


def gen_teams(rng, max_t=8, max_k=15):
    """A legal league: (teams) as list of (letter, subs)."""
    t = rng.randint(1, max_t)
    letters = rng.sample([chr(ord('A') + i) for i in range(26)], t)
    teams = []
    for x in letters:
        k = rng.randint(0, max_k)
        if k == 0:
            teams.append((x, []))
            continue
        # strictly increasing minutes per team: sample then sort
        minutes = sorted(rng.sample(range(1, 301), k))
        subs = []
        for m in minutes:
            p = chr(ord('A') + rng.randint(0, 25))
            v = "AC" if rng.random() < 0.45 else "WA"
            subs.append((p, m, v))
        teams.append((x, subs))
    return teams


def render(teams):
    out = [f"{len(teams)}"]
    for letter, subs in teams:
        out.append(f"{letter} {len(subs)}")
        for p, m, v in subs:
            out.append(f"{p} {m} {v}")
    return "\n".join(out) + "\n"


def stress():
    exe = build("op21_1_standings")
    for it in range(ITERS):
        teams = gen_teams(rng)
        inp = render(teams)
        want = orc.standings(orc.parse_standings_in(inp))
        got = run(exe, inp)
        if got != want:
            dump_failure(f"op21_1_it{it}", inp, got, want)
    # boundary cases — each pins one rule of §21.3
    cases = {
        "single_team": (
            [("A", [("A", 120, "AC")])], 1),
        "max_penalty_shape": (
            # 99 WAs on the AC's OWN problem (minutes 1..99) then an
            # AC at minute 300: penalty 300 + 20*99 = 2,280 — the
            # bound check of the header comment.  (The 20-minute
            # charge is per-problem: WAs scattered over other
            # problems would NOT reach the bound.)
            [("A", [("A", i + 1, "WA") for i in range(99)]
                  + [("A", 300, "AC")]),
             ("B", [("A", 10, "AC")])], 2),
        "wa_after_ac_free": (
            # WAs on the SAME problem strictly after its first AC are
            # free (the Ch. 17 rule's free-later-WAs half): penalty
            # stays 10 even with two later WAs
            [("A", [("A", 10, "AC"), ("A", 20, "WA"), ("A", 30, "WA")])], 1),
        "second_ac_free_in_score": (
            # a second AC on the same problem costs the score nothing
            # (Ch. 17) but counts as a submission (tie-break key):
            # A = AC@30 + AC@90 -> penalty 30 (NOT 120), subs 2;
            # C = AC@90 alone -> penalty 90, subs 1.  A must rank
            # first on penalty; a program that charges the second AC
            # would print 120 and flip the order.
            [("A", [("A", 30, "AC"), ("A", 90, "AC")]),
             ("C", [("A", 90, "AC")])], 2),
        "all_26_full_tie": (
            [(chr(ord('A') + i), [("A", 50, "AC")]) for i in range(26)], 26),
        "dense_ranks_no_skip": (
            # three distinct stat-groups + a tie inside the first:
            # ranks must be 1, 1, 2, 3 — dense, never skipping
            [("A", [("A", 60, "AC")]),
             ("B", [("A", 60, "AC")]),
             ("C", [("A", 50, "WA"), ("A", 70, "AC")]),
             ("D", [("A", 5, "WA"), ("B", 200, "AC")])], 4),
    }
    for name, (teams, _t) in cases.items():
        inp = render(teams)
        want = orc.standings(orc.parse_standings_in(inp))
        got = run(exe, inp)
        if got != want:
            dump_failure(f"op21_1_boundary_{name}", inp, got, want)
    print(f"op21_1 OK ({ITERS} iters + {len(cases)} boundary cases)")


if __name__ == "__main__":
    stress()
    print(f"stress_ops: OP 21.1 OK, seed 212121, {ITERS} iters")