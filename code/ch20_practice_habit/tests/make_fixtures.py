#!/usr/bin/env python3
"""Generate and verify the Ch. 20 fixtures in tests/.

Every fixture's expected output below is HAND-DERIVED from the problem
statement (the derivation is written out next to each value), then the
compiled C++ program is run on the input and must agree — the fixture is
only written if program == hand.  Each hand derivation is additionally
cross-checked against tests/oracles.py (a two-pass mechanism: graduation
scan, then list-based replay — no shared code with the C++'s single
incremental pass), so a typo in a hand string is caught even before the
programs run.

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
from oracles import schedule, parse_log  # noqa: E402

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


def log_in(entries, D):
    return f"{len(entries)} {D}\n" + \
        "".join(f"{x} {d} {ev}\n" for x, d, ev in entries)


def parse_in(inp):
    log, D = parse_log(inp)
    return log, D


# ---------------------------------------------------------------- fixtures
# (name, entries, D, hand-derived expected, note)
#
# The worked example (§20.4.2): three techniques, eight log entries,
# today = day 20.  Hand trace of the schedule (intervals 1,3,7,15,31,
# rolling re-anchor on each success; MISSED demotes to +1):
#   A 1 LEARN          -> due 1+1   = 2
#   B 2 LEARN          -> due 2+1   = 3
#   A 5 REVIEW_OK      -> due 5+3   = 8   (1st success: interval[1])
#   B 6 REVIEW_OK      -> due 6+3   = 9
#   C 7 LEARN          -> due 7+1   = 8
#   A 8 REVIEW_OK      -> due 8+7   = 15  (2nd success: interval[2])
#   B 9 REVIEW_OK      -> due 9+7   = 16
#   C 20 REVIEW_MISSED -> DEMOTE: due 20+1 = 21
# At D = 20: A due (15 <= 20, overdue 5), B due (16, overdue 4),
# C not due (21 > 20).  Queue: most overdue first -> A 5, B 4.
EXAMPLE = ([ ("A", 1, "LEARN"), ("B", 2, "LEARN"), ("A", 5, "REVIEW_OK"),
             ("B", 6, "REVIEW_OK"), ("C", 7, "LEARN"), ("A", 8, "REVIEW_OK"),
             ("B", 9, "REVIEW_OK"), ("C", 20, "REVIEW_MISSED")], 20,
           "A next:15 overdue:5\n"
           "B next:16 overdue:4\n"
           "C next:21 overdue:-\n"
           "queue: 2\n"
           "A 5\n"
           "B 4\n")

# graduated: five successes consume intervals 1,3,7,15,31 and the
# technique graduates — it leaves the queue.  Hand trace:
#   A 1 LEARN   -> due 2
#   A 2 OK      -> due 2+3  = 5
#   A 5 OK      -> due 5+7  = 12
#   A 12 OK     -> due 12+15 = 27
#   A 27 OK     -> due 27+31 = 58
#   A 58 OK     -> 5th success -> GRADUATED
# D = 60 (after graduation): A GRADUATED, queue empty.  The full
# on-time span is 1+3+7+15+31 = 57 days (the chapter's graduation
# arithmetic).
GRADUATED = ([ ("A", 1, "LEARN"), ("A", 2, "REVIEW_OK"),
               ("A", 5, "REVIEW_OK"), ("A", 12, "REVIEW_OK"),
               ("A", 27, "REVIEW_OK"), ("A", 58, "REVIEW_OK")], 60,
             "A GRADUATED -\n"
             "queue: 0\n")

# demoted: a MISSED review restarts the schedule.  Hand trace:
#   A 1 LEARN   -> due 2
#   A 3 OK      -> due 3+3 = 6   (1st success)
#   A 10 MISSED -> DEMOTE: due 10+1 = 11
# D = 12: due (11 <= 12), overdue 1.
DEMOTED = ([ ("A", 1, "LEARN"), ("A", 3, "REVIEW_OK"),
             ("A", 10, "REVIEW_MISSED")], 12,
           "A next:11 overdue:1\n"
           "queue: 1\n"
           "A 1\n")

# due_tie: the due-today boundary (overdue 0) AND the queue tie-break
# (equal overdue -> alphabetical).  Hand trace:
#   A 1 LEARN -> due 2
#   A 2 OK    -> due 2+3 = 5
#   B 4 LEARN -> due 4+1 = 5
# D = 5: BOTH due exactly today, overdue 0 each.  Queue ties by letter:
# A 0 then B 0.
DUE_TIE = ([ ("A", 1, "LEARN"), ("A", 2, "REVIEW_OK"),
             ("B", 4, "LEARN")], 5,
           "A next:5 overdue:0\n"
           "B next:5 overdue:0\n"
           "queue: 2\n"
           "A 0\n"
           "B 0\n")

# empty: m = 0 — no techniques, no reviews, empty queue.
EMPTY = ([], 5, "queue: 0\n")

# post_graduation: graduation is ABSORBING — events after the fifth
# success change nothing, including a MISSED (which would demote a
# not-yet-graduated technique).  Hand trace: the first six entries are
# the graduated fixture's (A graduates at day 58); then
#   A 60 REVIEW_OK    -> ignored (graduated)
#   A 61 REVIEW_MISSED -> ignored (graduated — no demotion)
# D = 62: A GRADUATED, queue empty.
POST_GRAD = ([ ("A", 1, "LEARN"), ("A", 2, "REVIEW_OK"),
               ("A", 5, "REVIEW_OK"), ("A", 12, "REVIEW_OK"),
               ("A", 27, "REVIEW_OK"), ("A", 58, "REVIEW_OK"),
               ("A", 60, "REVIEW_OK"), ("A", 61, "REVIEW_MISSED")], 62,
             "A GRADUATED -\n"
             "queue: 0\n")

FIXTURES = [
    ("example", EXAMPLE),
    ("graduated", GRADUATED),
    ("demoted", DEMOTED),
    ("due_tie", DUE_TIE),
    ("empty", EMPTY),
    ("post_graduation", POST_GRAD),
]


def main():
    exe = build("op20_1_review_scheduler")
    written = 0
    for name, (entries, D, hand) in FIXTURES:
        inp = log_in(entries, D)
        # 1. oracle cross-check of the hand derivation (input parsed
        #    back from the rendered form, so the fixture is checked as
        #    stored)
        log, Dp = parse_in(inp)
        assert Dp == D
        want = schedule(log, D)
        if want != hand:
            sys.exit(f"ORACLE MISMATCH op20_1_review_scheduler_{name}: "
                     f"hand={hand!r} oracle={want!r}")
        # 2. program must agree with hand
        got = run(exe, inp)
        if got != hand:
            sys.exit(f"PROGRAM MISMATCH op20_1_review_scheduler_{name}: "
                     f"hand={hand!r} program={got!r}")
        # 3. write only when both agree; never silently clobber a
        #    different existing fixture (fixtures are committed artifacts)
        ipath = os.path.join(HERE, f"op20_1_review_scheduler_{name}.in")
        opath = os.path.join(HERE, f"op20_1_review_scheduler_{name}.out")
        if os.path.exists(ipath):
            old = open(ipath).read()
            if old != inp and not FORCE:
                sys.exit(f"existing fixture op20_1_review_scheduler_{name}.in "
                         f"differs (use --force to rewrite)")
            oldo = open(opath).read() if os.path.exists(opath) else None
            if oldo is not None and oldo != hand and not FORCE:
                sys.exit(f"existing fixture op20_1_review_scheduler_{name}.out "
                         f"differs (use --force to rewrite)")
        with open(ipath, "w") as f:
            f.write(inp)
        with open(opath, "w") as f:
            f.write(hand)
        written += 1
        print(f"OK op20_1_review_scheduler_{name}: hand == oracle == program "
              f"({len(inp)} bytes in, {hand.count(chr(10))} lines out)")
    print(f"make_fixtures: {len(FIXTURES)} fixtures verified "
          f"({written} written)")


if __name__ == "__main__":
    main()
