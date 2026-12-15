#!/usr/bin/env python3
"""Stress test: negative-cycle detection vs a Bellman-Ford oracle.

On tiny random DIRECTED graphs (weights -5..5, self-loops and duplicate
edges allowed), p7_9_cycle_finding.cpp must:
  - print YES + a real negative cycle exactly when one exists (oracle:
    Bellman-Ford with a virtual source, dist[*] = 0);
  - print NO otherwise.
When YES is printed, the cycle is verified node-by-node: consecutive
nodes must be joined by an edge and the total weight must be negative.
"""
import random
import sys

from stress_lib import build, run, dump_failure

ITERS = int(sys.argv[1]) if len(sys.argv) > 1 else 300


def oracle_has_negative_cycle(n, edges):
    """Bellman-Ford with virtual source: dist[*] = 0 for all nodes."""
    dist = [0] * (n + 1)
    for rnd in range(n):
        changed = False
        for a, b, w in edges:
            if dist[a] + w < dist[b]:
                dist[b] = dist[a] + w
                changed = True
        if not changed:
            return False
    return True    # the n-th round still relaxed => negative cycle


def main():
    ex_cyc = build("p7_9_cycle_finding")
    rng = random.Random(1197)

    for it in range(1, ITERS + 1):
        n = rng.randint(2, 8)
        m = rng.randint(n, 2 * n)
        edges = [(rng.randint(1, n), rng.randint(1, n), rng.randint(-5, 5))
                 for _ in range(m)]
        lines = [f"{n} {m}"] + [f"{a} {b} {w}" for a, b, w in edges]
        inp = "\n".join(lines) + "\n"

        expected_cycle = oracle_has_negative_cycle(n, edges)
        out_lines = run(ex_cyc, inp).strip().split("\n")

        if not expected_cycle:
            if out_lines != ["NO"]:
                dump_failure(f"cycle_it{it}", inp, "\n".join(out_lines), "NO expected")
        else:
            if len(out_lines) != 2 or out_lines[0].strip() != "YES":
                dump_failure(f"cycle_it{it}", inp, "\n".join(out_lines),
                             "YES + cycle expected")
            cyc = [int(t) for t in out_lines[1].split()]
            if len(cyc) < 2 or cyc[0] != cyc[-1]:
                dump_failure(f"cycle_it{it}", inp, str(cyc),
                             "cycle must start and end at the same node")
            body = cyc[:-1]
            # cheapest weight per ordered pair (duplicate edges allowed)
            cheapest = {}
            for a, b, w in edges:
                k = (a, b)
                cheapest[k] = min(cheapest.get(k, w), w)
            total = 0
            ok = True
            for x, y in zip(body, body[1:] + body[:1]):
                k = (x, y)
                if k not in cheapest:
                    ok = False
                    break
                total += cheapest[k]
            if not ok:
                dump_failure(f"cycle_it{it}", inp, str(cyc),
                             "consecutive nodes are not joined by an edge")
            elif total >= 0:
                dump_failure(f"cycle_it{it}", inp, str(cyc),
                             f"cycle weight {total} is not negative")
        if it % 50 == 0:
            print(f"  ok {it}/{ITERS}", flush=True)

    print(f"stress_cycle_finding: {ITERS}/{ITERS} random graphs agree "
          "(Bellman-Ford virtual source == printed cycle validity)")


if __name__ == "__main__":
    main()