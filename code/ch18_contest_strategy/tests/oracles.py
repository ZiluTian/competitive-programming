#!/usr/bin/env python3
"""Independent oracles for the Ch. 18 harness — Python mechanisms that
share no code with the C++ program (the book's stress-test discipline).

prefix_plan   : the C++ makes ONE linear scan over the sorted order,
                marking ATTEMPT while cum <= T.  The oracle sorts the
                same way but then BINARY-SEARCHES the prefix-sum array
                for the largest prefix <= T (a different mechanism — and
                the same binary search Ch. 5 teaches), then renders the
                lines from the prefix sums.
brute_max_count: the optimality claim itself, verified by enumeration:
                for small n, the maximum number of problems whose total
                cost fits in T is found by enumerating every subset size
                (combinations) — no greedy involved.  If no k-set fits,
                no (k+1)-set fits (costs are positive), so the search
                stops at the first failure.
"""
from itertools import combinations


def prefix_plan(problems, T):
    """problems: list of (id, cost) in INPUT order.
    Returns (lines, plan, slack) exactly as the C++ prints it."""
    order = sorted(range(len(problems)), key=lambda i: (problems[i][1], i))
    pref = []
    s = 0
    for i in order:
        s += problems[i][1]
        pref.append(s)
    # binary search: largest k with pref[k-1] <= T
    lo, hi, k = 0, len(pref), 0
    while lo < hi:
        mid = (lo + hi) // 2
        if pref[mid] <= T:
            k = mid + 1
            lo = mid + 1
        else:
            hi = mid
    lines = []
    for pos, i in enumerate(order):
        verdict = "ATTEMPT" if pref[pos] <= T else "SKIP"
        lines.append(f"{problems[i][0]} {problems[i][1]} {pref[pos]} {verdict}")
    last = pref[k - 1] if k >= 1 else 0
    return lines, k, T - last


def format_plan(problems, T):
    lines, plan, slack = prefix_plan(problems, T)
    return "\n".join(lines + [f"plan: {plan}", f"slack: {slack}"]) + "\n"


def brute_max_count(problems, T):
    """Exhaustive optimality check (small n only): the maximum subset
    size whose total cost <= T."""
    costs = [c for _, c in problems]
    for k in range(len(costs), -1, -1):
        if any(sum(combo) <= T for combo in combinations(costs, k)):
            return k
    return 0
