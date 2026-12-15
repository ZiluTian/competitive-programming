#!/usr/bin/env python3
"""Stress test: p16_7_min_euclidean_distance (sweep line) AND
closest_pair_dc (divide and conquer) -- both vs an O(n^2) brute force.

Random distinct integer points in [-30, 30]^2; adversarial families mixed
in: collinear runs, tight clusters (many equal minimal distances), and
coordinates at the 1e9 extreme (overflow boundary: d^2 up to 8e18).
Both solutions must equal the brute force on every iteration.

Usage: python3 stress_closest.py [iterations]
"""
import random
import sys

import stress_lib as L


def brute(pts):
    best = None
    n = len(pts)
    for i in range(n):
        for j in range(i + 1, n):
            dx = pts[i][0] - pts[j][0]
            dy = pts[i][1] - pts[j][1]
            v = dx * dx + dy * dy
            if best is None or v < best:
                best = v
    return best


def gen_points(rng):
    family = rng.random()
    pts = None
    if family < 0.25:                      # collinear run
        x0, y0 = rng.randint(-30, 0), rng.randint(-30, 0)
        dx, dy = rng.randint(0, 3), rng.randint(0, 3)
        pts = [(x0 + i * dx, y0 + i * dy) for i in range(rng.randint(2, 15))]
    elif family < 0.5:                     # tight cluster + outliers
        cx, cy = rng.randint(-20, 20), rng.randint(-20, 20)
        pts = [(cx + rng.randint(-1, 1), cy + rng.randint(-1, 1))
               for _ in range(rng.randint(2, 8))]
        pts += [(rng.randint(-30, 30), rng.randint(-30, 30))
                for _ in range(rng.randint(0, 5))]
    elif family < 0.6:                     # extreme coordinates
        pts = [(rng.choice([-10**9, 10**9]), rng.choice([-10**9, 10**9]))
               for _ in range(rng.randint(2, 6))]
    else:                                  # free random
        pts = [(rng.randint(-30, 30), rng.randint(-30, 30))
               for _ in range(rng.randint(2, 60))]
    # dedup (the problems guarantee distinct points)
    return sorted(set(pts))


def main():
    iters = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    rng = random.Random(20261217)
    exe_sweep = L.build("p16_7_min_euclidean_distance")
    exe_dc = L.build("closest_pair_dc")
    for it in range(iters):
        pts = gen_points(rng)
        if len(pts) < 2:
            continue
        inp = str(len(pts)) + "\n" + "".join(f"{x} {y}\n" for x, y in pts)
        want = str(brute(pts))
        got1 = L.run(exe_sweep, inp).strip()
        got2 = L.run(exe_dc, inp).strip()
        if got1 != want:
            L.dump_failure("closest-sweep", inp, got1, want)
        if got2 != want:
            L.dump_failure("closest-dc", inp, got2, want)
    print(f"stress_closest: {iters}/{iters} point sets agree "
          f"(sweep == divide-and-conquer == brute force)")


if __name__ == "__main__":
    main()
