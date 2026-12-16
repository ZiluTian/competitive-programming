#!/usr/bin/env python3
"""Checker for CSES 1682: YES iff strongly connected; a NO witness pair (a, b) must truly have no route a -> b.."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oracles as orc  # noqa: E402


def main():
    tokens = open(sys.argv[1]).read().split()
    n, m = int(tokens[0]), int(tokens[1])
    edges = [(int(tokens[2 + 2 * i]), int(tokens[3 + 2 * i]))
             for i in range(m)]
    out = (sys.stdin.read() if sys.argv[2] == "-"
           else open(sys.argv[2]).read()).split()
    if not orc.check_routes_verdict(n, edges, out):
        print("FAIL: verdict/witness invalid")
        sys.exit(1)
    sys.exit(0)


main()
