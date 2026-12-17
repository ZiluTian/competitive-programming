#!/usr/bin/env python3
"""Generate and verify the Ch. 19 fixtures in tests/.

Every fixture's expected output below is HAND-DERIVED from the problem
statement (the derivation is written out next to each value), then the
compiled C++ program is run on the input and must agree — the fixture is
only written if program == hand.  Each hand derivation is additionally
cross-checked against tests/oracles.py (a Python big-integer sum that
cannot overflow — correct by construction), so a typo in a hand string
is caught even before the programs run.  The bound arithmetic behind
the fixtures' type claims (which type survives, by how much) is
recomputed by oracles.bound_audit and checked against the hand notes.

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
from oracles import overflow_sum, format_sum, bound_audit  # noqa: E402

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


def pairs_in(pairs):
    return f"{len(pairs)}\n" + "".join(f"{a} {b}\n" for a, b in pairs)


def parse_in(inp):
    toks = inp.split()
    n = int(toks[0])
    return [(int(toks[1 + 2 * i]), int(toks[2 + 2 * i])) for i in range(n)]


# ---------------------------------------------------------------- fixtures
# (name, pairs, hand-derived expected, note)
#
# The worked example (§19.4.2): four pairs, one per interesting regime —
# a product that overflows int32 (10^6 * 2*10^6 = 2*10^12), a tiny one
# (3*4 = 12), a zero product (0 * 3*10^6), and a second over-int32
# product (250000^2 = 6.25*10^10, ~29x int32's max):
#   2,000,000,000,000 + 12 + 0 + 62,500,000,000 = 2,062,500,000,012
EXAMPLE = ([(1000000, 2000000), (3, 4), (0, 3000000), (250000, 250000)],
           "2062500000012\n")

# empty: n = 0 — the degenerate sum.  Hand: 0.
EMPTY = ([], "0\n")

# single_max: the constraint maximum as a single pair — 3*10^6 * 3*10^6
# = 9*10^12 = 9,000,000,000,000.  Hand: 9000000000000.  Type claim:
# this ONE product is 4,190.95x int32's max — an int32 accumulator dies
# on the first line of data, before the sum even starts (the product
# itself does not fit).
SINGLE_MAX = ([(3000000, 3000000)], "9000000000000\n")

# sum_overflow: the OTHER misreading — every product FITS int32
# (2000 * 500000 = 10^9 = 46.6% of int32's max) but the SUM does not:
# 3 * 10^9 = 3,000,000,000, which is ~40% over int32's max.  Hand:
# 3000000000.  This fixture pins the second overflow trap: the
# intermediate is safe, the accumulator is not.
SUM_OVERFLOW = ([(2000, 500000)] * 3, "3000000000\n")

# zeros: the all-zero input — every pair (0, 0) or (0, 3*10^6).  Hand:
# 0.  Pins the degenerate case Ch. 19 §19.5's edge list names first.
ZEROS = ([(0, 0), (0, 3000000), (0, 0), (0, 0)], "0\n")

# mixed: five pairs touching every regime at once — two max-one-sided
# products (3*10^6 each), a 1.5*10^6 squared (2.25*10^12), a zero, and
# a trivial one (700).  Hand:
#   3,000,000 + 3,000,000 + 2,250,000,000,000 + 0 + 700
#   = 2,250,006,000,700
MIXED = ([(3000000, 1), (1, 3000000), (1500000, 1500000), (0, 0),
          (7, 100)], "2250006000700\n")

FIXTURES = [
    ("example", EXAMPLE),
    ("empty", EMPTY),
    ("single_max", SINGLE_MAX),
    ("sum_overflow", SUM_OVERFLOW),
    ("zeros", ZEROS),
    ("mixed", MIXED),
]


def main():
    exe = build("op19_1_overflow")
    # the bound audit: the fixtures' type claims, recomputed from the
    # constraint set (Ch. 19 §19.4.4's numbers)
    audit = bound_audit()
    assert audit["sum_fits_llong"], "bound audit: worst sum must fit ll"
    assert abs(audit["sum_headroom_pct"] - 2.48) < 0.01, \
        f"bound audit: headroom {audit['sum_headroom_pct']}"
    assert audit["product_overflows_int32"], "bound audit: product must " \
        "overflow int32"
    written = 0
    for name, (pairs, hand) in FIXTURES:
        # 1. oracle cross-check of the hand derivation (input parsed
        #    back from the rendered form, so the fixture is checked as
        #    stored; the oracle is a bignum sum — cannot overflow)
        want = format_sum(parse_in(pairs_in(pairs)))
        if want != hand:
            sys.exit(f"ORACLE MISMATCH op19_1_overflow_{name}: "
                     f"hand={hand!r} oracle={want!r}")
        # 2. program must agree with hand (the program's asserts also
        #    run here — they must not fire on legal input)
        got = run(exe, pairs_in(pairs))
        if got != hand:
            sys.exit(f"PROGRAM MISMATCH op19_1_overflow_{name}: "
                     f"hand={hand!r} program={got!r}")
        # 3. write only when both agree; never silently clobber a
        #    different existing fixture (fixtures are committed artifacts)
        ipath = os.path.join(HERE, f"op19_1_overflow_{name}.in")
        opath = os.path.join(HERE, f"op19_1_overflow_{name}.out")
        if os.path.exists(ipath):
            old = open(ipath).read()
            if old != pairs_in(pairs) and not FORCE:
                sys.exit(f"existing fixture op19_1_overflow_{name}.in differs "
                         f"(use --force to rewrite)")
            oldo = open(opath).read() if os.path.exists(opath) else None
            if oldo is not None and oldo != hand and not FORCE:
                sys.exit(f"existing fixture op19_1_overflow_{name}.out differs "
                         f"(use --force to rewrite)")
        with open(ipath, "w") as f:
            f.write(pairs_in(pairs))
        with open(opath, "w") as f:
            f.write(hand)
        written += 1
        print(f"OK op19_1_overflow_{name}: hand == oracle == program "
              f"({len(pairs_in(pairs))} bytes in, {hand.count(chr(10))} lines out)")
    print(f"make_fixtures: {len(FIXTURES)} fixtures verified "
          f"({written} written); bound audit: worst sum "
          f"{audit['worst_sum']} fits ll with "
          f"{audit['sum_headroom_pct']:.2f}% headroom")


if __name__ == "__main__":
    main()
