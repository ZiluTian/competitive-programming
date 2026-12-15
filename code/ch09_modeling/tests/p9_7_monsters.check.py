#!/usr/bin/env python3
"""Validity checker for p9_7_monsters (CSES 1194 "Monsters").

Official judge accepts ANY valid escape path (and the monsters know the
path in advance — they act as an adversarial field).  We verify:

  1. Compute the monster earliest-arrival field mt with a multi-source
     BFS ("may take one step" = monsters may also wait, so a cell is
     holdable from mt onward; cells no monster can reach are safe at
     every time and get +infinity).
  2. If your own BFS (entering a cell at time t requires mt > t) finds
     no escape, the output must be "NO".
  3. Otherwise the output is YES, a length L, and a move string over
     {U, D, L, R}: simulating from A must stay inside the grid, never
     enter a wall, satisfy mt[cell] > t at every step t, end on a
     boundary square, and have L <= n*m.

Usage: python3 p9_7_monsters.check.py <input-file> <- reads stdout>
Exit 0 = valid, nonzero = invalid.
"""
import sys
from collections import deque

MOVES = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}
INF = 10**9


def main():
    inf, outf = sys.argv[1], sys.argv[2]
    data = open(inf).read().split()
    p = 0
    n = int(data[p]); p += 1
    m = int(data[p]); p += 1
    grid = []
    for _ in range(n):
        grid.append(data[p]); p += 1

    start = None
    q = deque()
    mt = [[INF] * m for _ in range(n)]
    for i in range(n):
        for j in range(m):
            if grid[i][j] == "A":
                start = (i, j)
            elif grid[i][j] == "M":
                mt[i][j] = 0
                q.append((i, j))
    while q:
        r, c = q.popleft()
        for dr, dc in MOVES.values():
            nr, nc = r + dr, c + dc
            if 0 <= nr < n and 0 <= nc < m and grid[nr][nc] != "#" \
                    and mt[nr][nc] == INF:
                mt[nr][nc] = mt[r][c] + 1
                q.append((nr, nc))

    def on_boundary(r, c):
        return r == 0 or r == n - 1 or c == 0 or c == m - 1

    # own escape BFS (waiting never helps: mt is monotone)
    escapable = on_boundary(*start)
    if not escapable:
        seen = [[False] * m for _ in range(n)]
        seen[start[0]][start[1]] = True
        dq = deque([(start[0], start[1], 0)])
        while dq and not escapable:
            r, c, t = dq.popleft()
            for dr, dc in MOVES.values():
                nr, nc = r + dr, c + dc
                if not (0 <= nr < n and 0 <= nc < m) or grid[nr][nc] == "#" \
                        or seen[nr][nc] or mt[nr][nc] <= t + 1:
                    continue
                seen[nr][nc] = True
                if on_boundary(nr, nc):
                    escapable = True
                    break
                dq.append((nr, nc, t + 1))

    raw = sys.stdin.read() if outf == "-" else open(outf).read()
    tokens = raw.split()

    if not escapable:
        if tokens != ["NO"]:
            sys.exit(f"no escape exists, expected NO, got {raw!r}")
        return

    if len(tokens) < 2 or tokens[0] != "YES":
        sys.exit(f"an escape exists, but output is {raw!r}")
    try:
        length = int(tokens[1])
    except ValueError:
        sys.exit(f"length is not an integer: {tokens[1]!r}")
    moves = tokens[2] if len(tokens) > 2 else ""
    if length != len(moves) or any(ch not in MOVES for ch in moves):
        sys.exit(f"move string {moves!r} does not match length {length}")
    if length > n * m:
        sys.exit(f"path length {length} exceeds n*m = {n * m}")

    r, c = start
    for t, ch in enumerate(moves, 1):
        dr, dc = MOVES[ch]
        r, c = r + dr, c + dc
        if not (0 <= r < n and 0 <= c < m) or grid[r][c] == "#":
            sys.exit(f"move {ch} at time {t} leaves the corridor")
        if mt[r][c] <= t:
            sys.exit(f"a monster can stand on ({r}, {c}) at time {t}")
    if not on_boundary(r, c):
        sys.exit(f"path ends at ({r}, {c}), not on a boundary square")


if __name__ == "__main__":
    main()