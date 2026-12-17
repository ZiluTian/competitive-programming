#!/usr/bin/env python3
"""Scale stress: OP 21.1 at its stated maximum (t = 26 teams, k = 100
submissions per team — the largest legal league; worst penalty 2,280,
worst total 2,600), three rounds each, seed 212323.  Every run is
checked against the O(t^2) oracle AND timed — the colophon's
"max-scale timing" claim is a captured number from this script.

Cases per round:
  max_log       — 26 teams x 100 submissions, AC-biased verdicts: the
                  largest legal input (~2,600 submission lines)
  worst_penalty — every team shaped to the bound: 99 WAs then an AC at
                  minute 300 (penalty 2,280 each, full tie) — the
                  bound-regime case of the header's bound check
  mixed         — random sizes and verdict mix, D-free ranking across
                  several distinct stat-groups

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
rng = random.Random(212323)  # scales stress seed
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


def render(teams):
    out = [f"{len(teams)}"]
    for letter, subs in teams:
        out.append(f"{letter} {len(subs)}")
        for p, m, v in subs:
            out.append(f"{p} {m} {v}")
    return "\n".join(out) + "\n"


def gen_max_log(rng):
    """26 teams x 100 submissions, strictly increasing minutes, AC at
    ~60%: the largest legal league."""
    letters = [chr(ord('A') + i) for i in range(26)]
    teams = []
    for x in letters:
        minutes = sorted(rng.sample(range(1, 301), 100))
        subs = [(chr(ord('A') + rng.randint(0, 25)), m,
                 "AC" if rng.random() < 0.6 else "WA") for m in minutes]
        teams.append((x, subs))
    return teams


def gen_worst_penalty(rng):
    """Every team at the bound: 99 WAs on the SAME problem (minutes
    1..99) then an AC on that problem at minute 300.  Penalty
    300 + 20*99 = 2,280 each — the header's bound check exercised as
    a full tie (all 26 teams rank 1).  The 20-minute charge is
    per-problem, so scattering the WAs would NOT reach the bound."""
    letters = [chr(ord('A') + i) for i in range(26)]
    teams = []
    for x in letters:
        p = chr(ord('A') + rng.randint(0, 25))
        subs = [(p, m, "WA") for m in range(1, 100)]
        subs.append((p, 300, "AC"))
        teams.append((x, subs))
    return teams


def gen_mixed(rng):
    """Random team count (up to 26), random sizes up to 100, random
    verdict mix — several distinct stat-groups for the dense-rank walk."""
    t = rng.randint(2, 26)
    letters = rng.sample([chr(ord('A') + i) for i in range(26)], t)
    teams = []
    for x in letters:
        k = rng.randint(0, 100)
        if k == 0:
            teams.append((x, []))
            continue
        minutes = sorted(rng.sample(range(1, 301), k))
        subs = [(chr(ord('A') + rng.randint(0, 25)), m,
                 "AC" if rng.random() < rng.choice([0.1, 0.3, 0.6, 0.9])
                 else "WA") for m in minutes]
        teams.append((x, subs))
    return teams


def main():
    exe = build("op21_1_standings")
    for rd in range(ROUNDS):
        for name, teams in [("max_log", gen_max_log(rng)),
                            ("worst_penalty", gen_worst_penalty(rng)),
                            ("mixed", gen_mixed(rng))]:
            inp = render(teams)
            want = orc.standings(teams)
            got, dt = timed_run(exe, inp)
            if got != want:
                dump_failure(f"op21_1_scale_{name}_rd{rd}", inp, got, want)
    print(f"op21_1 OK at scale ({ROUNDS} rounds x 3 cases, t up to 26, "
          f"k up to 100)")
    print(f"slowest max-scale run: {slowest[0]:.3f} s ({slowest[1]})")


if __name__ == "__main__":
    main()