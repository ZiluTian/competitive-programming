#!/usr/bin/env python3
"""Stress test: the eight cited CSES solutions against independent oracles.

Each oracle is a different algorithm/paradigm from the C++ solution, so
agreement is evidence both are right (not a tautology):

p11_1 stick lengths    : min-cost over every target x (brute force), not median
p11_2 missing coin sum : subset-sum reachability DP, not the sorted invariant
p11_3 removing digits  : memoized DP f[v] = min steps, not largest-digit greedy
p11_4 collecting nums  : simulate the actual round process, not descent count
p11_5 tasks/deadlines  : brute force over all orderings (n <= 7), not SPT
p11_6 factory machines : linear scan of T (not binary search); same feasibility
                         lemma but an independent search
p11_7 towers           : memoized placement search, not best-fit multiset
p11_8 concert tickets  : linear scan for the best ticket, not multiset bisect

Usage: python3 stress_p11.py [iterations]   (default 300)
"""
import itertools
import random
import sys
from functools import lru_cache

from stress_lib import build, run, dump_failure

ITERS = int(sys.argv[1]) if len(sys.argv) > 1 else 300

# ------------------------------------------------------------- oracles

def o_stick_lengths(p):
    """Minimize total |p_i - x| by trying every integer target in range."""
    lo, hi = min(p), max(p)
    return min(sum(abs(x - t) for x in p) for t in range(lo, hi + 1))


def o_missing_coin(coins):
    """Exact subset-sum reachability up to sum+1; first unreachable value."""
    total = sum(coins)
    reach = [False] * (total + 2)
    reach[0] = True
    for c in coins:
        for v in range(total, c - 1, -1):
            if reach[v - c]:
                reach[v] = True
    for v in range(1, total + 2):
        if not reach[v]:
            return v
    return total + 1


def o_removing_digits(n):
    """DP: f[v] = min steps to reach 0 from v (f[0] = 0)."""
    f = [0] * (n + 1)
    for v in range(1, n + 1):
        best = float("inf")
        for ch in str(v):
            d = int(ch)
            if d and f[v - d] + 1 < best:
                best = f[v - d] + 1
        f[v] = best
    return f[n]


def o_collecting(arr):
    """Simulate the real process: each round scans left to right collecting
    the next needed value whenever encountered; count rounds."""
    n = len(arr)
    needed = 1
    rounds = 0
    while needed <= n:
        rounds += 1
        for v in arr:
            if v == needed:
                needed += 1
                if needed > n:
                    break
    return rounds


def o_tasks_brute(tasks):
    """Brute force over all orderings: reward = sum(d) - sum(finish)."""
    best = None
    for perm in itertools.permutations(tasks):
        t = 0
        sum_f = 0
        for a, d in perm:
            t += a
            sum_f += t
        val = sum(d for _, d in perm) - sum_f
        if best is None or val > best:
            best = val
    return best


def o_factory_linear(t, ks):
    """Linear scan of T from 1 upward; feasibility = sum floor(T/k) >= t."""
    T = 1
    while sum(T // k for k in ks) < t:
        T += 1
    return T


def o_towers_brute(cubes):
    """Memoized search over placements: min number of towers."""
    cubes = tuple(cubes)

    @lru_cache(None)
    def go(i, tops):
        if i == len(cubes):
            return 0
        k = cubes[i]
        best = 1 + go(i + 1, tuple(sorted(tops + (k,))))   # new tower
        for j, t in enumerate(tops):
            if t > k:                                       # place on tower t
                nt = tuple(sorted(tops[:j] + tops[j + 1:] + (k,)))
                cand = go(i + 1, nt)
                if cand < best:
                    best = cand
        return best

    return go(0, ())


def o_tickets_scan(hs, ts):
    """For each customer, linear-scan remaining tickets for the best <= t."""
    h = list(hs)
    out = []
    for t in ts:
        bi, bv = -1, -1
        for i, v in enumerate(h):
            if v <= t and v > bv:
                bi, bv = i, v
        if bi >= 0:
            out.append(bv)
            h.pop(bi)
        else:
            out.append(-1)
    return out


# ------------------------------------------------------------- run

# p11_1 Stick Lengths
exe = build("p11_1_stick_lengths")
for it in range(ITERS):
    n = random.randint(1, 9)
    p = [random.randint(1, 20) for _ in range(n)]
    inp = f"{n}\n{' '.join(map(str, p))}\n"
    got = run(exe, inp).strip()
    want = str(o_stick_lengths(p))
    if got != want:
        dump_failure("p11_1", inp, got, want)
print(f"p11_1_stick_lengths: {ITERS} OK")

# p11_2 Missing Coin Sum
exe = build("p11_2_missing_coin_sum")
for it in range(ITERS):
    n = random.randint(1, 10)
    coins = [random.randint(1, 15) for _ in range(n)]
    inp = f"{n}\n{' '.join(map(str, coins))}\n"
    got = run(exe, inp).strip()
    want = str(o_missing_coin(coins))
    if got != want:
        dump_failure("p11_2", inp, got, want)
print(f"p11_2_missing_coin_sum: {ITERS} OK")

# p11_3 Removing Digits (n <= 2000 so the DP oracle stays fast)
exe = build("p11_3_removing_digits")
for it in range(ITERS):
    n = random.randint(1, 2000)
    inp = f"{n}\n"
    got = run(exe, inp).strip()
    want = str(o_removing_digits(n))
    if got != want:
        dump_failure("p11_3", inp, got, want)
print(f"p11_3_removing_digits: {ITERS} OK")

# p11_4 Collecting Numbers
exe = build("p11_4_collecting_numbers")
for it in range(ITERS):
    n = random.randint(1, 9)
    arr = list(range(1, n + 1))
    random.shuffle(arr)
    inp = f"{n}\n{' '.join(map(str, arr))}\n"
    got = run(exe, inp).strip()
    want = str(o_collecting(arr))
    if got != want:
        dump_failure("p11_4", inp, got, want)
print(f"p11_4_collecting_numbers: {ITERS} OK")

# p11_5 Tasks and Deadlines (n <= 7 for the permutation oracle)
exe = build("p11_5_tasks_and_deadlines")
for it in range(ITERS):
    n = random.randint(1, 7)
    tasks = [(random.randint(1, 9), random.randint(1, 15))
             for _ in range(n)]
    inp = f"{n}\n" + "".join(f"{a} {d}\n" for a, d in tasks)
    got = run(exe, inp).strip()
    want = str(o_tasks_brute(tasks))
    if got != want:
        dump_failure("p11_5", inp, got, want)
print(f"p11_5_tasks_and_deadlines: {ITERS} OK")

# p11_6 Factory Machines
exe = build("p11_6_factory_machines")
for it in range(ITERS):
    n = random.randint(1, 6)
    ks = [random.randint(1, 12) for _ in range(n)]
    t = random.randint(1, 30)
    inp = f"{n} {t}\n{' '.join(map(str, ks))}\n"
    got = run(exe, inp).strip()
    want = str(o_factory_linear(t, ks))
    if got != want:
        dump_failure("p11_6", inp, got, want)
print(f"p11_6_factory_machines: {ITERS} OK")

# p11_7 Towers (n <= 8 for the memoized placement oracle)
exe = build("p11_7_towers")
for it in range(ITERS):
    n = random.randint(1, 8)
    cubes = [random.randint(1, 9) for _ in range(n)]
    inp = f"{n}\n{' '.join(map(str, cubes))}\n"
    got = run(exe, inp).strip()
    want = str(o_towers_brute(cubes))
    if got != want:
        dump_failure("p11_7", inp, got, want)
print(f"p11_7_towers: {ITERS} OK")

# p11_8 Concert Tickets
exe = build("p11_8_concert_tickets")
for it in range(ITERS):
    n = random.randint(1, 8)
    m = random.randint(1, 8)
    hs = [random.randint(1, 15) for _ in range(n)]
    ts = [random.randint(1, 15) for _ in range(m)]
    inp = f"{n} {m}\n{' '.join(map(str, hs))}\n{' '.join(map(str, ts))}\n"
    got = run(exe, inp).strip().split()
    want = [str(v) for v in o_tickets_scan(hs, ts)]
    if got != want:
        dump_failure("p11_8", inp, " ".join(got), " ".join(want))
print(f"p11_8_concert_tickets: {ITERS} OK")

print("\nAll cited-problem stress tests passed.")
