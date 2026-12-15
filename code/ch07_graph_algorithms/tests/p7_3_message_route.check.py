#!/usr/bin/env python3
"""Validity checker for p7_3_message_route (CSES 1667 "Message Route").

Official judge accepts ANY shortest route; we verify with an independent
BFS oracle:

  1. If n is unreachable from 1, the output must be exactly "IMPOSSIBLE".
  2. Otherwise k must equal BFSdist(1, n) + 1 (computers = hops + 1), and
     the printed route must start at 1, end at n, have k nodes, and every
     consecutive pair must be an existing connection.

Usage: python3 p7_3_message_route.check.py <input-file> <- reads stdout>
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
    for _ in range(m):
        a = int(data[p]); b = int(data[p + 1]); p += 2
        adj[a].append(b)
        adj[b].append(a)

    # Oracle: BFS distances from node 1.
    dist = [-1] * (n + 1)
    dist[1] = 0
    dq = deque([1])
    while dq:
        u = dq.popleft()
        for v in adj[u]:
            if dist[v] == -1:
                dist[v] = dist[u] + 1
                dq.append(v)

    edges = set()
    for i in range(1, n + 1):
        for v in adj[i]:
            edges.add((min(i, v), max(i, v)))

    raw = sys.stdin.read() if outf == "-" else open(outf).read()
    lines = [l for l in raw.splitlines() if l.strip()]

    if dist[n] == -1:
        if not lines or lines[0].strip() != "IMPOSSIBLE":
            sys.exit(f"n unreachable from 1, expected IMPOSSIBLE, got {raw!r}")
        return

    if len(lines) < 2:
        sys.exit(f"expected k + route, got {raw!r}")
    try:
        k = int(lines[0])
    except ValueError:
        sys.exit(f"k is not an integer: {lines[0]!r}")
    if k != dist[n] + 1:
        sys.exit(f"k={k}, but the shortest route has {dist[n] + 1} computers")
    route = [int(t) for t in lines[1].split()]
    if len(route) != k:
        sys.exit(f"route has {len(route)} nodes, expected {k}")
    if route[0] != 1 or route[-1] != n:
        sys.exit(f"route must start at 1 and end at n, got {route[0]}..{route[-1]}")
    for x, y in zip(route, route[1:]):
        if (min(x, y), max(x, y)) not in edges:
            sys.exit(f"consecutive pair ({x}, {y}) is not a connection")


if __name__ == "__main__":
    main()