#!/usr/bin/env python3
"""Stress: p8_2 minimizing coins, p8_3 coin combinations I (ordered),
p8_4 coin combinations II (unordered) vs enumeration/BFS oracles."""
import os
import random
import sys
from collections import deque
from functools import lru_cache

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from stress_lib import build, run, dump_failure  # noqa: E402

ITERS = 300


def oracle_min_coins(coins, x):
    """BFS on residues 0..x: fewest coins summing to exactly x."""
    dist = [-1] * (x + 1)
    dist[0] = 0
    q = deque([0])
    while q:
        s = q.popleft()
        for c in coins:
            if s + c <= x and dist[s + c] == -1:
                dist[s + c] = dist[s] + 1
                q.append(s + c)
    return dist[x]


def oracle_ordered(coins, x):
    """Count ordered sequences (compositions) with parts from coins."""
    @lru_cache(None)
    def f(s):
        if s == 0:
            return 1
        return sum(f(s - c) for c in coins if c <= s)
    return f(x)


def oracle_unordered(coins, x):
    """Count multisets: coin-outer recursion (independent of sum-outer)."""
    @lru_cache(None)
    def f(i, s):
        if s == 0:
            return 1
        if i == len(coins):
            return 0
        total = 0
        k = 0
        while k * coins[i] <= s:
            total += f(i + 1, s - k * coins[i])
            k += 1
        return total
    return f(0, x)


def main():
    rng = random.Random(20261215)
    b2, b3, b4 = build("p8_2_minimizing_coins"), build(
        "p8_3_coin_combinations_i"), build("p8_4_coin_combinations_ii")
    for it in range(ITERS):
        n = rng.randint(1, 5)
        coins = sorted(rng.sample(range(1, 10), n))
        x = rng.randint(1, 25)
        inp = f"{n} {x}\n{' '.join(map(str, coins))}\n"

        got = run(b2, inp).strip()
        exp = oracle_min_coins(coins, x)
        if int(got) != exp:
            dump_failure("min_coins", inp, got, str(exp))

        got = run(b3, inp).strip()
        exp = oracle_ordered(coins, x)
        if int(got) != exp:
            dump_failure("combos_ordered", inp, got, str(exp))

        got = run(b4, inp).strip()
        exp = oracle_unordered(coins, x)
        if int(got) != exp:
            dump_failure("combos_unordered", inp, got, str(exp))
    print(f"stress_coin_dp: {ITERS} iterations OK")


if __name__ == "__main__":
    main()
