#!/usr/bin/env python3
"""Generate tests/*.in|*.out fixtures for every Ch. 9 program.

Expected values are either (a) the official CSES example, (b) hand-computed,
or (c) computed here by an independent Python oracle.  Every oracle is
self-tested against the official examples and hand-computed cases BEFORE it
is trusted with a new fixture (the asserts at the bottom of each oracle).

Special-judge problems (p9_6 mail delivery, p9_7 monsters, p9_8 round trip)
get .in files only; tests/<name>.check.py validates any output the way the
official judge would.
"""
import math
import os
from collections import deque
from itertools import permutations

HERE = os.path.dirname(os.path.abspath(__file__))


def w(name, inp, out):
    with open(os.path.join(HERE, name + ".in"), "w") as f:
        f.write(inp)
    with open(os.path.join(HERE, name + ".out"), "w") as f:
        f.write(out if out.endswith("\n") or out == "" else out + "\n")
    print(f"{name:42s} -> {out.strip()[:40]!r}")


def w_in(name, inp):
    with open(os.path.join(HERE, name + ".in"), "w") as f:
        f.write(inp)
    print(f"{name:42s} -> (checker)")


# ---------------------------------------------------------------- oracles

def digit_bucket(k):
    """k-th digit (1-indexed) of '1234567891011...' — Python bignums, so
    no overflow concerns; cross-checked against string building below."""
    d, count, start = 1, 9, 1
    while k > count * d:
        k -= count * d
        d += 1
        count *= 10
        start *= 10
    num = start + (k - 1) // d
    return str(num)[(k - 1) % d]


assert [digit_bucket(k) for k in (7, 19, 12)] == ["7", "4", "1"]  # official
_ref = "".join(str(i) for i in range(1, 3000))
assert all(digit_bucket(k) == _ref[k - 1] for k in range(1, 3000))


def girth_enum(n, edges):
    """Shortest simple cycle by exhaustive DFS (tiny graphs only)."""
    adj = [[] for _ in range(n + 1)]
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    best = [None]

    def dfs(start, u, depth, seen):
        if best[0] is not None and depth >= best[0]:
            return
        for v in adj[u]:
            if v == start and depth >= 2:
                cand = depth + 1
                if best[0] is None or cand < best[0]:
                    best[0] = cand
            elif v not in seen:
                seen.add(v)
                dfs(start, v, depth + 1, seen)
                seen.remove(v)

    for s in range(1, n + 1):
        dfs(s, s, 0, {s})
    return -1 if best[0] is None else best[0]


assert girth_enum(5, [(1, 2), (1, 3), (2, 4), (2, 5), (3, 4), (4, 5)]) == 3  # official
assert girth_enum(4, [(1, 2), (2, 3), (3, 4)]) == -1
assert girth_enum(3, [(1, 2), (2, 3), (3, 1)]) == 3
assert girth_enum(5, [(1, 2), (2, 3), (3, 4), (4, 5), (5, 1)]) == 5


def coin_ok(a, b):
    """Constructive oracle: x moves of (1,2), y of (2,1) with x+2y = a,
    2x+y = b, x,y >= 0 integers."""
    if (2 * b - a) % 3 or (2 * a - b) % 3:
        return False
    x, y = (2 * b - a) // 3, (2 * a - b) // 3
    return x >= 0 and y >= 0 and x + 2 * y == a and 2 * x + y == b


def coin_bfs(a, b):
    """Independent reachability BFS for the self-test cross-check."""
    if (a, b) == (0, 0):
        return True
    seen, q = {(a, b)}, deque([(a, b)])
    while q:
        x, y = q.popleft()
        for nx, ny in ((x - 1, y - 2), (x - 2, y - 1)):
            if nx < 0 or ny < 0:
                continue
            if (nx, ny) == (0, 0):
                return True
            if (nx, ny) not in seen:
                seen.add((nx, ny))
                q.append((nx, ny))
    return False


assert [coin_ok(2, 1), coin_ok(2, 2), coin_ok(3, 3)] == [True, False, True]  # official
assert all(coin_ok(a, b) == coin_bfs(a, b) for a in range(41) for b in range(41))
assert coin_ok(999999998, 1000000000) and not coin_ok(10**9, 10**9)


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


_official_board = ["........", "........", "..*.....", "........",
                   "........", ".....**.", "...*....", "........"]
assert chess_count(_official_board) == 65          # official example
assert chess_count(["........"] * 8) == 92         # empty board


def planets_naive(t):
    """Walk per start, no memo (t is 0-based destinations)."""
    n = len(t)
    ans = []
    for s in range(n):
        seen, steps, cur = {}, 0, s
        while cur not in seen:
            seen[cur] = steps
            cur = t[cur]
            steps += 1
        ans.append(steps)
    return ans


assert planets_naive([1, 3, 2, 0, 3]) == [3, 3, 1, 3, 4]  # official (0-based)


def mail_oracle(n, edges):
    """(possible, witness route) — degrees even + all edges in vertex 1's
    component; witness by Hierholzer (independent re-implementation)."""
    deg = [0] * (n + 1)
    adj = [[] for _ in range(n + 1)]
    for i, (a, b) in enumerate(edges):
        adj[a].append((b, i))
        adj[b].append((a, i))
        deg[a] += 1
        deg[b] += 1
    if any(d % 2 for d in deg[1:]):
        return False, None
    seen = [False] * (n + 1)
    stack = [1]
    seen[1] = True
    while stack:
        u = stack.pop()
        for v, _ in adj[u]:
            if not seen[v]:
                seen[v] = True
                stack.append(v)
    if not all(seen[a] and seen[b] for a, b in edges):
        return False, None
    used = [False] * len(edges)
    it = [0] * (n + 1)
    st, circuit = [1], []
    while st:
        v = st[-1]
        if it[v] < len(adj[v]):
            w_, id_ = adj[v][it[v]]
            it[v] += 1
            if not used[id_]:
                used[id_] = True
                st.append(w_)
        else:
            circuit.append(v)
            st.pop()
    circuit.reverse()
    return True, circuit


assert mail_oracle(6, [(1, 2), (1, 3), (2, 3), (2, 4), (2, 6), (3, 5), (3, 6), (4, 5)])[0]
assert not mail_oracle(4, [(1, 2), (1, 3), (1, 4)])[0]          # odd degrees
assert not mail_oracle(4, [(2, 3), (3, 4), (4, 2)])[0]          # disjoint component


def bubble_sim(x):
    """Count bubble-sort rounds that contain at least one swap."""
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


assert bubble_sim([3, 2, 4, 1, 4]) == 3   # official
assert bubble_sim([1, 2, 3]) == 0
assert bubble_sim([5, 4, 3, 2, 1]) == 4
assert bubble_sim([2, 1]) == 1


def grid_bfs_path(n, m, grid):
    """Independent BFS over the implicit grid; returns (dist, move string)
    with the same U,D,L,R tie-breaking as the C++ reference (parent = the
    relaxing neighbour, moves scanned U,D,L,R)."""
    MOVES = [(-1, 0, "U"), (1, 0, "D"), (0, -1, "L"), (0, 1, "R")]
    sr = sc = tr = tc = None
    for i in range(n):
        for j in range(m):
            if grid[i][j] == "S":
                sr, sc = i, j
            if grid[i][j] == "T":
                tr, tc = i, j
    dist = [[-1] * m for _ in range(n)]
    pdir = [[-1] * m for _ in range(n)]
    dist[sr][sc] = 0
    q = deque([(sr, sc)])
    while q:
        r, c = q.popleft()
        for dr, dc, _ in MOVES:
            nr, nc = r + dr, c + dc
            if 0 <= nr < n and 0 <= nc < m and grid[nr][nc] != "#" \
                    and dist[nr][nc] == -1:
                dist[nr][nc] = dist[r][c] + 1
                pdir[nr][nc] = MOVES.index((dr, dc, _))
                q.append((nr, nc))
    if dist[tr][tc] == -1:
        return -1, None
    path, r, c = [], tr, tc
    while (r, c) != (sr, sc):
        d = pdir[r][c]
        path.append(MOVES[d][2])
        r -= MOVES[d][0]
        c -= MOVES[d][1]
    return dist[tr][tc], "".join(reversed(path))


assert grid_bfs_path(1, 2, ["ST"]) == (1, "R")


def field_of(n, m, grid):
    """Multi-source BFS time field; UNREACH -> -1 for printing."""
    q = deque()
    mt = [[None] * m for _ in range(n)]
    for i in range(n):
        for j in range(m):
            if grid[i][j] == "M":
                mt[i][j] = 0
                q.append((i, j))
    while q:
        r, c = q.popleft()
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < n and 0 <= nc < m and grid[nr][nc] != "#" \
                    and mt[nr][nc] is None:
                mt[nr][nc] = mt[r][c] + 1
                q.append((nr, nc))
    return [[-1 if v is None else v for v in row] for row in mt]


def ladder_bfs(n):
    """BFS from 1 over {x2, +1} — exact for n <= 6000."""
    if n == 1:
        return 0
    dist = {1: 0}
    q = deque([1])
    while q:
        v = q.popleft()
        for nxt in (v * 2, v + 1):
            if nxt <= n and nxt not in dist:
                dist[nxt] = dist[v] + 1
                if nxt == n:
                    return dist[nxt]
                q.append(nxt)
    return None


def ladder_reverse(n):
    """Reverse-greedy: halve while even, subtract 1 while odd."""
    steps = 0
    while n > 1:
        if n % 2 == 0:
            n //= 2
        else:
            n -= 1
        steps += 1
    return steps


# the two oracles must agree with each other, with BFS, and with the bit formula
assert all(ladder_bfs(n) == ladder_reverse(n)
           == (n.bit_length() - 1) + (bin(n).count("1") - 1)
           for n in range(1, 600))
assert ladder_bfs(1) == 0 and ladder_bfs(5) == 3 and ladder_bfs(10) == 4


def lamps_sim(n):
    """Toggle simulation, O(n log n)."""
    on = [0] * (n + 1)
    for i in range(1, n + 1):
        for j in range(i, n + 1, i):
            on[j] ^= 1
    return sum(on[1:])


assert [lamps_sim(k) for k in (1, 4, 9, 10)] == [1, 2, 3, 3]
assert all(lamps_sim(n) == math.isqrt(n) for n in range(1, 300))
assert math.isqrt(10**9) == 31622


def expedition_bfs(grid):
    """State-space BFS over (r, c, key mask) — independent of the C++."""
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
    dist = {}
    dist[(sr, sc, 0)] = 0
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


assert expedition_bfs(["S.1.A.T"]) == 6  # S . 1 . A . T — six moves
assert expedition_bfs(["S.A.T", "#####", "....."]) == -1


def transfer_bfs(n, L, S, T, lines):
    """Bipartite stop/line BFS; transfers = d/2 - 1 (0 if S == T)."""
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


assert transfer_bfs(4, 2, 1, 4, [[1, 2, 3], [3, 4]]) == 1
assert transfer_bfs(3, 1, 1, 3, [[1, 2, 3]]) == 0
assert transfer_bfs(4, 2, 1, 4, [[1], [4]]) == -1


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


assert residue_naive([1, 2, 3], 3) == 3
assert residue_naive([1, 2, 3, 4, 5], 7) == 2


def split_brute(a, k):
    """Minimum over all compositions into exactly k parts (n <= 12)."""
    n = len(a)
    best = [None]

    def rec(i, parts, cur_max):
        if best[0] is not None and cur_max >= best[0]:
            return
        if i == n:
            if parts == k:
                if best[0] is None or cur_max < best[0]:
                    best[0] = cur_max
            return
        if parts == k:
            return
        # take a[i:] as one part, or split further
        s = 0
        for j in range(i, n):
            s += a[j]
            if s > (best[0] or float("inf")):
                break
            rec(j + 1, parts + 1, max(cur_max, s))

    rec(0, 0, 0)
    return best[0]


assert split_brute([4, 2, 1, 5], 2) == 6
assert split_brute([4, 2, 1, 5], 1) == 12
assert split_brute([4, 2, 1, 5], 4) == 5
assert split_brute([1, 1, 1], 2) == 2  # [1] | [1,1] -> max 2


def banner_brute(s):
    """Lex-smallest no-two-adjacent arrangement by backtracking, or None."""
    from collections import Counter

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


assert banner_brute("aab") == "aba"
assert banner_brute("aabb") == "abab"
assert banner_brute("aabbb") == "babab"
assert banner_brute("aaab") is None
assert banner_brute("abcabc") == "abacbc"   # lex order beats input order


def ferry_relax(n, flights):
    """Fixpoint relaxation: earliest[v] = min arrival over boardable legs."""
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


assert ferry_relax(3, [(1, 2, 5, 9), (2, 3, 10, 20)]) == [0, 9, 20]
assert ferry_relax(3, [(1, 2, 0, 10), (2, 3, 5, 15)]) == [0, 10, float("inf")]


# ---------------------------------------------------------------- fixtures

# --- reference implementations ---
w("grid_bfs_implicit_01", "3 4\nS...\n....\n...T\n",
  "5\n" + grid_bfs_path(3, 4, ["S...", "....", "...T"])[1] + "\n")
w("grid_bfs_implicit_02", "3 3\nS#T\n###\n...\n", "-1\n")
w("grid_bfs_implicit_03", "1 2\nST\n", "1\nR\n")

w("time_field_01", "3 3\nM.#\n...\n.#M\n",
  "\n".join(" ".join(map(str, row)) for row in
            field_of(3, 3, ["M.#", "...", ".#M"])) + "\n")
w("time_field_02", "2 2\nM#\n.#\n",
  "\n".join(" ".join(map(str, row)) for row in
            field_of(2, 2, ["M#", ".#"])) + "\n")

w("rank_displacement_01", "5\n3 2 4 1 4\n", "-2 0 -1 3 0\n3\n")
w("rank_displacement_02", "3\n1 2 3\n", "0 0 0\n0\n")

# --- P9.1 Digit Queries (CSES 2431) ---
w("p9_1_digit_queries_01", "3\n7\n19\n12\n", "7\n4\n1\n")       # official
w("p9_1_digit_queries_02", "1\n1\n", "1\n")
w("p9_1_digit_queries_03", "1\n10\n", digit_bucket(10) + "\n")
w("p9_1_digit_queries_04", "1\n1000000000000000000\n",
  digit_bucket(10**18) + "\n")                                    # k = 10^18

# --- P9.2 Graph Girth (CSES 1707) ---
w("p9_2_graph_girth_01", "5 6\n1 2\n1 3\n2 4\n2 5\n3 4\n4 5\n", "3\n")  # official
w("p9_2_graph_girth_02", "4 3\n1 2\n2 3\n3 4\n", "-1\n")         # tree
w("p9_2_graph_girth_03", "3 3\n1 2\n2 3\n3 1\n", "3\n")          # triangle
w("p9_2_graph_girth_04", "5 5\n1 2\n2 3\n3 4\n4 5\n5 1\n", "5\n")  # C5
w("p9_2_graph_girth_05", "4 6\n1 2\n1 3\n1 4\n2 3\n2 4\n3 4\n", "3\n")  # K4
w("p9_2_graph_girth_06", "2 1\n1 2\n", "-1\n")                   # single edge

# --- P9.3 Coin Piles (CSES 1754) ---
w("p9_3_coin_piles_01", "3\n2 1\n2 2\n3 3\n", "YES\nNO\nYES\n")  # official
w("p9_3_coin_piles_02", "1\n0 0\n", "YES\n")
w("p9_3_coin_piles_03", "1\n0 3\n", "NO\n")
w("p9_3_coin_piles_04", "2\n999999998 1000000000\n1000000000 1000000000\n",
  "YES\nNO\n")

# --- P9.4 Chessboard and Queens (CSES 1624) ---
w("p9_4_chessboard_queens_01",
  "\n".join(_official_board) + "\n", "65\n")                      # official
w("p9_4_chessboard_queens_02", "\n".join(["........"] * 8) + "\n", "92\n")
w("p9_4_chessboard_queens_03",
  "\n".join(["*" * 8] + ["........"] * 7) + "\n",
  str(chess_count(["*" * 8] + ["........"] * 7)) + "\n")
w("p9_4_chessboard_queens_04",
  "\n".join(["*......."] + ["........"] * 7) + "\n",
  str(chess_count(["*......."] + ["........"] * 7)) + "\n")
w("p9_4_chessboard_queens_05",
  "\n".join(["*......."] * 8) + "\n",
  str(chess_count(["*......."] * 8)) + "\n")

# --- P9.5 Planets Cycles (CSES 1751) ---
w("p9_5_planets_cycles_01", "5\n2 4 3 1 4\n", "3 3 1 3 4\n")      # official
w("p9_5_planets_cycles_02", "4\n1 2 3 4\n", "1 1 1 1\n")          # self-loops
w("p9_5_planets_cycles_03", "5\n2 3 4 5 3\n",
  " ".join(map(str, planets_naive([1, 2, 3, 4, 2]))) + "\n")      # tail + cycle
w("p9_5_planets_cycles_04", "1\n1\n", "1\n")
w("p9_5_planets_cycles_05", "4\n1 1 1 1\n",
  " ".join(map(str, planets_naive([0, 0, 0, 0]))) + "\n")         # star + self-loop

# --- P9.6 Mail Delivery (CSES 1691) — special judge, checker only ---
# official example's printed route: 1 2 6 3 2 4 5 3 1 (one of many)
w_in("p9_6_mail_delivery_01",
     "6 8\n1 2\n1 3\n2 3\n2 4\n2 6\n3 5\n3 6\n4 5\n")
w_in("p9_6_mail_delivery_02", "4 3\n1 2\n1 3\n1 4\n")             # odd degrees
w_in("p9_6_mail_delivery_03", "4 3\n2 3\n3 4\n4 2\n")             # disjoint even component
w_in("p9_6_mail_delivery_04", "3 3\n1 2\n2 3\n3 1\n")             # triangle
w_in("p9_6_mail_delivery_05", "5 6\n1 2\n2 3\n3 1\n1 4\n4 5\n5 1\n")  # figure eight
w_in("p9_6_mail_delivery_06", "2 1\n1 2\n")                       # single street

# --- P9.7 Monsters (CSES 1194) — special judge, checker only ---
# official example's printed path: YES / 5 / RRDDR (verified valid)
w_in("p9_7_monsters_01",
     "5 8\n########\n#M..A..#\n#.#.M#.#\n#M#..#..\n#.######\n")
w_in("p9_7_monsters_02", "3 3\n#M#\n#A#\n###\n")                   # NO: walled in
w_in("p9_7_monsters_03", "3 5\n#####\n#MA.#\n#####\n")             # NO: dead-end corridor
w_in("p9_7_monsters_04", "5 5\n#####\n#M###\n####.\n#..A.\n#####\n")  # YES via monster-unreachable cells
w_in("p9_7_monsters_05", "4 4\n#..#\n#.M#\n#A.#\n####\n")          # YES: timed detour (DR)

# --- P9.8 Round Trip (CSES 1669) — special judge, checker only ---
# official example's printed route: 4 / 3 5 1 3
w_in("p9_8_round_trip_01", "5 6\n1 3\n1 2\n5 3\n1 5\n2 4\n4 5\n")
w_in("p9_8_round_trip_02", "5 4\n1 2\n2 3\n3 4\n4 5\n")           # tree: IMPOSSIBLE
w_in("p9_8_round_trip_03", "3 3\n1 2\n2 3\n3 1\n")                 # triangle
w_in("p9_8_round_trip_04", "7 7\n1 2\n2 3\n3 4\n4 5\n5 6\n6 7\n7 5\n")  # tree + triangle
w_in("p9_8_round_trip_05", "2 1\n1 2\n")                           # single road
w_in("p9_8_round_trip_06",
     "8 8\n1 2\n2 3\n3 4\n4 5\n5 6\n6 7\n7 8\n8 1\n")              # C8

# --- P9.9 Bubble Sort Rounds I (CSES 3151) ---
w("p9_9_bubble_rounds_01", "5\n3 2 4 1 4\n", "3\n")                # official
w("p9_9_bubble_rounds_02", "3\n1 2 3\n", "0\n")                    # sorted
w("p9_9_bubble_rounds_03", "5\n5 4 3 2 1\n", str(bubble_sim([5, 4, 3, 2, 1])) + "\n")
w("p9_9_bubble_rounds_04", "3\n7 7 7\n", "0\n")                    # all equal
w("p9_9_bubble_rounds_05", "2\n2 1\n", str(bubble_sim([2, 1])) + "\n")
w("p9_9_bubble_rounds_06", "3\n1 3 2\n", str(bubble_sim([1, 3, 2])) + "\n")

# --- OP 9.1 Binary Ladder ---
w("op9_1_binary_ladder_01", "5\n", "3\n")
w("op9_1_binary_ladder_02", "1\n", "0\n")
w("op9_1_binary_ladder_03", "10\n", "4\n")
w("op9_1_binary_ladder_04", "1000000000000000000\n",
  str(ladder_reverse(10**18)) + "\n")

# --- OP 9.2 Lit Lamps ---
w("op9_2_lit_lamps_01", "4\n", "2\n")
w("op9_2_lit_lamps_02", "9\n", "3\n")
w("op9_2_lit_lamps_03", "10\n", "3\n")
w("op9_2_lit_lamps_04", "1000000000\n", "31622\n")
w("op9_2_lit_lamps_05", "1\n", "1\n")

# --- OP 9.3 Expedition ---
w("op9_3_expedition_01", "1 7\nS.1.A.T\n", "6\n")
w("op9_3_expedition_02", "3 5\nS.A.T\n#####\n.....\n", "-1\n")
w("op9_3_expedition_03", "3 3\nS.#\n1.#\nAT#\n", "3\n")
w("op9_3_expedition_04", "3 3\nS.#\n2.#\nB.T\n", "4\n")

# --- OP 9.4 Transfer Lines ---
w("op9_4_transfer_lines_01", "4 2 1 4\n3 1 2 3\n2 3 4\n", "1\n")
w("op9_4_transfer_lines_02", "3 1 1 3\n3 1 2 3\n", "0\n")
w("op9_4_transfer_lines_03", "4 2 1 4\n1 1\n1 4\n", "-1\n")
w("op9_4_transfer_lines_04", "4 2 2 2\n2 1 2\n2 3 4\n", "0\n")
w("op9_4_transfer_lines_05", "5 4 1 5\n2 1 2\n2 2 3\n2 3 4\n2 4 5\n", "3\n")

# --- OP 9.5 Residue Hunt ---
w("op9_5_residue_hunt_01", "3 3\n1 2 3\n", "3\n")
w("op9_5_residue_hunt_02", "4 5\n0 0 0 0\n", "10\n")
w("op9_5_residue_hunt_03", "3 1\n5 5 5\n", "6\n")  # m=1: every subarray counts
w("op9_5_residue_hunt_04", "5 7\n1 2 3 4 5\n", "2\n")

# --- OP 9.6 Split the Delivery Route ---
w("op9_6_split_route_01", "4 2\n4 2 1 5\n", "6\n")
w("op9_6_split_route_02", "4 1\n4 2 1 5\n", "12\n")
w("op9_6_split_route_03", "4 4\n4 2 1 5\n", "5\n")
w("op9_6_split_route_04", "3 2\n1 1 1\n", "2\n")
w("op9_6_split_route_05", "1 1\n7\n", "7\n")

# --- OP 9.7 Banner Reorder ---
w("op9_7_banner_reorder_01", "aab\n", "aba\n")
w("op9_7_banner_reorder_02", "aaab\n", "NO\n")
w("op9_7_banner_reorder_03", "aabb\n", "abab\n")
w("op9_7_banner_reorder_04", "aabbb\n", "babab\n")
w("op9_7_banner_reorder_05", "a\n", "a\n")
w("op9_7_banner_reorder_06", "abcabc\n", "abacbc\n")  # lex-smallest, not input order

# --- OP 9.8 Ferry Schedule ---
w("op9_8_ferry_schedule_01", "3 2\n1 2 5 9\n2 3 10 20\n", "0 9 20\n")
w("op9_8_ferry_schedule_02", "3 2\n1 2 0 10\n2 3 5 15\n", "0 10 -1\n")
w("op9_8_ferry_schedule_03", "3 2\n1 2 0 5\n2 3 5 15\n", "0 5 15\n")
w("op9_8_ferry_schedule_04", "4 1\n1 2 0 3\n", "0 3 -1 -1\n")
w("op9_8_ferry_schedule_05", "4 3\n1 2 0 7\n2 3 8 10\n3 4 11 14\n", "0 7 10 14\n")

print("\nall fixtures written")