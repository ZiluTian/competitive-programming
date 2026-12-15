#!/usr/bin/env python3
"""Stress test: Kruskal and Prim must produce the same MST total.

On random UNDIRECTED weighted graphs (possibly disconnected, possibly
with duplicate edges), kruskal.cpp and prim.cpp must print the same
answer: the MST total cost, or IMPOSSIBLE when the graph is disconnected.
"""
import random
import sys

from stress_lib import build, run, dump_failure

ITERS = int(sys.argv[1]) if len(sys.argv) > 1 else 300


def main():
    ex_k = build("kruskal")
    ex_p = build("prim")
    rng = random.Random(1675)

    for it in range(1, ITERS + 1):
        n = rng.randint(2, 30)
        m = rng.randint(0, 2 * n)
        lines = [f"{n} {m}"]
        for _ in range(m):
            a = rng.randint(1, n)
            b = rng.randint(1, n)
            w = rng.randint(1, 50)
            lines.append(f"{a} {b} {w}")
        inp = "\n".join(lines) + "\n"

        gk = run(ex_k, inp).strip()
        gp = run(ex_p, inp).strip()
        if gk != gp:
            dump_failure(f"mst_it{it}", inp, f"kruskal: {gk}", f"prim: {gp}")
        if it % 50 == 0:
            print(f"  ok {it}/{ITERS}", flush=True)

    print(f"stress_mst: {ITERS}/{ITERS} random graphs agree "
          "(kruskal == prim, including IMPOSSIBLE cases)")


if __name__ == "__main__":
    main()