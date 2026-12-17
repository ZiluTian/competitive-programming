#!/usr/bin/env python3
"""Generate and verify the Ch. 17 fixtures in tests/.

Every fixture's expected output below is HAND-DERIVED from the problem
statement (the derivation is written out next to each value), then the
compiled C++ program is run on the input and must agree — the fixture is
only written if program == hand.  Each hand derivation is additionally
cross-checked against tests/oracles.py (an independent Python mechanism:
group-by-problem with min/filter, no chronological pass), so a typo in a
hand string is caught even before the programs run.

The max fixture's input is generated (300 submission lines); its expected
output is hand-derived as 300 + 20*299 = 6,280 and cross-checked with the
oracle.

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
from oracles import penalty_replay, format_replay  # noqa: E402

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


def log_in(subs):
    """Render a submission list [(char, minute, verdict), ...] as the
    problem's input format."""
    return f"{len(subs)}\n" + "".join(f"{x} {m} {v}\n" for x, m, v in subs)


def parse_log(inp):
    """Parse the input back into the oracle's list-of-tuples form."""
    toks = inp.split()
    k = int(toks[0])
    subs = []
    i = 1
    for _ in range(k):
        subs.append((toks[i], int(toks[i + 1]), toks[i + 2]))
        i += 3
    return subs


# ---------------------------------------------------------------- fixtures
# (name, input, hand-derived expected, note)
#
# The worked contest (the chapter's §17.5.2 example), minute by minute:
#   B 30 WA, A 45 AC, B 55 WA, B 80 AC, C 120 WA, C 150 AC, D 200 WA,
#   E 250 WA, F 290 AC.
#   A: first AC @45, 0 WAs before -> 45 + 0  =  45
#   B: first AC @80, WAs @30,@55 before -> 80 + 20*2 = 120
#   C: first AC @150, WA @120 before -> 150 + 20*1 = 170
#   D, E: WAs only, never solved -> invisible to the score
#   F: first AC @290, 0 WAs before -> 290 + 0 = 290
#   solved: 4 (A, B, C, F); penalty: 45+120+170+290 = 625
EXAMPLE = log_in([("B", 30, "WA"), ("A", 45, "AC"), ("B", 55, "WA"),
                  ("B", 80, "AC"), ("C", 120, "WA"), ("C", 150, "AC"),
                  ("D", 200, "WA"), ("E", 250, "WA"), ("F", 290, "AC")])
EXAMPLE_OUT = ("A 45 0 45\n"
               "B 80 2 120\n"
               "C 150 1 170\n"
               "F 290 0 290\n"
               "solved: 4\n"
               "penalty: 625\n")

# wa_after_ac: A WA@10, AC@20, WA@30.  The WA at 30 is AFTER the first AC
# -> does not count.  A 20 1 40; solved 1; penalty 40.
WA_AFTER = log_in([("A", 10, "WA"), ("A", 20, "AC"), ("A", 30, "WA")])
WA_AFTER_OUT = "A 20 1 40\nsolved: 1\npenalty: 40\n"

# unsolved: A five WAs, B three WAs, no AC anywhere.  Nothing solved ->
# no per-problem lines; solved 0; penalty 0 (the team's 8 submissions are
# a TIME cost the score does not see — §17.5.4).
UNSOLVED = log_in([("A", 10, "WA"), ("A", 40, "WA"), ("B", 60, "WA"),
                   ("A", 90, "WA"), ("B", 120, "WA"), ("A", 150, "WA"),
                   ("B", 180, "WA"), ("A", 210, "WA")])
UNSOLVED_OUT = "solved: 0\npenalty: 0\n"

# empty: k = 0 -> solved 0, penalty 0.
EMPTY = "0\n"
EMPTY_OUT = "solved: 0\npenalty: 0\n"

# multiwa: B four WAs then AC@100 -> 100 + 20*4 = 180.  Z AC@110 then a
# WA@130 (after the AC: ignored) -> Z 110 0 110.  Alphabetical: B, Z.
# solved 2; penalty 180 + 110 = 290.
MULTIWA = log_in([("B", 20, "WA"), ("B", 40, "WA"), ("B", 60, "WA"),
                  ("B", 80, "WA"), ("B", 100, "AC"), ("Z", 110, "AC"),
                  ("Z", 130, "WA")])
MULTIWA_OUT = ("B 100 4 180\n"
               "Z 110 0 110\n"
               "solved: 2\n"
               "penalty: 290\n")

# max: the worst legal log — A takes 299 WAs at minutes 1..299, then the
# AC at minute 300 (k = 300, the constraint maximum).  Penalty =
# 300 + 20*299 = 6,280; solved 1.
MAX_SUBS = [("A", m, "WA") for m in range(1, 300)] + [("A", 300, "AC")]
MAX = log_in(MAX_SUBS)
MAX_OUT = "A 300 299 6280\nsolved: 1\npenalty: 6280\n"

FIXTURES = [
    ("example", EXAMPLE, EXAMPLE_OUT),
    ("wa_after_ac", WA_AFTER, WA_AFTER_OUT),
    ("unsolved", UNSOLVED, UNSOLVED_OUT),
    ("empty", EMPTY, EMPTY_OUT),
    ("multiwa", MULTIWA, MULTIWA_OUT),
    ("max", MAX, MAX_OUT),
]


def main():
    exe = build("op17_1_penalty")
    written = 0
    for name, inp, hand in FIXTURES:
        # 1. oracle cross-check of the hand derivation (input parsed back
        #    from the rendered form, so the fixture is checked as stored)
        want = format_replay(parse_log(inp))
        if want != hand:
            sys.exit(f"ORACLE MISMATCH op17_1_penalty_{name}: "
                     f"hand={hand!r} oracle={want!r}")
        # 2. program must agree with hand
        got = run(exe, inp)
        if got != hand:
            sys.exit(f"PROGRAM MISMATCH op17_1_penalty_{name}: "
                     f"hand={hand!r} program={got!r}")
        # 3. write only when both agree; never silently clobber a
        #    different existing fixture (fixtures are committed artifacts)
        ipath = os.path.join(HERE, f"op17_1_penalty_{name}.in")
        opath = os.path.join(HERE, f"op17_1_penalty_{name}.out")
        if os.path.exists(ipath):
            old = open(ipath).read()
            if old != inp and not FORCE:
                sys.exit(f"existing fixture op17_1_penalty_{name}.in differs "
                         f"(use --force to rewrite)")
            oldo = open(opath).read() if os.path.exists(opath) else None
            if oldo is not None and oldo != hand and not FORCE:
                sys.exit(f"existing fixture op17_1_penalty_{name}.out differs "
                         f"(use --force to rewrite)")
        with open(ipath, "w") as f:
            f.write(inp)
        with open(opath, "w") as f:
            f.write(hand)
        written += 1
        print(f"OK op17_1_penalty_{name}: hand == oracle == program "
              f"({len(inp)} bytes in, {hand.count(chr(10))} lines out)")
    print(f"make_fixtures: {len(FIXTURES)} fixtures verified "
          f"({written} written)")


if __name__ == "__main__":
    main()
