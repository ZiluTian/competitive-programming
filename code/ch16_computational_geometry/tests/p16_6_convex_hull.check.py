#!/usr/bin/env python3
"""Validity checker for p16_6_convex_hull (CSES 2195 "Convex Hull").

The official judge accepts the hull points in ANY order, and requires ALL
points that lie on the hull boundary -- including collinear points inside
hull edges. We verify with an independent oracle:

  1. compute the STRICT hull with a Python monotone chain (pop on
     cross <= 0 -- different code path from the C++ solution),
  2. expected set = strict hull vertices + every input point lying on some
     hull edge (exact integer segment test),
  3. the output must be exactly that set: right count, no duplicates,
     every printed point an input point, set equality.

Usage: python3 p16_6_convex_hull.check.py <input-file> <- reads stdout>
Exit 0 = valid, nonzero = invalid.
"""
import sys


def main():
    inf, outf = sys.argv[1], sys.argv[2]
    data = open(inf).read().split()
    ptr = 0
    n = int(data[ptr]); ptr += 1
    pts = []
    for _ in range(n):
        x = int(data[ptr]); y = int(data[ptr + 1]); ptr += 2
        pts.append((x, y))
    pts = sorted(set(pts))

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    # strict hull (Python monotone chain)
    if len(pts) <= 2:
        hull = pts
    else:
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
        hull = lower[:-1] + upper[:-1]

    def on_seg(a, b, p):
        return (cross(a, b, p) == 0
                and min(a[0], b[0]) <= p[0] <= max(a[0], b[0])
                and min(a[1], b[1]) <= p[1] <= max(a[1], b[1]))

    expected = set(hull)
    m = len(hull)
    for i in range(m):                      # add input points on hull edges
        a, b = hull[i], hull[(i + 1) % m]
        for p in pts:
            if on_seg(a, b, p):
                expected.add(p)

    got = sys.stdin.read().split()
    if not got:
        sys.exit(1)
    k = int(got[0])
    printed = []
    idx = 1
    for _ in range(k):
        x = int(got[idx]); y = int(got[idx + 1]); idx += 2
        printed.append((x, y))
    if len(set(printed)) != k:
        sys.exit(1)                         # duplicates in output
    if set(printed) != expected:
        sys.exit(1)                         # wrong set (missing/extra point)
    if idx != len(got):
        sys.exit(1)                         # trailing garbage


if __name__ == "__main__":
    main()
