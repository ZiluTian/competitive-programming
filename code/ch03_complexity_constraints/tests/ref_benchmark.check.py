#!/usr/bin/env python3
"""Validity checker for ref_benchmark (run_tests.sh checker mode).

Timing output is not reproducible by nature, so this fixture is
validity-checked instead of exact-diffed — the same mode the book's
harness uses for special-judge problems.  The checker asserts:

  1. the header line names the machine run,
  2. exactly the four known loop shapes appear, in order, each with a
     measured rate in ops/s,
  3. every rate lies in a PLAUSIBLE band [10^6, 10^11]: wide enough to
     survive a loaded machine and the sanitizer pass (ASan slows
     memory-bound loops the most), tight enough that a broken program
     (zero rate, garbage, missing shape) fails,
  4. the two caveat lines are present (the chapter's §3.8 point: the
     numbers belong to THIS machine and THIS run).

Usage: python3 ref_benchmark.check.py <input-file> <output-file-or-->
"""
import re
import sys

# Literal shape names (the program prints exactly these).  The regex is
# built from them, so name and pattern can never drift apart.
SHAPES = [
    "seq-add (cache-resident)",
    "branchy (unpredictable)",
    "strided (8 KB stride, 64 MB)",
    "random (64 MB)",
]
LINE = re.compile(
    r"^(" + "|".join(re.escape(s) for s in SHAPES) + r")"
    r"\s+([0-9.]+)e([+-][0-9]+) ops/s")
LO, HI = 1e6, 1e11


def main():
    text = sys.stdin.read()
    lines = text.splitlines()
    if not lines or not lines[0].startswith("benchmark: 4 loop shapes"):
        sys.exit("missing header line")
    found = []
    for ln in lines[1:]:
        m = LINE.match(ln)
        if not m:
            continue
        rate = float(m.group(2)) * 10 ** int(m.group(3))
        if not (LO <= rate <= HI):
            sys.exit(f"implausible rate {rate:.3e} for {m.group(1)}")
        found.append(m.group(1))
    if found != SHAPES:
        sys.exit(f"shapes wrong or out of order: {found}")
    if len(lines) < 2 or not lines[-2].startswith("note: rates are THIS machine"):
        sys.exit("missing machine caveat")
    if "section 3.8" not in lines[-1]:
        sys.exit("missing judge caveat")
    sys.exit(0)


if __name__ == "__main__":
    main()
