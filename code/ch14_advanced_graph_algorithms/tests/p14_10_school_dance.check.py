#!/usr/bin/env python3
"""Checker for CSES 1696: the pairs must be a valid matching of MAXIMUM size (Hopcroft-Karp oracle).."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oracles as orc  # noqa: E402


def main():
    tokens = open(sys.argv[1]).read().split()
    n, m, k = int(tokens[0]), int(tokens[1]), int(tokens[2])
    pairs = [(int(tokens[3 + 2 * i]), int(tokens[4 + 2 * i]))
             for i in range(k)]
    out = (sys.stdin.read() if sys.argv[2] == "-"
           else open(sys.argv[2]).read()).split()
    if not orc.check_matching(n, m, pairs, out):
        print("FAIL: matching invalid or not maximum")
        sys.exit(1)
    sys.exit(0)


main()
