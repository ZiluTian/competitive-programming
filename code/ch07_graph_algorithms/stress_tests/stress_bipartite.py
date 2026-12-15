#!/usr/bin/env python3
"""Stress test: 2-coloring vs exhaustive brute force.

On tiny random UNDIRECTED graphs (n <= 9) the bipartiteness question can
be answered by trying all 2^n team assignments. The results of
  - p7_5_building_teams.cpp  (BFS 2-coloring, prints colors or IMPOSSIBLE)
  - bipartite_check.cpp      (BFS 2-coloring, prints YES/colors or NO)
must match the brute-force oracle, and every printed coloring must be a
genuine valid split (or correctly declared impossible).
"""
import itertools
import random
import sys

from stress_lib import build, run, dump_failure

ITERS = int(sys.argv[1]) if len(sys.argv) > 1 else 300


def brute_force(n, edges):
    """Return a valid assignment (list of n values in {1,2}) or None."""
    for assign in itertools.product((1, 2), repeat=n):
        if all(assign[a - 1] != assign[b - 1] for a, b in edges):
            return list(assign)
    return None


def main():
    ex_teams = build("p7_5_building_teams")
    ex_check = build("bipartite_check")
    rng = random.Random(1668)

    for it in range(1, ITERS + 1):
        n = rng.randint(2, 9)
        m = rng.randint(0, 3 * n)
        edges = [(rng.randint(1, n), rng.randint(1, n)) for _ in range(m)]
        edges = [(a, b) for a, b in edges if a != b]
        lines = [f"{n} {len(edges)}"] + [f"{a} {b}" for a, b in edges]
        inp = "\n".join(lines) + "\n"

        oracle = brute_force(n, edges)
        out_teams = run(ex_teams, inp).split()
        out_check = run(ex_check, inp).split("\n")

        if oracle is None:
            if out_teams != ["IMPOSSIBLE"] or out_check[0].strip() != "NO":
                dump_failure(f"bipartite_it{it}", inp,
                             f"teams: {out_teams}", f"check: {out_check}")
        else:
            teams = [int(t) for t in out_teams]
            if len(teams) != n or any(t not in (1, 2) for t in teams):
                dump_failure(f"bipartite_it{it}", inp, str(teams), "colors")
            if any(teams[a - 1] == teams[b - 1] for a, b in edges):
                dump_failure(f"bipartite_it{it}", inp, str(teams), "invalid split")
            if out_check[0].strip() != "YES":
                dump_failure(f"bipartite_it{it}", inp, "YES expected",
                             str(out_check))
            cols = [int(t) for t in out_check[1].split()]
            if len(cols) != n or any(cols[a - 1] == cols[b - 1] for a, b in edges):
                dump_failure(f"bipartite_it{it}", inp, str(cols), "invalid colors")
        if it % 50 == 0:
            print(f"  ok {it}/{ITERS}", flush=True)

    print(f"stress_bipartite: {ITERS}/{ITERS} random graphs agree "
          "(BFS 2-coloring == brute force, including IMPOSSIBLE cases)")


if __name__ == "__main__":
    main()