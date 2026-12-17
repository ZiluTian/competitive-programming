#!/usr/bin/env python3
"""Checker for P5.2 (CSES 1640 Sum of Two Values).

Usage: python3 p5_2_sum_two_values.check.py <input-file> -
The solution's stdout is piped to stdin.  Exits 0 iff the output is a valid
pair (or IMPOSSIBLE exactly when no pair exists), validated by oracles.py's
brute-force existence check — never by trusting the solution.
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
    sys.exit(0 if orc.valid_two_values(a, x, out) else 1)


if __name__ == "__main__":
    main()
