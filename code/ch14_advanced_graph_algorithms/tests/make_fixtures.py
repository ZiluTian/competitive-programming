#!/usr/bin/env python3
"""Fixture generator for the Ch. 14 harness.

Creates tests/<name>*.in (+ .out for exact-answer programs; special-
judge programs get .in only and are validated by their .check.py
mirror, which this script also writes).  Every official CSES example
is a committed fixture, and every oracle in oracles.py is FIRST
self-tested against the official outputs: if an oracle cannot
reproduce an official example, fixture generation aborts rather than
shipping wrong expectations.

Naming: <sol>_official.in/.out   (official / hand-made example),
        <sol>_official2.in       (second hand-made example, op14_7),
        <sol>_g<k>.in/.out       (random generated case, seeded).
The runner keys everything by SOLUTION name.
"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oracles as orc  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SEED = 20261216  # reproducible fixtures
rng = random.Random(SEED)


def w(name, content):
    with open(os.path.join(HERE, name), "w") as f:
        f.write(content)


def die(msg):
    print(f"ABORT: {msg}")
    sys.exit(1)


def expect(cond, msg):
    if not cond:
        die(msg)


# ======================================================================
# 1. Self-test every oracle against the OFFICIAL CSES examples.
# ======================================================================
E1683 = [(1, 2), (2, 3), (3, 1), (3, 4), (4, 5), (5, 4)]
expect(orc.check_kingdoms(5, E1683, ["2", "1", "1", "1", "2", "2"]),
       "1683: oracle rejects the official answer")

E1682 = [(1, 2), (2, 3), (3, 1), (1, 4), (3, 4)]
expect(orc.check_routes_verdict(4, E1682, ["NO", "4", "2"]),
       "1682: oracle rejects the official answer")

W1684 = ["+", "1", "+", "2", "-", "1", "+", "3", "+", "4", "-", "2"]
C1684 = orc.parse_wishes(W1684)
expect(orc.check_pizza(5, C1684, ["-", "+", "+", "+", "-"]),
       "1684: oracle rejects the official answer")
_sat, _sym = orc.two_sat_satisfying(5, C1684)
expect(_sat and orc.check_pizza(5, C1684, _sym),
       "1684: SCC oracle assignment invalid")
_bf, _bsym = orc.brute_force_2sat(5, C1684)
expect(_bf == _sat and (not _sat or orc.check_pizza(5, C1684, _bsym)),
       "1684: brute force disagrees with the SCC oracle")

_t = [0, 2, 1, 1, 4]
expect([orc.teleport_query(4, _t, 1, 2), orc.teleport_query(4, _t, 3, 4),
        orc.teleport_query(4, _t, 4, 1)] == [1, 2, 4],
       "1750: oracle disagrees with the official answer")

expect(orc.flight_discount(3, [(1, 2, 3), (2, 3, 1), (1, 3, 7),
                               (2, 1, 5)]) == 2,
       "1195: oracle disagrees with the official answer")

expect(orc.investigation(4, [(1, 4, 5), (1, 2, 4), (2, 4, 5), (1, 3, 2),
                             (3, 4, 3)]) == (5, 2, 1, 2),
       "1202: oracle disagrees with the official answer")

expect(orc.k_shortest_walks(
    4, 3, [(1, 2, 1), (1, 3, 3), (2, 3, 2), (2, 4, 6), (3, 2, 8),
           (3, 4, 1)]) == [4, 4, 7],
    "1196: oracle disagrees with the official answer")

expect(orc.max_flow_from_edges(
    4, [(1, 2, 3), (2, 4, 2), (1, 3, 4), (3, 4, 5), (4, 1, 3)],
    1, 4) == 6,
    "1694: oracle disagrees with the official answer")

E1695 = [(1, 2), (1, 3), (2, 3), (3, 4), (1, 4)]
expect(orc.check_police_cut(4, E1695, ["2", "3", "4", "1", "4"]),
       "1695: oracle rejects the official answer")
expect(orc.max_flow_undirected(4, E1695, 1, 4) == 2,
       "1695: flow oracle disagrees with the official cut size")

P1696 = [(1, 1), (1, 2), (2, 1), (3, 1)]
expect(orc.check_matching(3, 2, P1696, ["2", "1", "2", "3", "1"]),
       "1696: oracle rejects the official answer")
expect(orc.matching_hopcroft_karp(3, 2, P1696) == 2
       and orc.matching_kuhn(3, 2, P1696)[0] == 2,
       "1696: HK and Kuhn oracles disagree")

# OP hand-made examples: the oracle decides the expected output.
expect(orc.scc_stats(3, [(1, 2), (2, 3)]) == (3, 2),
       "op14_1: oracle disagrees with the hand-made example")
expect(orc.bridges_aps(4, [(1, 2), (2, 3), (3, 4)]) == ([1, 2, 3], [2, 3]),
       "op14_2: oracle disagrees with the hand-made example")
expect(orc.lca_queries(
    7, [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7)],
    [(2, 1), (3, 2), (4, 3), (5, 4), (6, 5), (7, 6)]) == [1, 2, 3, 4, 5, 6],
    "op14_3: oracle disagrees with the hand-made example")
expect(orc.grid_min_cost(3, 3, ["010", "011", "001"]) == 1,
       "op14_4: oracle disagrees with the hand-made example")
expect(orc.vertex_disjoint_paths(4, [(1, 2), (1, 3), (2, 4), (3, 4)]) == 2,
       "op14_5: oracle disagrees with the hand-made example")
expect(orc.matching_kuhn(3, 2, [(1, 1), (1, 2), (2, 2)])[0] == 2,
       "op14_6: oracle disagrees with the hand-made example")
E_EULER = [(1, 2), (2, 3), (3, 1), (2, 4), (4, 2)]
expect(orc.check_euler(4, E_EULER, ["YES", "1", "4", "5", "2", "3"]),
       "op14_7: oracle rejects the hand-made circuit")
expect(not orc.euler_exists(3, [(1, 2), (2, 1), (1, 3), (3, 2)]),
       "op14_7: oracle claims a circuit where none exists")

# ref programs: deterministic canonical outputs on the official examples
expect(orc.scc_labels(5, E1683) == [0, 1, 1, 1, 2, 2],
       "ref_scc: canonical labels disagree with the official example")
print("oracle self-tests against official examples: ok")

# ======================================================================
# 2. Official / hand-made fixtures.
# ======================================================================
def digraph_input(n, edges):
    return f"{n} {len(edges)}\n" + "".join(f"{a} {b}\n" for a, b in edges)


# --- exact-answer cited problems (official example + official output) --
w("p14_4_planets_queries_official.in", "4 3\n2 1 1 4\n1 2\n3 4\n4 1\n")
w("p14_4_planets_queries_official.out", "1\n2\n4\n")
w("p14_5_flight_discount_official.in",
  "3 4\n1 2 3\n2 3 1\n1 3 7\n2 1 5\n")
w("p14_5_flight_discount_official.out", "2\n")
w("p14_6_investigation_official.in",
  "4 5\n1 4 5\n1 2 4\n2 4 5\n1 3 2\n3 4 3\n")
w("p14_6_investigation_official.out", "5 2 1 2\n")
w("p14_7_flight_routes_official.in",
  "4 6 3\n1 2 1\n1 3 3\n2 3 2\n2 4 6\n3 2 8\n3 4 1\n")
w("p14_7_flight_routes_official.out", "4 4 7\n")
w("p14_8_download_speed_official.in",
  "4 5\n1 2 3\n2 4 2\n1 3 4\n3 4 5\n4 1 3\n")
w("p14_8_download_speed_official.out", "6\n")

# --- special-judge cited problems (official example, .in only) ---------
w("p14_1_planets_kingdoms_official.in", digraph_input(5, E1683))
w("p14_2_flight_routes_check_official.in", digraph_input(4, E1682))
w("p14_3_giant_pizza_official.in",
  "3 5\n+ 1 + 2\n- 1 + 3\n+ 4 - 2\n")
w("p14_9_police_chase_official.in",
  "4 5\n1 2\n1 3\n2 3\n3 4\n1 4\n")
w("p14_10_school_dance_official.in",
  "3 2 4\n1 1\n1 2\n2 1\n3 1\n")

# --- reference components (canonical outputs, exact-diffable) ----------
w("ref_scc_official.in", digraph_input(5, E1683))
w("ref_scc_official.out", "2\n1 1 1 2 2\n")
w("ref_dinic_official.in",
  "4 5\n1 2 3\n2 4 2\n1 3 4\n3 4 5\n4 1 3\n")
w("ref_dinic_official.out", "6\n")
w("ref_lifting_official.in",
  "7 4\n1 2\n2 3\n3 4\n4 5\n5 6\n6 7\n1 4 6\n1 6 2\n2 5 3\n2 7 10\n")
w("ref_lifting_official.out", "4\n2\n2\n0\n")

# --- OPs: hand-made examples, oracle-verified outputs -------------------
w("op14_1_scc_sizes_official.in", "3 2\n1 2\n2 3\n")
w("op14_1_scc_sizes_official.out", "3 2\n")
w("op14_2_bridges_aps_official.in", "4 3\n1 2\n2 3\n3 4\n")
_b, _a = orc.bridges_aps(4, [(1, 2), (2, 3), (3, 4)])
w("op14_2_bridges_aps_official.out",
  f"{len(_b)}" + "".join(f" {x}" for x in _b) + "\n"
  + f"{len(_a)}" + "".join(f" {x}" for x in _a) + "\n")
w("op14_3_lca_euler_rmq_official.in",
  "7 6\n1 2\n2 3\n3 4\n4 5\n5 6\n6 7\n2 1\n3 2\n4 3\n5 4\n6 5\n7 6\n")
_l = orc.lca_queries(7, [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7)],
                     [(2, 1), (3, 2), (4, 3), (5, 4), (6, 5), (7, 6)])
w("op14_3_lca_euler_rmq_official.out", "".join(f"{x}\n" for x in _l))
w("op14_4_grid_01_official.in", "3 3\n010\n011\n001\n")
w("op14_4_grid_01_official.out",
  f"{orc.grid_min_cost(3, 3, ['010', '011', '001'])}\n")
w("op14_5_vertex_disjoint_official.in", "4 4\n1 2\n1 3\n2 4\n3 4\n")
w("op14_5_vertex_disjoint_official.out",
  f"{orc.vertex_disjoint_paths(4, [(1, 2), (1, 3), (2, 4), (3, 4)])}\n")
w("op14_6_hopcroft_karp_official.in", "3 2 3\n1 1\n1 2\n2 2\n")
w("op14_6_hopcroft_karp_official.out",
  f"{orc.matching_kuhn(3, 2, [(1, 1), (1, 2), (2, 2)])[0]}\n")
# op14_7: YES circuit + NO (unbalanced) example, checker mode
w("op14_7_euler_circuit_official.in", digraph_input(4, E_EULER))
w("op14_7_euler_circuit_official2.in", "3 4\n1 2\n2 1\n1 3\n3 2\n")

# ======================================================================
# 3. Special-judge checkers (mirrors; keyed by solution name).
# ======================================================================
CHECKER_HEADER = '''#!/usr/bin/env python3
"""Checker for {title}."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oracles as orc  # noqa: E402

'''

w("p14_1_planets_kingdoms.check.py", CHECKER_HEADER.format(
    title="CSES 1683: the labels must partition the planets exactly "
    "into the strongly connected components.") + '''
def main():
    tokens = open(sys.argv[1]).read().split()
    n, m = int(tokens[0]), int(tokens[1])
    edges = [(int(tokens[2 + 2 * i]), int(tokens[3 + 2 * i]))
             for i in range(m)]
    out = (sys.stdin.read() if sys.argv[2] == "-"
           else open(sys.argv[2]).read()).split()
    if not orc.check_kingdoms(n, edges, out):
        print("FAIL: labels are not the SCC partition")
        sys.exit(1)
    sys.exit(0)


main()
''')

w("p14_2_flight_routes_check.check.py", CHECKER_HEADER.format(
    title="CSES 1682: YES iff strongly connected; a NO witness pair "
    "(a, b) must truly have no route a -> b.") + '''
def main():
    tokens = open(sys.argv[1]).read().split()
    n, m = int(tokens[0]), int(tokens[1])
    edges = [(int(tokens[2 + 2 * i]), int(tokens[3 + 2 * i]))
             for i in range(m)]
    out = (sys.stdin.read() if sys.argv[2] == "-"
           else open(sys.argv[2]).read()).split()
    if not orc.check_routes_verdict(n, edges, out):
        print("FAIL: verdict/witness invalid")
        sys.exit(1)
    sys.exit(0)


main()
''')

w("p14_3_giant_pizza.check.py", CHECKER_HEADER.format(
    title="CSES 1684: the symbols must satisfy every wish, or the "
    "formula must be truly unsatisfiable (IMPOSSIBLE).") + '''
def main():
    tokens = open(sys.argv[1]).read().split()
    n, m = int(tokens[0]), int(tokens[1])
    clauses = orc.parse_wishes(tokens[2:])
    out = (sys.stdin.read() if sys.argv[2] == "-"
           else open(sys.argv[2]).read()).split()
    if not orc.check_pizza(m, clauses, out):
        print("FAIL: assignment invalid or IMPOSSIBLE unproven")
        sys.exit(1)
    sys.exit(0)


main()
''')

w("p14_9_police_chase.check.py", CHECKER_HEADER.format(
    title="CSES 1695: the printed streets must be input streets, "
    "disconnect 1 from n, and number exactly the minimum cut.") + '''
def main():
    tokens = open(sys.argv[1]).read().split()
    n, m = int(tokens[0]), int(tokens[1])
    edges = [(int(tokens[2 + 2 * i]), int(tokens[3 + 2 * i]))
             for i in range(m)]
    out = (sys.stdin.read() if sys.argv[2] == "-"
           else open(sys.argv[2]).read()).split()
    if not orc.check_police_cut(n, edges, out):
        print("FAIL: cut invalid or not minimum")
        sys.exit(1)
    sys.exit(0)


main()
''')

w("p14_10_school_dance.check.py", CHECKER_HEADER.format(
    title="CSES 1696: the pairs must be a valid matching of "
    "MAXIMUM size (Hopcroft-Karp oracle).") + '''
def main():
    tokens = open(sys.argv[1]).read().split()
    n, m, k = int(tokens[0]), int(tokens[1]), int(tokens[2])
    pairs = [(int(tokens[3 + 2 * i]), int(tokens[4 + 2 * i]))
             for i in range(k)]
    out = (sys.stdin.read() if sys.argv[2] == "-"
           else open(sys.argv[2]).read()).split()
    if not orc.check_matching(n, m, pairs, out):
        print("FAIL: matching invalid or not maximum")
        sys.exit(1)
    sys.exit(0)


main()
''')

w("op14_7_euler_circuit.check.py", CHECKER_HEADER.format(
    title="OP 14.7: a YES answer must be a closed walk over every "
    "edge exactly once; a NO answer must be a graph with no Euler "
    "circuit (degree/connectivity theorem).") + '''
def main():
    tokens = open(sys.argv[1]).read().split()
    n, m = int(tokens[0]), int(tokens[1])
    edges = [(int(tokens[2 + 2 * i]), int(tokens[3 + 2 * i]))
             for i in range(m)]
    out = (sys.stdin.read() if sys.argv[2] == "-"
           else open(sys.argv[2]).read()).split()
    if not orc.check_euler(n, edges, out):
        print("FAIL: circuit invalid or verdict wrong")
        sys.exit(1)
    sys.exit(0)


main()
''')
print("checkers written: 6")

# ======================================================================
# 4. Random generated fixtures (seeded; oracle-checked).
#    Every generator takes the fixture index and returns
#    (input_string, output_string_or_None); None = checker mode.
# ======================================================================
def gen_digraph(lo_n, hi_n, lo_m, hi_m, allow_zero=False):
    n = rng.randint(lo_n, hi_n)
    m = rng.randint(0 if allow_zero else lo_m, hi_m)
    edges = [(rng.randint(1, n), rng.randint(1, n)) for _ in range(m)]
    return n, edges


# --- p14_1 / p14_2: random digraphs (checker mode) ----------------------
def g_digraph_check(idx):
    n, edges = gen_digraph(1, 30, 1, 60)
    return digraph_input(n, edges), None


# --- op14_1: random digraphs, m may be zero (exact) ----------------------
def g_scc_sizes(idx):
    n, edges = gen_digraph(1, 30, 0, 40, allow_zero=True)
    k, cross = orc.scc_stats(n, edges)
    return digraph_input(n, edges), f"{k} {cross}\n"


# --- p14_3: wish instances (4 random + 1 hand-made IMPOSSIBLE) -----------
def g_pizza(idx):
    if idx == 4:  # hand-made contradiction: x1 on AND x1 off
        return "2 1\n+ 1 + 1\n- 1 - 1\n", None
    n = rng.randint(1, 10)
    m = rng.randint(1, 8)
    lines = []
    for _ in range(n):
        lines.append("%s %d %s %d" % (
            rng.choice("+-"), rng.randint(1, m),
            rng.choice("+-"), rng.randint(1, m)))
    return f"{n} {m}\n" + "".join(l + "\n" for l in lines), None


# --- p14_4: functional graphs with big k --------------------------------
def g_teleport(idx):
    n = rng.randint(1, 50)
    t = [0] + [rng.randint(1, n) for _ in range(n)]
    q = rng.randint(1, 20)
    qs = [(rng.randint(1, n), rng.randint(0, 10**9)) for _ in range(q)]
    inp = f"{n} {q}\n" + " ".join(str(x) for x in t[1:]) + "\n"
    inp += "".join(f"{x} {k}\n" for x, k in qs)
    out = "".join(f"{orc.teleport_query(n, t, x, k)}\n" for x, k in qs)
    return inp, out


# --- p14_5 / p14_6: path-guaranteed weighted digraphs -------------------
def gen_weighted_path_graph(n, extra, cmax=10**6):
    """Weighted digraph with a guaranteed 1 -> n path."""
    mid = list(range(2, n))
    rng.shuffle(mid)
    path = [1] + mid + [n]
    edges = [(path[i], path[i + 1], rng.randint(1, cmax))
             for i in range(len(path) - 1)]
    for _ in range(extra):
        edges.append((rng.randint(1, n), rng.randint(1, n),
                      rng.randint(1, cmax)))
    return edges


def g_discount(idx):
    n = rng.randint(2, 40)
    edges = gen_weighted_path_graph(n, rng.randint(0, 40))
    inp = f"{n} {len(edges)}\n" + "".join(
        f"{a} {b} {c}\n" for a, b, c in edges)
    return inp, f"{orc.flight_discount(n, edges)}\n"


def g_investigation(idx):
    n = rng.randint(2, 40)
    edges = gen_weighted_path_graph(n, rng.randint(0, 40))
    inp = f"{n} {len(edges)}\n" + "".join(
        f"{a} {b} {c}\n" for a, b, c in edges)
    d, cnt, mn, mx = orc.investigation(n, edges)
    return inp, f"{d} {cnt} {mn} {mx}\n"


# --- p14_7: small graphs with >= k walks (retried) ----------------------
def g_kwalks(idx):
    k = rng.randint(1, 5)
    for _ in range(300):
        n = rng.randint(2, 6)
        edges = gen_weighted_path_graph(n, rng.randint(0, 6), cmax=9)
        if rng.random() < 0.5:
            edges.append((n, n, rng.randint(1, 9)))  # loop at the sink
        edges.append((n, rng.randint(1, n), rng.randint(1, 9)))
        walks = orc.k_shortest_walks(n, k, edges)
        if walks is not None:
            inp = (f"{n} {len(edges)} {k}\n" + "".join(
                f"{a} {b} {c}\n" for a, b, c in edges))
            return inp, " ".join(map(str, walks)) + "\n"
    die("p14_7: no instance with >= k walks found in 300 tries")


# --- p14_8: flow networks ------------------------------------------------
def g_flow(idx):
    n = rng.randint(2, 40)
    m = rng.randint(1, 100)
    edges = [(rng.randint(1, n), rng.randint(1, n),
              rng.randint(1, 10**9)) for _ in range(m)]
    inp = f"{n} {m}\n" + "".join(f"{a} {b} {c}\n" for a, b, c in edges)
    return inp, f"{orc.max_flow_from_edges(n, edges, 1, n)}\n"


# --- p14_9: undirected streets (unique pairs), checker mode --------------
def g_police(idx):
    n = rng.randint(2, 30)
    # m can never exceed the number of distinct pairs, or the
    # unique-edge sampler below would spin forever on small n
    m = rng.randint(1, min(60, n * (n - 1) // 2))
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
    return inp, None


# --- p14_10 / op14_6: bipartite graphs -----------------------------------
def g_dance(idx):
    n = rng.randint(1, 20)
    m = rng.randint(1, 20)
    k = rng.randint(1, 40)
    pairs = [(rng.randint(1, n), rng.randint(1, m)) for _ in range(k)]
    inp = f"{n} {m} {k}\n" + "".join(f"{a} {b}\n" for a, b in pairs)
    return inp, None


def g_hk(idx):
    n = rng.randint(1, 20)
    m = rng.randint(1, 20)
    k = rng.randint(1, 50)
    pairs = [(rng.randint(1, n), rng.randint(1, m)) for _ in range(k)]
    inp = f"{n} {m} {k}\n" + "".join(f"{a} {b}\n" for a, b in pairs)
    return inp, f"{orc.matching_kuhn(n, m, pairs)[0]}\n"


# --- op14_2: undirected multigraphs (parallel + loops allowed) -----------
def g_bridges(idx):
    n = rng.randint(1, 20)
    m = rng.randint(0, 30)
    edges = [(rng.randint(1, n), rng.randint(1, n)) for _ in range(m)]
    inp = f"{n} {m}\n" + "".join(f"{a} {b}\n" for a, b in edges)
    bridges, aps = orc.bridges_aps(n, edges)
    out = (f"{len(bridges)}" + "".join(f" {x}" for x in bridges) + "\n"
           + f"{len(aps)}" + "".join(f" {x}" for x in aps) + "\n")
    return inp, out


# --- op14_3: random trees + LCA queries -----------------------------------
def g_lca(idx):
    n = rng.randint(2, 40)
    edges = [(rng.randint(1, v - 1), v) for v in range(2, n + 1)]
    q = rng.randint(1, 20)
    qs = [(rng.randint(1, n), rng.randint(1, n)) for _ in range(q)]
    inp = f"{n} {q}\n" + "".join(f"{a} {b}\n" for a, b in edges)
    inp += "".join(f"{a} {b}\n" for a, b in qs)
    out = "".join(f"{x}\n" for x in orc.lca_queries(n, edges, qs))
    return inp, out


# --- op14_4: toll grids with blocked cells --------------------------------
def g_grid(idx):
    n = rng.randint(1, 8)
    m = rng.randint(1, 8)
    grid = []
    for _ in range(n):
        row = "".join(rng.choice(".01") if rng.random() < 0.85
                      else rng.choice("01") for _ in range(m))
        grid.append(row)
    inp = f"{n} {m}\n" + "".join(r + "\n" for r in grid)
    return inp, f"{orc.grid_min_cost(n, m, grid)}\n"


# --- op14_5: simple digraphs ------------------------------------------------
def g_vdisjoint(idx):
    n = rng.randint(2, 20)
    allpairs = [(a, b) for a in range(1, n + 1) for b in range(1, n + 1)
                if a != b]
    m = rng.randint(0, min(len(allpairs), 40))
    edges = rng.sample(allpairs, m)
    inp = f"{n} {m}\n" + "".join(f"{a} {b}\n" for a, b in edges)
    return inp, f"{orc.vertex_disjoint_paths(n, edges)}\n"


# --- op14_7: alternating YES (closed walks) / NO (random) ------------------
def g_euler(idx):
    if idx % 2 == 0:
        n = rng.randint(1, 10)
        k = rng.randint(1, 10)
        edges = []
        cur = 1
        for _ in range(k):
            nxt = rng.randint(1, n)
            edges.append((cur, nxt))
            cur = nxt
        edges.append((cur, 1))
        return digraph_input(n, edges), None
    n, edges = 2, []
    for _ in range(100):
        n = rng.randint(2, 8)
        m = rng.randint(1, 15)
        edges = [(rng.randint(1, n), rng.randint(1, n))
                 for _ in range(m)]
        if not orc.euler_exists(n, edges):
            break
    return digraph_input(n, edges), None


EXACT_GENS = {
    "p14_4_planets_queries": g_teleport,
    "p14_5_flight_discount": g_discount,
    "p14_6_investigation": g_investigation,
    "p14_7_flight_routes": g_kwalks,
    "p14_8_download_speed": g_flow,
    "op14_1_scc_sizes": g_scc_sizes,
    "op14_2_bridges_aps": g_bridges,
    "op14_3_lca_euler_rmq": g_lca,
    "op14_4_grid_01": g_grid,
    "op14_5_vertex_disjoint": g_vdisjoint,
    "op14_6_hopcroft_karp": g_hk,
}
CHECKER_GENS = {
    "p14_1_planets_kingdoms": g_digraph_check,
    "p14_2_flight_routes_check": g_digraph_check,
    "p14_3_giant_pizza": g_pizza,
    "p14_9_police_chase": g_police,
    "p14_10_school_dance": g_dance,
    "op14_7_euler_circuit": g_euler,
}

count = 0
for name, gen in EXACT_GENS.items():
    for g in range(5):
        inp, out = gen(g)
        expect(out is not None, f"{name}_g{g}: oracle produced no output")
        w(f"{name}_g{g}.in", inp)
        w(f"{name}_g{g}.out", out)
        count += 1

for name, gen in CHECKER_GENS.items():
    for g in range(5):
        inp, out = gen(g)
        expect(out is None, f"{name}_g{g}: checker-mode fixture got .out")
        w(f"{name}_g{g}.in", inp)
        count += 1

print(f"fixtures written: {count} generated "
      "+ 24 official / hand-made / reference")
print("make_fixtures: done")
