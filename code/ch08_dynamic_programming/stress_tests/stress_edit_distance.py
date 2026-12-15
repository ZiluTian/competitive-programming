#!/usr/bin/env python3
"""Stress: p8_7 edit distance vs BFS on the edit graph + metric properties."""
import os
import random
import sys
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from stress_lib import build, run, dump_failure  # noqa: E402

ITERS = 300
ALPHA = "ABC"


def bfs_edit(a, b):
    """Uniform-cost BFS over strings; edges = insert/delete/replace (cost 1)."""
    alpha = ALPHA
    start, target = a, b
    if start == target:
        return 0
    seen = {start}
    q = deque([(start, 0)])
    limit = max(len(a), len(b)) + 2  # never useful to exceed this length
    while q:
        s, d = q.popleft()
        nxt = set()
        for i in range(len(s) + 1):
            for c in alpha:  # insert
                nxt.add(s[:i] + c + s[i:])
        for i in range(len(s)):  # delete
            nxt.add(s[:i] + s[i + 1:])
        for i in range(len(s)):  # replace
            for c in alpha:
                if c != s[i]:
                    nxt.add(s[:i] + c + s[i + 1:])
        for t in nxt:
            if len(t) > limit:
                continue
            if t == target:
                return d + 1
            if t not in seen:
                seen.add(t)
                q.append((t, d + 1))
    return -1  # unreachable (never happens)


def main():
    rng = random.Random(31337)
    b = build("p8_7_edit_distance")
    for it in range(ITERS):
        la = rng.randint(0, 7)
        lb = rng.randint(0, 7)
        a = "".join(rng.choice(ALPHA) for _ in range(la))
        c = "".join(rng.choice(ALPHA) for _ in range(lb))
        d = "".join(rng.choice(ALPHA) for _ in range(rng.randint(0, 7)))
        inp_ab = f"{a}\n{c}\n"
        got = int(run(b, inp_ab).strip())
        exp = bfs_edit(a, c)
        if got != exp:
            dump_failure("edit_bfs", inp_ab, str(got), str(exp))

        # metric properties against a third string
        got_ac = int(run(b, f"{a}\n{d}\n").strip())
        got_cd = int(run(b, f"{c}\n{d}\n").strip())
        if not (abs(la - lb) <= got <= max(la, lb)):
            dump_failure("edit_bounds", inp_ab, str(got), f"|len diff|={abs(la-lb)}, max={max(la,lb)}")
        if got_ac > got + got_cd:
            dump_failure("edit_triangle", f"{a} {c} {d}", str(got_ac), f"{got}+{got_cd}")
    print(f"stress_edit_distance: {ITERS} iterations OK")


if __name__ == "__main__":
    main()
