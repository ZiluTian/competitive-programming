#!/usr/bin/env python3
"""Stress test: the three reference implementations.

grid_bfs_implicit:  random grids; the printed distance must equal an
                    independent BFS, and the printed move string must
                    simulate to a real shortest path (in bounds, no
                    walls, ends at T, length == distance).
time_field:         random grids; the printed monster earliest-arrival
                    field must equal an independent multi-source BFS.
rank_displacement:  random arrays with duplicates; line 1 (displacements)
                    must match independently computed stable-sort target
                    positions, line 2 (the answer) must equal the
                    literal bubble-sort round count.
"""
import random
import sys
from collections import deque

from stress_lib import build, run, dump_failure

ITERS = int(sys.argv[1]) if len(sys.argv) > 1 else 300

MOVES = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}


def grid_bfs_dist(n, m, grid):
    sr = sc = tr = tc = None
    for i in range(n):
        for j in range(m):
            if grid[i][j] == "S":
                sr, sc = i, j
            if grid[i][j] == "T":
                tr, tc = i, j
    dist = [[-1] * m for _ in range(n)]
    dist[sr][sc] = 0
    q = deque([(sr, sc)])
    while q:
        r, c = q.popleft()
        for dr, dc in MOVES.values():
            nr, nc = r + dr, c + dc
            if 0 <= nr < n and 0 <= nc < m and grid[nr][nc] != "#" \
                    and dist[nr][nc] == -1:
                dist[nr][nc] = dist[r][c] + 1
                q.append((nr, nc))
    return dist[tr][tc]


def time_field_of(n, m, grid):
    q = deque()
    mt = [[None] * m for _ in range(n)]
    for i in range(n):
        for j in range(m):
            if grid[i][j] == "M":
                mt[i][j] = 0
                q.append((i, j))
    while q:
        r, c = q.popleft()
        for dr, dc in MOVES.values():
            nr, nc = r + dr, c + dc
            if 0 <= nr < n and 0 <= nc < m and grid[nr][nc] != "#" \
                    and mt[nr][nc] is None:
                mt[nr][nc] = mt[r][c] + 1
                q.append((nr, nc))
    return [[-1 if v is None else v for v in row] for row in mt]


def stable_targets(x):
    order = sorted(range(len(x)), key=lambda i: (x[i], i))
    tgt = [0] * len(x)
    for rank, i in enumerate(order):
        tgt[i] = rank
    return [i - tgt[i] for i in range(len(x))]


def bubble_sim(x):
    x = list(x)
    r = 0
    while True:
        swapped = False
        for i in range(len(x) - 1):
            if x[i] > x[i + 1]:
                x[i], x[i + 1] = x[i + 1], x[i]
                swapped = True
        if not swapped:
            return r
        r += 1


def main():
    rng = random.Random(9091)

    # grid_bfs_implicit
    exe = build("grid_bfs_implicit")
    for _ in range(ITERS):
        n, m = rng.randint(1, 6), rng.randint(1, 6)
        cells = ["#" if rng.random() < 0.25 else "." for _ in range(n * m)]
        free = [i for i, ch in enumerate(cells) if ch == "."]
        if len(free) < 2:
            continue
        si, ti = rng.sample(free, 2)
        cells[si], cells[ti] = "S", "T"
        grid = ["".join(cells[i * m:(i + 1) * m]) for i in range(n)]
        inp = f"{n} {m}\n" + "\n".join(grid) + "\n"
        out = run(exe, inp).split("\n")
        d_prog = int(out[0])
        path = out[1] if len(out) > 1 else ""
        d_or = grid_bfs_dist(n, m, grid)
        if d_prog != d_or:
            dump_failure("grid_dist", inp, str(d_prog), str(d_or))
        if d_or == -1:
            continue
        # simulate the move string
        r, c = next((i, j) for i in range(n) for j in range(m)
                    if grid[i][j] == "S")
        if len(path) != d_or:
            dump_failure("grid_path_len", inp, path, f"length {d_or}")
        for ch in path:
            dr, dc = MOVES[ch]
            r, c = r + dr, c + dc
            if not (0 <= r < n and 0 <= c < m) or grid[r][c] == "#":
                dump_failure("grid_path_valid", inp, path, "left grid / wall")
        if grid[r][c] != "T":
            dump_failure("grid_path_end", inp, path, "does not end at T")
    print(f"grid_bfs_implicit ok: distance + path validity, {ITERS} grids")

    # time_field
    exe = build("time_field")
    for _ in range(ITERS):
        n, m = rng.randint(1, 6), rng.randint(1, 6)
        cells = []
        for _ in range(n * m):
            r = rng.random()
            cells.append("#" if r < 0.25 else ("M" if r < 0.45 else "."))
        if "M" not in cells:
            cells[rng.randrange(n * m)] = "M"
        grid = ["".join(cells[i * m:(i + 1) * m]) for i in range(n)]
        inp = f"{n} {m}\n" + "\n".join(grid) + "\n"
        got = run(exe, inp).split()
        want = [str(v) for row in time_field_of(n, m, grid) for v in row]
        if got != want:
            dump_failure("time_field", inp, " ".join(got), " ".join(want))
    print(f"time_field ok: {ITERS} grids vs independent multi-source BFS")

    # rank_displacement
    exe = build("rank_displacement")
    for _ in range(ITERS):
        n = rng.randint(1, 30)
        x = [rng.randint(1, 12) for _ in range(n)]
        inp = f"{n}\n" + " ".join(map(str, x)) + "\n"
        out = run(exe, inp).strip().split("\n")
        want_disp = " ".join(map(str, stable_targets(x)))
        if out[0].strip() != want_disp:
            dump_failure("rank_disp", inp, out[0], want_disp)
        if out[1].strip() != str(bubble_sim(x)):
            dump_failure("rank_ans", inp, out[1], str(bubble_sim(x)))
    print(f"rank_displacement ok: {ITERS} arrays vs stable targets + simulation")


if __name__ == "__main__":
    main()