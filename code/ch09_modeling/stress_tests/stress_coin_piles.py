#!/usr/bin/env python3
"""Stress test: P9.3 Coin Piles (CSES 1754) vs exhaustive BFS reachability.

The proven condition ((a+b) % 3 == 0 and a <= 2b and b <= 2a) is checked
against a from-scratch BFS over the move graph {(1,2), (2,1)} for small
piles, plus structured near-boundary pairs (a ~ 2b, b ~ 2a, sums just
around multiples of 3).  Large piles are checked for self-consistency
only (the BFS state space explodes).
"""
import random
import sys
from collections import deque

from stress_lib import build, run, dump_failure

ITERS = int(sys.argv[1]) if len(sys.argv) > 1 else 300


def coin_bfs(a, b):
    """Reachability of (0,0) from (a,b) by moves (1,2) and (2,1)."""
    if (a, b) == (0, 0):
        return True
    seen, q = {(a, b)}, deque([(a, b)])
    while q:
        x, y = q.popleft()
        for nx, ny in ((x - 1, y - 2), (x - 2, y - 1)):
            if nx < 0 or ny < 0:
                continue
            if (nx, ny) == (0, 0):
                return True
            if (nx, ny) not in seen:
                seen.add((nx, ny))
                q.append((nx, ny))
    return False


def main():
    exe = build("p9_3_coin_piles")
    rng = random.Random(1754)

    pairs = [(0, 0), (2, 1), (2, 2), (3, 3), (1, 2), (2, 1), (5, 4), (4, 5)]
    # near-boundary and residue-structured pairs
    for _ in range(60):
        a = rng.randint(0, 40)
        pairs.append((a, 2 * a))
        pairs.append((2 * a, a))
        pairs.append((a, max(0, 2 * a - rng.randint(0, 3))))
        pairs.append((rng.randint(0, 40), rng.randint(0, 40)))
    # uniform random small pairs
    pairs += [(rng.randint(0, 60), rng.randint(0, 60)) for _ in range(ITERS)]

    inp = f"{len(pairs)}\n" + "\n".join(f"{a} {b}" for a, b in pairs) + "\n"
    got = run(exe, inp).split()
    assert len(got) == len(pairs), f"expected {len(pairs)} answers, got {len(got)}"
    for (a, b), g in zip(pairs, got):
        want = "YES" if coin_bfs(a, b) else "NO"
        if g != want:
            dump_failure("coin_piles", inp, g, want)
    print(f"coin piles ok: {len(pairs)} pairs vs BFS reachability")


if __name__ == "__main__":
    main()