#!/usr/bin/env python3
"""Validity checker for p7_4_labyrinth (CSES 1193 "Labyrinth").

Official judge accepts ANY shortest path (the official example's
LDDRRRRRU is one of several optimal routes through the same corridor);
we verify with an independent BFS oracle:

  1. If B is unreachable from A, the output must be exactly "NO".
  2. Otherwise: line 1 == "YES", line 2 == BFS distance, line 3 is a
     string over {U, D, L, R} of exactly that length which, simulated
     from A, stays inside the grid, never enters a wall, and ends at B.

Usage: python3 p7_4_labyrinth.check.py <input-file> <- reads stdout>
Exit 0 = valid, nonzero = invalid.
"""
import sys
from collections import deque

MOVES = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}


def main():
    inf, outf = sys.argv[1], sys.argv[2]
    data = open(inf).read().split()
    p = 0
    n = int(data[p]); p += 1
    m = int(data[p]); p += 1
    grid = []
    for _ in range(n):
        grid.append(data[p]); p += 1

    start = end = None
    for i in range(n):
        for j in range(m):
            if grid[i][j] == "A":
                start = (i, j)
            elif grid[i][j] == "B":
                end = (i, j)

    # Oracle: BFS distance from A.
    dist = [[-1] * m for _ in range(n)]
    dist[start[0]][start[1]] = 0
    dq = deque([start])
    while dq:
        r, c = dq.popleft()
        for dr, dc in MOVES.values():
            nr, nc = r + dr, c + dc
            if 0 <= nr < n and 0 <= nc < m and grid[nr][nc] != "#" \
                    and dist[nr][nc] == -1:
                dist[nr][nc] = dist[r][c] + 1
                dq.append((nr, nc))

    raw = sys.stdin.read() if outf == "-" else open(outf).read()
    lines = [l for l in raw.splitlines() if l.strip()]

    if dist[end[0]][end[1]] == -1:
        if not lines or lines[0].strip() != "NO":
            sys.exit(f"B unreachable from A, expected NO, got {raw!r}")
        return

    if len(lines) < 3:
        sys.exit(f"expected YES + length + moves, got {raw!r}")
    if lines[0].strip() != "YES":
        sys.exit(f"expected YES, got {lines[0]!r}")
    try:
        length = int(lines[1])
    except ValueError:
        sys.exit(f"length is not an integer: {lines[1]!r}")
    if length != dist[end[0]][end[1]]:
        sys.exit(f"length={length}, but the shortest path has "
                 f"{dist[end[0]][end[1]]} moves")
    moves = lines[2].strip()
    if len(moves) != length or any(ch not in MOVES for ch in moves):
        sys.exit(f"move string {moves!r} is malformed")

    r, c = start
    for ch in moves:
        dr, dc = MOVES[ch]
        r, c = r + dr, c + dc
        if not (0 <= r < n and 0 <= c < m) or grid[r][c] == "#":
            sys.exit(f"move {ch} from ({r - dr}, {c - dc}) leaves the corridor")
    if (r, c) != end:
        sys.exit(f"path ends at ({r}, {c}), not at B {end}")


if __name__ == "__main__":
    main()