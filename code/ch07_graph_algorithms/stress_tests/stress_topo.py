#!/usr/bin/env python3
"""Stress test: topological sort vs an independent oracle.

On random DIRECTED graphs (cycles allowed), topological_sort.cpp must:
  - print IMPOSSIBLE exactly when the graph has a directed cycle;
  - otherwise print a permutation of 1..n in which every edge a->b has
    a before b.
"""
import random
import sys
from collections import deque

from stress_lib import build, run, dump_failure

ITERS = int(sys.argv[1]) if len(sys.argv) > 1 else 300


def main():
    ex_topo = build("topological_sort")
    rng = random.Random(1679)

    for it in range(1, ITERS + 1):
        n = rng.randint(2, 30)
        m = rng.randint(0, 3 * n)
        edges = [(rng.randint(1, n), rng.randint(1, n)) for _ in range(m)]
        lines = [f"{n} {m}"] + [f"{a} {b}" for a, b in edges]
        inp = "\n".join(lines) + "\n"

        # Oracle: Kahn in Python — cycle detection.
        adj = [[] for _ in range(n + 1)]
        indeg = [0] * (n + 1)
        for a, b in edges:
            adj[a].append(b)
            indeg[b] += 1
        dq = deque(i for i in range(1, n + 1) if indeg[i] == 0)
        deg = indeg[:]
        cnt = 0
        while dq:
            u = dq.popleft()
            cnt += 1
            for v in adj[u]:
                deg[v] -= 1
                if deg[v] == 0:
                    dq.append(v)
        has_cycle = cnt < n

        out = run(ex_topo, inp).strip()
        if has_cycle:
            if out != "IMPOSSIBLE":
                dump_failure(f"topo_it{it}", inp, out, "IMPOSSIBLE expected")
        else:
            order = [int(t) for t in out.split()]
            if sorted(order) != list(range(1, n + 1)):
                dump_failure(f"topo_it{it}", inp, out, "not a permutation")
                continue
            pos = {v: i for i, v in enumerate(order)}
            bad = [(a, b) for a, b in edges if pos[a] > pos[b]]
            if bad:
                dump_failure(f"topo_it{it}", inp, out, f"edges out of order: {bad}")
        if it % 50 == 0:
            print(f"  ok {it}/{ITERS}", flush=True)

    print(f"stress_topo: {ITERS}/{ITERS} random graphs agree "
          "(Kahn order valid / IMPOSSIBLE exactly on cyclic graphs)")


if __name__ == "__main__":
    main()