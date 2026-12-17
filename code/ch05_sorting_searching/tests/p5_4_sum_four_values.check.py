#!/usr/bin/env python3
"""Checker for P5.4 (CSES 1642 Sum of Four Values).

Usage: python3 p5_4_sum_four_values.check.py <input-file> -
Exits 0 iff the output is a valid quadruple (or IMPOSSIBLE exactly when no
quadruple exists), validated by oracles.py's O(n^4) brute force.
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
    sys.exit(0 if orc.valid_four_values(a, x, out) else 1)


if __name__ == "__main__":
    main()
