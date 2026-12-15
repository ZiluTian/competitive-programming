#!/usr/bin/env python3
"""Validity checker for p7_1_building_roads (CSES 1666 "Building Roads").

The official judge accepts ANY set of k roads that connects all components
(the official example's expected output is "1\\n2 3", but "1\\n1 3" is
equally valid — our solution prints "1\\n1 3" and must pass). So this
problem is tested with a validity checker instead of an exact diff,
mirroring the special judge:

  1. k equals the true minimum c - 1, where c = number of components of
     the input graph;
  2. every printed road connects two distinct cities in 1..n;
  3. adding the k roads makes the whole graph connected.

Usage: python3 p7_1_building_roads.check.py <input-file> <- reads stdout>
Exit 0 = valid, nonzero = invalid.
"""
import sys


def main():
    inf, outf = sys.argv[1], sys.argv[2]
    data = open(inf).read().split()
    p = 0
    n = int(data[p]); p += 1
    m = int(data[p]); p += 1
    edges = []
    for _ in range(m):
        a = int(data[p]); b = int(data[p + 1]); p += 2
        edges.append((a, b))

    # Components of the original graph (BFS).
    adj = [[] for _ in range(n + 1)]
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    seen = [False] * (n + 1)
    comps = 0
    for s in range(1, n + 1):
        if not seen[s]:
            comps += 1
            stack = [s]
            seen[s] = True
            while stack:
                u = stack.pop()
                for v in adj[u]:
                    if not seen[v]:
                        seen[v] = True
                        stack.append(v)

    raw = sys.stdin.read() if outf == "-" else open(outf).read()
    toks = raw.split()
    if not toks:
        sys.exit("empty output")
    k = int(toks[0])
    roads = [int(t) for t in toks[1:]]

    if k != comps - 1:
        sys.exit(f"k={k}, but the minimum is {comps - 1} (components={comps})")
    if len(roads) != 2 * k:
        sys.exit(f"expected {k} roads, got {len(roads)} integers")

    # Add the printed roads; check endpoint validity and final connectivity.
    parent = list(range(n + 1))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, b in edges:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb
    for i in range(k):
        u, v = roads[2 * i], roads[2 * i + 1]
        if not (1 <= u <= n and 1 <= v <= n) or u == v:
            sys.exit(f"road {i + 1}: invalid endpoints {u} {v}")
        ru, rv = find(u), find(v)
        if ru != rv:
            parent[ru] = rv

    roots = {find(i) for i in range(1, n + 1)}
    if len(roots) != 1:
        sys.exit(f"graph still split into {len(roots)} components after adding roads")


if __name__ == "__main__":
    main()