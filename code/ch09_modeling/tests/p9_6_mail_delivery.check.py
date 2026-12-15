#!/usr/bin/env python3
"""Validity checker for p9_6_mail_delivery (CSES 1691 "Mail Delivery").

Official judge accepts ANY Euler circuit from crossing 1; we verify:

  1. If no Euler circuit exists (some degree odd, or the streets are not
     all in the component of crossing 1), the output must be exactly
     "IMPOSSIBLE" (checked with an independent degree + connectivity
     oracle).
  2. Otherwise the route is a list of m+1 crossings whose first and last
     is 1, every consecutive pair is a street, and every street is used
     exactly once.

Usage: python3 p9_6_mail_delivery.check.py <input-file> <- reads stdout>
Exit 0 = valid, nonzero = invalid.
"""
import sys
from collections import Counter


def main():
    inf, outf = sys.argv[1], sys.argv[2]
    data = open(inf).read().split()
    p = 0
    n = int(data[p]); p += 1
    m = int(data[p]); p += 1
    edges = []
    for _ in range(m):
        a = int(data[p]); p += 1
        b = int(data[p]); p += 1
        edges.append((a, b))

    # independent existence oracle
    deg = [0] * (n + 1)
    adj = [[] for _ in range(n + 1)]
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
        deg[a] += 1
        deg[b] += 1
    possible = all(deg[v] % 2 == 0 for v in range(1, n + 1))
    if possible:
        seen = [False] * (n + 1)
        stack = [1]
        seen[1] = True
        while stack:
            u = stack.pop()
            for v in adj[u]:
                if not seen[v]:
                    seen[v] = True
                    stack.append(v)
        possible = all(seen[a] and seen[b] for a, b in edges)

    raw = sys.stdin.read() if outf == "-" else open(outf).read()
    tokens = raw.split()

    if not possible:
        if tokens != ["IMPOSSIBLE"]:
            sys.exit(f"no Euler circuit exists, expected IMPOSSIBLE, got {raw!r}")
        return

    if not tokens or tokens[0] == "IMPOSSIBLE":
        sys.exit(f"an Euler circuit exists, but output is {raw!r}")

    route = [int(t) for t in tokens]
    if len(route) != m + 1:
        sys.exit(f"route has {len(route)} crossings, expected m+1 = {m + 1}")
    if route[0] != 1 or route[-1] != 1:
        sys.exit(f"route must start and end at the post office (1), got "
                 f"{route[0]} ... {route[-1]}")
    if any(v < 1 or v > n for v in route):
        sys.exit("route contains a crossing outside 1..n")

    edge_set = Counter(edges)
    used = Counter()
    for i in range(m):
        a, b = route[i], route[i + 1]
        key = (a, b) if (a, b) in edge_set else (b, a)
        if key not in edge_set:
            sys.exit(f"step {route[i]} -> {route[i + 1]} is not a street")
        used[key] += 1
    if used != edge_set:
        sys.exit("some street is used more or less than exactly once")


if __name__ == "__main__":
    main()