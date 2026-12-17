#!/usr/bin/env python3
"""Stress test: all thirteen OP programs against independent oracles.

op10_1 closest pair sum   : O(n^2) pair scan (signed values)
op10_2 shortest run       : O(n^2) window scan (positives)
op10_3 equilibrium indices: O(n^2) prefix/suffix re-derivation
op10_4 minimum arrows     : endpoint-subset stabbing search (small coords)
op10_5 range count        : per-query linear count
op10_6 closest subset sum : full 2^n subset enumeration (n <= 12)
op10_7 maximum xor subset : full 2^n subset enumeration (n <= 12)
op10_8 k-th pair sum      : sorted all-pairs-sums list (n <= 30, small vals)
op10_9 divisible by k     : O(n^2) signed window-sum count (mixed signs)
op10_10 longest divisible : O(n^2) signed window scan (dense + large-k)
op10_11 max divisible     : O(n^2) signed window-sum max (dense + large-k)
op10_12 balanced bits     : O(n^2) mapped-sum window count
op10_13 max span          : O(n^2) signed window scan, (sum,l,r) + tie-break

Usage: python3 stress_ops.py [iterations]   (default 300)
"""
import random
import sys

from stress_lib import build, run, dump_failure

ITERS = int(sys.argv[1]) if len(sys.argv) > 1 else 300

# ------------------------------------------------------------- oracles

def o_closest_pair(a, t):
    return min(abs(a[i] + a[j] - t)
               for i in range(len(a)) for j in range(i + 1, len(a)))


def o_shortest_run(a, s):
    best = -1
    for i in range(len(a)):
        tot = 0
        for j in range(i, len(a)):
            tot += a[j]
            if tot >= s:
                length = j - i + 1
                if best == -1 or length < best:
                    best = length
                break
    return best


def o_equilibrium(a):
    n = len(a)
    cnt = 0
    for i in range(n):
        left = sum(a[:i])
        right = sum(a[i + 1:])
        if left == right:
            cnt += 1
    return cnt


def o_arrows(segs):
    """Minimum stabbing points; an optimal set sits on interval endpoints,
    so try every subset of endpoints."""
    cand = sorted({x for l, r in segs for x in (l, r)})
    best = len(segs)
    for mask in range(1 << len(cand)):
        if bin(mask).count("1") >= best:
            continue
        pts = [cand[i] for i in range(len(cand)) if mask >> i & 1]
        if all(any(l <= p <= r for p in pts) for l, r in segs):
            best = bin(mask).count("1")
    return best


def o_range_count(a, L, R):
    return sum(1 for v in a if L <= v <= R)


def o_closest_subset(t, x):
    best = None
    for mask in range(1 << len(t)):
        s = 0
        m = mask
        while m:
            b = m & -m
            s += t[b.bit_length() - 1]
            m ^= b
        d = abs(s - x)
        if best is None or d < best:
            best = d
    return best


def o_max_xor_subset(a):
    best = 0
    for mask in range(1 << len(a)):
        x = 0
        m = mask
        while m:
            b = m & -m
            x ^= a[b.bit_length() - 1]
            m ^= b
        best = max(best, x)
    return best


def o_kth_pair(a, k):
    sums = sorted(a[i] + a[j]
                  for i in range(len(a)) for j in range(i + 1, len(a)))
    return sums[k - 1]


def o_divisible_k(a, k):
    """Count subarrays whose sum is divisible by k.  Python's % already
    returns a non-negative residue for positive k, so this shares nothing
    with the solution's C++ sign-normalization step."""
    cnt = 0
    for i in range(len(a)):
        s = 0
        for j in range(i, len(a)):
            s += a[j]
            if s % k == 0:
                cnt += 1
    return cnt


def o_longest_divisible(a, k):
    """Length of the longest subarray whose sum is divisible by k, or 0."""
    best = 0
    for i in range(len(a)):
        s = 0
        for j in range(i, len(a)):
            s += a[j]
            if s % k == 0 and j - i + 1 > best:
                best = j - i + 1
    return best


def o_max_divisible(a, k):
    """Maximum divisible subarray sum, or 0 if no subarray is divisible.
    None-vs-zero keeps a negative answer distinguishable from 'no hit'."""
    best = None
    for i in range(len(a)):
        s = 0
        for j in range(i, len(a)):
            s += a[j]
            if s % k == 0 and (best is None or s > best):
                best = s
    return 0 if best is None else best


def o_balanced_bits(a):
    """Count subarrays with an equal number of 0s and 1s."""
    cnt = 0
    for i in range(len(a)):
        s = 0
        for j in range(i, len(a)):
            s += 1 if a[j] else -1
            if s == 0:
                cnt += 1
    return cnt


def o_max_span(a, k):
    """(sum, l, r) of the max-sum divisible subarray; ties prefer the
    smaller r, then the smaller l.  Candidate-list-plus-key selection —
    a different coding from the literal rule in tests/make_fixtures.py,
    which replaces the best in place."""
    cands = []
    for l in range(len(a)):
        s = 0
        for r in range(l, len(a)):
            s += a[r]
            if s % k == 0:
                cands.append((s, l, r))
    if not cands:
        return (0, -1, -1)
    s, l, r = max(cands, key=lambda c: (c[0], -c[2], -c[1]))
    return (s, l, r)


# ------------------------------------------------------------- harness

random.seed(2020)

# op10_1 Closest Pair Sum: signed values, small n
exe = build("op10_1_closest_pair_sum")
for it in range(ITERS):
    n = random.randint(2, 8)
    a = [random.randint(-20, 20) for _ in range(n)]
    t = random.randint(-25, 25)
    inp = f"{n} {t}\n{' '.join(map(str, a))}\n"
    got = run(exe, inp).strip()
    want = str(o_closest_pair(a, t))
    if got != want:
        dump_failure("op10_1", inp, got, want)
print(f"op10_1_closest_pair_sum: {ITERS} OK")

# op10_2 Shortest Run: positives; force some unreachable targets
exe = build("op10_2_shortest_run")
for it in range(ITERS):
    n = random.randint(1, 9)
    a = [random.randint(1, 9) for _ in range(n)]
    s = random.randint(1, 4 * n)          # sometimes > total -> -1
    inp = f"{n} {s}\n{' '.join(map(str, a))}\n"
    got = run(exe, inp).strip()
    want = str(o_shortest_run(a, s))
    if got != want:
        dump_failure("op10_2", inp, got, want)
print(f"op10_2_shortest_run: {ITERS} OK")

# op10_3 Equilibrium Indices: signed values
exe = build("op10_3_equilibrium_indices")
for it in range(ITERS):
    n = random.randint(1, 9)
    a = [random.randint(-9, 9) for _ in range(n)]
    inp = f"{n}\n{' '.join(map(str, a))}\n"
    got = run(exe, inp).strip()
    want = str(o_equilibrium(a))
    if got != want:
        dump_failure("op10_3", inp, got, want)
print(f"op10_3_equilibrium_indices: {ITERS} OK")

# op10_4 Minimum Arrows: small coords, many overlaps
exe = build("op10_4_minimum_arrows")
for it in range(ITERS):
    n = random.randint(1, 6)
    segs = []
    for _ in range(n):
        l = random.randint(1, 8)
        r = l + random.randint(1, 6)
        segs.append((l, r))
    inp = f"{n}\n" + "\n".join(f"{l} {r}" for l, r in segs) + "\n"
    got = run(exe, inp).strip()
    want = str(o_arrows(segs))
    if got != want:
        dump_failure("op10_4", inp, got, want)
print(f"op10_4_minimum_arrows: {ITERS} OK")

# op10_5 Range Count: duplicates and queries at the edges
exe = build("op10_5_range_count")
for it in range(ITERS):
    n = random.randint(1, 10)
    q = random.randint(1, 5)
    a = [random.randint(1, 12) for _ in range(n)]
    qs = [(random.randint(1, 12), random.randint(1, 12)) for _ in range(q)]
    qs = [(min(L, R), max(L, R)) for L, R in qs]
    inp = f"{n} {q}\n{' '.join(map(str, a))}\n"
    inp += "\n".join(f"{L} {R}" for L, R in qs) + "\n"
    got = run(exe, inp).split()
    want = [str(o_range_count(a, L, R)) for L, R in qs]
    if got != want:
        dump_failure("op10_5", inp, " ".join(got), " ".join(want))
print(f"op10_5_range_count: {ITERS} OK")

# op10_6 Closest Subset Sum: n <= 12
exe = build("op10_6_closest_subset_sum")
for it in range(ITERS):
    n = random.randint(1, 12)
    t = [random.randint(1, 8) for _ in range(n)]
    x = random.randint(0, 4 * n)
    inp = f"{n} {x}\n{' '.join(map(str, t))}\n"
    got = run(exe, inp).strip()
    want = str(o_closest_subset(t, x))
    if got != want:
        dump_failure("op10_6", inp, got, want)
print(f"op10_6_closest_subset_sum: {ITERS} OK")

# op10_7 Maximum XOR Subset: n <= 12, values < 64
exe = build("op10_7_maximum_xor_subset")
for it in range(ITERS):
    n = random.randint(1, 12)
    a = [random.randint(0, 63) for _ in range(n)]
    inp = f"{n}\n{' '.join(map(str, a))}\n"
    got = run(exe, inp).strip()
    want = str(o_max_xor_subset(a))
    if got != want:
        dump_failure("op10_7", inp, got, want)
print(f"op10_7_maximum_xor_subset: {ITERS} OK")

# op10_8 K-th Pair Sum: n <= 30, values small so pair sums repeat a lot
exe = build("op10_8_kth_pair_sum")
for it in range(ITERS):
    n = random.randint(2, 30)
    a = [random.randint(1, 10) for _ in range(n)]
    k = random.randint(1, n * (n - 1) // 2)
    inp = f"{n} {k}\n{' '.join(map(str, a))}\n"
    got = run(exe, inp).strip()
    want = str(o_kth_pair(a, k))
    if got != want:
        dump_failure("op10_8", inp, got, want)
print(f"op10_8_kth_pair_sum: {ITERS} OK")

# op10_9 Divisible by K: signed values, small k so residues collide densely
exe = build("op10_9_divisible_by_k")
for it in range(ITERS):
    n = random.randint(1, 12)
    a = [random.randint(-20, 20) for _ in range(n)]
    k = random.randint(1, 12)
    inp = f"{n} {k}\n{' '.join(map(str, a))}\n"
    got = run(exe, inp).strip()
    want = str(o_divisible_k(a, k))
    if got != want:
        dump_failure("op10_9", inp, got, want)
print(f"op10_9_divisible_by_k: {ITERS} OK")

# op10_10 Longest Divisible Subarray: two regimes — dense small k (residues
# collide often) and large values / k up to 1e9 (sign normalization, 64-bit
# prefixes).  Regime alternates by iteration parity.
exe = build("op10_10_longest_divisible_subarray")
for it in range(ITERS):
    n = random.randint(1, 12)
    if it % 2:
        a = [random.randint(-10**9, 10**9) for _ in range(n)]
        k = random.randint(1, 10**9)
    else:
        a = [random.randint(-20, 20) for _ in range(n)]
        k = random.randint(1, 12)
    inp = f"{n} {k}\n{' '.join(map(str, a))}\n"
    got = run(exe, inp).strip()
    want = str(o_longest_divisible(a, k))
    if got != want:
        dump_failure("op10_10", inp, got, want)
print(f"op10_10_longest_divisible_subarray: {ITERS} OK")

# op10_11 Maximum Divisible Subarray: same two regimes as op10_10
exe = build("op10_11_maximum_divisible_subarray")
for it in range(ITERS):
    n = random.randint(1, 12)
    if it % 2:
        a = [random.randint(-10**9, 10**9) for _ in range(n)]
        k = random.randint(1, 10**9)
    else:
        a = [random.randint(-20, 20) for _ in range(n)]
        k = random.randint(1, 12)
    inp = f"{n} {k}\n{' '.join(map(str, a))}\n"
    got = run(exe, inp).strip()
    want = str(o_max_divisible(a, k))
    if got != want:
        dump_failure("op10_11", inp, got, want)
print(f"op10_11_maximum_divisible_subarray: {ITERS} OK")

# op10_12 Balanced Bits: bits only; every mapped window sum stays in [-n, n]
exe = build("op10_12_balanced_bits")
for it in range(ITERS):
    n = random.randint(1, 12)
    a = [random.randint(0, 1) for _ in range(n)]
    inp = f"{n}\n{' '.join(map(str, a))}\n"
    got = run(exe, inp).strip()
    want = str(o_balanced_bits(a))
    if got != want:
        dump_failure("op10_12", inp, got, want)
print(f"op10_12_balanced_bits: {ITERS} OK")

# op10_13 Maximum Divisible Span: same two regimes as op10_10/op10_11;
# output is "sum l r", no hit -> "0 -1 -1"
exe = build("op10_13_maximum_divisible_span")
for it in range(ITERS):
    n = random.randint(1, 12)
    if it % 2:
        a = [random.randint(-10**9, 10**9) for _ in range(n)]
        k = random.randint(1, 10**9)
    else:
        a = [random.randint(-20, 20) for _ in range(n)]
        k = random.randint(1, 12)
    inp = f"{n} {k}\n{' '.join(map(str, a))}\n"
    got = run(exe, inp).strip()
    s, l, r = o_max_span(a, k)
    want = f"{s} {l} {r}"
    if got != want:
        dump_failure("op10_13", inp, got, want)
print(f"op10_13_maximum_divisible_span: {ITERS} OK")

print("\nAll OP stress tests passed.")
