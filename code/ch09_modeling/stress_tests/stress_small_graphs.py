#!/usr/bin/env python3
"""Stress test: P9.2 Graph Girth (CSES 1707) vs cycle enumeration, and
P9.6 Mail Delivery / P9.8 Round Trip (CSES 1691 / 1669) against their
official-style validity checkers.

Girth: random SIMPLE undirected graphs (n <= 7) vs exhaustive shortest
simple-cycle enumeration.

Mail / Round Trip: random simple graphs; run the solution, pipe stdout
through tests/<name>.check.py — the checker independently decides
whether any valid answer exists (degree/connectivity oracle for Euler;
iterative-DFS cycle oracle for Round Trip) and validates the witness.
Sparse and dense densities cover both the IMPOSSIBLE and witness
branches.
"""
import itertools
import os
import random
import subprocess
import sys
import tempfile

from stress_lib import ROOT, build, run, dump_failure

ITERS = int(sys.argv[1]) if len(sys.argv) > 1 else 300


def girth_enum(n, edges):
    """Shortest simple cycle by exhaustive DFS (tiny graphs only)."""
    adj = [[] for _ in range(n + 1)]
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    best = [None]

    def dfs(start, u, depth, seen):
        if best[0] is not None and depth >= best[0]:
            return
        for v in adj[u]:
            if v == start and depth >= 2:
                cand = depth + 1
                if best[0] is None or cand < best[0]:
                    best[0] = cand
            elif v not in seen:
                seen.add(v)
                dfs(start, v, depth + 1, seen)
                seen.remove(v)

    for s in range(1, n + 1):
        dfs(s, s, 0, {s})
    return -1 if best[0] is None else best[0]


def check_with(name, inp):
    """Run tests/<name>.check.py on (inp, program output); return error
    message or None."""
    exe = build(name)
    out = run(exe, inp)
    with tempfile.NamedTemporaryFile("w", suffix=".in", delete=False) as f:
        f.write(inp)
        path = f.name
    try:
        r = subprocess.run(
            ["python3", os.path.join(ROOT, "tests", f"{name}.check.py"), path, "-"],
            input=out, capture_output=True, text=True, timeout=60)
    finally:
        os.unlink(path)
    if r.returncode != 0:
        return (r.stderr or r.stdout).strip() or f"exit {r.returncode}"
    return None


def random_simple_graph(rng, n, p):
    pairs = list(itertools.combinations(range(1, n + 1), 2))
    return [(a, b) for a, b in pairs if rng.random() < p]


def main():
    rng = random.Random(1707)

    # --- girth vs enumeration ---
    exe_g = build("p9_2_graph_girth")
    for it in range(ITERS):
        n = rng.randint(2, 7)
        pairs = list(itertools.combinations(range(1, n + 1), 2))
        rng.shuffle(pairs)
        m = rng.randint(1, min(len(pairs), 12))
        edges = pairs[:m]
        inp = f"{n} {m}\n" + "\n".join(f"{a} {b}" for a, b in edges) + "\n"
        got = run(exe_g, inp).strip()
        want = str(girth_enum(n, edges))
        if got != want:
            dump_failure("girth", inp, got, want)
    print(f"girth ok: {ITERS} random simple graphs vs enumeration")

    # --- mail delivery: checker validity ---
    for it in range(ITERS):
        n = rng.randint(2, 8)
        p = rng.choice([0.25, 0.45, 0.7])
        edges = random_simple_graph(rng, n, p)
        if not edges:
            edges = [(1, 2)]
        inp = f"{n} {len(edges)}\n" + "\n".join(f"{a} {b}" for a, b in edges) + "\n"
        err = check_with("p9_6_mail_delivery", inp)
        if err:
            dump_failure("mail_delivery", inp, err, "checker accepted")
    print(f"mail delivery ok: {ITERS} random graphs pass the checker")

    # --- round trip: checker validity ---
    for it in range(ITERS):
        n = rng.randint(2, 8)
        p = rng.choice([0.2, 0.35, 0.6, 0.9])
        edges = random_simple_graph(rng, n, p)
        inp = f"{n} {len(edges)}\n" + "\n".join(f"{a} {b}" for a, b in edges) + "\n"
        err = check_with("p9_8_round_trip", inp)
        if err:
            dump_failure("round_trip", inp, err, "checker accepted")
    print(f"round trip ok: {ITERS} random graphs pass the checker")


if __name__ == "__main__":
    main()