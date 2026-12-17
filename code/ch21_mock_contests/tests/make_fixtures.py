#!/usr/bin/env python3
"""Generate and verify the Ch. 21 fixtures in tests/.

Every fixture's expected output below is HAND-DERIVED from the problem
statement (the derivation is written out next to each value), then the
compiled C++ program is run on the input and must agree — the fixture is
only written if program == hand.  Each hand derivation is additionally
cross-checked against tests/oracles.py (a different mechanism: per-team
grouping without the chronological pass for the score line, O(t^2)
count-better ranking instead of sort-then-walk), so a typo in a hand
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
from oracles import standings, parse_standings_in  # noqa: E402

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


def render(teams):
    out = [f"{len(teams)}"]
    for letter, subs in teams:
        out.append(f"{letter} {len(subs)}")
        for p, m, v in subs:
            out.append(f"{p} {m} {v}")
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- fixtures
# (name, teams, hand-derived expected, note)
#
# The worked example (§21.3.2): two teams; team A's problem A gets a
# SECOND AC after its first (the score ignores it, the total-submissions
# tie-break key counts it).  Hand trace of each score line:
#   A: A AC@30 (first AC: solved 1, penalty += 30)
#      B AC@60 (first AC: solved 2, penalty += 60 -> 90)
#      C AC@90 (first AC: solved 3, penalty += 90 -> 180)
#      C AC@95 (second AC: score ignores it; total subs counts it)
#      -> solved 3, penalty 180, subs 4
#   B: same three ACs, no extras -> solved 3, penalty 180, subs 3
# Tie-break chain: solved tie (3 = 3), penalty tie (180 = 180), subs
# decides: B's 3 < A's 4, so B first, A second.  Dense ranks: subs IS
# one of the three rank keys, and it differs (3 vs 4), so the ranks
# are 1 (B) and 2 (A) — no sharing here; the sharing cases are pinned
# by the dense_rank and full_tie fixtures.
EXAMPLE = ([
    ("A", [("A", 30, "AC"), ("B", 60, "AC"), ("C", 90, "AC"),
           ("C", 95, "AC")]),
    ("B", [("A", 30, "AC"), ("B", 60, "AC"), ("C", 90, "AC")]),
],
    "1 B solved:3 penalty:180 subs:3\n"
    "2 A solved:3 penalty:180 subs:4\n")

# dense_rank: four teams, two pairs of exact three-key ties.  Hand
# trace:
#   A: A WA@10, A AC@50  -> solved 1, penalty 50 + 20*1 = 70, subs 2
#   B: A AC@60           -> solved 1, penalty 60, subs 1
#   C: A AC@60           -> solved 1, penalty 60, subs 1  (identical
#                          stats to B except letter)
#   D: A WA@5, B AC@200  -> the WA is on problem A, the AC on problem
#                          B — a wrong submission on a DIFFERENT
#                          problem does not charge the AC's penalty
#                          (Ch. 17's rule is per-problem).  solved 1,
#                          penalty 200, subs 2
# Sort by the chain: B and C tie on all three keys, so letter breaks
# the DISPLAY order only (B before C); ranks stay tied.  Distinct
# 3-key tuples in sort order: (1,60,1) [B, C], (1,70,2) [A],
# (1,200,2) [D] — A's penalty 70 is lower than D's 200, so A sorts
# before D.  Dense ranks increment per distinct tuple: B and C share
# rank 1, A gets rank 2, D gets rank 3 (dense, never skipping —
# competition ranking would print 3 and 4 here).
# Output order (display): B, C, A, D with ranks 1, 1, 2, 3.
DENSE_RANK = ([
    ("A", [("A", 10, "WA"), ("A", 50, "AC")]),
    ("B", [("A", 60, "AC")]),
    ("C", [("A", 60, "AC")]),
    ("D", [("A", 5, "WA"), ("B", 200, "AC")]),
],
    "1 B solved:1 penalty:60 subs:1\n"
    "1 C solved:1 penalty:60 subs:1\n"
    "2 A solved:1 penalty:70 subs:2\n"
    "3 D solved:1 penalty:200 subs:2\n")

# wa_free: a WA strictly AFTER the first AC costs nothing (the Ch. 17
# rule's free-later-WAs half).  Hand trace:
#   A: A WA@100, A AC@50?  Impossible — minutes strictly increase per
#   team, so the log is A AC@50 then A WA@100: WA at 100 is AFTER the
#   first AC@50 -> free.  solved 1, penalty 50, subs 2.
WA_FREE = ([
    ("A", [("A", 50, "AC"), ("A", 100, "WA")]),
],
    "1 A solved:1 penalty:50 subs:2\n")

# nobody_solves: no ACs at all — every team is (solved 0, penalty 0),
# and with IDENTICAL submission counts the teams tie on all three rank
# keys: both rank 1, display order by letter.  Hand trace:
#   A: two WAs -> solved 0, penalty 0, subs 2
#   B: two WAs -> solved 0, penalty 0, subs 2
# (A differing-subs variant of this shape is pinned by the example and
# dense_rank fixtures, where subs decides the order.)
NOBODY = ([
    ("A", [("A", 10, "WA"), ("B", 20, "WA")]),
    ("B", [("A", 10, "WA"), ("C", 30, "WA")]),
],
    "1 A solved:0 penalty:0 subs:2\n"
    "1 B solved:0 penalty:0 subs:2\n")

# full_tie: every team with the identical three-key tuple — same
# solved, same penalty, same subs, different letters.  All rank 1,
# display by letter.  Hand trace:
#   each: A AC@50 -> solved 1, penalty 50, subs 1.
FULL_TIE = ([
    ("C", [("A", 50, "AC")]),
    ("A", [("A", 50, "AC")]),
    ("B", [("A", 50, "AC")]),
],
    "1 A solved:1 penalty:50 subs:1\n"
    "1 B solved:1 penalty:50 subs:1\n"
    "1 C solved:1 penalty:50 subs:1\n")

FIXTURES = [
    ("example", EXAMPLE),
    ("dense_rank", DENSE_RANK),
    ("wa_free", WA_FREE),
    ("nobody_solves", NOBODY),
    ("full_tie", FULL_TIE),
]


def main():
    exe = build("op21_1_standings")
    written = 0
    for name, (teams, hand) in FIXTURES:
        inp = render(teams)
        # 1. oracle cross-check of the hand derivation (input parsed
        #    back from the rendered form, so the fixture is checked as
        #    stored)
        teams2 = parse_standings_in(inp)
        want = standings(teams2)
        if want != hand:
            sys.exit(f"ORACLE MISMATCH op21_1_standings_{name}: "
                     f"hand={hand!r} oracle={want!r}")
        # 2. program must agree with hand
        got = run(exe, inp)
        if got != hand:
            sys.exit(f"PROGRAM MISMATCH op21_1_standings_{name}: "
                     f"hand={hand!r} program={got!r}")
        # 3. write only when both agree; never silently clobber a
        #    different existing fixture (fixtures are committed artifacts)
        ipath = os.path.join(HERE, f"op21_1_standings_{name}.in")
        opath = os.path.join(HERE, f"op21_1_standings_{name}.out")
        if os.path.exists(ipath):
            old = open(ipath).read()
            if old != inp and not FORCE:
                sys.exit(f"existing fixture op21_1_standings_{name}.in "
                         f"differs (use --force to rewrite)")
            oldo = open(opath).read() if os.path.exists(opath) else None
            if oldo is not None and oldo != hand and not FORCE:
                sys.exit(f"existing fixture op21_1_standings_{name}.out "
                         f"differs (use --force to rewrite)")
        with open(ipath, "w") as f:
            f.write(inp)
        with open(opath, "w") as f:
            f.write(hand)
        written += 1
        print(f"OK op21_1_standings_{name}: hand == oracle == program "
              f"({len(inp)} bytes in, {hand.count(chr(10))} lines out)")
    print(f"make_fixtures: {len(FIXTURES)} fixtures verified "
          f"({written} written)")


if __name__ == "__main__":
    main()