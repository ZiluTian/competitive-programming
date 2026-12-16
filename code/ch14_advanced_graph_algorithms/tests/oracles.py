#!/usr/bin/env python3
"""Independent oracles + validity checks for the Ch. 14 harness.

Every function here is an INDEPENDENT implementation (different
language, different algorithm family where it matters) of what the
C++ solutions compute:

  SCC family      : iterative Kosaraju (ref_scc cross-checks Tarjan
                    inside the C++ program itself)
  2-SAT (p14_3)   : SCC-based solver + exhaustive brute force for
                    small m (the two cross-validate each other)
  functional walk (p14_4): cycle-detection walk, not binary lifting
  coupon (p14_5)  : Bellman-Ford over the 2-layer state graph
                    (solution uses Dijkstra)
  investigation (p14_6): Bellman-Ford + shortest-path-DAG DP for
                    count/min/max flights (solution: Dijkstra)
  k walks (p14_7) : best-first WALK enumeration with no node pruning
                    (solution: k-expansions-per-vertex Dijkstra)
  max flow (p14_8/p14_9/op14_5): Edmonds-Karp BFS augmenting paths
                    on a capacity matrix (solution: Dinic)
  matching (p14_10/op14_6): Hopcroft-Karp <-> Kuhn, each used as the
                    oracle for the other's algorithm
  bridges/APs (op14_2): brute force — remove each edge / vertex and
                    recount components
  LCA (op14_3)    : parent-climb after BFS rooting
  0-1 grid (op14_4): heapq Dijkstra (solution: deque Dijkstra)
  Euler (op14_7)  : degree/connectivity theorem + walk chaining

Naming mirrors the solution files: oracle_<topic> computes,
check_<topic> validates a solution output.
"""
import heapq
from collections import deque

INF = float("inf")
MOD = 10**9 + 7


# ======================================================================
# Graph utilities
# ======================================================================
def scc_labels(n, edges):
    """Iterative Kosaraju.  edges: list of 1-based (a, b).
    Returns labels[1..n]: component ids in order of first appearance
    scanning vertices 1..n (canonical, like ref_scc)."""
    g = [[] for _ in range(n + 1)]
    gr = [[] for _ in range(n + 1)]
    for a, b in edges:
        g[a].append(b)
        gr[b].append(a)
    # pass 1: finish order (iterative DFS)
    vis = [False] * (n + 1)
    it = [0] * (n + 1)
    order = []
    for s in range(1, n + 1):
        if vis[s]:
            continue
        vis[s] = True
        stk = [s]
        while stk:
            v = stk[-1]
            if it[v] < len(g[v]):
                u = g[v][it[v]]
                it[v] += 1
                if not vis[u]:
                    vis[u] = True
                    stk.append(u)
            else:
                order.append(v)
                stk.pop()
    # pass 2: reverse graph in reverse finish order
    comp = [0] * (n + 1)
    vis = [False] * (n + 1)
    k = 0
    for i in range(len(order) - 1, -1, -1):
        s = order[i]
        if vis[s]:
            continue
        k += 1
        vis[s] = True
        stk = [s]
        while stk:
            v = stk.pop()
            comp[v] = k
            for u in gr[v]:
                if not vis[u]:
                    vis[u] = True
                    stk.append(u)
    # canonicalize by order of first appearance
    remap = {}
    out = [0] * (n + 1)
    nxt = 0
    for v in range(1, n + 1):
        if comp[v] not in remap:
            nxt += 1
            remap[comp[v]] = nxt
        out[v] = remap[comp[v]]
    return out


def has_path(n, edges, s, t):
    g = [[] for _ in range(n + 1)]
    for a, b in edges:
        g[a].append(b)
    seen = {s}
    dq = deque([s])
    while dq:
        v = dq.popleft()
        if v == t:
            return True
        for u in g[v]:
            if u not in seen:
                seen.add(u)
                dq.append(u)
    return t == s


def strongly_connected(n, edges):
    return all(has_path(n, edges, a, b)
               for a in range(1, n + 1) for b in range(1, n + 1))


# ======================================================================
# p14_1 — Planets and Kingdoms (CSES 1683), special judge
# ======================================================================
def check_kingdoms(n, edges, out_tokens):
    """out_tokens: [k, label_1, ..., label_n].  Valid iff the labels
    partition the planets EXACTLY into the SCCs (and k counts the
    parts, all used)."""
    if len(out_tokens) != n + 1:
        return False
    try:
        k = int(out_tokens[0])
        labels = [int(x) for x in out_tokens[1:]]
    except ValueError:
        return False
    if k < 1 or any(l < 1 or l > k for l in labels):
        return False
    if set(labels) != set(range(1, k + 1)):
        return False  # an unused label inflates the kingdom count
    groups = {}
    for v, l in enumerate(labels, start=1):
        groups.setdefault(l, set()).add(v)
    oracle = scc_labels(n, edges)
    ogroups = {}
    for v in range(1, n + 1):
        ogroups.setdefault(oracle[v], set()).add(v)
    return sorted(map(frozenset, groups.values())) == \
        sorted(map(frozenset, ogroups.values()))


# ======================================================================
# p14_2 — Flight Routes Check (CSES 1682), special judge
# ======================================================================
def check_routes_verdict(n, edges, out_tokens):
    if not out_tokens:
        return False
    if out_tokens[0] == "YES":
        return len(out_tokens) == 1 and strongly_connected(n, edges)
    if out_tokens[0] != "NO" or len(out_tokens) != 3:
        return False
    a, b = int(out_tokens[1]), int(out_tokens[2])
    if not (1 <= a <= n and 1 <= b <= n) or a == b:
        return False
    return not has_path(n, edges, a, b)


# ======================================================================
# p14_3 — Giant Pizza (CSES 1684), 2-SAT, special judge
# ======================================================================
def parse_wishes(tokens):
    """tokens: the wish tokens after n and m.  Returns clauses: list
    of ((var, sign), (var, sign)) with sign +1 for '+ x', -1 for '- x'
    meaning the literal (x on the pizza)."""
    clauses = []
    for i in range(0, len(tokens), 4):
        s1, x1, s2, x2 = tokens[i:i + 4]
        clauses.append(((int(x1), s1 == "+"), (int(x2), s2 == "+")))
    return clauses


def two_sat_satisfying(m, clauses):
    """SCC-based 2-SAT solver.  Returns (sat, symbols or None)."""
    # literal id: 2*(x-1) + (0 if False else 1); negation = xor 1
    g = [[] for _ in range(2 * m)]
    gr = [[] for _ in range(2 * m)]

    def lid(var, positive):
        return 2 * (var - 1) + (1 if positive else 0)

    for (v1, p1), (v2, p2) in clauses:
        l1, l2 = lid(v1, p1), lid(v2, p2)
        g[l1 ^ 1].append(l2)
        g[l2 ^ 1].append(l1)
        gr[l2].append(l1 ^ 1)
        gr[l1].append(l2 ^ 1)
    # iterative Kosaraju on the implication graph
    vis = [False] * (2 * m)
    it = [0] * (2 * m)
    order = []
    for s in range(2 * m):
        if vis[s]:
            continue
        vis[s] = True
        stk = [s]
        while stk:
            v = stk[-1]
            if it[v] < len(g[v]):
                u = g[v][it[v]]
                it[v] += 1
                if not vis[u]:
                    vis[u] = True
                    stk.append(u)
            else:
                order.append(v)
                stk.pop()
    comp = [0] * (2 * m)
    vis = [False] * (2 * m)
    k = 0
    for i in range(len(order) - 1, -1, -1):
        s = order[i]
        if vis[s]:
            continue
        k += 1
        vis[s] = True
        stk = [s]
        while stk:
            v = stk.pop()
            comp[v] = k
            for u in gr[v]:
                if not vis[u]:
                    vis[u] = True
                    stk.append(u)
    for x in range(1, m + 1):
        if comp[2 * (x - 1)] == comp[2 * (x - 1) + 1]:
            return False, None
    symbols = []
    for x in range(1, m + 1):
        symbols.append("+" if comp[2 * (x - 1) + 1] > comp[2 * (x - 1)]
                       else "-")
    return True, symbols


def brute_force_2sat(m, clauses):
    """Exhaustive over all 2^m topping choices.  Returns (sat, symbols
    or None).  Only for small m."""
    for mask in range(1 << m):
        on = {x + 1: bool(mask >> x & 1) for x in range(m)}
        if all(on[v1] == p1 or on[v2] == p2 for (v1, p1), (v2, p2)
               in clauses):
            return True, ["+" if on[x] else "-" for x in range(1, m + 1)]
    return False, None


def check_pizza(m, clauses, out_tokens):
    if not out_tokens:
        return False
    if out_tokens[0] == "IMPOSSIBLE":
        if len(out_tokens) != 1:
            return False
        if m <= 14:
            sat, _ = brute_force_2sat(m, clauses)
            return not sat
        sat, _ = two_sat_satisfying(m, clauses)
        return not sat
    if len(out_tokens) != m:
        return False
    if any(tok not in ("+", "-") for tok in out_tokens):
        return False
    on = {x + 1: out_tokens[x] == "+" for x in range(m)}
    return all(on[v1] == p1 or on[v2] == p2 for (v1, p1), (v2, p2)
               in clauses)


# ======================================================================
# p14_4 — Planets Queries I (CSES 1750): cycle-detecting walk
# ======================================================================
def teleport_query(n, t, x, k):
    """t: 1-based list, t[v] = destination.  Walk k steps with cycle
    detection (O(n), no lifting): stop at the first repeated vertex,
    then reduce k modulo the cycle length."""
    seen = {}
    v = x
    step = 0
    while v not in seen:
        seen[v] = step
        v = t[v]
        step += 1
    if step <= k:
        # v is the first repeat: cycle from index 'start' has length
        # cyc = step - start; the answer is the vertex (k - start) % cyc
        # steps past the cycle entry.
        start = seen[v]
        cyc = step - start
        # re-walk to the cycle entry, then the remainder
        u = x
        for _ in range(start):
            u = t[u]
        for _ in range((k - start) % cyc):
            u = t[u]
        return u
    # walked past the end of the tail: just finish the walk
    u = x
    for _ in range(k):
        u = t[u]
    return u



# ======================================================================
# p14_5 — Flight Discount (CSES 1195): Bellman-Ford, 2 layers
# ======================================================================
def flight_discount(n, edges):
    dist = [[INF, INF] for _ in range(n + 1)]
    dist[1][0] = 0
    for _ in range(2 * n + 2):
        changed = False
        for a, b, c in edges:
            if dist[a][0] + c < dist[b][0]:
                dist[b][0] = dist[a][0] + c
                changed = True
            if dist[a][0] + c // 2 < dist[b][1]:
                dist[b][1] = dist[a][0] + c // 2
                changed = True
            if dist[a][1] + c < dist[b][1]:
                dist[b][1] = dist[a][1] + c
                changed = True
        if not changed:
            break
    return min(dist[n][0], dist[n][1])


# ======================================================================
# p14_6 — Investigation (CSES 1202): Bellman-Ford + DAG DP
# ======================================================================
def investigation(n, edges):
    dist = [INF] * (n + 1)
    dist[1] = 0
    for _ in range(n + 1):
        changed = False
        for a, b, c in edges:
            if dist[a] + c < dist[b]:
                dist[b] = dist[a] + c
                changed = True
        if not changed:
            break
    cnt = [0] * (n + 1)
    mnE = [INF] * (n + 1)
    mxE = [-1] * (n + 1)
    cnt[1] = 1
    mnE[1] = 0
    mxE[1] = 0
    # positive weights => shortest-path edges strictly increase dist,
    # so sorting by dist is a topological order of the shortest-path DAG
    order = sorted((v for v in range(1, n + 1) if dist[v] < INF),
                   key=lambda v: dist[v])
    for v in order:
        if cnt[v] == 0:
            continue
        for a, b, c in edges:
            if a == v and dist[a] + c == dist[b]:
                cnt[b] = (cnt[b] + cnt[v]) % MOD
                mnE[b] = min(mnE[b], mnE[v] + 1)
                mxE[b] = max(mxE[b], mxE[v] + 1)
    return dist[n], cnt[n] % MOD, mnE[n], mxE[n]


# ======================================================================
# p14_7 — Flight Routes (CSES 1196): best-first walk enumeration
# ======================================================================
def k_shortest_walks(n, k, edges, max_len=400):
    """Returns the k cheapest walk prices 1 -> n, or None if fewer
    than k walks exist within the length cap."""
    g = [[] for _ in range(n + 1)]
    for a, b, c in edges:
        g[a].append((b, c))
    heap = [(0, (1,))]
    found = []
    while heap and len(found) < k:
        cost, walk = heapq.heappop(heap)
        v = walk[-1]
        if v == n:
            found.append(cost)
            # n is EXTENDED too: a route may pass through n and come
            # back (walks may revisit cities), so an arrival at n is
            # both recorded and expanded.
        if len(walk) - 1 >= max_len:
            continue
        for u, c in g[v]:
            heapq.heappush(heap, (cost + c, walk + (u,)))
    return found if len(found) == k else None


# ======================================================================
# Max flow — Edmonds-Karp on a capacity matrix (all flow problems)
# ======================================================================
def max_flow_matrix(N, cap, s, t):
    """cap: N x N matrix (0-indexed vertices), mutated.  Returns flow."""
    flow = 0
    while True:
        # BFS augmenting path
        parent = [-1] * N
        parent[s] = s
        dq = deque([s])
        while dq and parent[t] < 0:
            v = dq.popleft()
            for u in range(N):
                if cap[v][u] > 0 and parent[u] < 0:
                    parent[u] = v
                    dq.append(u)
        if parent[t] < 0:
            return flow
        # bottleneck
        f = INF
        v = t
        while v != s:
            f = min(f, cap[parent[v]][v])
            v = parent[v]
        v = t
        while v != s:
            cap[parent[v]][v] -= f
            cap[v][parent[v]] += f
            v = parent[v]
        flow += f


def max_flow_from_edges(n, edge_list, s, t):
    """edge_list: (a, b, cap) triples on vertices 1..n.  Builds the
    capacity matrix and runs Edmonds-Karp.  Parallel edges sum."""
    N = n + 1
    cap = [[0] * N for _ in range(N)]
    for a, b, c in edge_list:
        if a == b:
            continue  # self-loops never carry net flow
        cap[a][b] += c
    return max_flow_matrix(N, cap, s, t)


def max_flow_undirected(n, undirected_edges, s, t):
    """Undirected edges as TWO unit arcs each (the p14_9 model):
    cap[a][b] += 1 and cap[b][a] += 1.  The matrix residual updates
    keep the net flow across each street bounded by 1."""
    N = n + 1
    cap = [[0] * N for _ in range(N)]
    for a, b in undirected_edges:
        if a == b:
            continue
        cap[a][b] += 1
        cap[b][a] += 1
    return max_flow_matrix(N, cap, s, t)


def vertex_disjoint_paths(n, directed_edges):
    """op14_5: node splitting + Edmonds-Karp.  v_in = v, v_out = v+n;
    intermediate vertices get a unit in->out edge; graph edges become
    a_out -> b_in.  Source n+1 (= 1_out), sink n (= n_in)."""
    N = 2 * n + 1
    cap = [[0] * N for _ in range(N)]
    for v in range(2, n):  # intermediate vertices only
        cap[v][v + n] += 1
    for a, b in directed_edges:
        if a == b:
            continue
        cap[a + n][b] += 1
    return max_flow_matrix(N, cap, n + 1, n)


# ======================================================================
# Bipartite matching — Kuhn and Hopcroft-Karp (each oracles the other)
# ======================================================================
def matching_kuhn(n, m, pairs):
    """Returns (size, matchG) — girl -> boy."""
    g = [[] for _ in range(n + 1)]
    for a, b in pairs:
        g[a].append(b)
    matchG = [0] * (m + 1)

    def augment(b, used):
        for girl in g[b]:
            if used[girl]:
                continue
            used[girl] = True
            if matchG[girl] == 0 or augment(matchG[girl], used):
                matchG[girl] = b
                return True
        return False

    size = 0
    for b in range(1, n + 1):
        if augment(b, [False] * (m + 1)):
            size += 1
    return size, matchG


def matching_hopcroft_karp(n, m, pairs):
    """Returns the maximum matching SIZE (the op14_6 oracle; the
    solution for p14_10 uses Kuhn and vice versa)."""
    g = [[] for _ in range(n + 1)]
    for a, b in pairs:
        g[a].append(b)
    matchL = [0] * (n + 1)
    matchR = [0] * (m + 1)
    dist = [0] * (n + 1)

    def bfs():
        dq = deque()
        for b in range(1, n + 1):
            if matchL[b] == 0:
                dist[b] = 0
                dq.append(b)
            else:
                dist[b] = INF
        found = False
        while dq:
            b = dq.popleft()
            for girl in g[b]:
                b2 = matchR[girl]
                if b2 == 0:
                    found = True
                elif dist[b2] == INF:
                    dist[b2] = dist[b] + 1
                    dq.append(b2)
        return found

    def dfs(b):
        for girl in g[b]:
            b2 = matchR[girl]
            if b2 == 0 or (dist[b2] == dist[b] + 1
                           and dfs(b2)):
                matchL[b] = girl
                matchR[girl] = b
                return True
        dist[b] = INF
        return False

    import sys as _sys
    _sys.setrecursionlimit(100000)
    size = 0
    while bfs():
        for b in range(1, n + 1):
            if matchL[b] == 0 and dfs(b):
                size += 1
    return size


def check_matching(n, m, pairs, out_tokens):
    """p14_10 checker: r lines of 'boy girl' must be a VALID matching
    of MAXIMUM size (pairs may repeat in the input; each output pair
    must be a real, distinct-for-everyone edge)."""
    if not out_tokens:
        return False
    try:
        r = int(out_tokens[0])
    except ValueError:
        return False
    if len(out_tokens) != 1 + 2 * r:
        return False
    seen_boy, seen_girl = set(), set()
    allowed = set(pairs)
    got = set()
    for i in range(r):
        try:
            a, b = int(out_tokens[1 + 2 * i]), int(out_tokens[2 + 2 * i])
        except ValueError:
            return False
        if (a, b) not in allowed or a in seen_boy or b in seen_girl:
            return False
        seen_boy.add(a)
        seen_girl.add(b)
        got.add((a, b))
    if len(got) != r:
        return False
    best = matching_hopcroft_karp(n, m, pairs)
    return r == best


# ======================================================================
# op14_1 — SCC count + condensation edge count
# ======================================================================
def scc_stats(n, edges):
    labels = scc_labels(n, edges)
    k = max(labels) if n else 0
    cross = sum(1 for a, b in edges if labels[a] != labels[b])
    return k, cross


# ======================================================================
# op14_2 — bridges + articulation points by brute force
# ======================================================================
def _comp_count(n, edges, skip_edge=None, remove_vert=None):
    """Component count of the undirected graph, optionally with one
    edge index removed or one vertex removed."""
    adj = [[] for _ in range(n + 1)]
    for i, (a, b) in enumerate(edges):
        if i == skip_edge:
            continue
        if remove_vert is not None and (a == remove_vert
                                        or b == remove_vert):
            continue
        adj[a].append(b)
        adj[b].append(a)
    vis = [False] * (n + 1)
    comps = 0
    for s in range(1, n + 1):
        if remove_vert is not None and s == remove_vert:
            continue
        if vis[s]:
            continue
        comps += 1
        vis[s] = True
        dq = deque([s])
        while dq:
            v = dq.popleft()
            for u in adj[v]:
                if not vis[u]:
                    vis[u] = True
                    dq.append(u)
    return comps


def bridges_aps(n, edges):
    base = _comp_count(n, edges)
    bridges = [i + 1 for i in range(len(edges))
               if _comp_count(n, edges, skip_edge=i) > base]
    aps = [v for v in range(1, n + 1)
           if _comp_count(n, edges, remove_vert=v) > base]
    return bridges, aps


# ======================================================================
# op14_3 — LCA by parent climb (BFS rooting)
# ======================================================================
def lca_queries(n, tree_edges, queries):
    depth = [0] * (n + 1)
    par = [0] * (n + 1)
    adj = [[] for _ in range(n + 1)]
    for a, b in tree_edges:
        adj[a].append(b)
        adj[b].append(a)
    order = [1]
    seen = {1}
    for v in order:
        for u in adj[v]:
            if u not in seen:
                seen.add(u)
                par[u] = v
                depth[u] = depth[v] + 1
                order.append(u)
    out = []
    for a, b in queries:
        while depth[a] > depth[b]:
            a = par[a]
        while depth[b] > depth[a]:
            b = par[b]
        while a != b:
            a, b = par[a], par[b]
        out.append(a)
    return out


# ======================================================================
# op14_4 — grid 0-1 BFS by heapq Dijkstra
# ======================================================================
def grid_min_cost(n, m, grid):
    """grid: list of n strings over {'.', '0', '1'}."""
    def cost(i, j):
        c = grid[i][j]
        return -1 if c == "." else int(c)

    dist = [[INF] * m for _ in range(n)]
    if cost(0, 0) < 0:
        return -1
    dist[0][0] = cost(0, 0)
    heap = [(dist[0][0], 0, 0)]
    while heap:
        d, i, j = heapq.heappop(heap)
        if d > dist[i][j]:
            continue
        for di, dj in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ni, nj = i + di, j + dj
            if 0 <= ni < n and 0 <= nj < m:
                w = cost(ni, nj)
                if w >= 0 and d + w < dist[ni][nj]:
                    dist[ni][nj] = d + w
                    heapq.heappush(heap, (dist[ni][nj], ni, nj))
    return -1 if dist[n - 1][m - 1] == INF else dist[n - 1][m - 1]


# ======================================================================
# op14_7 — directed Euler circuit
# ======================================================================
def euler_exists(n, edges):
    """The directed-Euler theorem: balanced degrees + one connected
    component of edges (underlying undirected view)."""
    indeg = [0] * (n + 1)
    outdeg = [0] * (n + 1)
    for a, b in edges:
        outdeg[a] += 1
        indeg[b] += 1
    for v in range(1, n + 1):
        if indeg[v] != outdeg[v]:
            return False
    if not edges:
        return False
    adj = [[] for _ in range(n + 1)]
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    start = next(v for v in range(1, n + 1) if outdeg[v] > 0)
    seen = {start}
    dq = deque([start])
    while dq:
        v = dq.popleft()
        for u in adj[v]:
            if u not in seen:
                seen.add(u)
                dq.append(u)
    return len(seen) == sum(1 for v in range(1, n + 1)
                            if outdeg[v] > 0 or indeg[v] > 0)


def check_euler(n, edges, out_tokens):
    if not out_tokens:
        return False
    if out_tokens[0] == "NO":
        return len(out_tokens) == 1 and not euler_exists(n, edges)
    if out_tokens[0] != "YES":
        return False
    m = len(edges)
    if len(out_tokens) != 1 + m:
        return False
    try:
        seq = [int(x) for x in out_tokens[1:]]
    except ValueError:
        return False
    if sorted(seq) != list(range(1, m + 1)):
        return False
    # chaining: head of edge i == tail of edge i+1, cyclically closed
    for i in range(m):
        a1, b1 = edges[seq[i] - 1]
        a2, _ = edges[seq[(i + 1) % m] - 1]
        if b1 != a2:
            return False
    return True



# ======================================================================
# p14_9 — Police Chase (CSES 1695), special judge
# ======================================================================
def check_police_cut(n, edges, out_tokens):
    """edges: 1-based undirected streets (a, b).  out_tokens: [k,
    then k lines/pairs 'a b'].  Valid iff k equals the minimum cut
    size (= max flow) AND removing the printed streets disconnects
    1 from n."""
    if not out_tokens:
        return False
    try:
        k = int(out_tokens[0])
    except ValueError:
        return False
    if k < 0 or len(out_tokens) != 1 + 2 * k:
        return False
    remaining = list(edges)
    for i in range(k):
        try:
            a = int(out_tokens[1 + 2 * i])
            b = int(out_tokens[2 + 2 * i])
        except ValueError:
            return False
        found = None
        for idx, (x, y) in enumerate(remaining):
            if (x == a and y == b) or (x == b and y == a):
                found = idx
                break
        if found is None:
            return False  # not a street, or printed twice
        remaining.pop(found)
    # connectivity of 1 and n after the removal
    adj = [[] for _ in range(n + 1)]
    for a, b in remaining:
        adj[a].append(b)
        adj[b].append(a)
    seen = {1}
    dq = deque([1])
    while dq:
        v = dq.popleft()
        for u in adj[v]:
            if u not in seen:
                seen.add(u)
                dq.append(u)
    if n in seen:
        return False  # still connected: not a cut at all
    best = max_flow_undirected(n, edges, 1, n)
    return k == best
