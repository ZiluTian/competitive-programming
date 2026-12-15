#!/usr/bin/env python3
"""Validity checker for p7_5_building_teams (CSES 1668 "Building Teams").

Official judge accepts ANY valid split; we verify with an independent
oracle:

  1. If the friendship graph has an odd cycle (is not bipartite), the
     output must be exactly "IMPOSSIBLE".
  2. Otherwise the output must be n numbers in {1, 2} and every
     friendship edge must join pupils of DIFFERENT teams.

Usage: python3 p7_5_building_teams.check.py <input-file> <- reads stdout>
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
    edges = []
    adj = [[] for _ in range(n + 1)]
    for _ in range(m):
        a = int(data[p]); b = int(data[p + 1]); p += 2
        edges.append((a, b))
        adj[a].append(b)
        adj[b].append(a)

    # Oracle: is the graph bipartite?
    color = [0] * (n + 1)
    bipartite = True
    for s in range(1, n + 1):
        if color[s]:
            continue
        color[s] = 1
        dq = deque([s])
        while dq and bipartite:
            u = dq.popleft()
            for v in adj[u]:
                if not color[v]:
                    color[v] = 3 - color[u]
                    dq.append(v)
                elif color[v] == color[u]:
                    bipartite = False
                    break

    raw = sys.stdin.read() if outf == "-" else open(outf).read()
    toks = raw.split()

    if not bipartite:
        if not toks or toks[0] != "IMPOSSIBLE":
            sys.exit(f"graph has an odd cycle, expected IMPOSSIBLE, got {raw!r}")
        return

    if len(toks) != n:
        sys.exit(f"expected {n} team numbers, got {len(toks)}")
    teams = [int(t) for t in toks]
    if any(t not in (1, 2) for t in teams):
        sys.exit(f"team numbers must be 1 or 2: {teams}")
    for a, b in edges:
        if teams[a - 1] == teams[b - 1]:
            sys.exit(f"friends {a} and {b} are on the same team {teams[a - 1]}")


if __name__ == "__main__":
    main()