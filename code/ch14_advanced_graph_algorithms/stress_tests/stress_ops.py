#!/usr/bin/env python3
"""Stress test: the seven original OP solutions against independent
brute-force oracles (tests/oracles.py).

op14_1  SCC sizes + condensation : Kosaraju oracle + edge scan
op14_2  Bridges + articulation   : BRUTE FORCE — remove each edge /
                                   vertex, recount components
op14_3  LCA (Euler + RMQ)        : parent-climb oracle
op14_4  0-1 grid BFS             : heapq Dijkstra oracle
op14_5  Vertex-disjoint paths    : node-splitting + Edmonds-Karp
op14_6  Hopcroft-Karp matching   : Kuhn oracle (the other algorithm)
op14_7  Euler circuit            : degree/connectivity theorem +
                                   walk chaining

Usage: python3 stress_ops.py [iterations]   (default 100)
"""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "tests"))
from stress_lib import build, run, dump_failure  # noqa: E402
import oracles as orc  # noqa: E402

ITERS = int(sys.argv[1]) if len(sys.argv) > 1 else 100
rng = random.Random(313131)  # stress seed, different from fixture seed


# ------------------------------------------------------------------
def stress_op14_1():
    exe = build("op14_1_scc_sizes")
    for it in range(ITERS):
        n = rng.randint(1, 40)
        m = rng.randint(0, 60)
        edges = [(rng.randint(1, n), rng.randint(1, n))
                 for _ in range(m)]
        inp = f"{n} {m}\n" + "".join(f"{a} {b}\n" for a, b in edges)
        got = run(exe, inp).split()
        want = [str(x) for x in orc.scc_stats(n, edges)]
        if got != want:
            dump_failure(f"op14_1_it{it}", inp, " ".join(got),
                         " ".join(want))


def stress_op14_2():
    exe = build("op14_2_bridges_aps")
    for it in range(ITERS):
        n = rng.randint(1, 20)
        m = rng.randint(0, 30)
        edges = [(rng.randint(1, n), rng.randint(1, n))
                 for _ in range(m)]  # loops + parallels allowed
        inp = f"{n} {m}\n" + "".join(f"{a} {b}\n" for a, b in edges)
        got = run(exe, inp).split()
        bridges, aps = orc.bridges_aps(n, edges)
        want = ([str(len(bridges))] + [str(x) for x in bridges]
                + [str(len(aps))] + [str(x) for x in aps])
        if got != want:
            dump_failure(f"op14_2_it{it}", inp, " ".join(got),
                         " ".join(want))


def stress_op14_3():
    exe = build("op14_3_lca_euler_rmq")
    for it in range(ITERS):
        n = rng.randint(2, 60)
        edges = [(rng.randint(1, v - 1), v) for v in range(2, n + 1)]
        q = rng.randint(1, 40)
        qs = [(rng.randint(1, n), rng.randint(1, n)) for _ in range(q)]
        inp = f"{n} {q}\n" + "".join(f"{a} {b}\n" for a, b in edges)
        inp += "".join(f"{a} {b}\n" for a, b in qs)
        got = run(exe, inp).split()
        want = [str(x) for x in orc.lca_queries(n, edges, qs)]
        if got != want:
            dump_failure(f"op14_3_it{it}", inp, " ".join(got),
                         " ".join(want))


def stress_op14_4():
    exe = build("op14_4_grid_01")
    for it in range(ITERS):
        n = rng.randint(1, 10)
        m = rng.randint(1, 10)
        grid = ["".join(rng.choice(".01") for _ in range(m))
                for _ in range(n)]
        inp = f"{n} {m}\n" + "".join(r + "\n" for r in grid)
        got = run(exe, inp).split()
        want = str(orc.grid_min_cost(n, m, grid))
        if got != [want]:
            dump_failure(f"op14_4_it{it}", inp, " ".join(got), want)


def stress_op14_5():
    exe = build("op14_5_vertex_disjoint")
    for it in range(ITERS):
        n = rng.randint(2, 25)
        allpairs = [(a, b) for a in range(1, n + 1)
                    for b in range(1, n + 1) if a != b]
        m = rng.randint(0, min(len(allpairs), 60))
        edges = rng.sample(allpairs, m)
        inp = f"{n} {m}\n" + "".join(f"{a} {b}\n" for a, b in edges)
        got = run(exe, inp).split()
        want = str(orc.vertex_disjoint_paths(n, edges))
        if got != [want]:
            dump_failure(f"op14_5_it{it}", inp, " ".join(got), want)


def stress_op14_6():
    exe = build("op14_6_hopcroft_karp")
    for it in range(ITERS):
        n = rng.randint(1, 40)
        m = rng.randint(1, 40)
        k = rng.randint(1, 150)
        pairs = [(rng.randint(1, n), rng.randint(1, m))
                 for _ in range(k)]
        inp = f"{n} {m} {k}\n" + "".join(f"{a} {b}\n"
                                         for a, b in pairs)
        got = run(exe, inp).split()
        want = str(orc.matching_kuhn(n, m, pairs)[0])
        if got != [want]:
            dump_failure(f"op14_6_it{it}", inp, " ".join(got), want)


def stress_op14_7():
    exe = build("op14_7_euler_circuit")
    for it in range(ITERS):
        if it % 2 == 0:  # closed walks: always Eulerian
            n = rng.randint(1, 12)
            cur = 1
            edges = []
            for _ in range(rng.randint(1, 12)):
                nxt = rng.randint(1, n)
                edges.append((cur, nxt))
                cur = nxt
            edges.append((cur, 1))
        else:  # random digraphs: mostly NOT Eulerian
            n = rng.randint(2, 10)
            edges = []
            for _ in range(150):
                n2 = rng.randint(2, 10)
                edges = [(rng.randint(1, n2), rng.randint(1, n2))
                         for _ in range(rng.randint(1, 15))]
                n = n2
                if not orc.euler_exists(n, edges):
                    break
        inp = f"{n} {len(edges)}\n" + "".join(f"{a} {b}\n"
                                              for a, b in edges)
        got = run(exe, inp).split()
        if not orc.check_euler(n, edges, got):
            dump_failure(f"op14_7_it{it}", inp, " ".join(got),
                         "oracle: circuit invalid or verdict wrong")


if __name__ == "__main__":
    stress_op14_1()
    print("op14_1 ok")
    stress_op14_2()
    print("op14_2 ok")
    stress_op14_3()
    print("op14_3 ok")
    stress_op14_4()
    print("op14_4 ok")
    stress_op14_5()
    print("op14_5 ok")
    stress_op14_6()
    print("op14_6 ok")
    stress_op14_7()
    print("op14_7 ok")
    print("ALL OP STRESS TESTS PASSED")
