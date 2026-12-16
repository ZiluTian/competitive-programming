#!/usr/bin/env python3
"""Checker for CSES 1111: the answer must be a palindromic substring of
the input string of MAXIMAL length (any such substring is accepted)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oracles as orc


def main():
    tokens = open(sys.argv[1]).read().split()
    if not tokens:
        print("FAIL: empty input"); sys.exit(1)
    s = tokens[0]
    out = (sys.stdin.read() if sys.argv[2] == "-"
           else open(sys.argv[2]).read()).split()
    if len(out) != 1:
        print(f"FAIL: expected exactly one line, got {len(out)}")
        sys.exit(1)
    ans = out[0]
    if not orc.check_longest_palindrome(s, ans):
        print(f"FAIL: {ans!r} is not a longest palindromic substring "
              f"of {s!r} (best length "
              f"{orc.longest_palindrome_len(s)})")
        sys.exit(1)
    sys.exit(0)


main()
