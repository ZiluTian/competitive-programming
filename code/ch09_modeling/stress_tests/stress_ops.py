#!/usr/bin/env python3
"""Stress test: all eight OP programs against independent oracles.

op9_1 binary ladder   : reverse-greedy halve/subtract walk (+ bit formula)
op9_2 lit lamps       : math.isqrt + perfect-square boundaries
op9_3 expedition      : state-space BFS over (r, c, key mask)
op9_4 transfer lines  : bipartite stop/line BFS
op9_5 residue hunt    : O(n^2) subarray-sum count
op9_6 split route     : brute force over all compositions (n <= 8)
op9_7 banner reorder  : EXHAUSTIVE backtracking over every string of
                        length <= 7 over {a, b, c, d} (21844 strings),
                        plus random longer strings
op9_8 ferry schedule  : fixpoint timetable relaxation
"""
import itertools
import math
import random
import sys
from collections import Counter, deque

from stress_lib import build, run, dump_failure

ITERS = int(sys.argv[1]) if len(sys.argv) > 1 else 300

# ------------------------------------------------------------- oracles

def ladder_greedy(n):
    """Correct reverse-greedy (one op per loop turn)."""
    steps = 0
    while n > 1:
        if n % 2 == 0:
            n //= 2
        else:
            n -= 1
        steps += 1
    return steps


def expedition_bfs(grid):
    n, m = len(grid), len(grid[0])
    KEY = {"1": 1, "2": 2, "3": 4}
    DOOR = {"A": 1, "B": 2, "C": 4}
    sr = sc = tr = tc = None
    for i in range(n):
        for j in range(m):
            if grid[i][j] == "S":
                sr, sc = i, j
            if grid[i][j] == "T":
                tr, tc = i, j
    dist = {(sr, sc, 0): 0}
    q = deque([(sr, sc, 0)])
    while q:
        r, c, mask = q.popleft()
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if not (0 <= nr < n and 0 <= nc < m):
                continue
            ch = grid[nr][nc]
            if ch == "#":
                continue
            if ch in DOOR and not (mask & DOOR[ch]):
                continue
            nmask = mask | KEY.get(ch, 0)
            if (nr, nc, nmask) in dist:
                continue
            dist[(nr, nc, nmask)] = dist[(r, c, mask)] + 1
            if (nr, nc) == (tr, tc):
                return dist[(nr, nc, nmask)]
            q.append((nr, nc, nmask))
    return -1


def transfer_bfs(n, L, S, T, lines):
    if S == T:
        return 0
    adj = [[] for _ in range(n + L)]
    for i, stops in enumerate(lines):
        for s in stops:
            adj[s - 1].append(n + i)
            adj[n + i].append(s - 1)
    dist = [-1] * (n + L)
    dist[S - 1] = 0
    q = deque([S - 1])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if dist[v] == -1:
                dist[v] = dist[u] + 1
                q.append(v)
    d = dist[T - 1]
    return -1 if d == -1 else d // 2 - 1


def residue_naive(a, m):
    n = len(a)
    cnt = 0
    for i in range(n):
        s = 0
        for j in range(i, n):
            s += a[j]
            if s % m == 0:
                cnt += 1
    return cnt


def split_brute(a, k):
    n = len(a)
    best = [None]

    def rec(i, parts, cur_max):
        if best[0] is not None and cur_max >= best[0]:
            return
        if i == n:
            if parts == k and (best[0] is None or cur_max < best[0]):
                best[0] = cur_max
            return
        if parts == k:
            return
        s = 0
        for j in range(i, n):
            s += a[j]
            if best[0] is not None and s > best[0]:
                break
            rec(j + 1, parts + 1, max(cur_max, s))

    rec(0, 0, 0)
    return best[0]


def banner_brute(s):
    need = Counter(s)
    left = len(s)
    letters = sorted(need)
    out = []

    def rec(prev):
        nonlocal left
        if left == 0:
            return True
        for c in letters:
            if need[c] == 0 or c == prev:
                continue
            need[c] -= 1
            left -= 1
            out.append(c)
            if rec(c):
                return True
            out.pop()
            need[c] += 1
            left += 1
        return False

    return "".join(out) if rec(None) else None


def ferry_relax(n, flights):
    INF = float("inf")
    earliest = {v: INF for v in range(1, n + 1)}
    earliest[1] = 0
    changed = True
    while changed:
        changed = False
        for u, v, dep, arr in flights:
            if earliest[u] <= dep and arr < earliest[v]:
                earliest[v] = arr
                changed = True
    return [earliest[v] for v in range(1, n + 1)]


# ------------------------------------------------------------- helpers

def check_one(exe, name, inp, want, tag_extra=""):
    got = run(exe, inp).strip()
    if got != str(want):
        dump_failure(name + tag_extra, inp, got, str(want))


def main():
    rng = random.Random(9101)

    # op9_1 binary ladder
    exe = build("op9_1_binary_ladder")
    ks = [1, 2, 3, 4, 5, 10, 100]
    for k in range(1, 60):
        ks += [2 ** k - 1, 2 ** k, 2 ** k + 1]
    ks += [rng.randint(1, 10 ** 18) for _ in range(ITERS)]
    for k in ks:
        check_one(exe, "op9_1", f"{k}\n", ladder_greedy(k))
    print(f"op9_1 ok: {len(ks)} values (boundaries 2^k +/- 1 + random <= 10^18)")

    # op9_2 lit lamps
    exe = build("op9_2_lit_lamps")
    ks = list(range(1, 25))
    for k in range(1, 31624):
        ks += [k * k - 1, k * k, k * k + 1]
    ks += [rng.randint(1, 10 ** 9) for _ in range(ITERS)]
    for k in ks:
        check_one(exe, "op9_2", f"{k}\n", math.isqrt(k))
    print(f"op9_2 ok: {len(ks)} values (perfect-square boundaries + random)")

    # op9_3 expedition
    exe = build("op9_3_expedition")
    POOL = "#..123ABC"
    for _ in range(ITERS):
        n, m = rng.randint(2, 5), rng.randint(2, 6)
        cells = [rng.choice(POOL) for _ in range(n * m)]
        nonrock = [i for i, ch in enumerate(cells) if ch != "#"]
        if len(nonrock) < 2:
            for i in rng.sample(range(n * m), 2):
                cells[i] = "."
            nonrock = [i for i, ch in enumerate(cells) if ch != "#"]
        si, ti = rng.sample(nonrock, 2)
        cells[si], cells[ti] = "S", "T"
        grid = ["".join(cells[i * m:(i + 1) * m]) for i in range(n)]
        inp = f"{n} {m}\n" + "\n".join(grid) + "\n"
        check_one(exe, "op9_3", inp, expedition_bfs(grid))
    print(f"op9_3 ok: {ITERS} random key/door grids vs state-space BFS")

    # op9_4 transfer lines
    exe = build("op9_4_transfer_lines")
    for _ in range(ITERS):
        n = rng.randint(2, 10)
        L = rng.randint(1, 5)
        lines = []
        for _ in range(L):
            stops = sorted(rng.sample(range(1, n + 1),
                                      rng.randint(1, n)))
            lines.append(stops)
        S = rng.randint(1, n)
        T = rng.randint(1, n)
        inp = f"{n} {L} {S} {T}\n"
        for stops in lines:
            inp += f"{len(stops)} " + " ".join(map(str, stops)) + "\n"
        check_one(exe, "op9_4", inp, transfer_bfs(n, L, S, T, lines))
    print(f"op9_4 ok: {ITERS} random line systems vs bipartite BFS")

    # op9_5 residue hunt
    exe = build("op9_5_residue_hunt")
    for _ in range(ITERS):
        n = rng.randint(1, 60)
        m = rng.choice([1, 1, 2, 3, 5, 7, 13, 30, 1000])
        a = [rng.randint(0, 50) for _ in range(n)]
        inp = f"{n} {m}\n" + " ".join(map(str, a)) + "\n"
        check_one(exe, "op9_5", inp, residue_naive(a, m))
    print(f"op9_5 ok: {ITERS} arrays (m=1 and m=1000 included) vs naive count")

    # op9_6 split route
    exe = build("op9_6_split_route")
    for _ in range(ITERS):
        n = rng.randint(1, 8)
        k = rng.randint(1, n)
        a = [rng.randint(1, 9) for _ in range(n)]
        inp = f"{n} {k}\n" + " ".join(map(str, a)) + "\n"
        check_one(exe, "op9_6", inp, split_brute(a, k))
    print(f"op9_6 ok: {ITERS} arrays vs brute-force compositions")

    # op9_7 banner reorder — EXHAUSTIVE over all strings length <= 7
    exe = build("op9_7_banner_reorder")
    total = 0
    for length in range(1, 8):
        for tup in itertools.product("abcd", repeat=length):
            s = "".join(tup)
            want = banner_brute(s)
            got = run(exe, s + "\n").strip()
            if got != (want if want else "NO"):
                dump_failure("op9_7", s + "\n", got, want or "NO")
            total += 1
    print(f"op9_7 ok: {total} strings (ALL of length 1..7 over {{a,b,c,d}})")
    for _ in range(ITERS):
        n = rng.randint(1, 40)
        s = "".join(rng.choice("abcde") for _ in range(n))
        want = banner_brute(s)
        got = run(exe, s + "\n").strip()
        if got != (want if want else "NO"):
            dump_failure("op9_7_long", s + "\n", got, want or "NO")
    print(f"op9_7 ok: {ITERS} random strings length <= 40 vs backtracking")

    # op9_8 ferry schedule
    exe = build("op9_8_ferry_schedule")
    for _ in range(ITERS):
        n = rng.randint(2, 8)
        m = rng.randint(1, 15)
        flights = []
        for _ in range(m):
            u, v = rng.randint(1, n), rng.randint(1, n)
            dep = rng.randint(0, 60)
            arr = dep + rng.randint(1, 25)
            flights.append((u, v, dep, arr))
        inp = f"{n} {m}\n" + "\n".join(f"{u} {v} {d} {a}"
                                       for u, v, d, a in flights) + "\n"
        want = " ".join(str(t) if t != float("inf") else "-1"
                        for t in ferry_relax(n, flights))
        check_one(exe, "op9_8", inp, want)
    print(f"op9_8 ok: {ITERS} random timetables vs fixpoint relaxation")


if __name__ == "__main__":
    main()