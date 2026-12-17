#!/usr/bin/env python3
"""Independent oracles for the Ch. 22 harness — Python mechanisms that
share no code with the C++ program (the book's stress-test discipline).

The C++ makes a per-week sweep: copy the week's counts, sort them
descending, and subtract the largest until the sum is <= L.  The oracle
does it the other way, with a MAX-HEAP:

  weeks_by_index — days are grouped into weeks by index // 7 (a different
  way of forming the weeks than the C++'s start/end loop; the trailing
  partial week falls out of the integer division naturally).

  week_rests     — for one week: push every count onto a max-heap
                   (negated values), keep popping the largest and
                   subtracting it from the running sum until the sum is
                   <= L; the number of pops is the week's minimum rests.
                   Incremental largest-extraction, versus the C++'s
                   sort-once-then-scan — a different mechanism over the
                   same exchange-argument rule.

The total is the sum of the per-week rests.
"""
import heapq


def weeks_by_index(n):
    """Group day indices into weeks of at most 7 (index // 7).
    Returns a list of weeks, each a list of day indices."""
    weeks = []
    for start in range(0, n, 7):
        weeks.append(list(range(start, min(start + 7, n))))
    return weeks


def week_rests(counts, L):
    """Minimum rests for ONE week's counts so their sum is <= L.
    Max-heap incremental extraction: pop the largest, subtract, repeat
    until the sum is <= L.  counts: list of ints (the week's daily
    session counts)."""
    heap = [-c for c in counts]
    heapq.heapify(heap)
    total = sum(counts)
    rests = 0
    while total > L and heap:
        total += heapq.heappop(heap)   # popped value is negated
        rests += 1
    return rests


def sustainable_routine(n, L, d):
    """d: list of n daily session counts.  Returns the full output text
    exactly as the C++ prints it (the minimum total rest days)."""
    total = 0
    for week in weeks_by_index(n):
        total += week_rests([d[i] for i in week], L)
    return f"{total}\n"


def parse_in(inp):
    toks = inp.split()
    n = int(toks[0])
    L = int(toks[1])
    d = [int(t) for t in toks[2:2 + n]]
    return n, L, d