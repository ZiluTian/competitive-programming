#!/usr/bin/env python3
"""Stress test for the two hull programs -- both against oracles that use
NO hull algorithm at all.

Phase 1: p16_6_convex_hull vs the SUPPORTING-SEGMENT oracle.
  A point p of the input lies on the convex hull boundary iff there exist
  input points a, b with p on segment ab and ALL input points on one side
  of the line ab.  The expected output is exactly that set -- which is
  what CSES 2195 asks for (all points on the hull, including collinear
  ones inside hull edges).  O(n^3) per test, n <= 9.

Phase 2: convex_hull (STRICT hull, CCW output) vs direct POLYGON
  verification -- no hull computation anywhere:
    (a) every printed vertex is an input point;
    (b) consecutive turns are strictly left (cross > 0), so the polygon is
        strictly convex and no vertex is inside the hull of the others;
    (c) every input point lies on the left side of every edge (all cross
        >= 0 for the CCW output), so conv(output) contains conv(input);
    (d) output vertices are input points, so conv(output) subset
        conv(input).  (a)-(d) together force output == strict hull.
  Degenerate k <= 2 only needs (a) + (c).

Usage: python3 stress_hull.py [iterations]
"""
import math
import random
import sys

import stress_lib as L


def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def on_seg(a, b, p):
    return (cross(a, b, p) == 0
            and min(a[0], b[0]) <= p[0] <= max(a[0], b[0])
            and min(a[1], b[1]) <= p[1] <= max(a[1], b[1]))


# ---------------- phase 1: supporting-segment oracle ----------------

def oracle_boundary_set(pts):
    """All points of pts that lie on the boundary of conv(pts)."""
    out = set()
    n = len(pts)
    for p in pts:
        for i in range(n):
            for j in range(i + 1, n):
                a, b = pts[i], pts[j]
                if not on_seg(a, b, p):
                    continue
                pos = neg = False
                for q in pts:
                    cr = cross(a, b, q)
                    pos |= cr > 0
                    neg |= cr < 0
                if not (pos and neg):          # supporting segment
                    out.add(p)
                    break
    return out


def read_points(text):
    data = text.split()
    n = int(data[0])
    return [(int(data[1 + 2 * i]), int(data[2 + 2 * i])) for i in range(n)]


def gen_family(rng):
    fam = rng.random()
    if fam < 0.3:                              # points on one line
        x0, y0 = rng.randint(-9, 0), rng.randint(-9, 0)
        dx, dy = rng.randint(0, 3), rng.randint(0, 3)
        pts = [(x0 + i * dx, y0 + i * dy) for i in range(rng.randint(3, 8))]
    elif fam < 0.6:                            # integer grid (many collinear)
        w, h = rng.randint(1, 3), rng.randint(1, 3)
        pts = [(x, y) for x in range(w + 1) for y in range(h + 1)]
        rng.shuffle(pts)
        pts = pts[:rng.randint(4, min(len(pts), 9))]
    elif fam < 0.8:                            # points on a circle
        r = rng.randint(2, 9)
        k = rng.randint(3, 6)
        base = rng.uniform(0, 2 * math.pi)
        pts = [(round(r * math.cos(base + 2 * math.pi * i / k)),
                round(r * math.sin(base + 2 * math.pi * i / k)))
               for i in range(k)]
    else:                                      # free random
        pts = [(rng.randint(-9, 9), rng.randint(-9, 9))
               for _ in range(rng.randint(3, 9))]
    return sorted(set(pts))


def phase1(iters, rng):
    exe = L.build("p16_6_convex_hull")
    done = 0
    for it in range(iters):
        pts = gen_family(rng)
        if len(pts) < 3:
            continue
        done += 1
        inp = str(len(pts)) + "\n" + "".join(f"{x} {y}\n" for x, y in pts)
        got = L.run(exe, inp).split()
        k = int(got[0])
        printed = [(int(got[1 + 2 * i]), int(got[2 + 2 * i]))
                   for i in range(k)]
        if len(set(printed)) != k:
            L.dump_failure("hull-dup", inp, str(k), "dupes")
        want = oracle_boundary_set(pts)
        if set(printed) != want:
            L.dump_failure("hull-set", inp,
                           f"k={k} got={sorted(printed)}", f"want={sorted(want)}")
    print(f"stress_hull phase 1: {done}/{iters} point sets agree "
          f"(monotone chain == supporting-segment oracle)")


# ---------------- phase 2: strict hull polygon verification ----------------

def phase2(iters, rng):
    exe = L.build("convex_hull")
    done = 0
    for it in range(iters):
        fam = rng.random()
        if fam < 0.3:
            pts = [(rng.randint(-30, 30), rng.randint(-30, 30))
                   for _ in range(rng.randint(1, 40))]
        elif fam < 0.5:                        # collinear (strict hull = 2 pts)
            x0, y0 = rng.randint(-9, 0), rng.randint(-9, 0)
            dx, dy = rng.randint(0, 3), rng.randint(0, 3)
            pts = [(x0 + i * dx, y0 + i * dy) for i in range(rng.randint(1, 12))]
        elif fam < 0.7:                        # grid
            pts = [(x, y) for x in range(4) for y in range(4)]
        else:
            pts = [(rng.randint(-9, 9), rng.randint(-9, 9))
                   for _ in range(rng.randint(3, 15))]
        pts = sorted(set(pts))
        if not pts:
            continue
        done += 1
        inp = str(len(pts)) + "\n" + "".join(f"{x} {y}\n" for x, y in pts)
        got = L.run(exe, inp).split()
        k = int(got[0])
        hull = [(int(got[1 + 2 * i]), int(got[2 + 2 * i])) for i in range(k)]
        # (a) vertices are input points, no dupes
        if len(set(hull)) != k or not set(hull) <= set(pts):
            L.dump_failure("strict-subset", inp, f"k={k} hull={hull}", "input pts")
            continue
        if k >= 3:
            # (b) strictly convex, CCW
            for i in range(k):
                cr = cross(hull[i], hull[(i + 1) % k], hull[(i + 2) % k])
                if cr <= 0:
                    L.dump_failure("strict-turn", inp,
                                   f"edge {i} cross={cr}", "all > 0")
            # (c) all input points left of every edge (CCW containment)
            for i in range(k):
                a, b = hull[i], hull[(i + 1) % k]
                for q in pts:
                    if cross(a, b, q) < 0:
                        L.dump_failure("strict-contain", inp,
                                       f"pt {q} right of edge {a}-{b}", "all >= 0")
        else:                                   # degenerate: containment only
            for q in pts:
                # k==2: every input must be ON the segment between them
                if k == 2 and not on_seg(hull[0], hull[1], q):
                    L.dump_failure("strict-degen", inp,
                                   f"pt {q} off segment", "on segment")
                # k==1: the only input point (deduped) is the hull
                if k == 1 and q != hull[0]:
                    L.dump_failure("strict-degen", inp,
                                   f"pt {q} != hull", "single point")
    print(f"stress_hull phase 2: {done}/{iters} point sets agree "
          f"(strict hull verified as polygon: subset + strict CCW turns "
          f"+ containment)")


def main():
    iters = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    rng = random.Random(20261218)
    phase1(iters, rng)
    phase2(iters, rng)


if __name__ == "__main__":
    main()