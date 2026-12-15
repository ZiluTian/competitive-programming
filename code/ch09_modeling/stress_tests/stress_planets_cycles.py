#!/usr/bin/env python3
"""Stress test: P9.5 Planets Cycles (CSES 1751) vs naive per-start walk.

Random functional graphs (self-loops occur naturally since t_i may equal
i), plus structured shapes: pure cycle, cycle with hanging trees, star
with a self-loop at the center.
"""
import random
import sys

from stress_lib import build, run, dump_failure

ITERS = int(sys.argv[1]) if len(sys.argv) > 1 else 300


def planets_naive(t):
    """Walk per start, no memo (t is 0-based destinations)."""
    n = len(t)
    ans = []
    for s in range(n):
        seen, steps, cur = {}, 0, s
        while cur not in seen:
            seen[cur] = steps
            cur = t[cur]
            steps += 1
        ans.append(steps)
    return ans


def main():
    exe = build("p9_5_planets_cycles")
    rng = random.Random(1751)

    cases = [
        [1, 3, 2, 0, 3],       # official (0-based)
        [0, 1, 2, 3],          # all self-loops
        [0, 0, 0, 0],          # star + self-loop center
        [1, 2, 3, 4, 2],       # tail into cycle
        [0],                   # single self-loop
    ]
    for _ in range(ITERS):
        n = rng.randint(1, 60)
        cases.append([rng.randrange(n) for _ in range(n)])
    # structured: permutation (pure cycles) + trees hanging off
    for _ in range(30):
        n = rng.randint(2, 60)
        perm = list(range(n))
        rng.shuffle(perm)
        cases.append(perm)

    for t in cases:
        n = len(t)
        inp = f"{n}\n" + " ".join(str(v + 1) for v in t) + "\n"
        got = run(exe, inp).split()
        want = list(map(str, planets_naive(t)))
        if got != want:
            dump_failure("planets_cycles", inp, " ".join(got), " ".join(want))
    print(f"planets cycles ok: {len(cases)} functional graphs vs naive walk")


if __name__ == "__main__":
    main()