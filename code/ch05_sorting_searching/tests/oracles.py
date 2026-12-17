#!/usr/bin/env python3
"""Independent oracles + validity checkers for the Ch. 5 harness.

Every oracle here recomputes an answer from a DIFFERENT algorithm/structure
than the C++ solution it checks:
  - distinct count: Python set vs sort+adjacent-compare
  - sum of k values: O(n^k) enumeration vs sort+bounds / two pointers / pair table
  - nested ranges: O(n^2) pairwise vs Fenwick order statistics
  - array division: O(n^2 k) DP vs binary search on the answer
  - traffic lights: recompute-from-scratch vs incremental ordered set
  - room allocation: sweep max-overlap vs min-heap reuse (checker validates)
  - josephus: literal circle pointer simulation vs Fenwick binary lifting
  - first/last, range count: Python bisect vs hand-rolled / STL bounds
  - aggressive cows: exhaustive candidate-distance scan vs binary search
  - min ship capacity: linear capacity scan vs binary search
  - leaderboard: Python tuple sort vs C++ comparator
  - k-th pair sum: enumerate-and-sort all pairs vs binary search + count
  - rotated search: linear scan vs two-half binary search
  - ceil sqrt: math.isqrt vs integer binary search
Nothing here imports or mirrors solution code.

The four "any valid solution" problems (P5.2, P5.3, P5.4, P5.9) have no
single expected output; their oracles are VALIDATORS (valid_two_values,
valid_three_values, valid_four_values, valid_room_allocation) that the
tests/*.check.py scripts call.  A validator re-derives ground truth
(brute-force existence, sweep min-rooms) and checks the solution's output
against it — never trusting the solution's own answer.
"""
import math
from bisect import bisect_left, bisect_right
from collections import defaultdict
from itertools import combinations


# ---------- P5.1 distinct numbers ----------

def distinct_count(a):
    """Distinct values via a set (the solution sorts + compares neighbours)."""
    return len(set(a))


# ---------- P5.2 / P5.3 / P5.4 sum of k values ----------

def sum_two_exists(a, x):
    """Brute-force O(n^2): a valid (1-based i, j) pair or None."""
    n = len(a)
    for i in range(n):
        for j in range(i + 1, n):
            if a[i] + a[j] == x:
                return (i + 1, j + 1)
    return None


def sum_three_exists(a, x):
    """Brute-force O(n^3): a valid (1-based i, j, k) triple or None."""
    n = len(a)
    for i in range(n):
        for j in range(i + 1, n):
            for k in range(j + 1, n):
                if a[i] + a[j] + a[k] == x:
                    return (i + 1, j + 1, k + 1)
    return None


def sum_four_exists(a, x):
    """Brute-force O(n^4): a valid (1-based i,j,k,l) quadruple or None."""
    n = len(a)
    for comb in combinations(range(n), 4):
        if a[comb[0]] + a[comb[1]] + a[comb[2]] + a[comb[3]] == x:
            return tuple(c + 1 for c in comb)
    return None


def valid_two_values(a, x, out_tokens):
    """Validate P5.2 output: 'IMPOSSIBLE' iff no pair sums to x, else a
    valid distinct-position pair."""
    truth = sum_two_exists(a, x)
    if out_tokens == ["IMPOSSIBLE"]:
        return truth is None
    if len(out_tokens) != 2:
        return False
    try:
        i, j = int(out_tokens[0]), int(out_tokens[1])
    except ValueError:
        return False
    n = len(a)
    if not (1 <= i <= n and 1 <= j <= n) or i == j:
        return False
    return a[i - 1] + a[j - 1] == x


def valid_three_values(a, x, out_tokens):
    truth = sum_three_exists(a, x)
    if out_tokens == ["IMPOSSIBLE"]:
        return truth is None
    if len(out_tokens) != 3:
        return False
    try:
        i, j, k = (int(t) for t in out_tokens)
    except ValueError:
        return False
    n = len(a)
    if not all(1 <= t <= n for t in (i, j, k)):
        return False
    if len({i, j, k}) != 3:
        return False
    return a[i - 1] + a[j - 1] + a[k - 1] == x


def valid_four_values(a, x, out_tokens):
    truth = sum_four_exists(a, x)
    if out_tokens == ["IMPOSSIBLE"]:
        return truth is None
    if len(out_tokens) != 4:
        return False
    try:
        i, j, k, l = (int(t) for t in out_tokens)
    except ValueError:
        return False
    n = len(a)
    if not all(1 <= t <= n for t in (i, j, k, l)):
        return False
    if len({i, j, k, l}) != 4:
        return False
    return a[i - 1] + a[j - 1] + a[k - 1] + a[l - 1] == x


# ---------- P5.5 / P5.6 nested ranges ----------

def nested_check(a_list):
    """O(n^2) pairwise: (contains_list, contained_list) of 0/1 in input order.
    a_list is [(x, y), ...]."""
    n = len(a_list)
    contains = [0] * n
    contained = [0] * n
    for i in range(n):
        ai, bi = a_list[i]
        for j in range(n):
            if i == j:
                continue
            aj, bj = a_list[j]
            if ai <= aj and bj <= bi:      # i contains j
                contains[i] = 1
            if aj <= ai and bi <= bj:      # j contains i
                contained[i] = 1
    return contains, contained


def nested_count(a_list):
    """O(n^2) pairwise: (contains_count, contained_count) in input order."""
    n = len(a_list)
    contains = [0] * n
    contained = [0] * n
    for i in range(n):
        ai, bi = a_list[i]
        for j in range(n):
            if i == j:
                continue
            aj, bj = a_list[j]
            if ai <= aj and bj <= bi:
                contains[i] += 1
            if aj <= ai and bi <= bj:
                contained[i] += 1
    return contains, contained


# ---------- P5.7 array division ----------

def array_division_dp(a, k):
    """Min-max partition by DP over (prefix, parts) — O(n^2 k), a completely
    different algorithm from the solution's binary search + greedy."""
    n = len(a)
    prefix = [0] * (n + 1)
    for i in range(n):
        prefix[i + 1] = prefix[i] + a[i]
    INF = float("inf")
    dp = [[INF] * (k + 1) for _ in range(n + 1)]
    dp[0][0] = 0
    for i in range(1, n + 1):
        for j in range(1, min(k, i) + 1):
            best = INF
            for t in range(j - 1, i):        # last part is a[t:i]
                if dp[t][j - 1] == INF:
                    continue
                seg = prefix[i] - prefix[t]
                cand = dp[t][j - 1] if dp[t][j - 1] > seg else seg
                if cand < best:
                    best = cand
            dp[i][j] = best
    return dp[n][k]


# ---------- P5.8 traffic lights ----------

def traffic_lights_recompute(x, positions):
    """Recompute the longest gap from scratch after each addition."""
    results = []
    cur = [0, x]
    for p in positions:
        cur = sorted(cur + [p])
        results.append(max(cur[i + 1] - cur[i] for i in range(len(cur) - 1)))
    return results


# ---------- P5.9 room allocation ----------

def room_min_rooms(customers):
    """Minimum rooms = max overlap of the CLOSED intervals [a, b] (interval
    graphs are perfect; max clique = max point-overlap).  Sweep with +1 at
    each arrival processed before -1 at each departure at the same day, so
    two customers touching at a day (b1 == a2) count as overlapping — which
    is exactly when they CANNOT share (reuse needs b1 < a2)."""
    events = []
    for a, b in customers:
        events.append((a, 1))
        events.append((b, -1))
    events.sort(key=lambda e: (e[0], -e[1]))  # +1 before -1 at ties
    cur = mx = 0
    for _, dt in events:
        cur += dt
        if cur > mx:
            mx = cur
    return mx


def valid_room_allocation(customers, k, assign):
    """Validate P5.9: k == sweep min-rooms, assignment rooms in 1..k, and
    every room's customers (by arrival) satisfy departure < next arrival."""
    if k != room_min_rooms(customers):
        return False
    n = len(customers)
    if len(assign) != n:
        return False
    if any(not (1 <= assign[i] <= k) for i in range(n)):
        return False
    rooms = defaultdict(list)
    for i, (a, b) in enumerate(customers):
        rooms[assign[i]].append((a, b))
    for lst in rooms.values():
        lst.sort()
        for j in range(len(lst) - 1):
            if lst[j][1] >= lst[j + 1][0]:   # need departure < next arrival
                return False
    return True


# ---------- P5.10 josephus ----------

def josephus_order(n, k):
    """Literal circle simulation: a list of children, a pointer that advances
    k positions then removes — structurally different from the solution's
    Fenwick order-statistic tree."""
    children = list(range(1, n + 1))
    order = []
    pos = 0
    while children:
        m = len(children)
        pos = (pos + k) % m          # the child to remove
        order.append(children.pop(pos))
        if pos >= len(children):     # popped the last slot -> wrap
            pos = 0
    return order


# ---------- OP 5.1 / OP 5.2 bounds ----------

def first_last(a, x):
    """(first, last) 1-based occurrence via bisect, or (-1, -1)."""
    lo = bisect_left(a, x)
    if lo == len(a) or a[lo] != x:
        return (-1, -1)
    hi = bisect_right(a, x)
    return (lo + 1, hi)


def range_count(a, L, R):
    return bisect_right(a, R) - bisect_left(a, L)


# ---------- OP 5.3 aggressive cows ----------

def cows_brute(positions, c):
    """Exhaustive candidate scan: the answer is the largest d in [0, span]
    for which greedy placement of c cows with gaps >= d succeeds.  Every
    feasible d is a pairwise difference, but scanning all d in [0, span] is
    simpler and clearly independent of the solution's binary search."""
    pos = sorted(positions)
    span = pos[-1] - pos[0]

    def feasible(d):
        last = pos[0]
        placed = 1
        for i in range(1, len(pos)):
            if pos[i] - last >= d:
                placed += 1
                last = pos[i]
                if placed >= c:
                    return True
        return placed >= c

    best = 0
    for d in range(span + 1):
        if feasible(d):
            best = d
        else:
            break  # feasibility is monotone: once false, all larger false
    return best


# ---------- OP 5.4 min ship capacity ----------

def min_ship_brute(w, D):
    """Linear scan of candidate capacities with a greedy day count — the
    solution binary searches the same predicate."""
    n = len(w)
    if D >= n:
        return max(w)
    lo, hi = max(w), sum(w)
    for C in range(lo, hi + 1):
        days = 1
        cur = 0
        ok = True
        for v in w:
            if cur + v > C:
                days += 1
                cur = v
                if days > D:
                    ok = False
                    break
            else:
                cur += v
        if ok and days <= D:
            return C
    return hi


# ---------- OP 5.5 leaderboard ----------

def leaderboard_sort(records):
    """Sort by (solves desc, penalty asc, time asc, name asc) with Python
    tuples; records are (name, solves, time, penalty)."""
    keyed = sorted(records, key=lambda r: (-r[1], r[3], r[2], r[0]))
    return [r[0] for r in keyed]


# ---------- OP 5.6 k-th pair sum ----------

def kth_pair_sum(a, k):
    """Enumerate every pair sum, sort, pick the k-th (1-indexed)."""
    sums = [a[i] + a[j] for i in range(len(a)) for j in range(i + 1, len(a))]
    sums.sort()
    return sums[k - 1]


# ---------- OP 5.7 rotated search ----------

def rotated_find(a, x):
    """Linear scan; returns 1-based position or -1."""
    for i, v in enumerate(a):
        if v == x:
            return i + 1
    return -1


# ---------- reference components ----------

def ref_ceil_sqrt(N):
    """Ceiling square root via math.isqrt (the solution binary searches)."""
    r = math.isqrt(N)
    return r if r * r == N else r + 1
