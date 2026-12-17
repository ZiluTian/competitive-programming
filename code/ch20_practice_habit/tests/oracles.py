#!/usr/bin/env python3
"""Independent oracles for the Ch. 20 harness — Python mechanisms that
share no code with the C++ program (the book's stress-test discipline).

The C++ makes ONE chronological pass with per-technique counter state
(interval index, next-due day, graduated flag).  The oracle does it in
TWO PASSES per technique, with list-based bookkeeping:

  pass 1 — graduation scan: walk the technique's events counting OKs
           since the last reset (LEARN or REVIEW_MISSED); if the count
           reaches 5, the technique graduates at that position and the
           scan stops (graduation is absorbing — post-graduation events,
           including MISSEDs, change nothing).
  pass 2 — replay: only when pass 1 found no graduation, replay the
           whole event list keeping a LIST of review days; next-due is
           read off the list (last_ok + IV[len(ok_days)] for an OK,
           anchor + IV[0] for a LEARN/MISSED).  Pass 2 can assume at
           most 4 OKs survive, so the interval lookup is in range.

A different mechanism over the same rule: decision-then-replay with
list state, versus one incremental pass with counter state — and the
two-pass structure makes the absorbing-graduation rule explicit instead
of encoding it in a flag.

The queue is built by grouping the due techniques and sorting with an
explicit key (-overdue, letter).
"""
from collections import defaultdict

IV = [1, 3, 7, 15, 31]


def graduates(evs):
    """Pass 1: True iff the technique reaches 5 OKs since its last
    reset before the log ends (graduation is absorbing)."""
    count = 0
    for _, ev in evs:
        if ev in ("LEARN", "REVIEW_MISSED"):
            count = 0
        elif ev == "REVIEW_OK":
            count += 1
            if count >= 5:
                return True
    return False


def tech_state(evs):
    """Returns ("GRADUATED", None) or ("next", due_day)."""
    if graduates(evs):
        return ("GRADUATED", None)
    ok_days = []
    due = None
    for day, ev in evs:
        if ev == "REVIEW_OK":
            ok_days.append(day)
            due = day + IV[len(ok_days)]   # len <= 4: no graduation
        else:                              # LEARN or REVIEW_MISSED
            ok_days = []
            due = day + IV[0]
    return ("next", due)


def schedule(log, D):
    """log: list of (letter, day, event) in chronological order.
    Returns the full output text exactly as the C++ prints it."""
    by_tech = defaultdict(list)
    for x, day, ev in log:
        by_tech[x].append((day, ev))
    states = {x: tech_state(evs) for x, evs in by_tech.items()}
    lines = []
    queue = []
    for x in sorted(states):
        kind, due = states[x]
        if kind == "GRADUATED":
            lines.append(f"{x} GRADUATED -")
        elif due <= D:
            over = D - due
            lines.append(f"{x} next:{due} overdue:{over}")
            queue.append((x, over))
        else:
            lines.append(f"{x} next:{due} overdue:-")
    queue.sort(key=lambda t: (-t[1], t[0]))
    lines.append(f"queue: {len(queue)}")
    for x, over in queue:
        lines.append(f"{x} {over}")
    return "\n".join(lines) + ("\n" if lines else "")


def parse_log(inp):
    toks = inp.split()
    m, D = int(toks[0]), int(toks[1])
    log = []
    i = 2
    for _ in range(m):
        log.append((toks[i], int(toks[i + 1]), toks[i + 2]))
        i += 3
    return log, D
