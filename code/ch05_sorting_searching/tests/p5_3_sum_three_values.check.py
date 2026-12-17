#!/usr/bin/env python3
"""Checker for P5.3 (CSES 1641 Sum of Three Values).

Usage: python3 p5_3_sum_three_values.check.py <input-file> -
Exits 0 iff the output is a valid triple (or IMPOSSIBLE exactly when no
triple exists), validated by oracles.py's O(n^3) brute force.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oracles as orc  # noqa: E402


def main():
    with open(sys.argv[1]) as f:
        toks = f.read().split()
    n, x = int(toks[0]), int(toks[1])
    a = [int(t) for t in toks[2:2 + n]]
    out = sys.stdin.read().split()
    sys.exit(0 if orc.valid_three_values(a, x, out) else 1)


if __name__ == "__main__":
    main()
