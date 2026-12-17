#!/usr/bin/env python3
"""Checker for P5.9 (CSES 1164 Room Allocation).

Usage: python3 p5_9_room_allocation.check.py <input-file> -
Exits 0 iff: k equals the independently-computed sweep minimum, every room
number is in 1..k, and each room's customers (by arrival) satisfy
departure < next arrival.  Validated by oracles.py, never by the solution.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oracles as orc  # noqa: E402


def main():
    with open(sys.argv[1]) as f:
        toks = f.read().split()
    n = int(toks[0])
    customers = [(int(toks[1 + 2 * i]), int(toks[2 + 2 * i])) for i in range(n)]
    out = sys.stdin.read().split()
    if len(out) != n + 1:
        sys.exit(1)
    k = int(out[0])
    assign = [int(t) for t in out[1:1 + n]]
    sys.exit(0 if orc.valid_room_allocation(customers, k, assign) else 1)


if __name__ == "__main__":
    main()
