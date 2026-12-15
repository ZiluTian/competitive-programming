#!/usr/bin/env python3
"""Stress: knapsack_01, bounded_knapsack, subset_sums vs subset enumeration."""
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from stress_lib import build, run, dump_failure  # noqa: E402

ITERS = 300


def main():
    rng = random.Random(8115)
    bk = build("knapsack_01")
    bb = build("bounded_knapsack")
    bs = build("subset_sums")
    for it in range(ITERS):
        # --- 0/1 knapsack: compare value; verify the printed selection ---
        n = rng.randint(1, 9)
        W = rng.randint(1, 25)
        items = [(rng.randint(1, 15), rng.randint(1, 15)) for _ in range(n)]
        inp = f"{n} {W}\n" + "".join(f"{w} {v}\n" for w, v in items)
        got = run(bk, inp).split()
        exp_val = 0
        for mask in range(1 << n):
            tw = sum(items[i][0] for i in range(n) if mask >> i & 1)
            if tw <= W:
                tv = sum(items[i][1] for i in range(n) if mask >> i & 1)
                exp_val = max(exp_val, tv)
        if int(got[0]) != exp_val:
            dump_failure("knapsack_value", inp, run(bk, inp), str(exp_val))
        # selection feasibility + value check
        idx = [int(t) - 1 for t in got[1:]]
        tw = sum(items[i][0] for i in idx)
        tv = sum(items[i][1] for i in idx)
        if tw > W or tv != exp_val:
            dump_failure("knapsack_selection", inp, str(idx), f"feasible={tw <= W}, value={tv}")

        # --- bounded knapsack: expand counts, enumerate ---
        n = rng.randint(1, 4)
        cap = rng.randint(1, 20)
        kinds = []
        for _ in range(n):
            w, v = rng.randint(1, 9), rng.randint(1, 15)
            c = rng.randint(1, 3)
            kinds.append((w, v, c))
        expanded = [(w, v) for w, v, c in kinds for _ in range(c)]
        if len(expanded) > 12:  # keep 2^k small
            continue
        inp = f"{n} {cap}\n" + "".join(f"{w} {v} {c}\n" for w, v, c in kinds)
        got = int(run(bb, inp).strip())
        exp = 0
        for mask in range(1 << len(expanded)):
            tw = sum(expanded[i][0] for i in range(len(expanded)) if mask >> i & 1)
            if tw <= cap:
                exp = max(exp, sum(expanded[i][1] for i in range(len(expanded)) if mask >> i & 1))
        if got != exp:
            dump_failure("bounded", inp, str(got), str(exp))

        # --- subset sums: each coin once, positive reachable sums <= X ---
        n = rng.randint(1, 8)
        X = rng.randint(1, 40)
        coins = [rng.randint(1, 30) for _ in range(n)]
        inp = f"{n} {X}\n{' '.join(map(str, coins))}\n"
        got = run(bs, inp).split()
        reach = {0}
        for c in coins:
            reach |= {s + c for s in reach}
        exp = sorted(s for s in reach if 0 < s <= X)
        if got != list(map(str, exp)):
            dump_failure("subset_sums", inp, " ".join(got), " ".join(map(str, exp)))
    print(f"stress_knapsack: {ITERS} iterations OK")


if __name__ == "__main__":
    main()
