#!/usr/bin/env python3
"""Stress test: P9.7 Monsters (CSES 1194) vs its validity checker.

Random small labyrinth grids (walls, monsters, optional zero-monster
maps, A anywhere including the boundary — the checker decides
escapability independently via its own multi-source BFS + escape BFS).
The solution's output must always be accepted: either "NO" exactly when
no escape exists, or a YES witness that stays inside the grid, never
enters a cell a monster can hold at that time, and ends on a boundary.
"""
import os
import random
import subprocess
import sys
import tempfile

from stress_lib import ROOT, build, run, dump_failure

ITERS = int(sys.argv[1]) if len(sys.argv) > 1 else 300


def check_with(name, inp, out):
    with tempfile.NamedTemporaryFile("w", suffix=".in", delete=False) as f:
        f.write(inp)
        path = f.name
    try:
        r = subprocess.run(
            ["python3", os.path.join(ROOT, "tests", f"{name}.check.py"), path, "-"],
            input=out, capture_output=True, text=True, timeout=60)
    finally:
        os.unlink(path)
    if r.returncode != 0:
        return (r.stderr or r.stdout).strip() or f"exit {r.returncode}"
    return None


def random_grid(rng):
    n = rng.randint(2, 6)
    m = rng.randint(2, 6)
    monsters = 0 if rng.random() < 0.15 else rng.randint(0, 3)
    cells = []
    for _ in range(n * m):
        r = rng.random()
        if r < 0.22:
            cells.append("#")
        elif r < 0.22 + 0.12 * (1 if monsters else 0):
            cells.append("M")
            monsters -= 1
        else:
            cells.append(".")
    # place A on a non-wall cell (boundary sometimes — legal input)
    free = [i for i, ch in enumerate(cells) if ch != "#"]
    if not free:
        return None
    cells[rng.choice(free)] = "A"
    grid = ["".join(cells[i * m:(i + 1) * m]) for i in range(n)]
    return f"{n} {m}\n" + "\n".join(grid) + "\n"


def main():
    exe = build("p9_7_monsters")
    rng = random.Random(1194)
    done = 0
    while done < ITERS:
        inp = random_grid(rng)
        if inp is None:
            continue
        out = run(exe, inp)
        err = check_with("p9_7_monsters", inp, out)
        if err:
            dump_failure("monsters", inp, err, "checker accepted")
        done += 1
    print(f"monsters ok: {ITERS} random grids pass the checker")


if __name__ == "__main__":
    main()