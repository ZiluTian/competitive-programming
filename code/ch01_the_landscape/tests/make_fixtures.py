#!/usr/bin/env python3
"""Generate and verify the Ch. 1 fixtures in tests/.

Every fixture's expected output below is HAND-DERIVED from the problem
statements (the derivation is written out next to each value), then the
compiled C++ program is run on the input and must agree — the fixture
is only written if program == hand.  Each hand derivation is
additionally cross-checked against tests/oracles.py (independent Python
mechanisms: a literal O(n^2) double loop and a bisect count for OP 1.1;
run-start gaps for OP 1.2), so a typo in a hand string is caught even
before the programs run.

The max fixture's input is generated (200,000 values); its expected
answer is hand-derived as C(200000, 2) = 200000*199999/2 and
cross-checked with math.comb and the bisect oracle.

Usage: python3 make_fixtures.py [--force]
  --force rewrites fixtures that already exist; without it, an existing
  fixture with DIFFERENT content aborts the run (fixtures are committed
  artifacts, not disposable output).
"""
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from oracles import brute_pairs, bisect_pairs, streak_gaps  # noqa: E402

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


def pairs_in(n, X, a):
    return f"{n} {X}\n" + " ".join(map(str, a)) + "\n"


def streak_in(n, t):
    return f"{n}\n" + " ".join(map(str, t)) + "\n"


# ---------------------------------------------------------------- fixtures
# (program, name, input, hand-derived expected, oracle check)
N_MAX = 200000
FIXTURES = [
    # --- OP 1.1 — pairs under the limit -------------------------------
    # example: a = [3,1,4,1,5], X = 5.  Sorted: [1,1,3,4,5].  All 10
    # pairs by hand: 1+1=2 ok, 1+3=4 ok, 1+4=5 ok, 1+5=6 no,
    # 1+3=4 ok, 1+4=5 ok, 1+5=6 no, 3+4=7 no, 3+5=8 no, 4+5=9 no
    # -> 5 pairs.
    ("op1_1_pairs", "example", pairs_in(5, 5, [3, 1, 4, 1, 5]), "5\n",
     lambda inp: brute_pairs([3, 1, 4, 1, 5], 5)),
    # one: n = 1 -> no pairs exist at all -> 0.
    ("op1_1_pairs", "one", pairs_in(1, 5, [7]), "0\n",
     lambda inp: brute_pairs([7], 5)),
    # none: smallest sum is 5+6 = 11 > X = 2 -> 0.
    ("op1_1_pairs", "none", pairs_in(3, 2, [5, 6, 7]), "0\n",
     lambda inp: brute_pairs([5, 6, 7], 2)),
    # all: largest sum is 3+4 = 7 <= X = 100 -> every pair counts,
    # C(4,2) = 6.
    ("op1_1_pairs", "all", pairs_in(4, 100, [1, 2, 3, 4]), "6\n",
     lambda inp: brute_pairs([1, 2, 3, 4], 100)),
    # exact: (1,5) = 6 = X twice (the <= boundary), (5,5) = 10 > X
    # -> 2.
    ("op1_1_pairs", "exact", pairs_in(3, 6, [1, 5, 5]), "2\n",
     lambda inp: brute_pairs([1, 5, 5], 6)),
    # max: n = 200000, every a[i] = 1, X = 2 -> every pair sums to
    # exactly 2 = X, so the answer is C(200000, 2) =
    # 200000*199999/2 = 19,999,900,000 — past int32's 2,147,483,647,
    # the long-long pin.
    ("op1_1_pairs", "max",
     pairs_in(N_MAX, 2, [1] * N_MAX), "19999900000\n",
     lambda inp: math.comb(N_MAX, 2)),

    # --- OP 1.2 — the warm streak --------------------------------------
    # example: t = [5,3,4,4,6,7,2].  Runs: [5], [3,4], [4,6,7], [2]
    # -> longest is [4,6,7], length 3.
    ("op1_2_warm_streak", "example", streak_in(7, [5, 3, 4, 4, 6, 7, 2]),
     "3\n", lambda inp: streak_gaps([5, 3, 4, 4, 6, 7, 2])),
    # one: n = 1 -> a single day is a run of length 1.
    ("op1_2_warm_streak", "one", streak_in(1, [5]), "1\n",
     lambda inp: streak_gaps([5])),
    # increasing: the whole array is one run -> 5.
    ("op1_2_warm_streak", "increasing", streak_in(5, [1, 2, 3, 4, 5]),
     "5\n", lambda inp: streak_gaps([1, 2, 3, 4, 5])),
    # decreasing: every day breaks the run -> 1.
    ("op1_2_warm_streak", "decreasing", streak_in(5, [5, 4, 3, 2, 1]),
     "1\n", lambda inp: streak_gaps([5, 4, 3, 2, 1])),
    # plateau: 4 > 4 is false (NOT strictly warmer) -> 1.  Pins
    # "strictly".
    ("op1_2_warm_streak", "plateau", streak_in(4, [4, 4, 4, 4]), "1\n",
     lambda inp: streak_gaps([4, 4, 4, 4])),
    # strict: [1,1,2,3] — a non-strict solver reads [1,1,2,3] as one
    # run of length 4; strictly, the run is [1,2,3] (from index 1),
    # length 3.  Pins "strictly" against the plateau-blind reading.
    ("op1_2_warm_streak", "strict", streak_in(4, [1, 1, 2, 3]), "3\n",
     lambda inp: streak_gaps([1, 1, 2, 3])),
    # reset: [1,5,2,3,4] — the run restarts at the drop 5->2; a
    # solver who never resets would answer 4 (counting every rise);
    # the true longest run is [2,3,4], length 3.
    ("op1_2_warm_streak", "reset", streak_in(5, [1, 5, 2, 3, 4]), "3\n",
     lambda inp: streak_gaps([1, 5, 2, 3, 4])),
]


def main():
    built = {}
    written = 0
    for prog, name, inp, hand, oracle_check in FIXTURES:
        if prog not in built:
            built[prog] = build(prog)
        # 1. oracle cross-check of the hand derivation
        want = oracle_check(inp)
        if str(want) + "\n" != hand:
            sys.exit(f"ORACLE MISMATCH {prog}_{name}: hand={hand!r} "
                     f"oracle={want!r}")
        # 2. the bisect oracle double-checks OP 1.1 (different
        #    mechanism again); brute_pairs is O(n^2) and cannot run
        #    on the max fixture, so bisect covers it.
        if prog == "op1_1_pairs":
            n, X = (int(v) for v in inp.split()[0:2])
            a = [int(v) for v in inp.split()[2:]]
            if bisect_pairs(a, X) != want:
                sys.exit(f"BISECT MISMATCH {prog}_{name}: "
                         f"bisect={bisect_pairs(a, X)} hand={want!r}")
        # 3. program must agree with hand
        got = run(built[prog], inp)
        if got != hand:
            sys.exit(f"PROGRAM MISMATCH {prog}_{name}: "
                     f"hand={hand!r} program={got!r}")
        # 4. write only when all three agree
        ipath = os.path.join(HERE, f"{prog}_{name}.in")
        opath = os.path.join(HERE, f"{prog}_{name}.out")
        if os.path.exists(ipath):
            old = open(ipath).read()
            if old != inp:
                if not FORCE:
                    sys.exit(f"existing fixture {prog}_{name}.in differs "
                             f"(use --force to rewrite)")
            oldo = open(opath).read() if os.path.exists(opath) else None
            if oldo is not None and oldo != hand and not FORCE:
                sys.exit(f"existing fixture {prog}_{name}.out differs "
                         f"(use --force to rewrite)")
        with open(ipath, "w") as f:
            f.write(inp)
        with open(opath, "w") as f:
            f.write(hand)
        written += 1
        print(f"OK {prog}_{name}: hand == oracle == program "
              f"({len(inp)} bytes in, {hand.strip()} out)")
    print(f"make_fixtures: {len(FIXTURES)} fixtures verified "
          f"({written} written)")


if __name__ == "__main__":
    main()
