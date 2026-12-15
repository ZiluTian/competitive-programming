#!/usr/bin/env python3
"""Checker for op11_4: validate the printed start (or -1)."""
import sys

def main():
    data = open(sys.argv[1]).read().split()
    out = (sys.stdin.read() if sys.argv[2] == "-"
           else open(sys.argv[2]).read()).split()
    n = int(data[0])
    gas = list(map(int, data[1:1 + n]))
    cost = list(map(int, data[1 + n:1 + 2 * n]))
    if len(out) != 1:
        print("FAIL: expected exactly one line"); sys.exit(1)
    start = int(out[0])
    total = sum(g - c for g, c in zip(gas, cost))
    if total < 0:
        if start != -1:
            print(f"FAIL: total < 0 but start={start}"); sys.exit(1)
        sys.exit(0)
    if not (0 <= start < n):
        print(f"FAIL: start={start} out of range"); sys.exit(1)
    tank = 0
    for i in range(n):
        j = (start + i) % n
        tank += gas[j] - cost[j]
        if tank < 0:
            print(f"FAIL: tour from {start} dies at step {i}"); sys.exit(1)
    sys.exit(0)

main()
