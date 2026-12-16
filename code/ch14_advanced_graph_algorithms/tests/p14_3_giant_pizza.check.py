#!/usr/bin/env python3
"""Checker for CSES 1684: the symbols must satisfy every wish, or the formula must be truly unsatisfiable (IMPOSSIBLE).."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oracles as orc  # noqa: E402


def main():
    tokens = open(sys.argv[1]).read().split()
    n, m = int(tokens[0]), int(tokens[1])
    clauses = orc.parse_wishes(tokens[2:])
    out = (sys.stdin.read() if sys.argv[2] == "-"
           else open(sys.argv[2]).read()).split()
    if not orc.check_pizza(m, clauses, out):
        print("FAIL: assignment invalid or IMPOSSIBLE unproven")
        sys.exit(1)
    sys.exit(0)


main()
