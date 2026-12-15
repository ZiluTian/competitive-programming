#!/usr/bin/env python3
"""Stress test: P9.4 Chessboard and Queens (CSES 1624) vs exhaustive
column-permutation enumeration.

The board is fixed 8x8, so the official solution space is 8! = 40320
column placements — small enough for a literal enumeration oracle.
Random boards (various block densities), plus the empty board (92) and
structured blocked rows/columns.
"""
import random
import sys
from itertools import permutations

from stress_lib import build, run, dump_failure


def chess_count(board):
    """All 8! column permutations, filtered by free squares + diagonals."""
    free = [[board[r][c] == "." for c in range(8)] for r in range(8)]
    cnt = 0
    for perm in permutations(range(8)):
        if not all(free[r][perm[r]] for r in range(8)):
            continue
        d1, d2, bad = set(), set(), False
        for r in range(8):
            c = perm[r]
            if (r - c) in d1 or (r + c) in d2:
                bad = True
                break
            d1.add(r - c)
            d2.add(r + c)
        if not bad:
            cnt += 1
    return cnt


def main():
    exe = build("p9_4_chessboard_queens")
    rng = random.Random(1624)

    boards = []
    boards.append([["."] * 8 for _ in range(8)])                  # empty -> 92
    boards.append([["*"] * 8] + [["."] * 8 for _ in range(7)])    # first row blocked
    boards.append([["." for _ in range(8)] for _ in range(8)])    # same as empty
    for density in (0.05, 0.1, 0.2, 0.35):
        boards.append([["*" if rng.random() < density else "."
                        for _ in range(8)] for _ in range(8)])
    for _ in range(6):  # exactly a few blocked squares
        b = [["."] * 8 for _ in range(8)]
        for _ in range(rng.randint(1, 5)):
            b[rng.randrange(8)][rng.randrange(8)] = "*"
        boards.append(b)

    for board in boards:
        rows = ["".join(row) for row in board]
        inp = "\n".join(rows) + "\n"
        got = run(exe, inp).strip()
        want = str(chess_count(board))
        if got != want:
            dump_failure("chessboard", inp, got, want)
    print(f"chessboard ok: {len(boards)} boards vs 8! enumeration")


if __name__ == "__main__":
    main()