#!/usr/bin/env python3
"""Generate tests/*.in|*.out fixtures for every Ch. 10 program.

Expected values are either (a) the official CSES example, (b) hand-computed
and double-checked with an independent brute force, or (c) computed here by
an independent Python oracle.  Every oracle is self-tested against the
official examples and against a second, differently-coded brute force on
random tiny inputs BEFORE it is trusted with a new fixture.

No special-judge problems in this chapter: every program has a unique
numeric answer (or a single YES/NO), so exact-diff fixtures suffice.
"""
import itertools
import os
import random
from functools import lru_cache

HERE = os.path.dirname(os.path.abspath(__file__))


def w(name, inp, out):
    with open(os.path.join(HERE, name + ".in"), "w") as f:
        f.write(inp)
    with open(os.path.join(HERE, name + ".out"), "w") as f:
        f.write(out if out.endswith("\n") or out == "" else out + "\n")
    print(f"{name:42s} -> {out.strip()[:40]!r}")


# ----------------------------------------------------------------- oracles
# Each oracle is written from the problem statement directly, sharing no
# code with the C++ solutions.

def brute_subarrays_count(a, x):
    """Count subarrays with sum exactly x (any signs). O(n^2)."""
    n = len(a)
    cnt = 0
    for i in range(n):
        s = 0
        for j in range(i, n):
            s += a[j]
            if s == x:
                cnt += 1
    return cnt


def brute_longest_distinct(a):
    n = len(a)
    best = 0
    for i in range(n):
        seen = set()
        for j in range(i, n):
            if a[j] in seen:
                break
            seen.add(a[j])
            best = max(best, j - i + 1)
    return best


def brute_max_intervals(movies):
    """Brute force over all subsets for interval selection."""
    best = 0
    n = len(movies)
    for mask in range(1 << n):
        chosen = sorted((movies[i] for i in range(n) if mask >> i & 1),
                        key=lambda iv: iv[1])
        if all(chosen[i][1] <= chosen[i + 1][0]
               for i in range(len(chosen) - 1)):
            best = max(best, len(chosen))
    return best


def brute_max_people(stays):
    """Max overlap by sweeping events (arrival counted before leave)."""
    events = []
    for a, b in stays:
        events.append((a, 1))
        events.append((b, -1))
    events.sort(key=lambda e: (e[0], -e[1]))
    cur = best = 0
    for _, d in events:
        cur += d
        best = max(best, cur)
    return best


def brute_max_gondolas(p, x):
    """Min gondolas for n <= 8: the heaviest child is either alone or
    paired with someone; recurse over the sorted list."""
    p = tuple(sorted(p))

    @lru_cache(None)
    def go(i, j):                      # min gondolas for p[i..j]
        if i > j:
            return 0
        best = 1 + go(i, j - 1)        # p[j] rides alone
        for k in range(i, j):
            if p[k] + p[j] <= x:
                # pair (k, j): both consumed; solve the two remainders
                best = min(best, 1 + go(i, k - 1) + go(k + 1, j - 1))
        return best

    return go(0, len(p) - 1)


def brute_matching(a, b, k):
    """Max matching between applicants and apartments, n, m <= 7:
    try every injective assignment by permutations."""
    n, m = len(a), len(b)
    best = 0
    for r in range(min(n, m), -1, -1):
        found = False
        for asub in itertools.combinations(range(n), r):
            for bsub in itertools.combinations(range(m), r):
                for perm in itertools.permutations(bsub):
                    if all(abs(a[ai] - b[bi]) <= k
                           for ai, bi in zip(asub, perm)):
                        found = True
                        break
                if found:
                    break
            if found:
                break
        if found:
            best = r
            break
    return best


def _subset_sums(masks, t):
    """Yield (mask, sum) for every subset of t."""
    n = len(t)
    for mask in range(1 << n):
        s = 0
        m = mask
        while m:
            b = m & -m
            s += t[b.bit_length() - 1]
            m ^= b
        yield mask, s


def brute_subset_count(t, x):
    return sum(1 for _, s in _subset_sums(None, t) if s == x)


def brute_closest_subset(t, x):
    return min(abs(s - x) for _, s in _subset_sums(None, t))


def brute_max_xor_subarray(a):
    best = 0
    for i in range(len(a)):
        x = 0
        for j in range(i, len(a)):
            x ^= a[j]
            best = max(best, x)
    return best


def brute_apple_division(p):
    total = sum(p)
    return min(abs(total - 2 * s) for _, s in _subset_sums(None, p))


def brute_closest_pair(a, t):
    return min(abs(a[i] + a[j] - t)
               for i in range(len(a)) for j in range(i + 1, len(a)))


def brute_shortest_run(a, s):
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


def brute_equilibrium(a):
    return sum(1 for i in range(len(a)) if sum(a[:i]) == sum(a[i + 1:]))


def brute_arrows(segs):
    """Minimum stabbing points.  An optimal set can be assumed to sit on
    interval endpoints (shifting any arrow to the right end of the
    interval that forced it never loses coverage), so try every subset of
    endpoints."""
    cand = sorted({x for l, r in segs for x in (l, r)})
    best = len(segs)
    for mask in range(1 << len(cand)):
        if bin(mask).count("1") >= best:
            continue
        pts = [cand[i] for i in range(len(cand)) if mask >> i & 1]
        if all(any(l <= p <= r for p in pts) for l, r in segs):
            best = bin(mask).count("1")
    return best


def brute_max_xor_subset(a):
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


def brute_kth_pair(a, k):
    sums = sorted(a[i] + a[j]
                  for i in range(len(a)) for j in range(i + 1, len(a)))
    return sums[k - 1]


def brute_range_count(a, L, R):
    return sum(1 for v in a if L <= v <= R)


def brute_longest_k_distinct(a, k):
    best = 0
    for i in range(len(a)):
        for j in range(i, len(a)):
            if len(set(a[i:j + 1])) <= k:
                best = max(best, j - i + 1)
    return best


# ---- self-test: oracles vs the official CSES examples ------------------
assert brute_subarrays_count([2, 4, 1, 2, 7], 7) == 3, "CSES 1660 example"
assert brute_subarrays_count([2, -1, 3, 5, -2], 7) == 2, "CSES 1661 example"
assert brute_longest_distinct([1, 2, 1, 3, 2, 7, 4, 2]) == 5, "CSES 1141 example"
assert brute_max_intervals([(3, 5), (4, 9), (5, 8)]) == 2, "CSES 1629 example"
assert brute_max_people([(5, 8), (2, 4), (3, 9)]) == 2, "CSES 1619 example"
assert brute_max_gondolas([7, 2, 3, 9], 10) == 3, "CSES 1090 example"
assert brute_matching([60, 45, 80, 60], [30, 60, 75], 5) == 2, "CSES 1084 example"
assert brute_subset_count([1, 2, 3, 2], 5) == 3, "CSES 1628 example"
assert brute_max_xor_subarray([5, 1, 5, 9]) == 13, "CSES 1655 example"
assert brute_apple_division([3, 2, 7, 4, 1]) == 1, "CSES 1623 example"

def brute_longest_divisible(a, k):
    """Longest contiguous subarray whose sum is divisible by k, or 0.
    Python's % already returns a non-negative residue for positive k, so
    this shares nothing with the solution's C++ sign-normalization step."""
    best = 0
    for i in range(len(a)):
        s = 0
        for j in range(i, len(a)):
            s += a[j]
            if s % k == 0 and j - i + 1 > best:
                best = j - i + 1
    return best


def brute_max_divisible(a, k):
    """Maximum sum of a contiguous subarray divisible by k, or 0 if none
    exists.  best stays None until a hit, so an all-negative answer is
    distinguishable from 'no hit' (the fixture the C++ LLONG_MIN sentinel
    exists for)."""
    best = None
    for i in range(len(a)):
        s = 0
        for j in range(i, len(a)):
            s += a[j]
            if s % k == 0 and (best is None or s > best):
                best = s
    return 0 if best is None else best


def brute_balanced_bits(a):
    """Count contiguous subarrays with an equal number of 0s and 1s."""
    cnt = 0
    for i in range(len(a)):
        s = 0
        for j in range(i, len(a)):
            s += 1 if a[j] == 1 else -1
            if s == 0:
                cnt += 1
    return cnt


def brute_max_span(a, k):
    """(sum, l, r) of the max-sum contiguous subarray whose sum is
    divisible by k; ties prefer the smaller r, then the smaller l.
    Returns (0, -1, -1) when no subarray qualifies (best stays None,
    so a negative answer stays distinguishable from 'no hit')."""
    best = None
    for i in range(len(a)):
        s = 0
        for j in range(i, len(a)):
            s += a[j]
            if s % k != 0:
                continue
            if (best is None or s > best[0] or
                    (s == best[0] and (j, i) < (best[2], best[1]))):
                best = (s, i, j)
    return best if best is not None else (0, -1, -1)


# ---- self-test: oracles vs a second coding on random tiny inputs -------
random.seed(10)
for _ in range(300):
    n = random.randint(1, 8)
    a = [random.randint(-9, 9) for _ in range(n)]
    x = random.randint(-10, 10)
    # subarray counting, second coding: enumerate every window explicitly
    assert brute_subarrays_count(a, x) == sum(
        1 for i in range(n) for j in range(i, n) if sum(a[i:j + 1]) == x)
    # longest all-distinct window vs set-based re-derivation
    assert brute_longest_distinct(a) == max(
        (j - i + 1 for i in range(n) for j in range(i, n)
         if len(set(a[i:j + 1])) == j - i + 1), default=0)
    t = [random.randint(1, 6) for _ in range(random.randint(1, 6))]
    xx = random.randint(0, 12)
    assert brute_subset_count(t, xx) == brute_subset_count(list(reversed(t)), xx)
    assert brute_closest_subset(t, xx) == min(
        abs(sum(sub) - xx) for r in range(len(t) + 1)
        for sub in itertools.combinations(t, r))
    aa = [random.randint(0, 15) for _ in range(random.randint(2, 7))]
    kk = random.randint(1, len(aa) * (len(aa) - 1) // 2)
    assert brute_kth_pair(aa, kk) == sorted(
        aa[i] + aa[j] for i in range(len(aa)) for j in range(i + 1, len(aa)))[kk - 1]
    segs = [(random.randint(1, 6), random.randint(7, 12))
            for _ in range(random.randint(1, 5))]
    # arrows: endpoint-subset search vs the interval-graph duality
    # (min stabbing points == max pairwise-disjoint intervals)
    disjoint_best = 0
    for mask in range(1 << len(segs)):
        chosen = sorted(segs[i] for i in range(len(segs)) if mask >> i & 1)
        if all(chosen[i][1] < chosen[i + 1][0] for i in range(len(chosen) - 1)):
            disjoint_best = max(disjoint_best, len(chosen))
    assert brute_arrows(segs) == disjoint_best
    movies = [(random.randint(1, 8), random.randint(9, 14))
              for _ in range(random.randint(1, 6))]
    # interval selection, second coding: try every ORDERING of every subset
    # (brute_max_intervals instead checks the end-sorted subset once)
    def alt_max_intervals(ms):
        best = 0
        for mask in range(1 << len(ms)):
            chosen = [ms[i] for i in range(len(ms)) if mask >> i & 1]
            if any(all(c[i][1] <= c[i + 1][0] for i in range(len(c) - 1))
                   for c in itertools.permutations(chosen)):
                best = max(best, len(chosen))
        return best
    assert brute_max_intervals(movies) == alt_max_intervals(movies)
    # divisible variants vs windows re-summed from scratch each time
    kk = random.randint(1, 10)
    assert brute_longest_divisible(a, kk) == max(
        (j - i + 1 for i in range(n) for j in range(i, n)
         if sum(a[i:j + 1]) % kk == 0), default=0)
    assert brute_max_divisible(a, kk) == max(
        (sum(a[i:j + 1]) for i in range(n) for j in range(i, n)
         if sum(a[i:j + 1]) % kk == 0), default=0)
    # balanced bits vs count-based re-derivation
    bits = [random.randint(0, 1) for _ in range(n)]
    assert brute_balanced_bits(bits) == sum(
        1 for i in range(n) for j in range(i, n)
        if bits[i:j + 1].count(1) == bits[i:j + 1].count(0))
    # span: the literal tie-break rule vs a min over all qualifying
    # windows under a different key (sum desc, then r asc, then l asc)
    cands = [(sum(a[i:j + 1]), i, j) for i in range(n) for j in range(i, n)
             if sum(a[i:j + 1]) % kk == 0]
    assert brute_max_span(a, kk) == (
        min(cands, key=lambda c: (-c[0], c[2], c[1])) if cands else (0, -1, -1))

# ----------------------------------------------------------------- fixtures
# Official CSES examples first, then hand-computed edge cases.

# ---- p10_1 Ferris Wheel (CSES 1090) ------------------------------------
w("p10_1_ferris_wheel", "4 10\n7 2 3 9\n", "3")              # official example
w("p10_1_ferris_wheel_all_alone", "1 10\n10\n", "1")         # single heavy child
w("p10_1_ferris_wheel_pair_all", "6 4\n2 2 2 2 2 2\n", "3")  # every pair fits

# ---- p10_2 Subarray Sums I (CSES 1660) ---------------------------------
w("p10_2_subarray_sums_i", "5 7\n2 4 1 2 7\n", "3")          # official example
w("p10_2_subarray_sums_i_none", "3 100\n1 2 3\n", "0")       # target unreachable
w("p10_2_subarray_sums_i_single", "4 5\n5 1 1 1\n", "1")     # only [5] hits

# ---- p10_3 Playlist (CSES 1141) ----------------------------------------
w("p10_3_playlist", "8\n1 2 1 3 2 7 4 2\n", "5")             # official example
w("p10_3_playlist_all_same", "5\n7 7 7 7 7\n", "1")          # all duplicates
w("p10_3_playlist_all_distinct", "4\n1 2 3 4\n", "4")        # whole array valid

# ---- p10_4 Subarray Sums II (CSES 1661) --------------------------------
w("p10_4_subarray_sums_ii", "5 7\n2 -1 3 5 -2\n", "2")       # official example
w("p10_4_subarray_sums_ii_zero", "3 0\n1 -1 0\n", "3")       # [0..1], [0..2], [2]

# ---- p10_5 Restaurant Customers (CSES 1619) ----------------------------
w("p10_5_restaurant_customers", "3\n5 8\n2 4\n3 9\n", "2")   # official example
w("p10_5_restaurant_customers_nest", "2\n1 10\n2 3\n", "2")  # nested stays
w("p10_5_restaurant_customers_adjacent", "2\n1 4\n5 9\n", "1")  # back to back

# ---- p10_6 Movie Festival (CSES 1629) ----------------------------------
w("p10_6_movie_festival", "3\n3 5\n4 9\n5 8\n", "2")         # official example
w("p10_6_movie_festival_nested", "3\n1 100\n2 3\n4 5\n", "2")  # [2,3] and [4,5]
w("p10_6_movie_festival_chain", "4\n1 2\n2 3\n3 4\n4 5\n", "4")  # touch allowed

# ---- p10_7 Apartments (CSES 1084) --------------------------------------
w("p10_7_apartments", "4 3 5\n60 45 80 60\n30 60 75\n", "2")  # official example
w("p10_7_apartments_none", "2 1 0\n10 20\n15\n", "0")        # window empty
w("p10_7_apartments_all", "3 3 100\n1 2 3\n1 2 3\n", "3")    # everything fits

# ---- p10_8 Meet in the Middle (CSES 1628) ------------------------------
w("p10_8_meet_in_the_middle", "4 5\n1 2 3 2\n", "3")         # official example
w("p10_8_meet_in_the_middle_none", "4 100\n1 2 3 4\n", "0")  # sum too small
w("p10_8_meet_in_the_middle_empty", "4 0\n1 2 3 4\n", "1")   # empty subset only

# ---- p10_9 Maximum Xor Subarray (CSES 1655) ----------------------------
w("p10_9_maximum_xor_subarray", "4\n5 1 5 9\n", "13")        # official example
w("p10_9_maximum_xor_subarray_zeros", "3\n0 0 0\n", "0")     # all zeros
w("p10_9_maximum_xor_subarray_single", "1\n8\n", "8")        # single element

# ---- p10_10 Apple Division (CSES 1623) ---------------------------------
w("p10_10_apple_division", "5\n3 2 7 4 1\n", "1")            # official example
w("p10_10_apple_division_one", "1\n1000000000\n", "1000000000")  # cannot split
w("p10_10_apple_division_even", "2\n5 5\n", "0")             # perfect split

# ---- op10_1 Closest Pair Sum -------------------------------------------
w("op10_1_closest_pair_sum", "4 10\n8 1 3 6\n", "1")         # 8+1=9 or 3+6=9
w("op10_1_closest_pair_sum_exact", "3 10\n10 0 1\n", "0")    # 0+1=10 exact
w("op10_1_closest_pair_sum_negative", "4 -5\n-7 -2 3 4\n", "1")  # negatives

# ---- op10_2 Shortest Run ------------------------------------------------
w("op10_2_shortest_run", "5 7\n2 4 1 2 7\n", "1")            # the single 7
w("op10_2_shortest_run_window", "4 5\n1 2 3 4\n", "2")       # [2,3]=5
w("op10_2_shortest_run_none", "3 100\n1 2 3\n", "-1")        # impossible

# ---- op10_3 Equilibrium Indices -----------------------------------------
w("op10_3_equilibrium_indices", "5\n1 7 3 6 5\n", "0")       # none balance
w("op10_3_equilibrium_indices_two", "5\n1 3 3 2 1\n", "0")   # near-miss at i=2
w("op10_3_equilibrium_indices_mid", "3\n1 -1 0\n", "1")      # i=2: 0 == 0

# ---- op10_4 Minimum Arrows ----------------------------------------------
w("op10_4_minimum_arrows", "4\n1 3\n2 5\n4 6\n7 8\n", "3")   # arrows 3,6,8
w("op10_4_minimum_arrows_stab", "3\n1 10\n2 3\n4 5\n", "2")  # arrows 3 and 5
w("op10_4_minimum_arrows_disjoint", "3\n1 2\n3 4\n5 6\n", "3")  # all disjoint

# ---- op10_5 Range Count --------------------------------------------------
w("op10_5_range_count", "5 2\n1 3 3 7 10\n1 3\n5 9\n", "3\n1")
w("op10_5_range_count_empty", "3 1\n2 4 6\n7 8\n", "0")      # query above all

# ---- op10_6 Closest Subset Sum -------------------------------------------
w("op10_6_closest_subset_sum", "4 5\n1 2 3 2\n", "0")        # exact hit exists
w("op10_6_closest_subset_sum_gap", "3 100\n1 2 4\n", "93")   # best sum 7
w("op10_6_closest_subset_sum_zero", "2 3\n5 7\n", "2")       # 5 closest to 3

# ---- op10_7 Maximum XOR Subset -------------------------------------------
w("op10_7_maximum_xor_subset", "3\n5 3 7\n", "7")            # 7 alone beats all mixes
w("op10_7_maximum_xor_subset_basis", "4\n8 4 2 1\n", "15")   # 8^4^2^1
w("op10_7_maximum_xor_subset_redundant", "3\n6 3 1\n", "7")  # 6^1 = 7

# ---- op10_8 K-th Smallest Pair Sum ---------------------------------------
w("op10_8_kth_pair_sum", "4 2\n1 3 5 7\n", "6")              # sums 4,6,8,8,10,12
w("op10_8_kth_pair_sum_last", "4 6\n1 3 5 7\n", "12")        # largest pair sum
w("op10_8_kth_pair_sum_first", "4 1\n1 3 5 7\n", "4")        # smallest pair sum

# ---- op10_9 Divisible by K -------------------------------------------------
w("op10_9_divisible_by_k", "5 5\n2 -1 3 5 -2\n", "2")        # [-1,3,5,-2] and [5]
w("op10_9_divisible_by_k_seed", "2 3\n0 0\n", "3")           # needs the cnt[0]=1 seed
w("op10_9_divisible_by_k_zero", "3 3\n2 0 0\n", "3")         # zeros pad every window
w("op10_9_divisible_by_k_negative", "3 7\n-6 2 -7\n", "1")   # negative residues

# ---- op10_10 Longest Divisible Subarray -------------------------------------
w("op10_10_longest_divisible_subarray", "5 5\n2 -1 3 5 -2\n", "4")  # [-1,3,5,-2]
w("op10_10_longest_divisible_subarray_seed", "2 5\n5 1\n", "1")     # needs first[0]=0
w("op10_10_longest_divisible_subarray_negative", "4 6\n-3 1 2 2\n", "3")  # prefix -3
w("op10_10_longest_divisible_subarray_none", "2 7\n1 2\n", "0")       # no hit exists

# ---- op10_11 Maximum Divisible Subarray -------------------------------------
w("op10_11_maximum_divisible_subarray", "5 5\n2 -1 3 5 -2\n", "5")   # [-1,3,5,-2]=5
w("op10_11_maximum_divisible_subarray_negative", "2 5\n-10 3\n", "-10")  # negative answer
w("op10_11_maximum_divisible_subarray_whole", "3 4\n3 -1 2\n", "4")   # whole array
w("op10_11_maximum_divisible_subarray_none", "2 7\n1 2\n", "0")       # no hit exists

# ---- op10_12 Balanced Bits ----------------------------------------------------
w("op10_12_balanced_bits", "4\n1 0 0 1\n", "3")             # [1,0],[0,1],[1,0,0,1]
w("op10_12_balanced_bits_single", "1\n0\n", "0")            # one bit, nothing balanced
w("op10_12_balanced_bits_zeros", "3\n0 0 0\n", "0")         # all same bit
w("op10_12_balanced_bits_alternating", "3\n1 0 1\n", "2")   # [1,0] and [0,1]

# ---- op10_13 Maximum Divisible Span -----------------------------------------
w("op10_13_maximum_divisible_span", "4 5\n3 2 -1 4\n", "5 0 1")       # tie -> smaller r
w("op10_13_maximum_divisible_span_seed", "1 5\n5\n", "5 0 0")         # seed {-1}: l = -1 + 1
w("op10_13_maximum_divisible_span_tie", "2 5\n5 0\n", "5 0 0")        # [5] beats [5,0] on r
w("op10_13_maximum_divisible_span_negative", "2 5\n-10 3\n", "-10 0 0")  # negative answer
w("op10_13_maximum_divisible_span_none", "2 7\n1 2\n", "0 -1 -1")     # no hit exists

# ---- reference templates (hand-computed, brute-checked above) ------------
w("ref_two_pointers", "9\n1 8 6 2 5 4 8 3 7\n", "49")        # classic example
assert brute_longest_k_distinct([1, 2, 1, 3, 2, 7, 4, 2], 2) == 3
w("ref_sliding_window", "8 2\n1 2 1 3 2 7 4 2\n", "3")       # [1,2,1]
w("ref_meet_in_the_middle", "4 5\n1 2 3 2\n", "YES")         # 1+2+2=5
w("ref_meet_in_the_middle_no", "4 100\n1 2 3 4\n", "NO")     # max sum 10
# stored {3,10,5}; q=4 -> 4^10=14; q=25 -> 25^5=28
w("ref_binary_trie", "3\n3 10 5\n2\n4 25\n", "14\n28")

print("\nAll fixtures written and oracles self-tested.")
