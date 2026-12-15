#!/usr/bin/env python3
"""Validity checker for p9_8_round_trip (CSES 1669 "Round Trip").

Official judge accepts ANY round trip through two or more other cities.
The route is printed as k, then k cities c_1 .. c_k with c_1 == c_k
(the start repeated at the end), consecutive pairs being roads, and the
intermediate cities distinct.  In a simple undirected graph every cycle
has length >= 3 automatically, so k >= 4 is the only length bound.

  1. If the graph has no cycle (own iterative DFS oracle), the output
     must be exactly "IMPOSSIBLE".
  2. Otherwise verify the printed route: k >= 4, c_1 == c_k, all cities
     in 1..n, consecutive pairs are roads, c_1..c_{k-1} distinct.

Usage: python3 p9_8_round_trip.check.py <input-file> <- reads stdout>
Exit 0 = valid, nonzero = invalid.
"""
import sys


def has_cycle(n, adj):
    """Iterative DFS cycle detection (undirected, parent-edge skip)."""
    state = [0] * (n + 1)
    for s in range(1, n + 1):
        if state[s]:
            continue
        st = [(s, 0, -1)]
        state[s] = 1
        while st:
            v, ei, pe = st[-1]
            if ei < len(adj[v]):
                w, eid = adj[v][ei]
                st[-1] = (v, ei + 1, pe)
                if eid == pe:
                    continue
                if state[w] == 1:
                    return True
                if state[w] == 0:
                    state[w] = 1
                    st.append((w, 0, eid))
            else:
                state[v] = 2
                st.pop()
    return False


def main():
    inf, outf = sys.argv[1], sys.argv[2]
    data = open(inf).read().split()
    p = 0
    n = int(data[p]); p += 1
    m = int(data[p]); p += 1
    adj = [[] for _ in range(n + 1)]
    edge_set = set()
    for eid in range(m):
        a = int(data[p]); p += 1
        b = int(data[p]); p += 1
        adj[a].append((b, eid))
        adj[b].append((a, eid))
        edge_set.add((a, b))
        edge_set.add((b, a))

    cyclic = has_cycle(n, adj)

    raw = sys.stdin.read() if outf == "-" else open(outf).read()
    tokens = raw.split()

    if not cyclic:
        if tokens != ["IMPOSSIBLE"]:
            sys.exit(f"graph is acyclic, expected IMPOSSIBLE, got {raw!r}")
        return

    if not tokens or tokens[0] == "IMPOSSIBLE":
        sys.exit("a cycle exists, but output is IMPOSSIBLE")
    k = int(tokens[0])
    cities = [int(t) for t in tokens[1:1 + k]]
    if len(cities) != k:
        sys.exit(f"declared k={k} but printed {len(cities)} cities")
    if k < 4:
        sys.exit(f"k={k} < 4: a round trip needs two or more other cities")
    if cities[0] != cities[-1]:
        sys.exit(f"route does not return to its start: {cities}")
    if any(v < 1 or v > n for v in cities):
        sys.exit("route contains a city outside 1..n")
    interior = cities[:k - 1]
    if len(set(interior)) != k - 1:
        sys.exit(f"intermediate cities are not distinct: {cities}")
    for i in range(k - 1):
        if (cities[i], cities[i + 1]) not in edge_set:
            sys.exit(f"{cities[i]} -> {cities[i + 1]} is not a road")


if __name__ == "__main__":
    main()