#!/usr/bin/env python3
"""Stress: the structured-DP programs vs exhaustive oracles.

  interval_dp        stone merging      vs merge-sequence brute force
  tree_dp            max-weight IS      vs vertex-subset enumeration
  p8_10 tree matching                  vs edge-subset enumeration
  bitmask_tsp                             vs permutation enumeration
  p8_11 elevator rides                    vs partition enumeration
  p8_8 rectangle cutting                  vs top-down memo + symmetry
  p8_12 array description                 vs full array enumeration
  p8_5 book shop (max pages, price<=x)    vs subset enumeration
  p8_9 removal game                       vs memo-less game tree
"""
import os
import random
import sys
from itertools import permutations, product

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from stress_lib import build, run, dump_failure  # noqa: E402

ITERS = 300


def rand_tree(rng, n):
    edges = []
    for i in range(2, n + 1):
        p = rng.randint(1, i - 1)
        edges.append((p, i))
    return edges


# ------------------------------------------------------------- oracles
def merge_brute(piles):
    if len(piles) == 1:
        return 0
    best = float("inf")
    for i in range(len(piles) - 1):
        nxt = list(piles)
        cost = nxt[i] + nxt[i + 1]
        nxt[i:i + 2] = [cost]
        best = min(best, cost + merge_brute(tuple(nxt)))
    return best


def tree_is_brute(w, edges):
    n = len(w)
    best = 0
    for mask in range(1 << n):
        ok = all(not (mask >> (u - 1) & 1 and mask >> (v - 1) & 1) for u, v in edges)
        if ok:
            best = max(best, sum(w[i] for i in range(n) if mask >> i & 1))
    return best


def matching_brute(n_edges):
    best = 0
    for mask in range(1 << n_edges):
        used = set()
        cnt = 0
        ok = True
        for e in range(n_edges):
            if mask >> e & 1:
                u, v = n_edges_tree[e]
                if u in used or v in used:
                    ok = False
                    break
                used |= {u, v}
                cnt += 1
        if ok:
            best = max(best, cnt)
    return best


def tsp_brute(mat):
    n = len(mat)
    if n == 1:
        return 0
    best = min(mat[0][p[0]] + sum(mat[p[i]][p[i + 1]] for i in range(len(p) - 1))
               + mat[p[-1]][0] for p in permutations(range(1, n)))
    return best


def elevator_brute(n, x, ws):
    best = [n + 1]

    def rec(i, groups):
        if i == n:
            best[0] = min(best[0], sum(1 for g in groups if g[0]))
            return
        for g in groups:
            if g[1] + ws[i] <= x:
                g[1] += ws[i]
                g[0] += 1
                rec(i + 1, groups)
                g[1] -= ws[i]
                g[0] -= 1
        groups.append([1, ws[i]])
        rec(i + 1, groups)
        groups.pop()

    rec(0, [])
    return best[0]


def rect_memo(a, b, memo):
    if a == b:
        return 0
    if (a, b) in memo:
        return memo[(a, b)]
    best = min(
        [rect_memo(i, b, memo) + rect_memo(a - i, b, memo) + 1 for i in range(1, a)] +
        [rect_memo(a, j, memo) + rect_memo(a, b - j, memo) + 1 for j in range(1, b)])
    memo[(a, b)] = best
    return best


def arrdesc_brute(n, m, a):
    cnt = 0
    for arr in product(range(1, m + 1), repeat=n):
        if any(a[i] != 0 and arr[i] != a[i] for i in range(n)):
            continue
        if all(abs(arr[i] - arr[i - 1]) <= 1 for i in range(1, n)):
            cnt += 1
    return cnt


def bookshop_brute(n, x, prices, pages):
    best = 0
    for mask in range(1 << n):
        p = sum(prices[i] for i in range(n) if mask >> i & 1)
        if p <= x:
            best = max(best, sum(pages[i] for i in range(n) if mask >> i & 1))
    return best


def removal_brute(turn, xs):
    if len(xs) == 1:
        return xs[0] if turn == 0 else 0
    l = removal_brute((turn + 1) % 2, xs[1:])
    r = removal_brute((turn + 1) % 2, xs[:-1])
    if turn == 0:
        return max(xs[0] + l, xs[-1] + r)
    return min(l, r)


# ------------------------------------------------------------- driver
n_edges_tree = []  # used by matching_brute (set before each call)

def main():
    rng = random.Random(60606)
    b_int = build("interval_dp")
    b_tree = build("tree_dp")
    b_tm = build("p8_10_tree_matching")
    b_tsp = build("bitmask_tsp")
    b_el = build("p8_11_elevator_rides")
    b_rc = build("p8_8_rectangle_cutting")
    b_ad = build("p8_12_array_description")
    b_bs = build("p8_5_book_shop")
    b_rm = build("p8_9_removal_game")

    for it in range(ITERS):
        # --- stone merging ---
        n = rng.randint(1, 6)
        piles = tuple(rng.randint(1, 15) for _ in range(n))
        inp = f"{n}\n{' '.join(map(str, piles))}\n"
        got = int(run(b_int, inp).strip())
        exp = merge_brute(piles)
        if got != exp:
            dump_failure("merge", inp, str(got), str(exp))

        # --- tree independent set ---
        n = rng.randint(1, 9)
        w = [rng.randint(1, 20) for _ in range(n)]
        edges = rand_tree(rng, n)
        inp = f"{n}\n{' '.join(map(str, w))}\n" + "".join(f"{u} {v}\n" for u, v in edges)
        got = int(run(b_tree, inp).strip())
        exp = tree_is_brute(w, edges)
        if got != exp:
            dump_failure("tree_is", inp, str(got), str(exp))

        # --- tree matching ---
        n = rng.randint(1, 8)
        edges = rand_tree(rng, n)
        inp = f"{n}\n" + "".join(f"{u} {v}\n" for u, v in edges)
        got = int(run(b_tm, inp).strip())
        global n_edges_tree
        n_edges_tree = edges
        exp = matching_brute(len(edges)) if edges else 0
        if got != exp:
            dump_failure("tree_matching", inp, str(got), str(exp))

        # --- TSP ---
        n = rng.randint(1, 6)
        mat = [[0] * n for _ in range(n)]
        for i in range(n):
            for j in range(i + 1, n):
                v = rng.randint(1, 20)
                mat[i][j] = mat[j][i] = v
        inp = f"{n}\n" + "".join(" ".join(map(str, row)) + "\n" for row in mat)
        got = int(run(b_tsp, inp).strip())
        exp = tsp_brute(mat)
        if got != exp:
            dump_failure("tsp", inp, str(got), str(exp))

        # --- elevator rides ---
        n = rng.randint(1, 7)
        x = rng.randint(5, 25)
        ws = [rng.randint(1, x) for _ in range(n)]
        inp = f"{n} {x}\n{' '.join(map(str, ws))}\n"
        got = int(run(b_el, inp).strip())
        exp = elevator_brute(n, x, ws)
        if got != exp:
            dump_failure("elevator", inp, str(got), str(exp))

        # --- rectangle cutting (+ symmetry) ---
        a = rng.randint(1, 7)
        b = rng.randint(1, 7)
        got = int(run(b_rc, f"{a} {b}\n").strip())
        exp = rect_memo(a, b, {})
        if got != exp:
            dump_failure("rect", f"{a} {b}\n", str(got), str(exp))
        got_sw = int(run(b_rc, f"{b} {a}\n").strip())
        if got_sw != got:
            dump_failure("rect_symmetry", f"{a} {b}\n", str(got_sw), str(got))

        # --- array description ---
        n = rng.randint(1, 4)
        m = rng.randint(1, 4)
        arr = [0 if rng.random() < 0.5 else rng.randint(1, m) for _ in range(n)]
        inp = f"{n} {m}\n{' '.join(map(str, arr))}\n"
        got = int(run(b_ad, inp).strip())
        exp = arrdesc_brute(n, m, arr)
        if got != exp:
            dump_failure("arrdesc", inp, str(got), str(exp))

        # --- book shop (max pages, price <= x) ---
        n = rng.randint(1, 9)
        x = rng.randint(1, 30)
        prices = [rng.randint(1, 15) for _ in range(n)]
        pages = [rng.randint(1, 20) for _ in range(n)]
        inp = f"{n} {x}\n{' '.join(map(str, prices))}\n{' '.join(map(str, pages))}\n"
        got = int(run(b_bs, inp).strip())
        exp = bookshop_brute(n, x, prices, pages)
        if got != exp:
            dump_failure("bookshop", inp, str(got), str(exp))

        # --- removal game ---
        n = rng.randint(1, 7)
        xs = [rng.randint(-10, 10) for _ in range(n)]
        inp = f"{n}\n{' '.join(map(str, xs))}\n"
        got = int(run(b_rm, inp).strip())
        exp = removal_brute(0, tuple(xs))
        if got != exp:
            dump_failure("removal", inp, str(got), str(exp))

    print(f"stress_structured_dp: {ITERS} iterations x 9 programs OK")


if __name__ == "__main__":
    main()
