#!/usr/bin/env python3
"""Stress: p8_6 grid paths vs DFS recursion and (trap-free) combinatorics."""
import os
import random
import sys
from functools import lru_cache
from math import comb

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from stress_lib import build, run, dump_failure  # noqa: E402

ITERS = 300
MOD = 10**9 + 7


def dfs_paths(grid, n):
    @lru_cache(None)
    def f(i, j):
        if grid[i][j] == "*":
            return 0
        if i == n - 1 and j == n - 1:
            return 1
        total = 0
        if i + 1 < n:
            total += f(i + 1, j)
        if j + 1 < n:
            total += f(i, j + 1)
        return total
    return f(0, 0) % MOD


def main():
    rng = random.Random(90210)
    b = build("p8_6_grid_paths")
    for it in range(ITERS):
        n = rng.randint(1, 6)
        trap_free = it % 3 == 0
        if trap_free:
            grid = [["."] * n for _ in range(n)]
        else:
            grid = [["*" if rng.random() < 0.25 else "." for _ in range(n)]
                    for _ in range(n)]
            grid[0][0] = "."
            grid[n - 1][n - 1] = "."
        inp = f"{n}\n" + "".join("".join(row) + "\n" for row in grid)
        got = int(run(b, inp).strip())
        exp = dfs_paths(grid, n)
        if trap_free:
            exp2 = comb(2 * n - 2, n - 1) % MOD
            if exp != exp2:
                dump_failure("grid_formula", inp, str(exp), str(exp2))
        if got != exp:
            dump_failure("grid_paths", inp, str(got), str(exp))
    print(f"stress_grid_paths: {ITERS} iterations OK")


if __name__ == "__main__":
    main()
