#!/usr/bin/env python3
"""Stress test: p16_5_point_in_polygon vs TWO independent oracles.

Family A -- CONVEX polygons (strict hulls of random points, forced CCW):
  oracle = half-plane test.  For a CCW convex polygon, p is INSIDE iff
  cross(edge, p) >= 0 for every edge; BOUNDARY iff some cross == 0 (and
  all >= 0); OUTSIDE iff some cross < 0.  No ray casting at all.

Family B -- STAR-SHAPED simple polygons (vertices at strictly increasing
  angles around a center, radii random; rejected unless pairwise-simple):
  oracle = horizontal ray casting with Fractions: same half-open vertex
  rule ((a.y > py) != (b.y > py)) but the x-intercept is computed as an
  EXACT Fraction and compared with > -- a different arithmetic path from
  the C++ cross-multiplied __int128 version.

Queries in both families: EVERY lattice point of the bounding box (which
includes vertices and edge-interior lattice points -> BOUNDARY coverage)
plus random points outside.

Usage: python3 stress_pip.py [iterations]
"""
import math
import random
import sys
from fractions import Fraction

import stress_lib as L


# ---------- shared exact helpers ----------

def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def seg_intersect(a1, a2, b1, b2):
    """Parametric intersection test (same as stress_segments)."""
    rx, ry = a2[0] - a1[0], a2[1] - a1[1]
    ux, uy = b2[0] - b1[0], b2[1] - b1[1]
    wx, wy = b1[0] - a1[0], b1[1] - a1[1]
    det = rx * (-uy) - (-ux) * ry
    if det != 0:
        t = Fraction(wx * (-uy) - (-ux) * wy, det)
        s = Fraction(rx * wy - wx * ry, det)
        return 0 <= t <= 1 and 0 <= s <= 1
    if rx * wy - ry * wx != 0:
        return False
    rr = rx * rx + ry * ry
    tb1 = Fraction(wx * rx + wy * ry, rr)
    tb2 = Fraction((wx + ux) * rx + (wy + uy) * ry, rr)
    lo, hi = min(tb1, tb2), max(tb1, tb2)
    return lo <= 1 and hi >= 0


def is_simple(poly):
    n = len(poly)
    for i in range(n):
        for j in range(i + 1, n):
            if j == i or (j + 1) % n == i or (i + 1) % n == j:
                continue                      # adjacent edges share a vertex
            if seg_intersect(poly[i], poly[(i + 1) % n],
                             poly[j], poly[(j + 1) % n]):
                return False
    for i in range(n):                        # no 180-degree spikes
        a, b, c = poly[(i - 1) % n], poly[i], poly[(i + 1) % n]
        d1x, d1y = b[0] - a[0], b[1] - a[1]
        d2x, d2y = c[0] - b[0], c[1] - b[1]
        if d1x * d2y - d1y * d2x == 0 and d1x * d2x + d1y * d2y < 0:
            return False
    return True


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


# ---------- oracles ----------

def oracle_convex(poly, p):
    """Half-plane oracle for a CCW strictly convex polygon."""
    any_zero = False
    for i in range(len(poly)):
        cr = cross(poly[i], poly[(i + 1) % len(poly)], p)
        if cr < 0:
            return "OUTSIDE"
        any_zero |= cr == 0
    return "BOUNDARY" if any_zero else "INSIDE"


def oracle_rayfrac(poly, p):
    """Boundary-first, then horizontal ray casting with Fraction intercepts."""
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        cr = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        if (cr == 0
                and min(a[0], b[0]) <= p[0] <= max(a[0], b[0])
                and min(a[1], b[1]) <= p[1] <= max(a[1], b[1])):
            return "BOUNDARY"
    cnt = 0
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        if (a[1] > p[1]) != (b[1] > p[1]):
            xi = Fraction(a[0] * (b[1] - p[1]) - b[0] * (a[1] - p[1]),
                          b[1] - a[1])
            if xi > p[0]:
                cnt += 1
    return "INSIDE" if cnt % 2 else "OUTSIDE"


# ---------- generators ----------

def gen_convex(rng):
    pts = [(rng.randint(-9, 9), rng.randint(-9, 9))
           for _ in range(rng.randint(3, 10))]
    hull = strict_hull(pts)
    if len(hull) < 3:
        return None
    return force_ccw(hull)


def gen_star(rng):
    k = rng.randint(4, 9)
    cx, cy = rng.randint(-3, 3), rng.randint(-3, 3)
    angs = []
    cur = rng.uniform(0, 2 * math.pi)
    for _ in range(k):
        angs.append(cur)
        cur += rng.uniform(0.5, 1.5)
    poly = []
    for a in angs:
        r = rng.randint(2, 12)
        poly.append((cx + round(r * math.cos(a)), cy + round(r * math.sin(a))))
    if len(set(poly)) < 3 or not is_simple(poly):
        return None
    return poly


def queries(poly, rng):
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    qs = [(x, y)
          for x in range(min(xs), max(xs) + 1)
          for y in range(min(ys), max(ys) + 1)]
    qs += [(rng.randint(min(xs) - 4, max(xs) + 4),
            rng.randint(min(ys) - 4, max(ys) + 4)) for _ in range(20)]
    return qs


# ---------- driver ----------

def main():
    iters = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    rng = random.Random(20261219)
    exe = L.build("p16_5_point_in_polygon")
    done_a = done_b = 0
    tries = 0
    while (done_a < iters or done_b < iters) and tries < iters * 40:
        tries += 1
        if done_a < iters:
            poly = gen_convex(rng)
        elif done_b < iters:
            poly = gen_star(rng)
        else:
            break
        if poly is None:
            continue
        qs = queries(poly, rng)
        inp = f"{len(poly)} {len(qs)}\n" + \
              "".join(f"{x} {y}\n" for x, y in poly) + \
              "".join(f"{x} {y}\n" for x, y in qs)
        got = L.run(exe, inp).split()
        if done_a < iters:
            oracle = oracle_convex
            done_a += 1
            tag = "convex"
        else:
            oracle = oracle_rayfrac
            done_b += 1
            tag = "star"
        for i, (p, g) in enumerate(zip(qs, got)):
            want = oracle(poly, p)
            if g != want:
                L.dump_failure(f"pip-{tag}", inp,
                               f"q#{i} {p}: got {g}", f"want {want}")
    print(f"stress_pip: {done_a}/{iters} convex polygons (half-plane oracle) "
          f"+ {done_b}/{iters} star polygons (Fraction ray-cast oracle) agree")


if __name__ == "__main__":
    main()