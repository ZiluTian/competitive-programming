#!/usr/bin/env python3
"""Stress test: P9.9 Bubble Sort Rounds I (CSES 3151) vs simulation.

The rank-displacement formula max(0, max_i (i - f(i))) is checked against
a literal bubble-sort simulation (counting only passes with >= 1 swap)
on random arrays with heavy duplication, plus sorted / reverse-sorted /
all-equal edge cases.
"""
import random
import sys

from stress_lib import build, run, dump_failure

ITERS = int(sys.argv[1]) if len(sys.argv) > 1 else 300


def bubble_sim(x):
    """Count bubble-sort rounds that contain at least one swap."""
    x = list(x)
    r = 0
    while True:
        swapped = False
        for i in range(len(x) - 1):
            if x[i] > x[i + 1]:
                x[i], x[i + 1] = x[i + 1], x[i]
                swapped = True
        if not swapped:
            return r
        r += 1


def main():
    exe = build("p9_9_bubble_rounds")
    rng = random.Random(3151)

    cases = [
        [3, 2, 4, 1, 4],           # official
        [1, 2, 3],                 # sorted
        [5, 4, 3, 2, 1],           # reverse
        [7, 7, 7],                 # all equal
        [2, 1],                    # single swap
        [1, 3, 2],
        list(range(1, 41)),        # sorted 40
        list(range(40, 0, -1)),    # reverse 40
    ]
    for _ in range(ITERS):
        n = rng.randint(1, 40)
        cases.append([rng.randint(1, 10) for _ in range(n)])

    for x in cases:
        inp = f"{len(x)}\n" + " ".join(map(str, x)) + "\n"
        got = run(exe, inp).strip()
        want = str(bubble_sim(x))
        if got != want:
            dump_failure("bubble_rounds", inp, got, want)
    print(f"bubble rounds ok: {len(cases)} arrays vs simulation")


if __name__ == "__main__":
    main()