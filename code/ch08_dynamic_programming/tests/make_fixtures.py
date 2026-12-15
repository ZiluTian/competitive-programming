#!/usr/bin/env python3
"""Generate tests/*.in|*.out fixtures for every Ch. 8 program.

Expected values are either (a) the official CSES example, (b) hand-computed,
or (c) computed here by an independent Python oracle.  Every oracle is
self-tested against the official examples and hand-computed cases BEFORE it
is trusted with a new fixture (the asserts at the bottom of each oracle).
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = 10**9 + 7


def w(name, inp, out):
    with open(os.path.join(HERE, name + ".in"), "w") as f:
        f.write(inp)
    with open(os.path.join(HERE, name + ".out"), "w") as f:
        f.write(out if out.endswith("\n") or out == "" else out + "\n")
    print(f"{name:55s} -> {out.strip()!r}")


# ---------------------------------------------------------------- oracles
def dice_mod(n):  # compositions of n into parts 1..6, mod 1e9+7
    dp = [0] * (n + 1)
    dp[0] = 1
    for i in range(1, n + 1):
        dp[i] = sum(dp[i - s] for s in range(1, min(6, i) + 1)) % MOD
    return dp[n]


def rect_cut(a, b, memo=None):  # top-down recursion (independent of the C++ bottom-up)
    if memo is None:
        memo = {}
    if (a, b) in memo:
        return memo[(a, b)]
    if a == b:
        return 0
    best = 10**9
    for i in range(1, a):
        best = min(best, rect_cut(i, b, memo) + rect_cut(a - i, b, memo) + 1)
    for j in range(1, b):
        best = min(best, rect_cut(a, j, memo) + rect_cut(a, b - j, memo) + 1)
    memo[(a, b)] = best
    return best


def removal(turn, xs):  # full game tree, no memo; returns PLAYER 1's total
    if len(xs) == 1:
        return xs[0] if turn == 0 else 0
    l = removal((turn + 1) % 2, xs[1:])
    r = removal((turn + 1) % 2, xs[:-1])
    if turn == 0:  # player 1 takes a value; maximize own total
        return max(xs[0] + l, xs[-1] + r)
    return min(l, r)  # player 2 minimizes player 1's total


def elevator(n, x, ws):  # enumerate every capacity-feasible assignment of riders to rides
    best = [n + 1]

    def rec(i, groups):  # groups: list of [count, weight]
        if i == n:
            active = [g for g in groups if g[0] > 0]
            best[0] = min(best[0], len(active))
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


def arr_desc(n, m, a):  # plain DP over (position, value)
    dp = [0] * (m + 1)
    for i in range(n):
        nd = [0] * (m + 1)
        vals = range(1, m + 1) if a[i] == 0 else [a[i]]
        for v in vals:
            if i == 0:
                nd[v] = 1
            else:
                nd[v] = sum(dp[u] for u in range(max(1, v - 1), min(m, v + 1) + 1)) % MOD
        dp = nd
    return sum(dp[1:]) % MOD


# oracle self-tests (official examples + hand-computed cases)
assert all(dice_mod(k) == v for k, v in [(1, 1), (3, 4), (6, 32)])
assert all(rect_cut(a, b) == v for a, b, v in [(1, 1, 0), (1, 2, 1), (2, 2, 0), (3, 5, 3)])
assert removal(0, [5]) == 5
assert removal(0, [1, 2]) == 2
assert removal(0, [-1, -2, -3]) == -4
assert removal(0, [4, 5, 1, 3]) == 8
assert elevator(1, 5, [3]) == 1
assert elevator(3, 10, [2, 3, 4]) == 1
assert elevator(3, 5, [3, 3, 3]) == 3
assert elevator(4, 10, [4, 8, 6, 1]) == 2
assert arr_desc(3, 5, [2, 0, 2]) == 3
assert arr_desc(1, 5, [0]) == 5
assert arr_desc(3, 5, [1, 2, 3]) == 1
assert arr_desc(2, 3, [1, 0]) == 2
print("all oracle self-tests passed")

# ---------------------------------------------------------------- fixtures
print("== climbing_stairs (steps 1..3, exact int64) ==")
w("climbing_stairs_01", "1\n", "1")                       # hand: one way
w("climbing_stairs_02", "2\n", "2")                       # hand: 1+1, 2
w("climbing_stairs_03", "3\n", "4")                       # hand: tribonacci
w("climbing_stairs_04", "4\n", "7")                       # hand: tribonacci
w("climbing_stairs_05", "60\n", "4680045560037375")       # hand-checked separately, fits int64

print("== house_robber ==")
w("house_robber_01", "5\n2 7 9 3 1\n", "12")              # hand: 2+9+1
w("house_robber_02", "4\n1 2 3 1\n", "4")                 # hand: 1+3
w("house_robber_03", "1\n5\n", "5")                       # hand

print("== lis ==")
w("lis_01", "8\n10 9 2 5 3 7 101 18\n", "4")              # hand: 2 3 7 18
w("lis_02", "6\n0 1 0 3 2 3\n", "4")                      # hand: 0 1 2 3
w("lis_03", "5\n5 4 3 2 1\n", "1")                        # hand: strictly decreasing

print("== knapsack_01 (value line + chosen indices) ==")
w("knapsack_01_01", "3 6\n2 3\n3 4\n4 5\n", "8\n1 3")     # hand: items 1+3 = w6 v8
w("knapsack_01_02", "2 1\n5 10\n6 20\n", "0")             # hand: nothing fits
w("knapsack_01_03", "3 5\n2 3\n3 4\n4 5\n", "7\n1 2")     # hand: items 1+2 = w5 v7

print("== bounded_knapsack ==")
w("bounded_knapsack_01", "3 10\n3 4 2\n4 5 1\n5 7 1\n", "13")  # hand: 2x(w3,v4)+(w4,v5)
w("bounded_knapsack_02", "1 6\n2 3 3\n", "9")                     # hand: 3 copies
w("bounded_knapsack_03", "2 5\n5 100 1\n5 1 3\n", "100")          # hand: only the 100 fits

print("== lcs (length + one longest string) ==")
w("lcs_01", "AGGTAB\nGXTXAYB\n", "4\nGTAB")      # classic example, hand-verified
w("lcs_02", "ABCDA\nACB\n", "2\nAB")             # hand: no length-3 common subsequence
w("lcs_03", "ABC\nXYZ\n", "0")                   # hand: disjoint alphabets

print("== interval_dp (stone merging) ==")
w("interval_dp_01", "1\n5\n", "0")               # hand: no merges
w("interval_dp_02", "2\n1 2\n", "3")             # hand: one merge
w("interval_dp_03", "3\n1 2 3\n", "9")           # hand: (1+2)+3 = 3+6

print("== tree_dp (max-weight independent set) ==")
w("tree_dp_01", "5\n3 2 5 10 6\n1 2\n1 3\n2 4\n4 5\n", "15")  # hand: {v3,v4} = 5+10
w("tree_dp_02", "4\n10 1 1 1\n1 2\n1 3\n1 4\n", "10")         # hand: center beats 3 leaves
w("tree_dp_03", "1\n7\n", "7")                                  # hand
w("tree_dp_04", "3\n5 1 5\n1 2\n2 3\n", "10")                  # hand: both endpoints

print("== bitmask_tsp (Hamiltonian cycle, 0..n-1..0) ==")
w("bitmask_tsp_01", "4\n0 1 2 1\n1 0 1 2\n2 1 0 1\n1 2 1 0\n", "4")  # hand: 4-cycle
w("bitmask_tsp_02", "2\n0 5\n5 0\n", "10")                              # hand
w("bitmask_tsp_03", "1\n0\n", "0")                                      # hand
w("bitmask_tsp_04", "3\n0 1 3\n1 0 2\n3 2 0\n", "6")                    # hand

print("== subset_sums (reachable positive sums <= X) ==")
w("subset_sums_01", "3 10\n2 3 5\n", "2 3 5 7 8 10")   # hand: subset sums of {2,3,5}
w("subset_sums_02", "3 8\n1 4 6\n", "1 4 5 6 7")       # hand: 10, 11 exceed 8
w("subset_sums_03", "1 3\n5\n", "")                    # hand: 5 > 3

print("== p8_1 dice combinations ==")
w("p8_1_dice_combinations_01", "3\n", "4")                        # official
w("p8_1_dice_combinations_02", "1\n", "1")                        # hand
w("p8_1_dice_combinations_03", "6\n", "32")                       # hand: all 2^5 compositions valid
w("p8_1_dice_combinations_04", "1000000\n", str(dice_mod(1000000)))  # oracle

print("== p8_2 minimizing coins ==")
w("p8_2_minimizing_coins_01", "3 11\n1 5 7\n", "3")   # official
w("p8_2_minimizing_coins_02", "1 3\n2\n", "-1")       # hand: 3 not a multiple of 2
w("p8_2_minimizing_coins_03", "2 7\n2 5\n", "2")      # hand: 2+5

print("== p8_3 coin combinations I (ordered) ==")
w("p8_3_coin_combinations_i_01", "3 9\n2 3 5\n", "8")   # official (8 orderings listed)
w("p8_3_coin_combinations_i_02", "1 3\n3\n", "1")       # hand: 3+3+3 only
w("p8_3_coin_combinations_i_03", "2 4\n1 2\n", "5")     # hand: compositions of 4 into 1s/2s
w("p8_3_coin_combinations_i_04", "2 4\n3 5\n", "0")     # hand: 4 unreachable

print("== p8_4 coin combinations II (unordered; example is the spec) ==")
w("p8_4_coin_combinations_ii_01", "3 9\n2 3 5\n", "3")  # official example (multisets)
w("p8_4_coin_combinations_ii_02", "1 9\n3\n", "1")      # hand
w("p8_4_coin_combinations_ii_03", "2 4\n1 2\n", "3")    # hand: {1x4},{1,1,2},{2,2}
w("p8_4_coin_combinations_ii_04", "2 4\n3 5\n", "0")    # hand

print("== p8_5 book shop (max PAGES s.t. total PRICE <= x) ==")
w("p8_5_book_shop_01", "4 10\n4 8 5 3\n5 12 8 1\n", "13")  # official: books 1+3, price 9, pages 13
w("p8_5_book_shop_02", "1 1\n5\n10\n", "0")                # hand: price 5 > budget 1
w("p8_5_book_shop_03", "2 5\n2 3\n5 7\n", "12")            # hand: prices 2+3 = 5 exactly, pages 12

print("== p8_6 grid paths I ==")
w("p8_6_grid_paths_i_01", "4\n....\n.*..\n...*\n*...\n", "3")  # official
w("p8_6_grid_paths_i_02", "1\n.\n", "1")                          # hand
w("p8_6_grid_paths_i_03", "1\n*\n", "0")                          # hand
w("p8_6_grid_paths_i_04", "2\n..\n..\n", "2")                     # hand: RD, DR
w("p8_6_grid_paths_i_05", "2\n.*\n.*\n", "0")                     # hand: both routes trapped

print("== p8_7 edit distance ==")
w("p8_7_edit_distance_01", "LOVE\nMOVIE\n", "2")   # official
w("p8_7_edit_distance_02", "A\nA\n", "0")          # hand
w("p8_7_edit_distance_03", "ABC\nAC\n", "1")       # hand: delete B
w("p8_7_edit_distance_04", "ABC\nCBA\n", "2")      # hand: 2 substitutions; 1 impossible

print("== p8_8 rectangle cutting ==")
w("p8_8_rectangle_cutting_01", "3 5\n", "3")                  # official
w("p8_8_rectangle_cutting_02", "1 1\n", "0")                  # hand
w("p8_8_rectangle_cutting_03", "1 2\n", "1")                  # hand
w("p8_8_rectangle_cutting_04", "2 2\n", "0")                  # hand
w("p8_8_rectangle_cutting_05", "2 4\n", str(rect_cut(2, 4)))  # oracle

print("== p8_9 removal game ==")
w("p8_9_removal_game_01", "4\n4 5 1 3\n", "8")                                     # official
w("p8_9_removal_game_02", "1\n5\n", "5")                                           # hand
w("p8_9_removal_game_03", "2\n1 2\n", "2")                                         # hand: P1 takes 2
w("p8_9_removal_game_04", "3\n-1 -2 -3\n", "-4")                                   # hand: traced
w("p8_9_removal_game_05", "5\n1 5 2 4 3\n", str(removal(0, [1, 5, 2, 4, 3])))      # oracle: game tree

print("== p8_10 tree matching ==")
w("p8_10_tree_matching_01", "5\n1 2\n1 3\n3 4\n3 5\n", "2")  # official
w("p8_10_tree_matching_02", "1\n", "0")                      # hand
w("p8_10_tree_matching_03", "5\n1 2\n1 3\n1 4\n1 5\n", "1")  # hand: star K1,4
w("p8_10_tree_matching_04", "3\n1 2\n2 3\n", "1")            # hand: path

print("== p8_11 elevator rides ==")
w("p8_11_elevator_rides_01", "4 10\n4 8 6 1\n", "2")            # official
w("p8_11_elevator_rides_02", "1 5\n3\n", "1")                    # hand
w("p8_11_elevator_rides_03", "3 10\n2 3 4\n", "1")               # hand: sum 9 <= 10
w("p8_11_elevator_rides_04", "3 5\n3 3 3\n", "3")                # hand: each alone
w("p8_11_elevator_rides_05", "4 6\n4 3 2 5\n", str(elevator(4, 6, [4, 3, 2, 5])))  # oracle

print("== p8_12 array description ==")
w("p8_12_array_description_01", "3 5\n2 0 2\n", "3")   # official
w("p8_12_array_description_02", "1 5\n0\n", "5")       # hand: any of 1..5
w("p8_12_array_description_03", "3 5\n1 2 3\n", "1")   # hand: only 1 2 3
w("p8_12_array_description_04", "2 3\n1 0\n", "2")     # hand: x2 in {1,2}
w("p8_12_array_description_05", "3 3\n1 0 3\n", "1")   # hand: x2 forced to 2
w("p8_12_array_description_06", "4 5\n0 3 0 0\n", str(arr_desc(4, 5, [0, 3, 0, 0])))  # oracle

print("\nfixtures written:", len([f for f in os.listdir(HERE) if f.endswith(".in")]))
