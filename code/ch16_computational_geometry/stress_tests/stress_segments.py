#!/usr/bin/env python3
"""Stress test: p16_2_segment_intersection (orientation-predicate approach)
vs an INDEPENDENT parametric oracle (Fractions, Cramer's rule):

  solve a1 + t*r = b1 + s*u for t, s in [0, 1]  (r = a2-a1, u = b2-b1).
  det != 0: intersect iff 0 <= t <= 1 and 0 <= s <= 1.
  det == 0: parallel -- collinear? then overlap of the projections of
  b1, b2 onto the r axis with [0, 1]?

Random segments have integer endpoints in [-6, 6], so collinear, touching,
T-junction and overlap cases appear constantly.

Usage: python3 stress_segments.py [iterations]
"""
import random
import sys
from fractions import Fraction

import stress_lib as L


def oracle_intersect(a1, a2, b1, b2):
    rx, ry = a2[0] - a1[0], a2[1] - a1[1]
    ux, uy = b2[0] - b1[0], b2[1] - b1[1]
    wx, wy = b1[0] - a1[0], b1[1] - a1[1]
    det = rx * (-uy) - (-ux) * ry          # det [[rx, -ux], [ry, -uy]]
    if det != 0:
        t = Fraction(wx * (-uy) - (-ux) * wy, det)
        s = Fraction(rx * wy - wx * ry, det)
        return 0 <= t <= 1 and 0 <= s <= 1
    # parallel: collinear iff cross(r, w) == 0
    if rx * wy - ry * wx != 0:
        return False
    # project b1, b2 onto the r axis: t = <p - a1, r> / <r, r>
    rr = rx * rx + ry * ry
    tb1 = Fraction(wx * rx + wy * ry, rr)
    tb2 = Fraction((wx + ux) * rx + (wy + uy) * ry, rr)
    lo, hi = min(tb1, tb2), max(tb1, tb2)
    return lo <= 1 and hi >= 0             # closed-interval overlap with [0,1]


def main():
    iters = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    random.seed(20261215)
    exe = L.build("p16_2_segment_intersection")
    R = range(-6, 7)
    for it in range(iters):
        segs = []
        for _ in range(random.randint(1, 4)):
            while True:
                a1 = (random.choice(R), random.choice(R))
                a2 = (random.choice(R), random.choice(R))
                if a1 != a2:
                    break
            while True:
                b1 = (random.choice(R), random.choice(R))
                b2 = (random.choice(R), random.choice(R))
                if b1 != b2:
                    break
            segs.append((a1, a2, b1, b2))
        inp = str(len(segs)) + "\n" + "".join(
            f"{a1[0]} {a1[1]} {a2[0]} {a2[1]} {b1[0]} {b1[1]} {b2[0]} {b2[1]}\n"
            for a1, a2, b1, b2 in segs)
        got = L.run(exe, inp).split()
        for i, (a1, a2, b1, b2) in enumerate(segs):
            want = "YES" if oracle_intersect(a1, a2, b1, b2) else "NO"
            if got[i] != want:
                L.dump_failure("segments", inp, "\n".join(got), want)
    print(f"stress_segments: {iters}/{iters} batches agree "
          f"(orientation predicate == parametric Fraction oracle)")


if __name__ == "__main__":
    main()
