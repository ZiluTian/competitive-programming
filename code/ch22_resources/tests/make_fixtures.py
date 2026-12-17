#!/usr/bin/env python3
"""Generate and verify the Ch. 22 fixtures in tests/.

Every fixture's expected output below is HAND-DERIVED from the problem
statement (the derivation is written out next to each value), then the
compiled C++ program is run on the input and must agree — the fixture is
only written if program == hand.  Each hand derivation is additionally
cross-checked against tests/oracles.py (a different mechanism: weeks
formed by index // 7, and a max-heap incremental largest-extraction per
week instead of the C++'s sort-once-then-scan), so a typo in a hand
string is caught even before the programs run.

Usage: python3 make_fixtures.py [--force]
  --force rewrites fixtures that already exist; without it, an existing
  fixture with DIFFERENT content aborts the run (fixtures are committed
  artifacts, not disposable output).
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from oracles import sustainable_routine, parse_in  # noqa: E402

FORCE = "--force" in sys.argv


def build(name):
    exe = os.path.join(ROOT, "build", name)
    src = os.path.join(ROOT, name + ".cpp")
    if (not os.path.exists(exe)) or os.path.getmtime(src) > os.path.getmtime(exe):
        os.makedirs(os.path.join(ROOT, "build"), exist_ok=True)
        r = subprocess.run(["g++", "-std=c++20", "-O2", "-Wall", "-Wextra",
                            "-o", exe, src], capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit(f"compile failed for {src}:\n{r.stderr}")
        if r.stderr.strip():
            print(f"warning: {src} compiled with diagnostics:\n{r.stderr}")
    return exe


def run(exe, inp):
    r = subprocess.run([exe], input=inp, capture_output=True, text=True,
                       timeout=60)
    if r.returncode != 0:
        sys.exit(f"{exe} exited {r.returncode}\nstderr: {r.stderr}")
    return r.stdout


def render(n, L, d):
    return f"{n} {L}\n" + " ".join(map(str, d)) + "\n"


# ---------------------------------------------------------------- fixtures
# (name, n, L, d, hand-derived expected, note)
#
# The worked example (§22.4.2): a 9-day season, threshold 12.  Hand
# trace (weeks are blocks of at most 7 days; the trailing partial week
# counts):
#   week 0 = days 0..6: [8,1,6,2,7,0,3], sum = 8+1+6+2+7+0+3 = 27.
#     27 > 12, so rest the LARGEST first (exchange argument):
#     desc order [8,7,6,3,2,1,0]; rest 8 -> 19, rest 7 -> 12 <= 12.
#     2 rests.
#   week 1 = days 7..8: [4,5], sum = 9 <= 12.  0 rests.
#   total = 2 + 0 = 2.
EXAMPLE = (9, 12, [8, 1, 6, 2, 7, 0, 3, 4, 5], "2\n")

# exact_boundary: a week whose sum is EXACTLY L is sustainable (the <=
# is inclusive), and a week one over must rest once.  Hand trace
# (n = 14, L = 20, two full weeks):
#   week 0 = days 0..6: [5,5,5,5,0,0,0], sum = 20 == L -> sustainable,
#     0 rests (the boundary is inclusive).
#   week 1 = days 7..13: [5,5,5,5,1,0,0], sum = 21 == L+1 -> rest the
#     largest (5) -> 16 <= 20; 1 rest (and no more — the greedy stops
#     the moment the sum is <= L, so the overshoot does not add rests).
#   total = 0 + 1 = 1.
EXACT_BOUNDARY = (14, 20, [5, 5, 5, 5, 0, 0, 0, 5, 5, 5, 5, 1, 0, 0], "1\n")

# partial_week: the trailing partial week is a week too, and it can need
# rests.  Hand trace (n = 10, L = 10):
#   week 0 = days 0..6: [3,3,3,3,3,3,3], sum = 21 > 10.  desc
#     [3,3,3,3,3,3,3]; rest 3 -> 18, 3 -> 15, 3 -> 12, 3 -> 9 <= 10.
#     4 rests.
#   week 1 = days 7..9 (a PARTIAL week of 3 days): [8,8,8], sum = 24 >
#     10.  rest 8 -> 16, 8 -> 8 <= 10.  2 rests.
#   total = 4 + 2 = 6.
PARTIAL_WEEK = (10, 10, [3, 3, 3, 3, 3, 3, 3, 8, 8, 8], "6\n")

# all_zeros: every day is 0, so every week's sum is 0 <= L — no rests,
# even at the extreme L = 0.  Hand trace (n = 10, L = 0): week sums all
# 0 <= 0.  total = 0.
ALL_ZEROS = (10, 0, [0, 0, 0, 0, 0, 0, 0, 0, 0, 0], "0\n")

# zero_threshold: L = 0 means a week is sustainable only if EVERY day is
# 0, so the rests equal the count of positive days (the greedy zeroes
# each positive day; zeroing a 0-day would not help and is never
# reached).  Hand trace (n = 7, L = 0, d = [3,0,2,0,0,0,0]): week sum =
# 5 > 0; rest 3 -> 2, rest 2 -> 0 <= 0.  2 rests (the two positive
# days).  total = 2.
ZERO_THRESHOLD = (7, 0, [3, 0, 2, 0, 0, 0, 0], "2\n")

# single_day: n = 1 — a single partial week of one day.  Hand trace
# (n = 1, L = 5, d = [10]): week sum = 10 > 5; rest 10 -> 0 <= 5.
# 1 rest.  total = 1.
SINGLE_DAY = (1, 5, [10], "1\n")

FIXTURES = [
    ("example", EXAMPLE),
    ("exact_boundary", EXACT_BOUNDARY),
    ("partial_week", PARTIAL_WEEK),
    ("all_zeros", ALL_ZEROS),
    ("zero_threshold", ZERO_THRESHOLD),
    ("single_day", SINGLE_DAY),
]


def main():
    exe = build("op22_1_sustainable")
    written = 0
    for name, (n, L, d, hand) in FIXTURES:
        inp = render(n, L, d)
        # 1. oracle cross-check of the hand derivation (input parsed
        #    back from the rendered form, so the fixture is checked as
        #    stored)
        n2, L2, d2 = parse_in(inp)
        want = sustainable_routine(n2, L2, d2)
        if want != hand:
            sys.exit(f"ORACLE MISMATCH op22_1_sustainable_{name}: "
                     f"hand={hand!r} oracle={want!r}")
        # 2. program must agree with hand
        got = run(exe, inp)
        if got != hand:
            sys.exit(f"PROGRAM MISMATCH op22_1_sustainable_{name}: "
                     f"hand={hand!r} program={got!r}")
        # 3. write only when both agree; never silently clobber a
        #    different existing fixture (fixtures are committed artifacts)
        ipath = os.path.join(HERE, f"op22_1_sustainable_{name}.in")
        opath = os.path.join(HERE, f"op22_1_sustainable_{name}.out")
        if os.path.exists(ipath):
            old = open(ipath).read()
            if old != inp and not FORCE:
                sys.exit(f"existing fixture op22_1_sustainable_{name}.in "
                         f"differs (use --force to rewrite)")
            oldo = open(opath).read() if os.path.exists(opath) else None
            if oldo is not None and oldo != hand and not FORCE:
                sys.exit(f"existing fixture op22_1_sustainable_{name}.out "
                         f"differs (use --force to rewrite)")
        with open(ipath, "w") as f:
            f.write(inp)
        with open(opath, "w") as f:
            f.write(hand)
        written += 1
        print(f"OK op22_1_sustainable_{name}: hand == oracle == program "
              f"({len(inp)} bytes in, {hand.count(chr(10))} lines out)")
    print(f"make_fixtures: {len(FIXTURES)} fixtures verified "
          f"({written} written)")


if __name__ == "__main__":
    main()