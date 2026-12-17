#!/usr/bin/env python3
"""Generate and verify the Ch. 18 fixtures in tests/.

Every fixture's expected output below is HAND-DERIVED from the problem
statement (the derivation is written out next to each value), then the
compiled C++ program is run on the input and must agree — the fixture is
only written if program == hand.  Each hand derivation is additionally
cross-checked against tests/oracles.py (two independent mechanisms: the
binary-search prefix plan for the full output, and subset enumeration for
the optimality of the plan count), so a typo in a hand string is caught
even before the programs run.

The max fixture's input is generated (26 lines, costs 1..26); its
expected output is hand-derived from the triangular-number pattern
k(k+1)/2 (ATTEMPT through k = 24, where the cumulative hits T = 300
exactly; SKIP at k = 25, 325 > 300) and cross-checked with the oracle.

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
from oracles import prefix_plan, format_plan, brute_max_count  # noqa: E402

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


def plan_in(problems, T):
    """Render (id, cost) pairs + remaining time as the input format."""
    return f"{len(problems)} {T}\n" + \
        "".join(f"{i} {c}\n" for i, c in problems)


def parse_in(inp):
    toks = inp.split()
    n, T = int(toks[0]), int(toks[1])
    problems = [(toks[2 + 2 * i], int(toks[3 + 2 * i])) for i in range(n)]
    return problems, T


# ---------------------------------------------------------------- fixtures
# (name, problems, T, hand-derived expected, note)
#
# The worked contest checkpoint (§18.4.2): five unsolved problems, 100
# minutes left.  Sorted by cost: D 20, A 30, B 40, E 60, C 90.
# Cumulative: 20, 50, 90, 150, 240.  ATTEMPT while cum <= 100: D, A, B.
# E (150) and C (240) exceed the clock -> SKIP.  plan: 3, slack 100-90 = 10.
EXAMPLE = ([("B", 40), ("A", 30), ("C", 90), ("D", 20), ("E", 60)], 100,
           "D 20 20 ATTEMPT\n"
           "A 30 50 ATTEMPT\n"
           "B 40 90 ATTEMPT\n"
           "E 60 150 SKIP\n"
           "C 90 240 SKIP\n"
           "plan: 3\n"
           "slack: 10\n")

# exact_fit: the equality boundary — the last ATTEMPT lands cum == T.
# Sorted: C 10 (10), B 20 (30), A 30 (60 == T).  plan: 3, slack: 0.
EXACT_FIT = ([("A", 30), ("B", 20), ("C", 10)], 60,
             "C 10 10 ATTEMPT\n"
             "B 20 30 ATTEMPT\n"
             "A 30 60 ATTEMPT\n"
             "plan: 3\n"
             "slack: 0\n")

# nothing_fits: T = 0 — the clock is gone.  Both cumulative sums (5, 12)
# exceed 0.  plan: 0, slack: 0.
NOTHING_FITS = ([("A", 5), ("B", 7)], 0,
                "A 5 5 SKIP\n"
                "B 7 12 SKIP\n"
                "plan: 0\n"
                "slack: 0\n")

# one_over: a single problem whose cost exceeds T.  plan: 0, and the
# slack is the FULL T (nothing was consumed) — distinct from nothing_fits,
# where slack is 0 because T itself was 0.
ONE_OVER = ([("A", 6)], 5,
            "A 6 6 SKIP\n"
            "plan: 0\n"
            "slack: 5\n")

# ties: three problems at cost 10, T = 20.  Cost ties break by input
# order: A (cum 10, ATTEMPT), B (cum 20 == T, ATTEMPT), C (cum 30, SKIP).
# plan: 2, slack: 0.
TIES = ([("A", 10), ("B", 10), ("C", 10)], 20,
        "A 10 10 ATTEMPT\n"
        "B 10 20 ATTEMPT\n"
        "C 10 30 SKIP\n"
        "plan: 2\n"
        "slack: 0\n")

# max: the constraint maximum — n = 26, ids A..Z in order, costs 1..26,
# T = 300.  Costs are already ascending and distinct, so the sorted order
# is the input order; the cumulative after k problems is the triangular
# number k(k+1)/2.  k = 24 gives 300 == T (ATTEMPT — equality counts);
# k = 25 gives 325 > T (SKIP); k = 26 gives 351 (SKIP).
# plan: 24, slack: 0.
MAX_PROBLEMS = [(chr(ord('A') + i), i + 1) for i in range(26)]
_max_lines = []
_cum = 0
for _k, (_id, _c) in enumerate(MAX_PROBLEMS, start=1):
    _cum += _c
    _max_lines.append(f"{_id} {_c} {_cum} "
                      + ("ATTEMPT" if _cum <= 300 else "SKIP"))
MAX = (MAX_PROBLEMS, 300,
       "\n".join(_max_lines) + "\nplan: 24\nslack: 0\n")

FIXTURES = [
    ("example", EXAMPLE),
    ("exact_fit", EXACT_FIT),
    ("nothing_fits", NOTHING_FITS),
    ("one_over", ONE_OVER),
    ("ties", TIES),
    ("max", MAX),
]


def main():
    exe = build("op18_1_pacing")
    written = 0
    for name, (problems, T, hand) in FIXTURES:
        inp = plan_in(problems, T)
        # 1. oracle cross-check #1: the full plan via binary search
        want = format_plan(problems, T)
        if want != hand:
            sys.exit(f"ORACLE MISMATCH op18_1_pacing_{name}: "
                     f"hand={hand!r} oracle={want!r}")
        # 2. oracle cross-check #2: the plan count is the exhaustive
        #    optimum (all fixtures have n <= 26; combinations of 26 is
        #    too big, so the enumeration runs only where affordable —
        #    here n <= 5 except max; max's optimality is verified by the
        #    triangular-number closed form instead, which IS the hand
        #    derivation, so the stress suite's exhaustive checks carry
        #    the weight at scale)
        if len(problems) <= 14:
            brute = brute_max_count(problems, T)
            hand_plan = int(hand.split("plan: ")[1].split("\n")[0])
            if brute != hand_plan:
                sys.exit(f"BRUTE MISMATCH op18_1_pacing_{name}: "
                         f"hand plan={hand_plan} brute={brute}")
        else:
            # n > 14: subset enumeration is unaffordable; verify
            # optimality with the exchange bound instead (Ch. 11): the
            # plan count k must satisfy sum(k cheapest) <= T < sum(k+1
            # cheapest) — a k-set costs at least the k-cheapest sum, so
            # no (k+1)-set can fit when that sum exceeds T.
            hand_plan = int(hand.split("plan: ")[1].split("\n")[0])
            costs = sorted(c for _, c in problems)
            if not (sum(costs[:hand_plan]) <= T
                    and (hand_plan == len(costs)
                         or sum(costs[:hand_plan + 1]) > T)):
                sys.exit(f"EXCHANGE-BOUND MISMATCH op18_1_pacing_{name}: "
                         f"hand plan={hand_plan} violates the k-cheapest "
                         f"lower bound")
        # 3. program must agree with hand
        got = run(exe, inp)
        if got != hand:
            sys.exit(f"PROGRAM MISMATCH op18_1_pacing_{name}: "
                     f"hand={hand!r} program={got!r}")
        # 4. write only when both agree; never silently clobber
        ipath = os.path.join(HERE, f"op18_1_pacing_{name}.in")
        opath = os.path.join(HERE, f"op18_1_pacing_{name}.out")
        if os.path.exists(ipath):
            old = open(ipath).read()
            if old != inp and not FORCE:
                sys.exit(f"existing fixture op18_1_pacing_{name}.in differs "
                         f"(use --force to rewrite)")
            oldo = open(opath).read() if os.path.exists(opath) else None
            if oldo is not None and oldo != hand and not FORCE:
                sys.exit(f"existing fixture op18_1_pacing_{name}.out differs "
                         f"(use --force to rewrite)")
        with open(ipath, "w") as f:
            f.write(inp)
        with open(opath, "w") as f:
            f.write(hand)
        written += 1
        print(f"OK op18_1_pacing_{name}: hand == oracle == program "
              f"({len(inp)} bytes in, {hand.count(chr(10))} lines out)")
    print(f"make_fixtures: {len(FIXTURES)} fixtures verified "
          f"({written} written)")


if __name__ == "__main__":
    main()
