#!/usr/bin/env python3
"""Validity checker for p7_6_longest_flight_route (CSES 1680).

Official judge accepts ANY longest route (the graph is guaranteed to be a
DAG); we verify with an independent longest-path oracle:

  1. If n is unreachable from 1, the output must be exactly "IMPOSSIBLE".
  2. Otherwise the first line must equal the DAG longest-path length
     (computed by relaxing edges in topological order), and the printed
     route must start at 1, end at n, follow existing flights, and contain
     exactly that many cities.

Usage: python3 p7_6_longest_flight_route.check.py <input-file> <- reads stdout>
Exit 0 = valid, nonzero = invalid.
"""
import sys
from collections import deque


def main():
    inf, outf = sys.argv[1], sys.argv[2]
    data = open(inf).read().split()
    p = 0
    n = int(data[p]); p += 1
    m = int(data[p]); p += 1
    adj = [[] for _ in range(n + 1)]
    indeg = [0] * (n + 1)
    edge_set = set()
    for _ in range(m):
        a = int(data[p]); b = int(data[p + 1]); p += 2
        adj[a].append(b)
        indeg[b] += 1
        edge_set.add((a, b))

    # Oracle: Kahn + longest-path DP (graph is a DAG by problem promise).
    dq = deque(i for i in range(1, n + 1) if indeg[i] == 0)
    order = []
    deg = indeg[:]
    while dq:
        u = dq.popleft()
        order.append(u)
        for v in adj[u]:
            deg[v] -= 1
            if deg[v] == 0:
                dq.append(v)
    if len(order) < n:
        sys.exit("input graph has a directed cycle — violates the problem promise")

    length = [0] * (n + 1)
    length[1] = 1
    for u in order:
        if length[u] == 0:
            continue
        for v in adj[u]:
            if length[u] + 1 > length[v]:
                length[v] = length[u] + 1

    raw = sys.stdin.read() if outf == "-" else open(outf).read()
    lines = [l for l in raw.splitlines() if l.strip()]

    if length[n] == 0:
        if not lines or lines[0].strip() != "IMPOSSIBLE":
            sys.exit(f"n unreachable from 1, expected IMPOSSIBLE, got {raw!r}")
        return

    if len(lines) < 2:
        sys.exit(f"expected length + route, got {raw!r}")
    try:
        k = int(lines[0])
    except ValueError:
        sys.exit(f"length is not an integer: {lines[0]!r}")
    if k != length[n]:
        sys.exit(f"length={k}, but the longest route has {length[n]} cities")
    route = [int(t) for t in lines[1].split()]
    if len(route) != k:
        sys.exit(f"route has {len(route)} cities, expected {k}")
    if route[0] != 1 or route[-1] != n:
        sys.exit(f"route must start at 1 and end at n, got {route[0]}..{route[-1]}")
    for x, y in zip(route, route[1:]):
        if (x, y) not in edge_set:
            sys.exit(f"consecutive pair ({x}, {y}) is not a flight")


if __name__ == "__main__":
    main()