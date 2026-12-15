#!/usr/bin/env python3
"""Stress test: calipers.cpp (rotating calipers, O(n)) vs an O(n^2)
brute force over all vertex pairs, on random STRICTLY convex polygons.

Generator: random distinct integer points; Python monotone chain computes
the strict hull (no three consecutive collinear vertices, as the tool
requires); hull is forced to CCW order. Adversarial shape families are
mixed in: axis-aligned rectangles, points on a circle (regular-ish), and
point-symmetric clusters -- all of which create the parallel-supporting-
line TIE case the tool must handle.

Usage: python3 stress_calipers.py [iterations]
"""
import math
import random
import sys

import stress_lib as L


def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def strict_hull(pts):
    pts = sorted(set(pts))
    if len(pts) <= 2:
        return pts
    lower = []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def brute_diameter2(poly):
    best = 0
    n = len(poly)
    for i in range(n):
        for j in range(i + 1, n):
            dx = poly[i][0] - poly[j][0]
            dy = poly[i][1] - poly[j][1]
            best = max(best, dx * dx + dy * dy)
    return best


def gen_polygon(rng):
    family = rng.random()
    if family < 0.3:                       # axis-aligned rectangle (+ jitter pts)
        w, h = rng.randint(1, 8), rng.randint(1, 8)
        x0, y0 = rng.randint(-8, 0), rng.randint(-8, 0)
        pts = [(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h)]
    elif family < 0.6:                     # points on a circle
        r = rng.randint(2, 9)
        k = rng.randint(3, 5)
        base = rng.uniform(0, 2 * math.pi)
        pts = []
        for i in range(k * 3):             # oversample, hull filters
            a = base + 2 * math.pi * i / (k * 3) + rng.uniform(-0.2, 0.2)
            pts.append((round(r * math.cos(a)), round(r * math.sin(a))))
    else:                                  # free random points
        pts = [(rng.randint(-9, 9), rng.randint(-9, 9))
               for _ in range(rng.randint(3, 12))]
    hull = strict_hull(pts)
    if len(hull) < 3:
        return None
    # force CCW: shoelace sign
    s = sum(hull[i][0] * hull[(i + 1) % len(hull)][1]
            - hull[(i + 1) % len(hull)][0] * hull[i][1]
            for i in range(len(hull)))
    if s < 0:
        hull = hull[::-1]
    return hull


def main():
    iters = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    rng = random.Random(20261216)
    exe = L.build("calipers")
    done = 0
    tries = 0
    while done < iters and tries < iters * 20:
        tries += 1
        poly = gen_polygon(rng)
        if poly is None:
            continue
        done += 1
        inp = str(len(poly)) + "\n" + "".join(f"{x} {y}\n" for x, y in poly)
        got = int(L.run(exe, inp).strip())
        want = brute_diameter2(poly)
        if got != want:
            L.dump_failure("calipers", inp, str(got), str(want))
    print(f"stress_calipers: {done}/{iters} convex polygons agree "
          f"(rotating calipers == O(n^2) brute force)")


if __name__ == "__main__":
    main()
