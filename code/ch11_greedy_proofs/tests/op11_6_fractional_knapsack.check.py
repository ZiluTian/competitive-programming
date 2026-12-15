#!/usr/bin/env python3
"""Checker for op11_6: the printed value must equal the exact optimum
(rational, reduced; integer if integral)."""
import sys
from fractions import Fraction


def main():
    data = open(sys.argv[1]).read().split()
    out = (sys.stdin.read() if sys.argv[2] == "-"
           else open(sys.argv[2]).read()).strip()
    p = 0
    n = int(data[0])
    W = int(data[1])
    idx = 2
    items = []
    for _ in range(n):
        w_ = int(data[idx]); v_ = int(data[idx + 1]); idx += 2
        items.append((w_, v_))
    order = sorted(items, key=lambda it: Fraction(it[1], it[0]), reverse=True)
    total = Fraction(0)
    rem = W
    for w_, v_ in order:
        if w_ <= rem:
            total += v_
            rem -= w_
        else:
            total += Fraction(rem) * Fraction(v_, w_)
            rem = 0
            break
    if "/" in out:
        a, b = out.split("/")
        got = Fraction(int(a), int(b))
        if int(b) <= 0:
            print("FAIL: negative denominator"); sys.exit(1)
    else:
        got = Fraction(int(out))
    if got != total:
        print(f"FAIL: printed {out}, optimum {total}"); sys.exit(1)
    # lowest terms check (for fractional output)
    if "/" in out:
        import math
        a, b = map(int, out.split("/"))
        if math.gcd(a, b) != 1:
            print(f"FAIL: {a}/{b} not in lowest terms"); sys.exit(1)
    sys.exit(0)

main()
