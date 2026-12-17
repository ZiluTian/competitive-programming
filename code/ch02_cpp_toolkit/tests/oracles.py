#!/usr/bin/env python3
"""Independent oracles for the Ch. 2 harness.

Every oracle here recomputes an answer from a DIFFERENT mechanism than the
C++ solution it checks (Chapter 2's whole point is that the implementation
and the check share no assumptions):
  - read-until-EOF stats: Python builtin len/sum/max/min over the list
  - frequency counter:     collections.Counter + max over (count, -value)
  - overflow tripwire:     Python's arbitrary-precision ints + range test
  - heap top-k:            plain sort with key (-score, name)
  - bitset algebra:        Python set operations
  - bracket balance:       adjacent-pair STRIPPING + interval containment
                           (the C++ uses an opener stack; stripping never
                           touches a stack)
The three reference components and the template smoke test are fixed
demos: their fixtures are hand-derived line by line in make_fixtures.py
and cross-checked against Python arithmetic where a number appears.

No oracle here imports anything from the C++ side; they are pure Python.
"""
from collections import Counter

LL_MIN = -(2**63)
LL_MAX = 2**63 - 1


def eof_stats(vals):
    """OP 2.1: (count, sum, max, min) — sentinels-free builtins."""
    return (len(vals), sum(vals), max(vals), min(vals))


def freq_best(vals):
    """OP 2.2: most frequent value, ties -> SMALLEST value.
    max() over (count, -value) picks the largest count, breaking ties
    toward the largest -value == smallest value."""
    c = Counter(vals)
    value, count = max(c.items(), key=lambda kv: (kv[1], -kv[0]))
    return value, count


def tripwire(a, b, c):
    """OP 2.3: exact value of a*b + c (Python ints never overflow) and
    whether it lies in the signed-64 range.  Returns the full output line."""
    v = a * b + c
    fits = LL_MIN <= v <= LL_MAX
    return f"{v} {'FITS' if fits else 'OVERFLOWS'}"


def topk(recs, k):
    """OP 2.4: recs = [(name, score)]; top k by score DESC, name ASC.
    Plain sort — no heap anywhere."""
    ordered = sorted(recs, key=lambda r: (-r[1], r[0]))[:k]
    return "\n".join(f"{name} {score}" for name, score in ordered)


def bitset_answer(op, sets, args):
    """OP 2.5: one query against a list of Python sets.  args are the
    indices/values after the op name."""
    if op == "cnt":
        return str(len(sets[args[0]]))
    if op == "inter":
        return str(len(sets[args[0]] & sets[args[1]]))
    if op == "uni":
        return str(len(sets[args[0]] | sets[args[1]]))
    if op == "diff":
        return str(len(sets[args[0]] - sets[args[1]]))
    if op == "test":
        return "1" if args[1] in sets[args[0]] else "0"
    raise ValueError(f"unknown op {op!r}")


def bracket_balance(s):
    """OP 2.6: 'YES <max nesting depth>' or 'NO' — by STRIPPING, not a
    stack.  Repeatedly delete adjacent matched pairs until a fixpoint;
    if anything remains, unbalanced.  Depth of a pair = 1 + the number of
    pairs whose ORIGINAL interval strictly contains it (in a balanced
    string, intervals are nested-or-disjoint, so containment == being an
    ancestor on the stack)."""
    opener_for = {")": "(", "]": "[", "}": "{"}
    chars = list(s)
    pos = list(range(len(s)))
    pairs = []  # (orig_index_of_opener, orig_index_of_closer)
    changed = True
    while changed:
        changed = False
        for p in range(len(chars) - 1):
            if (chars[p] in "([{" and chars[p + 1] in ")]}"
                    and opener_for[chars[p + 1]] == chars[p]):
                pairs.append((pos[p], pos[p + 1]))
                del chars[p:p + 2]
                del pos[p:p + 2]
                changed = True
                break
    if chars:
        return "NO"
    depth = 0
    for i, j in pairs:
        ancestors = sum(1 for a, b in pairs if a < i and j < b)
        depth = max(depth, 1 + ancestors)
    return f"YES {depth}"