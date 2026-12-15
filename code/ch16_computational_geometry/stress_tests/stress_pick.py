#!/usr/bin/env python3
"""Stress test: pick_theorem (p16_4) vs lattice enumeration, plus an
overflow phase for the shoelace accumulation.

Phase 1 -- small convex polygons (coords in [-8, 8]):
  oracle = brute-force enumeration of every lattice point in the bounding
  box: for a CCW convex polygon, q is INSIDE iff cross(edge, q) > 0 for
  all edges, BOUNDARY iff all >= 0 with some == 0, else OUTSIDE.  Counts
  I and B directly -- no formula involved.

Phase 2 -- large star-shaped polygons (n up to 300 vertices, coords up to
  1e9): checks the __int128 shoelace accumulation against Python's exact
  integers.  The partial sums reach ~300 * 2e18 = 6e20 -- far past long
  long -- while the final |2A| stays below 8e18.  p16_3 must print |2A|
  and pick_theorem must print "I B" with I = (|2A| - B + 2) / 2 and
  B = sum of gcd(|dx|, |dy|), both computed here in exact Python ints.

Usage: python3 stress_pick.py [iterations]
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


def force_ccw(poly):
    s = sum(poly[i][0] * poly[(i + 1) % len(poly)][1]
            - poly[(i + 1) % len(poly)][0] * poly[i][1]
            for i in range(len(poly)))
    return poly if s > 0 else poly[::-1]


def oracle_counts(poly):
    """(I, B) by lattice enumeration for a CCW strictly convex polygon."""
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    n = len(poly)
    I = B = 0
    for qx in range(min(xs), max(xs) + 1):
        for qy in range(min(ys), max(ys) + 1):
            q = (qx, qy)
            allpos = True
            anyzero = False
            for i in range(n):
                cr = cross(poly[i], poly[(i + 1) % n], q)
                if cr < 0:
                    allpos = False
                    break
                anyzero |= cr == 0
            if not allpos:
                continue
            if anyzero:
                B += 1
            else:
                I += 1
    return I, B


def phase1(iters, rng):
    exe = L.build("pick_theorem")
    done = 0
    for it in range(iters):
        fam = rng.random()
        if fam < 0.25:                         # axis-aligned rectangle
            w, h = rng.randint(1, 8), rng.randint(1, 8)
            x0, y0 = rng.randint(-8, 0), rng.randint(-8, 0)
            poly = force_ccw([(x0, y0), (x0 + w, y0),
                              (x0 + w, y0 + h), (x0, y0 + h)])
        elif fam < 0.5:                        # right triangle, legs on axes
            a, b = rng.randint(1, 8), rng.randint(1, 8)
            poly = force_ccw([(0, 0), (a, 0), (0, b)])
        else:                                  # strict hull of random points
            pts = [(rng.randint(-8, 8), rng.randint(-8, 8))
                   for _ in range(rng.randint(3, 8))]
            hull = strict_hull(pts)
            if len(hull) < 3:
                continue
            poly = force_ccw(hull)
        done += 1
        inp = str(len(poly)) + "\n" + \
              "".join(f"{x} {y}\n" for x, y in poly)
        got = L.run(exe, inp).split()
        want = oracle_counts(poly)
        if (int(got[0]), int(got[1])) != want:
            L.dump_failure("pick", inp, f"got {got}", f"want {want}")
    print(f"stress_pick phase 1: {done}/{iters} convex polygons agree "
          f"(Pick's theorem == lattice enumeration)")


def phase2(iters, rng):
    exe_area = L.build("p16_3_polygon_area")
    exe_pick = L.build("pick_theorem")
    done = 0
    for it in range(iters):
        n = rng.randint(60, 300)
        k = n
        # strictly increasing angles, gaps normalized to sum to 2*pi
        mult = [rng.uniform(0.7, 1.3) for _ in range(k)]
        tot = sum(mult)
        angs = []
        cur = rng.uniform(0, 2 * math.pi)
        for m in mult:
            angs.append(cur)
            cur += 2 * math.pi * m / tot
        poly = []
        for a in angs:
            r = rng.randint(10**8, 10**9)
            poly.append((round(r * math.cos(a)), round(r * math.sin(a))))
        if len(set(poly)) < 3:
            continue
        done += 1
        # exact oracle in Python ints
        twoA = 0
        B = 0
        for i in range(len(poly)):
            x1, y1 = poly[i]
            x2, y2 = poly[(i + 1) % len(poly)]
            twoA += x1 * y2 - x2 * y1
            B += math.gcd(abs(x2 - x1), abs(y2 - y1))
        twoA = abs(twoA)
        I = (twoA - B + 2) // 2
        inp = str(len(poly)) + "\n" + \
              "".join(f"{x} {y}\n" for x, y in poly)
        got_area = int(L.run(exe_area, inp).strip())
        got_pick = L.run(exe_pick, inp).split()
        if got_area != twoA:
            L.dump_failure("pick-area", inp, str(got_area), str(twoA))
        if (int(got_pick[0]), int(got_pick[1])) != (I, B):
            L.dump_failure("pick-big", inp,
                           f"got {got_pick}", f"want {I} {B}")
    print(f"stress_pick phase 2: {done}/{iters} large polygons agree "
          f"(|2A| <= 8e18 via __int128 == exact Python shoelace; "
          f"partial sums would overflow long long)")


def main():
    iters = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    rng = random.Random(20261220)
    phase1(iters, rng)
    phase2(iters, rng)


if __name__ == "__main__":
    main()