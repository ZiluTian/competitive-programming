#!/usr/bin/env python3
"""Stress test: DFS components (Ch7 §7.4) vs union-find (Ch6 §6.4).

Same question — "how many connected components, and how big is the
largest?" — answered by two different tools:
  - ../ch06_data_structures/dsu.cpp   (union-find, no traversal)
  - dfs_components.cpp                (BFS/DFS traversal)
On random undirected graphs the two programs must print identical output.
"""
import os
import random
import subprocess
import sys

from stress_lib import HERE, ROOT, build, run, dump_failure

ITERS = int(sys.argv[1]) if len(sys.argv) > 1 else 300


def build_ch6_dsu():
    exe = os.path.join(ROOT, "build", "ch6_dsu")
    src = os.path.join(ROOT, "..", "ch06_data_structures", "dsu.cpp")
    if (not os.path.exists(exe)) or os.path.getmtime(src) > os.path.getmtime(exe):
        r = subprocess.run(["g++", "-std=c++20", "-O2", "-o", exe, src],
                           capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit(f"compile failed for {src}:\n{r.stderr}")
    return exe


def main():
    ex_dfs = build("dfs_components")
    ex_dsu = build_ch6_dsu()
    rng = random.Random(1234)

    for it in range(1, ITERS + 1):
        n = rng.randint(1, 60)
        m = rng.randint(0, 3 * n)
        lines = [f"{n} {m}"]
        for _ in range(m):
            a = rng.randint(1, n)
            b = rng.randint(1, n)
            lines.append(f"{a} {b}")
        inp = "\n".join(lines) + "\n"

        g_dfs = run(ex_dfs, inp).strip()
        g_dsu = run(ex_dsu, inp).strip()
        if g_dfs != g_dsu:
            dump_failure(f"graphs_it{it}", inp, f"dfs: {g_dfs}", f"dsu: {g_dsu}")
        if it % 50 == 0:
            print(f"  ok {it}/{ITERS}", flush=True)

    print(f"stress_graphs: {ITERS}/{ITERS} random graphs agree "
          "(DFS components == union-find components)")


if __name__ == "__main__":
    main()