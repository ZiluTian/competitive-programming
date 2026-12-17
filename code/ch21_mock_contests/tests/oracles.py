#!/usr/bin/env python3
"""Independent oracles for the Ch. 21 harness — Python mechanisms that
share no code with the C++ program (the book's stress-test discipline).

team_line   : the C++ makes one chronological pass per team with
              first-AC/wa-before arrays and adds the WA charges in a
              second sweep.  The oracle groups each team's submissions
              by problem WITHOUT the chronological pass (dict of lists,
              first AC = min() over AC minutes, WAs counted by a
              strict-below filter) — the Ch. 17 oracle's mechanism,
              reused here because the per-team rule is Ch. 17's rule.

dense_rank  : the C++ sorts by the tie-break chain and walks the sorted
              order, incrementing the rank when the 3-key tuple
              changes.  The oracle ranks the other way, DENSE: for
              each team, count the DISTINCT strictly-better stat
              tuples (a set comprehension — no sort, no walk) — rank =
              1 + that count.  Distinct-tuple counting is what makes
              it DENSE (competition ranking would count better TEAMS
              and skip ranks; the difference is pinned by the
              dense_rank fixture, where B and C tie and A must get
              rank 2, not 3).  Letter order is applied only to break
              the final display tie.
"""
from collections import defaultdict


def team_line(subs):
    """subs: list of (problem_char, minute, verdict) for ONE team.
    Returns (solved, penalty, total_subs)."""
    acs = defaultdict(list)
    was = defaultdict(list)
    for p, m, v in subs:
        (acs if v == "AC" else was)[p].append(m)
    solved = 0
    penalty = 0
    for p in acs:
        t = min(acs[p])
        w = sum(1 for m in was[p] if m < t)
        solved += 1
        penalty += t + 20 * w
    return solved, penalty, len(subs)


def standings(teams):
    """teams: list of (letter, subs) — subs as above.
    Returns the full output text exactly as the C++ prints it."""
    stats = []
    for letter, subs in teams:
        s, pen, k = team_line(subs)
        stats.append((letter, s, pen, k))
    # O(t^2) DENSE ranking: rank = 1 + count of DISTINCT strictly
    # better stat tuples (better = higher solved, or equal solved and
    # lower penalty, or equal both and fewer subs; letter does NOT
    # affect rank; distinct tuples, so ties never skip a rank)
    lines = []
    order = sorted(stats, key=lambda r: (-r[1], r[2], r[3], r[0]))
    ranks = {}
    for letter, s, pen, k in stats:
        better_tuples = {
            (s2, p2, k2) for l2, s2, p2, k2 in stats
            if (s2, -p2, -k2) > (s, -pen, -k)}
        ranks[letter] = 1 + len(better_tuples)
    for letter, s, pen, k in order:
        lines.append(f"{ranks[letter]} {letter} solved:{s} "
                     f"penalty:{pen} subs:{k}")
    return "\n".join(lines) + ("\n" if lines else "")


def parse_standings_in(inp):
    """Parse the input format: t, then per team 'LETTER K' + K lines
    'PROBLEM MINUTE VERDICT'.  Returns list of (letter, subs)."""
    toks = inp.split()
    t = int(toks[0])
    i = 1
    teams = []
    for _ in range(t):
        letter = toks[i]
        k = int(toks[i + 1])
        i += 2
        subs = []
        for _ in range(k):
            subs.append((toks[i], int(toks[i + 1]), toks[i + 2]))
            i += 3
        teams.append((letter, subs))
    return teams
