#!/usr/bin/env python3
"""Checker for OP 14.7: a YES answer must be a closed walk over every edge exactly once; a NO answer must be a graph with no Euler circuit (degree/connectivity theorem).."""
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
    if not orc.check_euler(n, edges, out):
        print("FAIL: circuit invalid or verdict wrong")
        sys.exit(1)
    sys.exit(0)


main()
