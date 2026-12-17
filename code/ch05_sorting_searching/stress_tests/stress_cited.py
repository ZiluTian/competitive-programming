#!/usr/bin/env python3
"""Stress test: the ten cited CSES solutions against independent
oracles (tests/oracles.py).

p5_1  Distinct Numbers     : Python set vs sort + adjacent compare
p5_2  Sum of Two Values    : O(n^2) pair enumeration existence check
                             (validator: any valid pair accepted)
p5_3  Sum of Three Values  : O(n^3) triple enumeration (validator)
p5_4  Sum of Four Values   : O(n^4) quadruple enumeration (validator)
p5_5  Nested Ranges Check  : O(n^2) pairwise containment
p5_6  Nested Ranges Count  : O(n^2) pairwise containment counts
p5_7  Array Division       : O(n^2 k) DP min-max partition
p5_8  Traffic Lights       : recompute-from-scratch longest gap
p5_9  Room Allocation      : sweep max-overlap min-rooms + per-room
                             validity (validator: any assignment accepted)
p5_10 Josephus Problem II  : literal circle-pointer simulation

Usage: python3 stress_cited.py [iterations]   (default 100)
"""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "tests"))
from stress_lib import build, run, dump_failure  # noqa: E402
import oracles as orc  # noqa: E402

ITERS = int(sys.argv[1]) if len(sys.argv) > 1 else 100
rng = random.Random(151515)  # cited stress seed


def sp(*xs):
    return " ".join(str(x) for x in xs)


# ------------------------------------------------------------------
def stress_p5_1():
    exe = build("p5_1_distinct_numbers")
    for it in range(ITERS):
        n = rng.randint(1, 200)
        a = [rng.randint(1, 60) for _ in range(n)]
        inp = f"{n}\n{sp(*a)}\n"
        got = run(exe, inp).strip()
        want = str(orc.distinct_count(a))
        if got != want:
            dump_failure(f"p5_1_it{it}", inp, got, want)
    print(f"p5_1 OK ({ITERS} iters)")


def stress_p5_2():
    exe = build("p5_2_sum_two_values")
    for it in range(ITERS):
        n = rng.randint(2, 60)
        a = [rng.randint(1, 50) for _ in range(n)]
        x = rng.randint(2, 100)
        inp = f"{n} {x}\n{sp(*a)}\n"
        out = run(exe, inp).split()
        if not orc.valid_two_values(a, x, out):
            dump_failure(f"p5_2_it{it}", inp, " ".join(out),
                         "oracle: " + str(orc.sum_two_exists(a, x)))
    print(f"p5_2 OK ({ITERS} iters)")


def stress_p5_3():
    exe = build("p5_3_sum_three_values")
    for it in range(ITERS):
        n = rng.randint(3, 40)  # O(n^3) oracle: keep n small
        a = [rng.randint(1, 40) for _ in range(n)]
        x = rng.randint(3, 120)
        inp = f"{n} {x}\n{sp(*a)}\n"
        out = run(exe, inp).split()
        if not orc.valid_three_values(a, x, out):
            dump_failure(f"p5_3_it{it}", inp, " ".join(out),
                         "oracle: " + str(orc.sum_three_exists(a, x)))
    print(f"p5_3 OK ({ITERS} iters)")


def stress_p5_4():
    exe = build("p5_4_sum_four_values")
    for it in range(ITERS):
        n = rng.randint(4, 15)  # O(n^4) oracle: keep n small
        a = [rng.randint(1, 30) for _ in range(n)]
        x = rng.randint(4, 110)
        inp = f"{n} {x}\n{sp(*a)}\n"
        out = run(exe, inp).split()
        if not orc.valid_four_values(a, x, out):
            dump_failure(f"p5_4_it{it}", inp, " ".join(out),
                         "oracle: " + str(orc.sum_four_exists(a, x)))
    print(f"p5_4 OK ({ITERS} iters)")


def stress_p5_5():
    exe = build("p5_5_nested_ranges_check")
    for it in range(ITERS):
        n = rng.randint(1, 60)
        rs, seen = [], set()
        while len(rs) < n:
            x = rng.randint(1, 40)
            y = x + rng.randint(1, 25)
            if (x, y) not in seen:
                seen.add((x, y))
                rs.append((x, y))
        inp = str(n) + "\n" + "\n".join(sp(x, y) for x, y in rs) + "\n"
        oc, ol = orc.nested_check(rs)
        want = sp(*oc) + "\n" + sp(*ol)
        got = run(exe, inp).strip()
        if got != want:
            dump_failure(f"p5_5_it{it}", inp, got, want)
    print(f"p5_5 OK ({ITERS} iters)")


def stress_p5_6():
    exe = build("p5_6_nested_ranges_count")
    for it in range(ITERS):
        n = rng.randint(1, 60)
        rs, seen = [], set()
        while len(rs) < n:
            x = rng.randint(1, 40)
            y = x + rng.randint(1, 25)
            if (x, y) not in seen:
                seen.add((x, y))
                rs.append((x, y))
        inp = str(n) + "\n" + "\n".join(sp(x, y) for x, y in rs) + "\n"
        cc, cl = orc.nested_count(rs)
        want = sp(*cc) + "\n" + sp(*cl)
        got = run(exe, inp).strip()
        if got != want:
            dump_failure(f"p5_6_it{it}", inp, got, want)
    print(f"p5_6 OK ({ITERS} iters)")


def stress_p5_7():
    exe = build("p5_7_array_division")
    for it in range(ITERS):
        n = rng.randint(1, 30)  # O(n^2 k) DP oracle
        k = rng.randint(1, n)
        a = [rng.randint(1, 40) for _ in range(n)]
        inp = f"{n} {k}\n{sp(*a)}\n"
        got = run(exe, inp).strip()
        want = str(orc.array_division_dp(a, k))
        if got != want:
            dump_failure(f"p5_7_it{it}", inp, got, want)
    print(f"p5_7 OK ({ITERS} iters)")


def stress_p5_8():
    exe = build("p5_8_traffic_lights")
    for it in range(ITERS):
        x = rng.randint(5, 300)
        n = rng.randint(1, min(60, x - 1))
        poss = rng.sample(range(1, x), n)
        inp = f"{x} {n}\n{sp(*poss)}\n"
        got = run(exe, inp).strip()
        want = sp(*orc.traffic_lights_recompute(x, poss))
        if got != want:
            dump_failure(f"p5_8_it{it}", inp, got, want)
    print(f"p5_8 OK ({ITERS} iters)")


def stress_p5_9():
    exe = build("p5_9_room_allocation")
    for it in range(ITERS):
        n = rng.randint(1, 60)
        cs = []
        for _ in range(n):
            a = rng.randint(1, 50)
            b = a + rng.randint(0, 25)
            cs.append((a, b))
        inp = str(n) + "\n" + "\n".join(sp(a, b) for a, b in cs) + "\n"
        out = run(exe, inp).split()
        k = int(out[0])
        assign = [int(t) for t in out[1:1 + n]]
        if not orc.valid_room_allocation(cs, k, assign):
            dump_failure(f"p5_9_it{it}", inp, " ".join(out),
                         f"oracle min rooms = {orc.room_min_rooms(cs)}")
    print(f"p5_9 OK ({ITERS} iters)")


def stress_p5_10():
    exe = build("p5_10_josephus_two")
    for it in range(ITERS):
        n = rng.randint(1, 400)  # O(n^2) literal-simulation oracle
        k = rng.randint(0, 1000)
        inp = f"{n} {k}\n"
        got = run(exe, inp).strip()
        want = sp(*orc.josephus_order(n, k))
        if got != want:
            dump_failure(f"p5_10_it{it}", inp, got, want)
    print(f"p5_10 OK ({ITERS} iters)")


if __name__ == "__main__":
    stress_p5_1()
    stress_p5_2()
    stress_p5_3()
    stress_p5_4()
    stress_p5_5()
    stress_p5_6()
    stress_p5_7()
    stress_p5_8()
    stress_p5_9()
    stress_p5_10()
    print("ALL CITED STRESS PASSED")
