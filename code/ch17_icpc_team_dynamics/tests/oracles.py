#!/usr/bin/env python3
"""Independent oracles for the Ch. 17 harness — Python mechanisms that
share no code with the C++ program (the book's stress-test discipline).

penalty_replay : the C++ makes ONE chronological pass, remembering each
                 problem's first-AC minute and counting WAs only while no
                 AC has arrived.  The oracle does it the other way: group
                 every submission by problem WITHOUT relying on the
                 chronological order, take the first AC as min() over AC
                 minutes, and count WAs by filtering minutes strictly
                 below it.  Two different mechanisms over the same rule.
"""
from collections import defaultdict


def penalty_replay(log):
    """log: list of (problem_char, minute, verdict) in any order.
    Returns (lines, solved, penalty) where lines is a list of
    (char, t, w, pen) tuples in alphabetical order."""
    acs = defaultdict(list)
    was = defaultdict(list)
    for x, m, v in log:
        (acs if v == "AC" else was)[x].append(m)
    lines = []
    solved = 0
    penalty = 0
    for x in sorted(acs):
        t = min(acs[x])
        w = sum(1 for m in was[x] if m < t)
        pen = t + 20 * w
        lines.append((x, t, w, pen))
        solved += 1
        penalty += pen
    return lines, solved, penalty


def format_replay(log):
    """Render penalty_replay's result exactly as the C++ prints it."""
    lines, solved, penalty = penalty_replay(log)
    out = [f"{x} {t} {w} {pen}" for x, t, w, pen in lines]
    out.append(f"solved: {solved}")
    out.append(f"penalty: {penalty}")
    return "\n".join(out) + ("\n" if out else "")
