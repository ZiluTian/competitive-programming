#!/usr/bin/env python3
"""Brute-force oracles for the Ch. 13 harness.

Every oracle is a direct simulation of the problem statement — no
segment trees, no Fenwicks, no suffix arrays.  They are deliberately
O(n) or O(n*q) per case so that stress tests against them are
meaningful.  All functions take 1-BASED inputs (matching the C++
solutions' input format) and return lists of answers (or plain
values), which make_fixtures.py joins into .out files.

Tree oracles assume the tree is rooted at node 1.
"""
from collections import defaultdict


# ======================================================================
# tree helpers
# ======================================================================
def random_tree(n, rng):
    """Random tree on nodes 1..n rooted at 1 (random recursive tree)."""
    return [(i, rng.randint(1, i - 1)) for i in range(2, n + 1)]


def build_adj(n, edges):
    adj = [[] for _ in range(n + 1)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    return adj


def parents_depths(n, edges):
    """BFS from root 1: parent[v], depth[v]."""
    adj = build_adj(n, edges)
    parent = [0] * (n + 1)
    depth = [0] * (n + 1)
    seen = [False] * (n + 1)
    from collections import deque
    q = deque([1])
    seen[1] = True
    while q:
        v = q.popleft()
        for u in adj[v]:
            if not seen[u]:
                seen[u] = True
                parent[u] = v
                depth[u] = depth[v] + 1
                q.append(u)
    return parent, depth


def path_nodes(parent, depth, a, b):
    """Nodes on the path a..b (inclusive), walking up to the LCA."""
    path = []
    while a != b:
        if depth[a] >= depth[b]:
            path.append(a)
            a = parent[a]
        else:
            path.append(b)
            b = parent[b]
    path.append(a)  # the LCA
    return path


# ======================================================================
# cited solutions
# ======================================================================
def range_xor(n, a, queries):
    """CSES 1650: xor of a[l..r].  a is a list of n values."""
    out = []
    for l, r in queries:
        x = 0
        for i in range(l - 1, r):
            x ^= a[i]
        out.append(x)
    return out


def pizzeria(n, p, queries):
    """CSES 2206: '1 k x' sets p[k]=x; '2 k' asks min_j (p_j + |j-k|)."""
    pr = [0] * (n + 1)
    for i in range(1, n + 1):
        pr[i] = p[i - 1]
    out = []
    for q in queries:
        if q[0] == 1:
            pr[q[1]] = q[2]
        else:
            k = q[1]
            out.append(min(pr[j] + abs(j - k) for j in range(1, n + 1)))
    return out


def hotel(n, h, requests):
    """CSES 1143: first hotel with >= r rooms, or 0."""
    hr = list(h)
    out = []
    for r in requests:
        pos = 0
        for i in range(n):
            if hr[i] >= r:
                pos = i + 1
                hr[i] -= r
                break
        out.append(pos)
    return out


def polynomial(n, a, queries):
    """CSES 1736: '1 l r' adds 1,2,3,... over [l,r]; '2 l r' asks sum."""
    t = [0] * (n + 1)
    for i in range(1, n + 1):
        t[i] = a[i - 1]
    out = []
    for q in queries:
        if q[0] == 1:
            for i in range(q[1], q[2] + 1):
                t[i] += i - q[1] + 1
        else:
            out.append(sum(t[q[1]:q[2] + 1]))
    return out


def salary(n, sal, queries):
    """CSES 1144: '! k x' sets employee k's salary; '? a b' counts
    employees with salary in [a, b]."""
    s = [0] * (n + 1)
    for i in range(1, n + 1):
        s[i] = sal[i - 1]
    out = []
    for q in queries:
        if q[0] == 1:
            s[q[1]] = q[2]
        else:
            out.append(sum(1 for i in range(1, n + 1)
                           if q[1] <= s[i] <= q[2]))
    return out


def subtree_queries(n, edges, vals, queries):
    """CSES 1137: '1 s x' sets v_s; '2 s' asks the subtree sum.
    Computed exactly via ancestor sets: node u is in s's subtree iff
    s is an ancestor of u (walk parents)."""
    parent, _ = parents_depths(n, edges)

    def is_anc(anc, x):
        while x:
            if x == anc:
                return True
            x = parent[x]
        return False

    v = [0] * (n + 1)
    for i in range(1, n + 1):
        v[i] = vals[i - 1]
    out = []
    for q in queries:
        if q[0] == 1:
            v[q[1]] = q[2]
        else:
            s = q[1]
            out.append(sum(v[u] for u in range(1, n + 1)
                           if is_anc(s, u)))
    return out


def path_queries(n, edges, vals, queries):
    """CSES 1138: '1 s x' sets v_s; '2 s' asks the root-to-s path sum."""
    parent, _ = parents_depths(n, edges)
    v = [0] * (n + 1)
    for i in range(1, n + 1):
        v[i] = vals[i - 1]
    out = []
    for q in queries:
        if q[0] == 1:
            v[q[1]] = q[2]
        else:
            total = 0
            x = q[1]
            while x:
                total += v[x]
                x = parent[x]
            out.append(total)
    return out


def counting_paths(n, edges, paths):
    """CSES 1136: count paths through each node; output per node 1..n."""
    parent, depth = parents_depths(n, edges)
    cnt = [0] * (n + 1)
    for a, b in paths:
        for u in path_nodes(parent, depth, a, b):
            cnt[u] += 1
    return cnt[1:]


def path_queries_ii(n, edges, vals, queries):
    """CSES 2134: '1 s x' sets v_s; '2 a b' asks the max on path a..b."""
    parent, depth = parents_depths(n, edges)
    v = [0] * (n + 1)
    for i in range(1, n + 1):
        v[i] = vals[i - 1]
    out = []
    for q in queries:
        if q[0] == 1:
            v[q[1]] = q[2]
        else:
            nodes = path_nodes(parent, depth, q[1], q[2])
            out.append(max(v[u] for u in nodes))
    return out


def range_copies(n, a, queries):
    """CSES 1737: arrays list; '1 k pos x' sets in array k; '2 k l r'
    sums; '3 k' appends a copy of array k."""
    arrays = [list(a)]
    out = []
    for q in queries:
        if q[0] == 1:
            arrays[q[1] - 1][q[2] - 1] = q[3]
        elif q[0] == 2:
            out.append(sum(arrays[q[1] - 1][q[2] - 1:q[3]]))
        else:
            arrays.append(list(arrays[q[1] - 1]))
    return out


def distinct_substrings(s):
    """CSES 2105: number of distinct substrings (set of all substrings)."""
    seen = set()
    n = len(s)
    for i in range(n):
        for j in range(i + 1, n + 1):
            seen.add(s[i:j])
    return len(seen)


# ======================================================================
# OP solutions
# ======================================================================
def max_subarray(n, p, queries):
    """OP 13.1: '1 k x' sets p[k]; '2 a b' asks the best non-empty
    contiguous run inside [a, b] (Kadane on the slice)."""
    arr = [0] * (n + 1)
    for i in range(1, n + 1):
        arr[i] = p[i - 1]
    out = []
    for q in queries:
        if q[0] == 1:
            arr[q[1]] = q[2]
        else:
            best = cur = arr[q[1]]
            for i in range(q[1] + 1, q[2] + 1):
                cur = max(arr[i], cur + arr[i])
                best = max(best, cur)
            out.append(best)
    return out


def assign_sum(n, w, queries):
    """OP 13.2: '1 a b v' assigns; '2 a b' sums."""
    arr = [0] * (n + 1)
    for i in range(1, n + 1):
        arr[i] = w[i - 1]
    out = []
    for q in queries:
        if q[0] == 1:
            for i in range(q[1], q[2] + 1):
                arr[i] = q[3]
        else:
            out.append(sum(arr[q[1]:q[2] + 1]))
    return out


def sqrt_loads(n, s, queries):
    """OP 13.3: '1 a b d' adds d over [a,b]; '2 a b' asks the max."""
    arr = [0] * (n + 1)
    for i in range(1, n + 1):
        arr[i] = s[i - 1]
    out = []
    for q in queries:
        if q[0] == 1:
            for i in range(q[1], q[2] + 1):
                arr[i] += q[3]
        else:
            out.append(max(arr[q[1]:q[2] + 1]))
    return out


def gcd_queries(n, a, queries):
    """OP 13.4: '1 k x' sets; '2 a b' asks gcd over the range."""
    from math import gcd
    arr = [0] * (n + 1)
    for i in range(1, n + 1):
        arr[i] = a[i - 1]
    out = []
    for q in queries:
        if q[0] == 1:
            arr[q[1]] = q[2]
        else:
            g = 0
            for i in range(q[1], q[2] + 1):
                g = gcd(g, arr[i])
            out.append(g)
    return out


def persistent_append(n, a, queries):
    """OP 13.5: versions (1-based; version 1 = initial array).
    '1 k pos x' -> new version; '2 k l r' -> sum; '3 k v' -> append."""
    versions = [list(a)]
    out = []
    for q in queries:
        if q[0] == 1:
            nv = list(versions[q[1] - 1])
            nv[q[2] - 1] = q[3]
            versions.append(nv)
        elif q[0] == 2:
            out.append(sum(versions[q[1] - 1][q[2] - 1:q[3]]))
        else:
            versions.append(list(versions[q[1] - 1]) + [q[2]])
    return out


def count_le(n, a, queries):
    """OP 13.6: each query (l, r, v): count indices i in [l,r] with
    a_i <= v."""
    out = []
    for l, r, v in queries:
        out.append(sum(1 for i in range(l - 1, r) if a[i] <= v))
    return out


def longest_repeat(s):
    """OP 13.7: length of the longest substring occurring >= 2 times
    (0 if none).  O(n^2) substrings, fine for stress sizes."""
    from collections import Counter
    cnt = Counter()
    n = len(s)
    for i in range(n):
        for j in range(i + 1, n + 1):
            cnt[s[i:j]] += 1
    best = 0
    for sub, c in cnt.items():
        if c >= 2:
            best = max(best, len(sub))
    return best


# ======================================================================
# reference components
# ======================================================================
def ref_point_range(n, a, queries):
    """ref_segtree: '1 k x' point set; '2 a b' range max."""
    arr = [0] * (n + 1)
    for i in range(1, n + 1):
        arr[i] = a[i - 1]
    out = []
    for q in queries:
        if q[0] == 1:
            arr[q[1]] = q[2]
        else:
            out.append(max(arr[q[1]:q[2] + 1]))
    return out


def ref_add_sum(n, a, queries):
    """ref_lazy: '1 a b d' range add; '2 a b' range sum."""
    arr = [0] * (n + 1)
    for i in range(1, n + 1):
        arr[i] = a[i - 1]
    out = []
    for q in queries:
        if q[0] == 1:
            for i in range(q[1], q[2] + 1):
                arr[i] += q[3]
        else:
            out.append(sum(arr[q[1]:q[2] + 1]))
    return out