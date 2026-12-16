#!/usr/bin/env python3
"""Stress test: the ten cited CSES solutions against independent
oracles (tests/oracles.py).

p14_1  Planets and Kingdoms : checker — labels must BE the SCC
                              partition (iterative Kosaraju oracle)
p14_2  Flight Routes Check  : checker — YES/NO verdict + witness pair
p14_3  Giant Pizza          : checker — every wish satisfied, or
                              IMPOSSIBLE proven by EXHAUSTIVE
                              brute force (m <= 8 here)
p14_4  Planets Queries I    : cycle-detection walk (no lifting)
p14_5  Flight Discount      : Bellman-Ford over the 2-layer state
                              graph (solution: Dijkstra)
p14_6  Investigation        : Bellman-Ford + shortest-path-DAG DP
                              (solution: Dijkstra with aggregates)
p14_7  Flight Routes        : best-first WALK enumeration, no node
                              pruning (solution: k-expansions-per-
                              vertex Dijkstra)
p14_8  Download Speed       : Edmonds-Karp on a capacity matrix
                              (solution: Dinic)
p14_9  Police Chase         : checker — cut size = EK max flow AND
                              removal disconnects 1 from n
p14_10 School Dance         : checker — maximum matching size via
                              Hopcroft-Karp (solution: Kuhn)

Usage: python3 stress_cited.py [iterations]   (default 100)
"""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "tests"))
from stress_lib import build, run, dump_failure  # noqa: E402
import oracles as orc  # noqa: E402

ITERS = int(sys.argv[1]) if len(sys.argv) > 1 else 100
rng = random.Random(131313)  # stress seed, different from fixture seed


def gen_weighted_path_graph(n, extra, cmax=10**6):
    mid = list(range(2, n))
    rng.shuffle(mid)
    path = [1] + mid + [n]
    edges = [(path[i], path[i + 1], rng.randint(1, cmax))
             for i in range(len(path) - 1)]
    for _ in range(extra):
        edges.append((rng.randint(1, n), rng.randint(1, n),
                      rng.randint(1, cmax)))
    return edges


# ------------------------------------------------------------------
def stress_p14_1():
    exe = build("p14_1_planets_kingdoms")
    for it in range(ITERS):
        n = rng.randint(1, 40)
        m = rng.randint(1, 80)
        edges = [(rng.randint(1, n), rng.randint(1, n))
                 for _ in range(m)]
        inp = f"{n} {m}\n" + "".join(f"{a} {b}\n" for a, b in edges)
        got = run(exe, inp).split()
        if not orc.check_kingdoms(n, edges, got):
            dump_failure(f"p14_1_it{it}", inp, " ".join(got),
                         "oracle: not the SCC partition")


def stress_p14_2():
    exe = build("p14_2_flight_routes_check")
    for it in range(ITERS):
        n = rng.randint(1, 40)
        m = rng.randint(1, 80)
        edges = [(rng.randint(1, n), rng.randint(1, n))
                 for _ in range(m)]
        inp = f"{n} {m}\n" + "".join(f"{a} {b}\n" for a, b in edges)
        got = run(exe, inp).split()
        if not orc.check_routes_verdict(n, edges, got):
            dump_failure(f"p14_2_it{it}", inp, " ".join(got),
                         "oracle: verdict/witness invalid")


def stress_p14_3():
    exe = build("p14_3_giant_pizza")
    for it in range(ITERS):
        m = rng.randint(1, 8)
        n = rng.randint(1, 12)
        wishes = []
        for _ in range(n):
            wishes.append("%s %d %s %d" % (
                rng.choice("+-"), rng.randint(1, m),
                rng.choice("+-"), rng.randint(1, m)))
        inp = f"{n} {m}\n" + "".join(l + "\n" for l in wishes)
        got = run(exe, inp).split()
        clauses = orc.parse_wishes(
            [tok for line in wishes for tok in line.split()])
        # m <= 8: check_pizza's IMPOSSIBLE branch brute-forces 2^m
        if not orc.check_pizza(m, clauses, got):
            dump_failure(f"p14_3_it{it}", inp, " ".join(got),
                         "oracle: assignment invalid / IMPOSSIBLE "
                         "unproven by exhaustive search")


def stress_p14_4():
    exe = build("p14_4_planets_queries")
    for it in range(ITERS):
        n = rng.randint(1, 60)
        t = [0] + [rng.randint(1, n) for _ in range(n)]
        q = rng.randint(1, 40)
        qs = [(rng.randint(1, n), rng.randint(0, 10**9))
              for _ in range(q)]
        inp = f"{n} {q}\n" + " ".join(str(x) for x in t[1:]) + "\n"
        inp += "".join(f"{x} {k}\n" for x, k in qs)
        got = run(exe, inp).split()
        want = [str(orc.teleport_query(n, t, x, k)) for x, k in qs]
        if got != want:
            dump_failure(f"p14_4_it{it}", inp, " ".join(got),
                         " ".join(want))


def stress_p14_5():
    exe = build("p14_5_flight_discount")
    for it in range(ITERS):
        n = rng.randint(2, 50)
        edges = gen_weighted_path_graph(n, rng.randint(0, 60))
        inp = f"{n} {len(edges)}\n" + "".join(
            f"{a} {b} {c}\n" for a, b, c in edges)
        got = run(exe, inp).split()
        want = str(orc.flight_discount(n, edges))
        if got != [want]:
            dump_failure(f"p14_5_it{it}", inp, " ".join(got), want)


def stress_p14_6():
    exe = build("p14_6_investigation")
    for it in range(ITERS):
        n = rng.randint(2, 50)
        edges = gen_weighted_path_graph(n, rng.randint(0, 60))
        inp = f"{n} {len(edges)}\n" + "".join(
            f"{a} {b} {c}\n" for a, b, c in edges)
        got = run(exe, inp).split()
        want = [str(x) for x in orc.investigation(n, edges)]
        if got != want:
            dump_failure(f"p14_6_it{it}", inp, " ".join(got),
                         " ".join(want))


def stress_p14_7():
    exe = build("p14_7_flight_routes")
    for it in range(ITERS):
        k = rng.randint(1, 4)
        for _ in range(200):
            n = rng.randint(2, 6)
            edges = gen_weighted_path_graph(n, rng.randint(0, 6),
                                            cmax=9)
            edges.append((n, 1, rng.randint(1, 9)))  # cycle back
            walks = orc.k_shortest_walks(n, k, edges)
            if walks is not None:
                break
        else:
            dump_failure(f"p14_7_it{it}", "", "no instance found", "")
        inp = (f"{n} {len(edges)} {k}\n" + "".join(
            f"{a} {b} {c}\n" for a, b, c in edges))
        got = run(exe, inp).split()
        want = [str(x) for x in walks]
        if got != want:
            dump_failure(f"p14_7_it{it}", inp, " ".join(got),
                         " ".join(want))


def stress_p14_8():
    exe = build("p14_8_download_speed")
    for it in range(ITERS):
        n = rng.randint(2, 50)
        m = rng.randint(1, 150)
        edges = [(rng.randint(1, n), rng.randint(1, n),
                  rng.randint(1, 10**9)) for _ in range(m)]
        inp = f"{n} {m}\n" + "".join(f"{a} {b} {c}\n"
                                     for a, b, c in edges)
        got = run(exe, inp).split()
        want = str(orc.max_flow_from_edges(n, edges, 1, n))
        if got != [want]:
            dump_failure(f"p14_8_it{it}", inp, " ".join(got), want)


def stress_p14_9():
    exe = build("p14_9_police_chase")
    for it in range(ITERS):
        n = rng.randint(2, 40)
        # m <= distinct-pair count, else the unique-edge sampler
        # would spin forever on small n
        m = rng.randint(1, min(80, n * (n - 1) // 2))
        seen = set()
        edges = []
        while len(edges) < m:
            a, b = rng.randint(1, n), rng.randint(1, n)
            if a == b:
                continue
            key = (min(a, b), max(a, b))
            if key in seen:
                continue
            seen.add(key)
            edges.append((a, b))
        inp = f"{n} {m}\n" + "".join(f"{a} {b}\n" for a, b in edges)
        got = run(exe, inp).split()
        if not orc.check_police_cut(n, edges, got):
            dump_failure(f"p14_9_it{it}", inp, " ".join(got),
                         "oracle: cut invalid or not minimum")


def stress_p14_10():
    exe = build("p14_10_school_dance")
    for it in range(ITERS):
        n = rng.randint(1, 30)
        m = rng.randint(1, 30)
        k = rng.randint(1, 80)
        pairs = [(rng.randint(1, n), rng.randint(1, m))
                 for _ in range(k)]
        inp = f"{n} {m} {k}\n" + "".join(f"{a} {b}\n"
                                         for a, b in pairs)
        got = run(exe, inp).split()
        if not orc.check_matching(n, m, pairs, got):
            dump_failure(f"p14_10_it{it}", inp, " ".join(got),
                         "oracle: matching invalid or not maximum")


if __name__ == "__main__":
    stress_p14_1()
    print("p14_1 ok")
    stress_p14_2()
    print("p14_2 ok")
    stress_p14_3()
    print("p14_3 ok")
    stress_p14_4()
    print("p14_4 ok")
    stress_p14_5()
    print("p14_5 ok")
    stress_p14_6()
    print("p14_6 ok")
    stress_p14_7()
    print("p14_7 ok")
    stress_p14_8()
    print("p14_8 ok")
    stress_p14_9()
    print("p14_9 ok")
    stress_p14_10()
    print("p14_10 ok")
    print("ALL CITED STRESS TESTS PASSED")
