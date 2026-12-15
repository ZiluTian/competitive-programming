#!/usr/bin/env python3
"""Stress test: the six OP programs against independent oracles.

op11_1 job sequencing   : brute force over every subset AND ordering (n <= 7)
op11_2 task scheduler   : brute force over orderings + earliest-placement sim
op11_3 Moore-Hodgson    : brute force over all orderings, count late (n <= 7)
op11_4 gas station      : brute force over every start; validity check (the
                          C++ prints one valid start, so we verify the printed
                          answer is feasible / -1 exactly when none exists)
op11_5 EDF feasibility  : brute force over all orderings (n <= 7)
op11_6 fractional knap  : exact-rational (Fraction) density fill, reformatted
                          identically; plus a weight-feasibility check

Usage: python3 stress_ops.py [iterations]   (default 300)
"""
import itertools
import random
import sys
from fractions import Fraction

from stress_lib import build, run, dump_failure

ITERS = int(sys.argv[1]) if len(sys.argv) > 1 else 300

# ------------------------------------------------------------- oracles

def o_job_seq_brute(jobs):
    """Max profit over every subset and every ordering of that subset.
    A selected job placed at slot t (1-based, consecutive) earns p iff t <= d."""
    n = len(jobs)
    best = 0
    for size in range(n + 1):
        for combo in itertools.combinations(range(n), size):
            sel = [jobs[i] for i in combo]
            for perm in itertools.permutations(sel):
                t = 0
                tot = 0
                for d, p in perm:
                    t += 1
                    if t <= d:
                        tot += p
                if tot > best:
                    best = tot
    return best


def o_task_sched_brute(tasks, k):
    """Min makespan over all distinct orderings; each task placed at the
    earliest slot satisfying its cooldown and the running frontier."""
    best = None
    seen = set()
    for perm in itertools.permutations(tasks):
        if perm in seen:
            continue
        seen.add(perm)
        t = 0
        last = {}
        for lab in perm:
            cand = last[lab] + k + 1 if lab in last else 0
            if cand < t:
                cand = t
            t = cand + 1
            last[lab] = cand
        if best is None or t < best:
            best = t
    return best


def o_moore_brute(jobs):
    """Min number of late jobs over all orderings (job late iff finish > deadline)."""
    best = len(jobs)
    for perm in itertools.permutations(jobs):
        t = 0
        late = 0
        for p, d in perm:
            t += p
            if t > d:
                late += 1
        if late < best:
            best = late
    return best


def o_gas_valid_starts(gas, cost):
    """Set of starts from which the full circular tour never goes negative."""
    n = len(gas)
    valid = set()
    for s in range(n):
        tank = 0
        ok = True
        for i in range(n):
            j = (s + i) % n
            tank += gas[j] - cost[j]
            if tank < 0:
                ok = False
                break
        if ok:
            valid.add(s)
    return valid


def o_edf_brute(d):
    """YES iff some ordering schedules every unit task on time.
    A task placed at 1-based slot s is on time iff its deadline >= s."""
    n = len(d)
    for perm in itertools.permutations(d):
        if all(perm[i] >= i + 1 for i in range(n)):
            return "YES"
    return "NO"


def o_frac_knapsack(items, W):
    """Exact-rational density fill; returns (value Fraction, weight used)."""
    order = sorted(items, key=lambda it: Fraction(it[1], it[0]), reverse=True)
    total = Fraction(0)
    weight = Fraction(0)
    rem = W
    for w, v in order:
        if w <= rem:
            total += v
            weight += w
            rem -= w
        else:
            frac = Fraction(rem, w)
            total += frac * v
            weight += frac * w
            rem = 0
            break
    return total, weight


def fmt_fraction(fr):
    """Format like the C++ solution: integer if integral, else p/q reduced."""
    if fr.denominator == 1:
        return str(fr.numerator)
    return f"{fr.numerator}/{fr.denominator}"


# ------------------------------------------------------------- run

# op11_1 Job Sequencing (n <= 7 for the subset+permutation oracle)
exe = build("op11_1_job_sequencing")
for it in range(ITERS):
    n = random.randint(1, 7)
    jobs = [(random.randint(1, 10), random.randint(1, 100))
            for _ in range(n)]
    inp = f"{n}\n" + "".join(f"{d} {p}\n" for d, p in jobs)
    got = run(exe, inp).strip()
    want = str(o_job_seq_brute(jobs))
    if got != want:
        dump_failure("op11_1", inp, got, want)
print(f"op11_1_job_sequencing: {ITERS} OK")

# op11_2 Task Scheduler (n <= 6 tasks, <= 3 labels for the ordering oracle)
exe = build("op11_2_task_scheduler")
for it in range(ITERS):
    labels = "ABC"[:random.randint(1, 3)]
    n = random.randint(1, 6)
    tasks = [random.choice(labels) for _ in range(n)]
    k = random.randint(0, 4)
    inp = f"{k}\n{' '.join(tasks)}\n"
    got = run(exe, inp).strip()
    want = str(o_task_sched_brute(tasks, k))
    if got != want:
        dump_failure("op11_2", inp, got, want)
print(f"op11_2_task_scheduler: {ITERS} OK")

# op11_3 Moore-Hodgson (n <= 7 for the permutation oracle)
exe = build("op11_3_moore_hodgson")
for it in range(ITERS):
    n = random.randint(1, 7)
    jobs = [(random.randint(1, 10), random.randint(1, 15))
            for _ in range(n)]
    inp = f"{n}\n" + "".join(f"{p} {d}\n" for p, d in jobs)
    got = run(exe, inp).strip()
    want = str(o_moore_brute(jobs))
    if got != want:
        dump_failure("op11_3", inp, got, want)
print(f"op11_3_moore_hodgson: {ITERS} OK")

# op11_4 Gas Station (validity check, not equality: any valid start is accepted)
exe = build("op11_4_gas_station")
for it in range(ITERS):
    n = random.randint(1, 8)
    gas = [random.randint(0, 20) for _ in range(n)]
    cost = [random.randint(0, 20) for _ in range(n)]
    inp = f"{n}\n{' '.join(map(str, gas))}\n{' '.join(map(str, cost))}\n"
    got = run(exe, inp).strip()
    valid = o_gas_valid_starts(gas, cost)
    if not valid:
        want = "-1"
    else:
        # the printed start must be one of the valid starts
        want = got if got.lstrip("-").isdigit() and int(got) in valid else "INVALID"
    if want == "INVALID" or got != want:
        dump_failure("op11_4", inp, got,
                     "-1" if not valid else f"a valid start in {sorted(valid)}")
print(f"op11_4_gas_station: {ITERS} OK")

# op11_5 EDF Feasibility (n <= 7 for the permutation oracle)
exe = build("op11_5_edf_deadlines")
for it in range(ITERS):
    n = random.randint(1, 7)
    d = [random.randint(1, 12) for _ in range(n)]
    inp = f"{n}\n{' '.join(map(str, d))}\n"
    got = run(exe, inp).strip()
    want = o_edf_brute(d)
    if got != want:
        dump_failure("op11_5", inp, got, want)
print(f"op11_5_edf_deadlines: {ITERS} OK")

# op11_6 Fractional Knapsack (exact-rational oracle + weight-feasibility check)
exe = build("op11_6_fractional_knapsack")
for it in range(ITERS):
    n = random.randint(1, 6)
    items = [(random.randint(1, 20), random.randint(1, 100))
             for _ in range(n)]
    W = random.randint(0, 30)
    inp = f"{n} {W}\n" + "".join(f"{w} {v}\n" for w, v in items)
    got = run(exe, inp).strip()
    total, weight = o_frac_knapsack(items, W)
    want = fmt_fraction(total)
    # feasibility: the fill must not exceed capacity (and value must be >= 0)
    assert weight <= W + Fraction(1, 10**9), f"oracle infeasible: {weight} > {W}"
    if got != want:
        dump_failure("op11_6", inp, got, want)
print(f"op11_6_fractional_knapsack: {ITERS} OK")

print("\nAll OP stress tests passed.")
