#!/usr/bin/env python3
"""Stress test: the three shortest-path algorithms must agree.

On random DIRECTED graphs with positive weights (Dijkstra's precondition),
distances from node 1 computed by
  - dijkstra.cpp        (heap, O((n+m) log n))
  - bellman_ford.cpp    (relaxation rounds, handles the same input)
  - floyd_warshall.cpp  (row 1 of the all-pairs matrix)
must be identical, including the -1 markers for unreachable nodes.
"""
import random
import sys

from stress_lib import build, run, dump_failure

ITERS = int(sys.argv[1]) if len(sys.argv) > 1 else 300


def main():
    ex_dij = build("dijkstra")
    ex_bf = build("bellman_ford")
    ex_fw = build("floyd_warshall")
    rng = random.Random(20261215)

    for it in range(1, ITERS + 1):
        n = rng.randint(2, 40)
        m = rng.randint(n, 3 * n)
        lines = [f"{n} {m}"]
        for _ in range(m):
            a = rng.randint(1, n)
            b = rng.randint(1, n)
            w = rng.randint(1, 20)
            lines.append(f"{a} {b} {w}")
        inp = "\n".join(lines) + "\n"

        d_dij = run(ex_dij, inp).split()
        d_bf = run(ex_bf, inp).split()
        fw = run(ex_fw, inp).splitlines()
        d_fw = fw[0].split()          # row 1 of the matrix

        if d_dij != d_bf or d_dij != d_fw:
            dump_failure(f"shortest_paths_it{it}", inp,
                         "dijkstra: " + " ".join(d_dij),
                         "bf: " + " ".join(d_bf) + " | fw: " + " ".join(d_fw))
        if it % 50 == 0:
            print(f"  ok {it}/{ITERS}", flush=True)

    print(f"stress_shortest_paths: {ITERS}/{ITERS} random graphs agree "
          "(dijkstra == bellman_ford == floyd_warshall row 1)")


if __name__ == "__main__":
    main()