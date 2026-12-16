#!/usr/bin/env python3
"""Generate tests/*.in + tests/*.out fixtures for the Ch. 15 harness.

Three sources, in order of authority:
  1. OFFICIAL CSES examples — hand-written below, and cross-checked
     against the oracles at generation time (an official fixture whose
     oracle disagrees would mean the problem was misread).
  2. Hand-built edge cases — a=0 ranges, single-stair games, cold
     Wythoff positions, k=0 paint, n=1 dice, all-even heaps.
  3. Seeded random instances (seed 150150) with expected outputs from
     tests/oracles.py — NEVER from the solutions. Game fixtures use
     brute-force game search (the independent oracle); probability
     fixtures use exact rational arithmetic; counting fixtures use
     naive enumeration.

Double-output discipline: fixtures for the float programs (p15_7..10,
op15_7) use SMALL value scales, so the program's double rounding
cannot drift across a 6-decimal tie boundary (the binary-search floor
for op15_7 is ~ulp of the value scale; at heights <= 40 that is ~1e-14,
while the tie spacing is 1e-6). Stress tests use tolerance compares.
"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oracles as orc  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
rng = random.Random(150150)

fixtures = []  # (name, input, output)


def add(name, inp, out):
    fixtures.append((name, inp, out))


def game_out(pos, succ):
    return "first\n" if orc.brute_win(pos, succ) else "second\n"


# ==================================================================
# 1. official CSES examples
# ==================================================================
OFFICIAL = [
    ("p15_1_nim_i", "3\n4\n5 7 2 5\n2\n4 1\n3\n3 5 6\n",
     "first\nfirst\nsecond\n"),
    ("p15_2_nim_ii", "3\n4\n5 7 2 5\n2\n4 1\n3\n4 4 4\n",
     "first\nfirst\nsecond\n"),
    ("p15_3_stair_game", "3\n3\n0 2 1\n4\n1 1 1 1\n2\n5 3\n",
     "first\nsecond\nfirst\n"),
    ("p15_4_stick_game", "10 3\n1 3 4\n", "WLWWWWLWLW\n"),
    ("p15_5_another_game", "3\n3\n1 2 3\n2\n2 2\n4\n5 5 4 5\n",
     "first\nsecond\nfirst\n"),
    ("p15_6_counting_numbers", "123 321\n", "171\n"),
    ("p15_7_dice_probability", "2 9 10\n", "0.194444\n"),
    ("p15_8_candy_lottery", "2 3\n", "2.444444\n"),
    ("p15_9_inversion_probability", "3\n5 2 7\n", "1.057143\n"),
    ("p15_10_moving_robots", "10\n", "23.120740\n"),
]
for name, inp, out in OFFICIAL:
    add(name + "_official", inp, out)

# cross-check the official strings against the oracles
assert orc.round6_frac(orc.dice_exact(2, 9, 10)) == "0.194444"
assert orc.round6_frac(orc.candy_exact(2, 3)) == "2.444444"
assert orc.round6_frac(orc.inv_exact(3, [5, 2, 7])) == "1.057143"
assert orc.round6_frac(orc.robots_exact(10)) == "23.120740"
assert orc.counting_brute(123, 321) == 171
assert orc.stick_g([1, 3, 4], 10) != 0  # first char W of the official
assert "WLWWWWLWLW" == "".join(
    "W" if orc.stick_g([1, 3, 4], i) else "L" for i in range(1, 11))
# official game examples through brute force
assert game_out((5, 7, 2, 5), orc.nim_succ).startswith("first")
assert game_out((4, 1), orc.nim_succ).startswith("first")
assert game_out((3, 5, 6), orc.nim_succ).startswith("second")
assert game_out((4, 4, 4), orc.bounded_nim_succ).startswith("second")
assert orc.stair_rule((0, 2, 1)) == "first"
assert orc.stair_rule((1, 1, 1, 1)) == "second"
assert orc.stair_rule((5, 3)) == "first"
assert game_out((1, 2, 3), orc.another_succ).startswith("first")
assert game_out((2, 2), orc.another_succ).startswith("second")
assert game_out((5, 5, 4, 5), orc.another_succ).startswith("first")
print("official examples: all cross-checked against oracles")

# ==================================================================
# 2. hand-built edge cases
# ==================================================================
add("p15_1_nim_i_edge", "1\n2\n7 7\n", "second\n")       # XOR 0
add("p15_2_nim_ii_edge", "1\n1\n4\n", "second\n")             # 4 % 4 == 0
add("p15_3_stair_game_edge_n1", "1\n1\n5\n", "second\n")          # stair 1 only: no moves
add("p15_3_stair_game_edge_zeros", "1\n2\n0 0\n", "second\n")     # no balls at all
add("p15_4_stick_game_edge", "1 1\n1\n", "W\n")
add("p15_5_another_game_edge", "1\n1\n6\n", "second\n")             # all even
add("p15_6_counting_numbers_zero", "0 0\n", "1\n")                      # 0 counts (convention)
add("p15_6_counting_numbers_zero_lo", "0 10\n", "11\n")                 # 0..9 plus 10
add("p15_6_counting_numbers_reject", "100 100\n", "0\n")                # 100 has 0,0 adjacent
add("p15_7_dice_probability_one", "1 1 6\n", "1.000000\n")
add("p15_7_dice_probability_ge2", "1 2 6\n", "0.833333\n")              # 5/6
add("p15_8_candy_lottery_one", "5 1\n", "1.000000\n")
add("p15_8_candy_lottery_avg", "1 5\n", "3.000000\n")                # (1+5)/2
add("p15_9_inversion_probability_single", "1\n5\n", "0.000000\n")            # no pairs
add("p15_10_moving_robots_k1", "1\n", orc.round6_frac(orc.robots_exact(1)) + "\n")
add("op15_1_grundy_sequence_edge", "3 1\n1\n", "1 0 1\n")
add("op15_3_div11_zero", "0 11\n", "2\n")                    # 0 and 11
add("op15_4_mahonian_edge", "1 0\n", "1\n")
add("op15_4_mahonian_toobig", "3 4\n", "0\n")                   # k > max inversions
add("op15_5_coin_runs_k1", "1\n", "2\n")
add("op15_5_coin_runs_k20", "20\n", "2097150\n")
# Wythoff fixture: the cold pairs (Beatty positions) plus winning
# neighbors. EXPECTED OUTPUTS COME FROM BRUTE-FORCE GAME SEARCH (shared
# memo), cross-checked against the Beatty description — the fixture
# originally hardcoded four cold pairs and MISSED the (14,23) region,
# where the first (stamp-array) implementation of op15_6 was wrong.
_w6 = [(0, 0), (1, 2), (3, 5), (4, 7), (8, 13), (12, 20), (14, 23),
       (30, 30), (0, 1), (2, 3), (14, 24), (25, 40)]
_m6 = {}
_inp6 = f"{len(_w6)}\n" + "".join(f"{a} {b}\n" for a, b in _w6)
_out6 = "".join(
    "first\n" if orc.brute_win(p, orc.wythoff_succ, _m6) else "second\n"
    for p in _w6)
for (a, b), v in zip(_w6, _out6.split()):
    assert (v == "second") == orc.wythoff_cold(a, b), (a, b, v)
add("op15_6_wythoff_cold", _inp6, _out6)
add("op15_6_wythoff_first", "1\n0 1\n", "first\n")
add("op15_7_fence_paint_zero_paint", "1 0\n7\n", "7.000000\n")
add("op15_7_fence_paint_equal", "3 6\n3 3 3\n", "5.000000\n")      # 3 + 6/3
add("op15_7_fence_paint_low", "2 5\n0 10\n", "5.000000\n")

# Worked examples for the OPs — every prose example of this chapter is
# a committed fixture, oracle-verified like the rest:
_g_stick = orc.grundy_seq([1, 3, 4], 10)          # the Stick Game move set
assert _g_stick == [1, 0, 1, 2, 3, 2, 0, 1, 0, 1]
add("op15_1_grundy_sequence_stick", "10 3\n1 3 4\n",
    " ".join(map(str, _g_stick)) + "\n")
add("op15_2_cdq_3d_demo", "3\n1 1 1\n2 2 2\n3 1 3\n",
    f"{orc.cdq_brute([(1, 1, 1), (2, 2, 2), (3, 1, 3)])}\n")
assert orc.cdq_brute([(1, 1, 1), (2, 2, 2), (3, 1, 3)]) == 2
assert orc.mahonian_brute(4, 2) == 5              # n=4 row: 1 3 5 6 5 3 1
add("op15_4_mahonian_demo", "4 2\n", "5\n")
assert orc.coin_exact(3) == orc.coin_linear(3) == 14
add("op15_5_coin_runs_k3", "3\n", "14\n")
_d6 = [(0, 0), (1, 2), (3, 5), (0, 1)]            # three cold pairs + one win
_o6 = "".join("first\n" if orc.brute_win(p, orc.wythoff_succ)
              else "second\n" for p in _d6)
for (a, b), v in zip(_d6, _o6.split()):
    assert (v == "second") == orc.wythoff_cold(a, b), (a, b, v)
add("op15_6_wythoff_demo",
    f"{len(_d6)}\n" + "".join(f"{a} {b}\n" for a, b in _d6), _o6)
_h7 = [1, 2, 3, 10]                            # the §15.7 worked example
assert orc.round6_frac(orc.fence_exact(_h7, 5)) == "3.666667"  # 11/3
add("op15_7_fence_paint_worked", "4 5\n1 2 3 10\n", "3.666667\n")

# ==================================================================
# 3. seeded random instances — oracle-verified
# ==================================================================

# --- game programs: brute-force game search is the oracle ---
for g in range(4):
    t = rng.randint(1, 3)
    lines = [str(t)]
    pos = []
    for _ in range(t):
        n = rng.randint(1, 4)
        h = tuple(rng.randint(1, 8) for _ in range(n))
        pos.append(h)
        lines.append(str(n))
        lines.append(" ".join(map(str, h)))
    inp = "\n".join(lines) + "\n"
    out = "".join(game_out(h, orc.nim_succ) for h in pos)
    add(f"p15_1_nim_i_g{g}", inp, out)

for g in range(4):
    t = rng.randint(1, 3)
    lines = [str(t)]
    for _ in range(t):
        n = rng.randint(1, 4)
        h = tuple(rng.randint(1, 10) for _ in range(n))
        lines.append(str(n))
        lines.append(" ".join(map(str, h)))
        def s2(p):
            out = []
            for i in range(len(p)):
                for j in (1, 2, 3):
                    if j <= p[i]:
                        q = list(p)
                        q[i] -= j
                        out.append(tuple(q))
            return out
    inp = "\n".join(lines) + "\n"
    # recompute per test with the bounded move set
    outs = []
    for line_i in range(1, len(lines) - 1, 2):
        n_i = int(lines[line_i])
        heaps = tuple(int(v) for v in lines[line_i + 1].split())
        outs.append(game_out(heaps, s2))
    add(f"p15_2_nim_ii_g{g}", inp, "".join(outs))

for g in range(4):
    t = rng.randint(1, 3)
    lines = [str(t)]
    pos = []
    for _ in range(t):
        n = rng.randint(2, 5)
        p = tuple(rng.randint(0, 5) for _ in range(n))
        pos.append(p)
        lines.append(str(n))
        lines.append(" ".join(map(str, p)))
    inp = "\n".join(lines) + "\n"
    out = "".join(game_out(p, orc.stair_succ) for p in pos)
    add(f"p15_3_stair_game_g{g}", inp, out)

for g in range(4):
    t = rng.randint(1, 3)
    lines = [str(t)]
    pos = []
    for _ in range(t):
        n = rng.randint(1, 4)
        p = tuple(rng.randint(1, 7) for _ in range(n))
        pos.append(p)
        lines.append(str(n))
        lines.append(" ".join(map(str, p)))
    inp = "\n".join(lines) + "\n"
    out = "".join(game_out(p, orc.another_succ) for p in pos)
    add(f"p15_5_another_game_g{g}", inp, out)

for g in range(3):
    t = rng.randint(1, 5)
    lines = [str(t)]
    pairs = []
    for _ in range(t):
        a, b = rng.randint(0, 30), rng.randint(0, 30)
        pairs.append((a, b))
        lines.append(f"{a} {b}")
    inp = "\n".join(lines) + "\n"
    memo = {}
    out = "".join(
        "first\n" if orc.brute_win(p, orc.wythoff_succ, memo) else "second\n"
        for p in pairs)
    add(f"op15_6_wythoff_g{g}", inp, out)

# --- subtraction-game programs: memoized-recursion oracle ---
for g in range(4):
    n = rng.randint(1, 200)
    k = rng.randint(1, min(8, n))
    moves = sorted(rng.sample(range(1, n + 1), k))
    if 1 not in moves:
        moves[0] = 1
    inp = f"{n} {k}\n" + " ".join(map(str, moves)) + "\n"
    if g % 2 == 0:
        out = "".join("W" if orc.stick_g(moves, i) else "L"
                      for i in range(1, n + 1)) + "\n"
        add(f"p15_4_stick_game_g{g}", inp, out)
    else:
        seq = orc.grundy_seq(moves, n)
        add(f"op15_1_grundy_sequence_g{g}", inp, " ".join(map(str, seq)) + "\n")

for g in range(2):
    n = rng.randint(1, 300)
    k = rng.randint(1, min(12, n))
    moves = sorted(rng.sample(range(1, n + 1), k))  # 1 not forced: OP 15.1 allows any distinct set
    inp = f"{n} {k}\n" + " ".join(map(str, moves)) + "\n"
    seq = orc.grundy_seq(moves, n)
    add(f"op15_1_grundy_sequence_g{n + 100}", inp, " ".join(map(str, seq)) + "\n")

# --- digit DP programs: naive range enumeration ---
for g in range(5):
    a = rng.randint(0, 500)
    b = rng.randint(a, min(a + 30000, 30000))
    inp = f"{a} {b}\n"
    add(f"p15_6_counting_numbers_g{g}", inp, f"{orc.counting_brute(a, b)}\n")
for g in range(4):
    a = rng.randint(0, 500)
    b = rng.randint(a, min(a + 30000, 40000))
    inp = f"{a} {b}\n"
    add(f"op15_3_div11_g{g}", inp, f"{orc.div11_brute(a, b)}\n")
# big-range digit fixtures (oracle too slow — verify the rule on the
# answer's structure instead: f(10^18) via the closed form 10*9^17 + ...
# is checked in the stress script at moderate scale; here use exact
# counts the brute force CAN reach plus known landmarks)
assert orc.counting_brute(0, 99) == 91  # 0..9 (10) + 81 two-digit distinct-adjacent
assert orc.counting_brute(0, 9) == 10
add("p15_6_counting_numbers_landmark", "0 99\n", "91\n")
add("op15_3_div11_landmark", "0 110\n", "11\n")  # 0, 11, ..., 110

# --- probability programs: exact-rational oracles ---
for g in range(4):
    n = rng.randint(1, 20)
    a = rng.randint(1, max(1, 6 * n - 4))
    b = rng.randint(a, min(6 * n, a + 4 * n))
    inp = f"{n} {a} {b}\n"
    add(f"p15_7_dice_probability_g{g}", inp,
        orc.round6_frac(orc.dice_exact(n, a, b)) + "\n")
for g in range(4):
    n = rng.randint(1, 20)
    k = rng.randint(1, 20)
    inp = f"{n} {k}\n"
    add(f"p15_8_candy_lottery_g{g}", inp,
        orc.round6_frac(orc.candy_exact(n, k)) + "\n")
    if k ** n <= 500:
        assert orc.candy_exact(n, k) == orc.candy_brute(n, k)
for g in range(3):
    n = rng.randint(1, 5)
    r = [rng.randint(1, 12) for _ in range(n)]
    inp = f"{n}\n" + " ".join(map(str, r)) + "\n"
    add(f"p15_9_inversion_probability_g{g}", inp,
        orc.round6_frac(orc.inv_exact(n, r)) + "\n")
    if n <= 3:
        assert orc.inv_exact(n, r) == orc.inv_brute(n, r)
for g in range(4):
    k = rng.randint(1, 10)
    inp = f"{k}\n"
    add(f"p15_10_moving_robots_g{g}", inp,
        orc.round6_frac(orc.robots_exact(k)) + "\n")

# --- counting / dominance ---
for g in range(4):
    n = rng.randint(2, 40)
    xs = rng.sample(range(1, 200), n)
    pts = []
    for x in xs:
        pts.append((x, rng.randint(1, 60), rng.randint(1, 60)))
    inp = f"{n}\n" + "\n".join(f"{x} {y} {z}" for x, y, z in pts) + "\n"
    add(f"op15_2_cdq_3d_g{g}", inp, f"{orc.cdq_brute(pts)}\n")
for g in range(4):
    n = rng.randint(1, 7)
    max_k = n * (n - 1) // 2
    k = rng.randint(0, max_k)
    inp = f"{n} {k}\n"
    add(f"op15_4_mahonian_g{g}", inp, f"{orc.mahonian_brute(n, k)}\n")
for g in range(4):
    k = rng.randint(1, 25)
    inp = f"{k}\n"
    add(f"op15_5_coin_runs_g{g}", inp, f"{orc.coin_exact(k)}\n")
    assert orc.coin_linear(k) == orc.coin_exact(k)

# --- fence paint: exact rational candidates ---
for g in range(5):
    n = rng.randint(1, 6)
    h = [rng.randint(1, 40) for _ in range(n)]
    k = rng.randint(0, 60)
    inp = f"{n} {k}\n" + " ".join(map(str, h)) + "\n"
    add(f"op15_7_fence_paint_g{g}", inp,
        orc.round6_frac(orc.fence_exact(h, k)) + "\n")

# ==================================================================
# reference components: fixed demos, no input
# ==================================================================
add("ref_sg_demo", "", orc.ref_sg_expected())
add("ref_numerical_demo", "", orc.ref_num_expected())

# ==================================================================
# write everything
# ==================================================================
for name, inp, out in fixtures:
    with open(os.path.join(HERE, name + ".in"), "w") as f:
        f.write(inp)
    with open(os.path.join(HERE, name + ".out"), "w") as f:
        f.write(out)
print(f"wrote {len(fixtures)} fixtures to tests/")
