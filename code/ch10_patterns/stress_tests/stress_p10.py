#!/usr/bin/env python3
"""Stress test: all ten cited CSES solutions against independent oracles.

p10_1 ferris wheel        : recursive pairing brute force (n <= 8)
p10_2 subarray sums I     : O(n^2) window-sum count (positives)
p10_3 playlist            : O(n^2) longest all-distinct window
p10_4 subarray sums II    : O(n^2) signed window-sum count
p10_5 restaurant customers: event sweep re-derived from scratch
p10_6 movie festival      : subset brute force over all orderings (n <= 6)
p10_7 apartments          : permutation matching brute force (n, m <= 5)
p10_8 meet in the middle  : full 2^n subset enumeration (n <= 12)
p10_9 maximum xor subarray: O(n^2) prefix-xor pair scan
p10_10 apple division     : full 2^n subset enumeration (n <= 11)

Usage: python3 stress_p10.py [iterations]   (default 300)
"""
import itertools
import random
import sys
from functools import lru_cache

from stress_lib import build, run, dump_failure

ITERS = int(sys.argv[1]) if len(sys.argv) > 1 else 300

# ------------------------------------------------------------- oracles

def o_gondolas(p, x):
    p = tuple(sorted(p))

    @lru_cache(None)
    def go(i, j):
        if i > j:
            return 0
        best = 1 + go(i, j - 1)
        for k in range(i, j):
            if p[k] + p[j] <= x:
                best = min(best, 1 + go(i, k - 1) + go(k + 1, j - 1))
        return best

    return go(0, len(p) - 1)


def o_subarray_count(a, x):
    cnt = 0
    for i in range(len(a)):
        s = 0
        for j in range(i, len(a)):
            s += a[j]
            if s == x:
                cnt += 1
    return cnt


def o_longest_distinct(a):
    best = 0
    for i in range(len(a)):
        seen = set()
        for j in range(i, len(a)):
            if a[j] in seen:
                break
            seen.add(a[j])
            best = max(best, j - i + 1)
    return best


def o_max_people(stays):
    """Count occupancy at every arrival instant (the max is attained there)."""
    best = 0
    for a0, b0 in stays:
        cur = sum(1 for a, b in stays if a <= a0 < b)
        best = max(best, cur)
    return best


def o_max_intervals(movies):
    best = 0
    for mask in range(1 << len(movies)):
        chosen = [movies[i] for i in range(len(movies)) if mask >> i & 1]
        for order in itertools.permutations(chosen):
            if all(order[i][1] <= order[i + 1][0]
                   for i in range(len(order) - 1)):
                best = max(best, len(order))
                break
    return best


def o_matching(a, b, k):
    best = 0
    for r in range(min(len(a), len(b)), -1, -1):
        ok = False
        for asub in itertools.combinations(range(len(a)), r):
            for bsub in itertools.combinations(range(len(b)), r):
                if any(all(abs(a[ai] - b[bi]) <= k
                           for ai, bi in zip(asub, perm))
                       for perm in itertools.permutations(bsub)):
                    ok = True
                    break
            if ok:
                break
        if ok:
            best = r
            break
    return best


def o_subset_count(t, x):
    cnt = 0
    for mask in range(1 << len(t)):
        s = 0
        m = mask
        while m:
            b = m & -m
            s += t[b.bit_length() - 1]
            m ^= b
        if s == x:
            cnt += 1
    return cnt


def o_max_xor_subarray(a):
    best = 0
    for i in range(len(a)):
        x = 0
        for j in range(i, len(a)):
            x ^= a[j]
            best = max(best, x)
    return best


def o_apple_division(p):
    total = sum(p)
    best = total
    for mask in range(1 << len(p)):
        s = 0
        m = mask
        while m:
            b = m & -m
            s += p[b.bit_length() - 1]
            m ^= b
        best = min(best, abs(total - 2 * s))
    return best


# ------------------------------------------------------------- harness

random.seed(1010)

# p10_1 Ferris Wheel: n <= 8, weights and capacity small
exe = build("p10_1_ferris_wheel")
for it in range(ITERS):
    n = random.randint(1, 8)
    x = random.randint(1, 12)
    p = [random.randint(1, 12) for _ in range(n)]
    inp = f"{n} {x}\n{' '.join(map(str, p))}\n"
    got = run(exe, inp).strip()
    want = str(o_gondolas(p, x))
    if got != want:
        dump_failure("p10_1", inp, got, want)
print(f"p10_1_ferris_wheel: {ITERS} OK")

# p10_2 Subarray Sums I: positives only (that is the problem's domain)
exe = build("p10_2_subarray_sums_i")
for it in range(ITERS):
    n = random.randint(1, 9)
    a = [random.randint(1, 9) for _ in range(n)]
    x = random.randint(1, 20)
    inp = f"{n} {x}\n{' '.join(map(str, a))}\n"
    got = run(exe, inp).strip()
    want = str(o_subarray_count(a, x))
    if got != want:
        dump_failure("p10_2", inp, got, want)
print(f"p10_2_subarray_sums_i: {ITERS} OK")

# p10_3 Playlist: ids from a small pool so duplicates are common
exe = build("p10_3_playlist")
for it in range(ITERS):
    n = random.randint(1, 10)
    k = [random.randint(1, 4) for _ in range(n)]
    inp = f"{n}\n{' '.join(map(str, k))}\n"
    got = run(exe, inp).strip()
    want = str(o_longest_distinct(k))
    if got != want:
        dump_failure("p10_3", inp, got, want)
print(f"p10_3_playlist: {ITERS} OK")

# p10_4 Subarray Sums II: signed values
exe = build("p10_4_subarray_sums_ii")
for it in range(ITERS):
    n = random.randint(1, 9)
    a = [random.randint(-9, 9) for _ in range(n)]
    x = random.randint(-10, 10)
    inp = f"{n} {x}\n{' '.join(map(str, a))}\n"
    got = run(exe, inp).strip()
    want = str(o_subarray_count(a, x))
    if got != want:
        dump_failure("p10_4", inp, got, want)
print(f"p10_4_subarray_sums_ii: {ITERS} OK")

# p10_5 Restaurant Customers: distinct times, a < b
exe = build("p10_5_restaurant_customers")
for it in range(ITERS):
    n = random.randint(1, 8)
    times = random.sample(range(1, 40), 2 * n)
    stays = []
    for i in range(n):
        a, b = sorted((times[2 * i], times[2 * i + 1]))
        stays.append((a, b))
    inp = f"{n}\n" + "\n".join(f"{a} {b}" for a, b in stays) + "\n"
    got = run(exe, inp).strip()
    want = str(o_max_people(stays))
    if got != want:
        dump_failure("p10_5", inp, got, want)
print(f"p10_5_restaurant_customers: {ITERS} OK")

# p10_6 Movie Festival: n <= 6, small coords (permutation oracle is O(2^n n!))
exe = build("p10_6_movie_festival")
for it in range(ITERS):
    n = random.randint(1, 6)
    movies = []
    for _ in range(n):
        a = random.randint(1, 12)
        b = a + random.randint(1, 8)
        movies.append((a, b))
    inp = f"{n}\n" + "\n".join(f"{a} {b}" for a, b in movies) + "\n"
    got = run(exe, inp).strip()
    want = str(o_max_intervals(movies))
    if got != want:
        dump_failure("p10_6", inp, got, want)
print(f"p10_6_movie_festival: {ITERS} OK")

# p10_7 Apartments: n, m <= 5 (permutation oracle is O(C(n,r) C(m,r) r!))
exe = build("p10_7_apartments")
for it in range(ITERS):
    n = random.randint(1, 5)
    m = random.randint(1, 5)
    k = random.randint(0, 5)
    a = [random.randint(1, 8) for _ in range(n)]
    b = [random.randint(1, 8) for _ in range(m)]
    inp = f"{n} {m} {k}\n{' '.join(map(str, a))}\n{' '.join(map(str, b))}\n"
    got = run(exe, inp).strip()
    want = str(o_matching(a, b, k))
    if got != want:
        dump_failure("p10_7", inp, got, want)
print(f"p10_7_apartments: {ITERS} OK")

# p10_8 Meet in the Middle: n <= 12, small values so hits are frequent
exe = build("p10_8_meet_in_the_middle")
for it in range(ITERS):
    n = random.randint(1, 12)
    t = [random.randint(1, 6) for _ in range(n)]
    x = random.randint(0, 3 * n)
    inp = f"{n} {x}\n{' '.join(map(str, t))}\n"
    got = run(exe, inp).strip()
    want = str(o_subset_count(t, x))
    if got != want:
        dump_failure("p10_8", inp, got, want)
print(f"p10_8_meet_in_the_middle: {ITERS} OK")

# p10_9 Maximum Xor Subarray: values up to 63 so xor saturates interestingly
exe = build("p10_9_maximum_xor_subarray")
for it in range(ITERS):
    n = random.randint(1, 12)
    a = [random.randint(0, 63) for _ in range(n)]
    inp = f"{n}\n{' '.join(map(str, a))}\n"
    got = run(exe, inp).strip()
    want = str(o_max_xor_subarray(a))
    if got != want:
        dump_failure("p10_9", inp, got, want)
print(f"p10_9_maximum_xor_subarray: {ITERS} OK")

# p10_10 Apple Division: n <= 11 (2^n oracle in Python)
exe = build("p10_10_apple_division")
for it in range(ITERS):
    n = random.randint(1, 11)
    p = [random.randint(1, 9) for _ in range(n)]
    inp = f"{n}\n{' '.join(map(str, p))}\n"
    got = run(exe, inp).strip()
    want = str(o_apple_division(p))
    if got != want:
        dump_failure("p10_10", inp, got, want)
print(f"p10_10_apple_division: {ITERS} OK")

print("\nAll cited-problem stress tests passed.")
