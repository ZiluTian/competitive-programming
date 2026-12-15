#!/usr/bin/env python3
"""Stress test for p6_8_hercule_poirot (CF 46F, "Hercule Poirot Problem").

Cross-checks the DSU-fixpoint solution against an exhaustive BFS over the full
state space — person positions x key holders x door-open bits — on random small
instances. The BFS is the ground-truth oracle: it enumerates every arrangement
reachable by the legal moves and reports whether Friday's arrangement can be
reached from Thursday's.

THE TWO RULES THAT MAKE OR FALSE (learned the hard way)
-------------------------------------------------------
The official statement constrains the move set in two ways a naive model
misses, and missing either one produces false "mismatches" against a correct
DSU solution:

  1. CLOSING IS NOT FREE.  "open and close doors ... using the keys at their
     disposal (every door can be opened and closed from each side)" — a door
     can only be opened OR CLOSED by someone standing in one of its two rooms
     while holding its key.  An earlier oracle let anyone close any open door,
     which made strictly more arrangements reachable than the real problem.

  2. FRIDAY ENDS WITH EVERY DOOR LOCKED.  "The same is known for Friday night,
     when all the doors were also locked" — the day's move sequence must END
     with all doors locked again, not merely reach Friday's people/key
     positions with the doors left open.

With both rules the BFS agrees with the DSU solution on every instance tested
(including the three a loose oracle flagged).  The DSU solution is the official
tutorial's algorithm (CF blog 917): normalize each night by opening every door
whose key holder's component touches an endpoint, then compare each cluster's
room-set / people / keys.

Instance sizes are capped so the BFS state space
    n^k * k^m * 2^m   (positions * holder-assignments * door-open patterns)
stays small (<= CAP states), which keeps the whole run fast while still
exercising every rule of the move set. Logic bugs are size-independent, so
small instances catch them just as well as large ones; the two official
examples (including the tricky "NO" case) are covered by the committed
fixtures in ../tests/.

Run from code/ch06_data_structures/ after ./run_tests.sh (needs build/):

    cd .. && ./run_tests.sh >/dev/null && python3 stress_tests/stress_46f.py
"""
import random
import subprocess
import sys
from collections import deque

BIN = "build/p6_8_hercule_poirot"
CAP = 1000          # max BFS state space per instance
TRIALS = 500
SEED = 46


def bfs_ref(n, doors, k, posT, holdT, posF, holdF):
    """Exhaustive BFS over (positions, holders, door-open bits).

    doors: list of (u, v) with 0-indexed rooms. posT/holdT/posF/holdF: lists.
    Returns True iff Friday's (posF, holdF) is reachable from Thursday's with
    every door locked again, under: open/close a door only from one of its two
    rooms while holding its key; walk through an open door; hand keys within a
    room.
    """
    m = len(doors)
    posT, holdT = tuple(posT), tuple(holdT)
    posF, holdF = tuple(posF), tuple(holdF)
    start = (posT, holdT, (0,) * m)          # Thursday, every door locked
    seen = {start}
    dq = deque([start])
    while dq:
        pos, hold, op = dq.popleft()
        # Goal: Friday's people + keys AND every door locked again.
        if pos == posF and hold == holdF and not any(op):
            return True
        for i, (u, v) in enumerate(doors):
            h = hold[i]
            at_door = (pos[h] == u or pos[h] == v)
            if not op[i] and at_door:                 # open from an endpoint
                ns = (pos, hold, op[:i] + (1,) + op[i + 1:])
                if ns not in seen:
                    seen.add(ns); dq.append(ns)
            if op[i] and at_door:                     # close -- STRICT
                ns = (pos, hold, op[:i] + (0,) + op[i + 1:])
                if ns not in seen:
                    seen.add(ns); dq.append(ns)
        # walk through open doors
        for i, (u, v) in enumerate(doors):
            if not op[i]:
                continue
            for p in range(k):
                if pos[p] == u:
                    ns = (pos[:p] + (v,) + pos[p + 1:], hold, op)
                    if ns not in seen:
                        seen.add(ns); dq.append(ns)
                elif pos[p] == v:
                    ns = (pos[:p] + (u,) + pos[p + 1:], hold, op)
                    if ns not in seen:
                        seen.add(ns); dq.append(ns)
        # hand a key to someone in the same room
        for i in range(m):
            h = hold[i]
            for p in range(k):
                if p != h and pos[p] == pos[h]:
                    ns = (pos, hold[:i] + (p,) + hold[i + 1:], op)
                    if ns not in seen:
                        seen.add(ns); dq.append(ns)
    return False


def state_bound(n, m, k):
    return (n ** k) * (k ** m) * (2 ** m)


def prog_yes(n, m, k, doors, thursday, friday):
    inp = f"{n} {m} {k}\n"
    for u, v in doors:
        inp += f"{u} {v}\n"
    for line in thursday:
        inp += " ".join(map(str, line)) + "\n"
    for line in friday:
        inp += " ".join(map(str, line)) + "\n"
    out = subprocess.run([BIN], input=inp, capture_output=True, text=True).stdout.strip()
    return out == "YES"


def gen(rng):
    # Resample until the BFS state space is within CAP. m is capped at the
    # number of distinct room pairs n*(n-1)/2, so the door sampler below always
    # terminates (a 2-room graph has only ONE possible door).
    while True:
        n = rng.randint(2, 3)
        max_doors = n * (n - 1) // 2          # n=2 -> 1, n=3 -> 3
        m = rng.randint(1, min(3, max_doors))
        k = rng.randint(1, 3)
        if state_bound(n, m, k) <= CAP:
            break
    doors = []; seen_pairs = set()
    while len(doors) < m:
        u, v = rng.randint(1, n), rng.randint(1, n)
        if u == v or (min(u, v), max(u, v)) in seen_pairs:
            continue
        seen_pairs.add((min(u, v), max(u, v)))
        doors.append((u, v))

    def night():
        pos = [rng.randint(1, n) for _ in range(k)]
        holders = [rng.randrange(k) for _ in range(m)]
        lines = []
        for p in range(k):
            ks = [i for i in range(m) if holders[i] == p]
            lines.append([f"P{p}", pos[p], len(ks)] + [i + 1 for i in ks])
        return pos, holders, lines

    posT, holdT, linesT = night()
    posF, holdF, linesF = night()
    doors0 = [(u - 1, v - 1) for u, v in doors]
    return dict(n=n, m=m, k=k, doors=doors, doors0=doors0,
                posT0=[x - 1 for x in posT], holdT=holdT,
                posF0=[x - 1 for x in posF], holdF=holdF,
                linesT=linesT, linesF=linesF)


def main():
    rng = random.Random(SEED)
    fails = 0
    for trial in range(TRIALS):
        inst = gen(rng)
        got = prog_yes(inst["n"], inst["m"], inst["k"], inst["doors"],
                       inst["linesT"], inst["linesF"])
        exp = bfs_ref(inst["n"], inst["doors0"], inst["k"],
                      inst["posT0"], inst["holdT"],
                      inst["posF0"], inst["holdF"])
        if got != exp:
            fails += 1
            print(f"MISMATCH trial {trial}: prog={got} bfs={exp}")
            print(f"  n={inst['n']} m={inst['m']} k={inst['k']} doors={inst['doors']}")
            print(f"  Thu: {inst['linesT']}\n  Fri: {inst['linesF']}")
            if fails > 2:
                sys.exit(1)
    print(f"p6_8: {TRIALS} random small instances, {fails} mismatches vs exhaustive BFS")


if __name__ == "__main__":
    main()
