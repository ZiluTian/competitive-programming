#!/usr/bin/env python3
"""Validity checker for p7_8_dijkstra_path (Codeforces 20C "Dijkstra?").

Official judge accepts ANY shortest path; we verify with an independent
Dijkstra oracle:

  1. If n is unreachable from 1, the output must be exactly -1.
  2. Otherwise the printed vertex list must start at 1, end at n, every
     consecutive pair must be joined by an edge (multi-edges and loops
     are legal inputs), and the sum of the CHEAPEST available edge
     weights along the walk must equal the oracle's shortest distance.

Usage: python3 p7_8_dijkstra_path.check.py <input-file> <- reads stdout>
Exit 0 = valid, nonzero = invalid.
"""
import sys
import heapq


def main():
    inf, outf = sys.argv[1], sys.argv[2]
    data = open(inf).read().split()
    p = 0
    n = int(data[p]); p += 1
    m = int(data[p]); p += 1
    adj = [[] for _ in range(n + 1)]
    best = {}                       # cheapest weight per unordered pair
    for _ in range(m):
        a = int(data[p]); b = int(data[p + 1]); w = int(data[p + 2]); p += 3
        adj[a].append((b, w))
        adj[b].append((a, w))
        key = (min(a, b), max(a, b))
        best[key] = min(best.get(key, w), w)

    # Oracle: Dijkstra from node 1.
    INF = float("inf")
    dist = [INF] * (n + 1)
    dist[1] = 0
    pq = [(0, 1)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue
        for v, w in adj[u]:
            if d + w < dist[v]:
                dist[v] = d + w
                heapq.heappush(pq, (dist[v], v))

    raw = sys.stdin.read() if outf == "-" else open(outf).read()
    toks = raw.split()

    if dist[n] == INF:
        if toks != ["-1"]:
            sys.exit(f"n unreachable from 1, expected -1, got {raw!r}")
        return

    if not toks:
        sys.exit("empty output")
    path = [int(t) for t in toks]
    if path[0] != 1 or path[-1] != n:
        sys.exit(f"path must start at 1 and end at n, got {path[0]}..{path[-1]}")
    total = 0
    for x, y in zip(path, path[1:]):
        key = (min(x, y), max(x, y))
        if key not in best:
            sys.exit(f"consecutive pair ({x}, {y}) is not an edge")
        total += best[key]
    if total != dist[n]:
        sys.exit(f"path costs {total}, but the shortest distance is {dist[n]}")


if __name__ == "__main__":
    main()