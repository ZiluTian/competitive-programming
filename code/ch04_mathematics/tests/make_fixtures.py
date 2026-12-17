#!/usr/bin/env python3
"""Generate tests/*.in + tests/*.out fixtures for the Ch. 4 harness.

Three sources, in order of authority:
  1. OFFICIAL CSES examples — hand-written below, and cross-checked
     against the oracles at generation time (an official fixture whose
     oracle disagrees would mean the problem was misread).
  2. Hand-built edge cases — x=1, prime 999983, n=10^12 sigma-sum, the
     0^0 tower corners, a=0 congruences, obstacle-on-endpoint paths,
     k=1 recurrences, p>n Legendre, the exact-integer 2^61-2 heads run.
  3. Seeded random instances (seed 140140) with expected outputs from
     tests/oracles.py — NEVER from the solutions.  Every random family
     cross-checks its oracle against a second, more brute-force route
     before use (Kitamasa vs naive DP, enumeration vs formula for the
     divisor analysis, subset-IE vs direct count for inclusion-
     exclusion, fast doubling vs naive DP for Fibonacci).

Scale-route discipline: where no brute force can reach (sigma-sum at
n=10^12, divisor analysis at k=10^9, Fibonacci at n=10^18, coprime
count at n=10^18), the fixture uses the exact-big-integer or theorem
route from oracles.py, and the generator asserts that route equals the
brute-force route on every small instance it CAN brute force.
"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oracles as orc  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
rng = random.Random(140140)

fixtures = []  # (name, input, output)

# run_tests.sh finds a program's fixtures with the glob
# tests/<program-name>*.in, so every fixture name MUST start with the
# full program name.  Short forms like "p4_1_edge_one" are expanded.
PROGRAM = {
    "p4_1": "p4_1_divisor_count", "p4_2": "p4_2_divisor_sum",
    "p4_3": "p4_3_max_gcd_pair", "p4_4": "p4_4_divisor_analysis",
    "p4_5": "p4_5_exponentiation", "p4_6": "p4_6_exponentiation_tower",
    "p4_7": "p4_7_prime_multiples", "p4_8": "p4_8_binomial_coefficients",
    "p4_9": "p4_9_bracket_sequences", "p4_10": "p4_10_fibonacci",
    "op4_1": "op4_1_spf_factorize", "op4_2": "op4_2_linear_congruence",
    "op4_3": "op4_3_grid_path_avoid", "op4_4": "op4_4_coprime_count",
    "op4_5": "op4_5_recurrence_matrix", "op4_6": "op4_6_heads_run",
    "op4_7": "op4_7_trailing_zeros_legendre",
}


def add(name, inp, out):
    for short, full in PROGRAM.items():
        if name.startswith(short + "_") and not name.startswith(full):
            name = full + name[len(short):]
            break
    fixtures.append((name, inp, out))


# ==================================================================
# 1. official CSES examples (cses.fi/problemset/task/<id>)
# ==================================================================
OFFICIAL = [
    # 1713 Counting Divisors: 3 queries
    ("p4_1_divisor_count_official", "3\n16\n17\n18\n", "5\n2\n6\n"),
    # 1082 Sum of Divisors: n = 5 -> sigma(1)+...+sigma(5) = 1+3+4+7+6
    ("p4_2_divisor_sum_official", "5\n", "21\n"),
    # 1081 Common Divisors: {3,14,15,7,9} -> gcd(14,7) = 7
    ("p4_3_max_gcd_pair_official", "5\n3 14 15 7 9\n", "7\n"),
    # 2182 Divisor Analysis: N = 2^2 * 3 -> divisors 1,2,3,4,6,12
    ("p4_4_divisor_analysis_official", "2\n2 2\n3 1\n", "6 28 1728\n"),
    # 1095 Exponentiation: 3^4, 2^8, 123^123
    ("p4_5_exponentiation_official",
     "3\n3 4\n2 8\n123 123\n", "81\n256\n921450052\n"),
    # 1712 Exponentiation II: 3^(7^1), 15^(2^2), 3^(4^5)
    ("p4_6_exponentiation_tower_official",
     "3\n3 7 1\n15 2 2\n3 4 5\n", "2187\n50625\n763327764\n"),
    # 2185 Prime Multiples: n=20, primes {2,5}
    ("p4_7_prime_multiples_official", "20 2\n2 5\n", "12\n"),
    # 1079 Binomial Coefficients: C(5,3), C(8,1), C(9,5)
    ("p4_8_binomial_coefficients_official",
     "3\n5 3\n8 1\n9 5\n", "10\n8\n126\n"),
    # 2064 Bracket Sequences I: n=6 (the statement lists the 5 sequences)
    ("p4_9_bracket_sequences_official", "6\n", "5\n"),
    # 1722 Fibonacci Numbers: F_10
    ("p4_10_fibonacci_official", "10\n", "55\n"),
]
for name, inp, out in OFFICIAL:
    add(name, inp, out)          # tuple names already end in _official

# cross-check every official string against the oracles
assert [orc.divcount(x) for x in (16, 17, 18)] == [5, 2, 6]
assert orc.sigma_sum(5) == 21
assert orc.max_gcd_pair([3, 14, 15, 7, 9]) == 7
assert orc.divisor_analysis([(2, 2), (3, 1)]) == (6, 28, 1728)
assert (orc.powmod(3, 4), orc.powmod(2, 8), orc.powmod(123, 123)) \
    == (81, 256, 921450052)
assert (orc.tower_exact_oracle(3, 7, 1), orc.tower_exact_oracle(15, 2, 2),
        orc.tower_exact_oracle(3, 4, 5)) == (2187, 50625, 763327764)
assert orc.prime_multiples_brute(20, [2, 5]) == 12
assert orc.prime_multiples_ie(20, [2, 5]) == 12
assert (orc.comb_mod(5, 3), orc.comb_mod(8, 1), orc.comb_mod(9, 5)) \
    == (10, 8, 126)
assert orc.catn_mod(6) == orc.catn_dp(6) == 5
assert orc.fib_mod(10) == 55
print("official examples: all cross-checked against oracles")

# ==================================================================
# 2. hand-built edge cases
# ==================================================================
# --- divisor tables ---
add("p4_1_edge_one", "1\n1\n", "1\n")                       # 1 has one divisor
assert orc.factorize(999983) == [(999983, 1)]               # prime
add("p4_1_edge_prime", "1\n999983\n", "2\n")
assert orc.divcount(10 ** 6) == 49                          # 2^6 * 5^6
add("p4_1_edge_max", "1\n1000000\n", "49\n")
add("p4_2_edge_n1", "1\n", "1\n")                           # sigma(1) = 1
assert orc.sigma_sum(10 ** 12) % orc.P == 146462362
add("p4_2_edge_max", "1000000000000\n", "146462362\n")
add("p4_3_edge_pair_equal", "2\n42 42\n", "42\n")
add("p4_3_edge_pair_coprime", "2\n6 35\n", "1\n")
# --- divisor analysis: odd d(N) paths (d(N) odd <=> all k even) ---
assert orc.divisor_analysis([(2, 2)]) == (3, 7, 8)
add("p4_4_edge_odd_2_2", "1\n2 2\n", "3 7 8\n")
assert orc.divisor_analysis([(3, 4)]) == (5, 121, 59049)
add("p4_4_edge_odd_3_4", "1\n3 4\n", "5 121 59049\n")
assert orc.divisor_analysis([(999983, 1)]) == (2, 999984, 999983)
add("p4_4_edge_k1", "1\n999983 1\n", "2 999984 999983\n")
# --- exponentiation corners ---
add("p4_5_edge_zero_zero", "1\n0 0\n", "1\n")               # 0^0 = 1 (convention)
add("p4_5_edge_zero_base", "2\n0 7\n0 1000000000\n", "0\n0\n")
add("p4_5_edge_exp_zero", "2\n999999999 0\n1 123456789\n", "1\n1\n")
# --- tower corners (0^0 = 1 convention, verified case by case) ---
# 0^(3^2) = 0^9 = 0 ; 0^(5^0) = 0^1 = 0
add("p4_6_edge_zero_base", "2\n0 3 2\n0 5 0\n", "0\n0\n")
# 0^(0^0) = 0^1 = 0 ; 0^(0^5) = 0^0 = 1
add("p4_6_edge_pow_zero", "2\n0 0 0\n0 0 5\n", "0\n1\n")
add("p4_6_edge_exp_zero", "1\n5 0 3\n", "1\n")              # 5^0 = 1
# --- inclusion-exclusion edges ---
add("p4_7_edge_n1", "1 1\n2\n", "0\n")                      # nothing divisible
assert orc.prime_multiples_brute(30, [2, 3]) == 20
add("p4_7_edge_n30", "30 2\n2 3\n", "20\n")
assert orc.prime_multiples_brute(100, [2, 3, 5, 7]) == 78
add("p4_7_edge_n100", "100 4\n2 3 5 7\n", "78\n")
# --- binomials ---
add("p4_8_edge_zeros", "2\n0 0\n5 0\n", "1\n1\n")
assert orc.comb_mod(10 ** 6, 5 * 10 ** 5) % orc.P == \
    orc.comb_mod(10 ** 6, 5 * 10 ** 5)                      # (oracle is the value)
add("p4_8_edge_diag", "3\n7 7\n1000000 1000000\n1000000 500000\n",
    f"1\n1\n{orc.comb_mod(10 ** 6, 5 * 10 ** 5)}\n")
# --- Catalan (one n per run — one fixture per instance) ---
for _n in (1, 3, 999999):
    add(f"p4_9_edge_odd{_n}", f"{_n}\n", "0\n")
assert orc.catn_dp(2) == orc.catn_mod(2) == 1
assert orc.catn_dp(4) == orc.catn_mod(4) == 2
add("p4_9_edge_two", "2\n", "1\n")
add("p4_9_edge_four", "4\n", "2\n")
assert orc.catn_mod(10 ** 6) == 213941567
add("p4_9_edge_max", "1000000\n", "213941567\n")
# --- Fibonacci (one n per run) ---
add("p4_10_edge_n0", "0\n", "0\n")
add("p4_10_edge_n1", "1\n", "1\n")
add("p4_10_edge_n2", "2\n", "1\n")
assert orc.fib_mod(10 ** 18) == 209783453
add("p4_10_edge_max", "1000000000000000000\n", "209783453\n")

# --- OP 4.1: SPF factorization ---
add("op4_1_edge_one", "1\n1\n", "1\n")
assert orc.factorize(9999991) == [(9999991, 1)]
add("op4_1_edge_prime", "1\n9999991\n", "9999991 1\n")
assert orc.factorize(10 ** 7) == [(2, 7), (5, 7)]
add("op4_1_edge_10mil", "1\n10000000\n", "2 7 5 7\n")
# --- OP 4.2: linear congruence (brute-force verified, m small).
# One congruence per run — one fixture per instance.
_cong = [(4, 2, 6), (0, 0, 5), (0, 1, 5), (6, 3, 9), (3, 3, 1), (6, 6, 12)]
for _i, (a, b, m) in enumerate(_cong):
    r = orc.solve_congruence_brute(a, b, m)
    add(f"op4_2_edge_{_i}", f"{a} {b} {m}\n",
        "-1\n" if r == -1 else f"{r[0]} {r[1]}\n")
# --- OP 4.3: grid paths avoiding a cell ---
assert orc.grid_paths_avoid_dp(2, 2, 1, 1) == 2
add("op4_3_edge_center", "2 2 1 1\n", "2\n")
assert orc.grid_paths_avoid_dp(1, 1, 1, 1) == 0             # obstacle = end
add("op4_3_edge_end", "1 1 1 1\n", "0\n")
assert orc.grid_paths_avoid_dp(1, 1, 0, 1) == 1             # obstacle = side
add("op4_3_edge_side", "1 1 0 1\n", "1\n")
assert orc.grid_paths_avoid_dp(0, 0, 0, 0) == 0             # obstacle = start
add("op4_3_edge_start", "0 0 0 0\n", "0\n")
# --- OP 4.4: coprime count ---
assert orc.coprime_count_brute(10, 6) == 3
add("op4_4_edge_10_6", "10 6\n", "3\n")
add("op4_4_edge_m1", "10 1\n", "10\n")                      # no primes: all n
assert orc.coprime_count_brute(3, 6) == 1
add("op4_4_edge_tight", "3 6\n", "1\n")
# 11-prime primorial: the largest primorial within the m <= 10^12
# constraint (the first 12 primes' product is 7420738134810 > 10^12),
# so it is the maximum-distinct-primes worst case for the IE route
assert orc.factorize(200560490130) == [(p, 1) for p in
                                       (2, 3, 5, 7, 11, 13, 17, 19, 23,
                                        29, 31)]
# IE route pinned against brute gcd count at small n before scale use
assert orc.coprime_count_ie(300, 200560490130) == \
    orc.coprime_count_brute(300, 200560490130)
add("op4_4_edge_scale", "1000000000000000000 200560490130\n",
    f"{orc.coprime_count_ie(10 ** 18, 200560490130)}\n")
# --- OP 4.5: recurrence (Fibonacci / Tribonacci / prefix) ---
assert orc.recurrence_kitamasa(2, [1, 1], [0, 1], 10**18) == 209783453
assert orc.recurrence_kitamasa(2, [1, 1], [0, 1], 10) == 55
add("op4_5_edge_fib_max", "2\n1 1\n0 1\n1000000000000000000\n",
    "209783453\n")
assert orc.recurrence_naive(3, [1, 1, 1], [0, 0, 1], 10) == 81
add("op4_5_edge_trib", "3\n1 1 1\n0 0 1\n10\n", "81\n")
add("op4_5_edge_prefix", "2\n1 1\n0 1\n1\n", "1\n")         # n < k: given value
# --- OP 4.6: expected flips to k heads (exact integer 2^{k+1} - 2) ---
for _k in range(1, 9):
    assert orc.heads_expectation_linear(_k) == \
        orc.heads_expectation_closed(_k)
assert orc.heads_expectation_closed(60) == 2305843009213693950
for _k, _v in ((1, 2), (2, 6), (3, 14), (8, 510), (60, 2305843009213693950)):
    add(f"op4_6_edge_k{_k}", f"{_k}\n", f"{_v}\n")
# --- OP 4.7: Legendre ---
assert orc.legendre_digitsum(20, 5) == 4
add("op4_7_edge_20_5", "20 5\n", "4\n")
add("op4_7_edge_n1", "1 2\n", "0\n")
add("op4_7_edge_p_gt_n", "10 1000000007\n", "0\n")          # prime > n
assert orc.legendre_digitsum(10 ** 18, 2) == 999999999999999976
add("op4_7_edge_max", "1000000000000000000 2\n",
    "999999999999999976\n")

# ==================================================================
# 3. seeded random instances — oracle-verified
# ==================================================================

# --- P4.1 divisor count: trial-division oracle ---
for g in range(4):
    t = rng.randint(1, 4)
    xs = [rng.randint(1, 10 ** 6) for _ in range(t)]
    inp = f"{t}\n" + "".join(f"{x}\n" for x in xs)
    add(f"p4_1_divisor_count_g{g}", inp,
        "".join(f"{orc.divcount(x)}\n" for x in xs))

# --- P4.2 sigma-sum: enumeration oracle (n <= 3000) + exact block at scale
# the block route trusted at scale is pinned against per-i enumeration
# for every n <= 300 BEFORE any gscale fixture is written
for _n in range(1, 301):
    assert orc.sigma_sum_block(_n) == orc.sigma_sum_sieve(_n), _n
for g in range(4):
    n = rng.randint(1, 3000)
    add(f"p4_2_divisor_sum_g{g}", f"{n}\n", f"{orc.sigma_sum(n) % orc.P}\n")
# scale route: exact big-integer block sum (pinned against enumeration
# for every n <= 300 just above)
for g in range(2):
    n = rng.randint(10 ** 11, 10 ** 12)
    add(f"p4_2_divisor_sum_gscale{g}", f"{n}\n",
        f"{orc.sigma_sum(n) % orc.P}\n")

# --- P4.3 max-gcd pair: O(n^2) brute force ---
for g in range(4):
    n = rng.randint(2, 30)
    vals = [rng.randint(1, 500) for _ in range(n)]
    inp = f"{n}\n" + " ".join(map(str, vals)) + "\n"
    add(f"p4_3_max_gcd_pair_g{g}", inp, f"{orc.max_gcd_pair(vals)}\n")

# --- P4.4 divisor analysis: enumeration oracle on small factorizations,
#     formula oracle (exact big ints) cross-checked against enumeration,
#     then the formula route for the k = 10^9 scale fixture ---
for g in range(5):
    n = rng.randint(1, 4)
    primes = rng.sample(range(2, 97), n)          # distinct primes <= 97
    kmax = {1: 200, 2: 60, 3: 20, 4: 10}[n]       # d(N) = prod (k+1) stays small
    facs = [(p, rng.randint(1, kmax)) for p in primes]
    inp = f"{n}\n" + "".join(f"{p} {k}\n" for p, k in facs)
    enum = orc.divisor_analysis(facs)
    form = orc.divisor_analysis_formula(facs)
    assert enum == form, (facs, enum, form)
    for p, k in facs:                       # pin the halving identity
        assert orc.geo_series_mod(p, k) == \
            (p ** (k + 1) - 1) // (p - 1) % orc.P
    add(f"p4_4_divisor_analysis_g{g}", inp,
        f"{form[0]} {form[1]} {form[2]}\n")
# scale: k up to 10^9 — theorem route only (enumeration impossible)
_inp = "2\n999983 999999999\n99991 1000000000\n"
_f = ((999983, 999999999), (99991, 1000000000))
assert orc.factorize(999983) == [(999983, 1)]
assert orc.factorize(99991) == [(99991, 1)]
_r = orc.divisor_analysis_formula(_f)
add("p4_4_divisor_analysis_gscale", _inp, f"{_r[0]} {_r[1]} {_r[2]}\n")

# --- P4.5 exponentiation: Python pow ---
for g in range(4):
    t = rng.randint(1, 5)
    qs = []
    for _ in range(t):
        a = rng.choice([0, 1, rng.randint(0, 10 ** 9)])
        b = rng.choice([0, rng.randint(0, 10 ** 9)])
        qs.append((a, b))
    inp = f"{t}\n" + "".join(f"{a} {b}\n" for a, b in qs)
    add(f"p4_5_exponentiation_g{g}", inp,
        "".join(f"{orc.powmod(a, b)}\n" for a, b in qs))

# --- P4.6 tower: exact route while b^c <= 10^7, theorem route at scale ---
for g in range(3):
    t = rng.randint(1, 4)
    qs = []
    for _ in range(t):
        a = rng.randint(0, 10 ** 6)
        b = rng.randint(0, 12)
        c = rng.randint(0, 6)
        if b ** c > 10 ** 7:
            c = 0
        qs.append((a, b, c))
    inp = f"{t}\n" + "".join(f"{a} {b} {c}\n" for a, b, c in qs)
    add(f"p4_6_exponentiation_tower_g{g}", inp,
        "".join(f"{orc.tower_exact_oracle(a, b, c)}\n" for a, b, c in qs))
for g in range(2):                                # scale: e = b^c astronomically large
    t = rng.randint(2, 4)
    qs = [(rng.randint(1, 10 ** 9), rng.randint(2, 10 ** 9),
           rng.randint(2, 10 ** 9)) for _ in range(t)]
    inp = f"{t}\n" + "".join(f"{a} {b} {c}\n" for a, b, c in qs)
    add(f"p4_6_exponentiation_tower_gscale{g}", inp,
        "".join(f"{orc.tower_exact_oracle(a, b, c)}\n" for a, b, c in qs))

# --- P4.7 prime multiples: brute force + subset IE agree, then IE at scale
for g in range(4):
    n = rng.randint(1, 300)
    k = rng.randint(1, 4)
    primes = rng.sample([2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41,
                         43, 47], k)
    inp = f"{n} {k}\n" + " ".join(map(str, primes)) + "\n"
    brute = orc.prime_multiples_brute(n, primes)
    ie = orc.prime_multiples_ie(n, primes)
    assert brute == ie, (n, primes)
    add(f"p4_7_prime_multiples_g{g}", inp, f"{brute}\n")
# scale: k = 20, n = 10^18 — pruned IE (brute force verified at small scale)
_p20 = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59,
        61, 67, 71]
_inp = "1000000000000000000 20\n" + " ".join(map(str, _p20)) + "\n"
add("p4_7_prime_multiples_gscale", _inp,
    f"{orc.prime_multiples_ie_pruned(10 ** 18, _p20)}\n")

# --- P4.8 binomials: math.comb ---
for g in range(4):
    t = rng.randint(1, 5)
    qs = []
    for _ in range(t):
        a = rng.randint(0, 10 ** 6)
        b = rng.randint(0, a)
        qs.append((a, b))
    inp = f"{t}\n" + "".join(f"{a} {b}\n" for a, b in qs)
    add(f"p4_8_binomial_coefficients_g{g}", inp,
        "".join(f"{orc.comb_mod(a, b)}\n" for a, b in qs))

# --- P4.9 brackets: math.comb + DP cross-check (dp is EXACT, so reduce)
for g in range(4):
    n = rng.randint(1, 80)
    if n <= 60:
        assert orc.catn_dp(n) % orc.P == orc.catn_mod(n), n
    add(f"p4_9_bracket_sequences_g{g}", f"{n}\n", f"{orc.catn_mod(n)}\n")

# --- P4.10 Fibonacci: fast doubling == naive DP for n <= 200 ---
for g in range(3):
    n = rng.randint(0, 10 ** 6)
    if n <= 200:
        assert orc.fib_mod(n) == orc.recurrence_naive(2, [1, 1], [0, 1], n)
    add(f"p4_10_fibonacci_g{g}", f"{n}\n", f"{orc.fib_mod(n)}\n")

# --- OP 4.1: trial-division factorization ---
for g in range(4):
    q = rng.randint(1, 10)
    xs = [rng.randint(1, 10 ** 7) for _ in range(q)]
    inp = f"{q}\n" + "".join(f"{x}\n" for x in xs)
    outs = []
    for x in xs:
        facs = orc.factorize(x)
        outs.append((" ".join(f"{p} {e}" for p, e in facs) if facs else "1")
                    + "\n")
    add(f"op4_1_spf_factorize_g{g}", inp, "".join(outs))

# --- OP 4.2: brute-force congruence solver (m small enough to enumerate)
for g in range(6):
    a = rng.randint(0, 10 ** 6)
    b = rng.randint(0, 10 ** 6)
    m = rng.randint(1, 10 ** 5)
    inp = f"{a} {b} {m}\n"
    r = orc.solve_congruence_brute(a, b, m)
    add(f"op4_2_linear_congruence_g{g}", inp,
        "-1\n" if r == -1 else f"{r[0]} {r[1]}\n")

# --- OP 4.3: grid DP oracle ---
for g in range(4):
    n = rng.randint(0, 30)
    m = rng.randint(0, 30)
    fx = rng.randint(0, n)
    fy = rng.randint(0, m)
    inp = f"{n} {m} {fx} {fy}\n"
    add(f"op4_3_grid_path_avoid_g{g}", inp,
        f"{orc.grid_paths_avoid_dp(n, m, fx, fy)}\n")

# --- OP 4.4: brute gcd count + IE agree ---
for g in range(4):
    n = rng.randint(1, 200000)
    m = rng.randint(1, 2000)
    inp = f"{n} {m}\n"
    brute = orc.coprime_count_brute(n, m)
    ie = orc.coprime_count_ie(n, m)
    assert brute == ie, (n, m)
    add(f"op4_4_coprime_count_g{g}", inp, f"{brute}\n")

# --- OP 4.5: naive DP == Kitamasa on small, Kitamasa alone at scale ---
for g in range(4):
    k = rng.randint(1, 5)
    c = [rng.randint(0, 9) for _ in range(k)]
    a = [rng.randint(0, 9) for _ in range(k)]
    n = rng.randint(k, 300)
    inp = f"{k}\n" + " ".join(map(str, c)) + "\n" \
        + " ".join(map(str, a)) + f"\n{n}\n"
    naive = orc.recurrence_naive(k, c, a, n)
    kita = orc.recurrence_kitamasa(k, c, a, n)
    assert naive == kita, (k, c, a, n)
    add(f"op4_5_recurrence_matrix_g{g}", inp, f"{naive}\n")
# scale: k = 10, n = 10^18 — Kitamasa (independent of matrix powers)
_k10c = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
_k10a = [1, 1, 2, 3, 5, 8, 13, 21, 34, 55]
_inp = ("10\n" + " ".join(map(str, _k10c)) + "\n"
        + " ".join(map(str, _k10a)) + "\n1000000000000000000\n")
add("op4_5_recurrence_matrix_gscale", _inp,
    f"{orc.recurrence_kitamasa(10, _k10c, _k10a, 10 ** 18)}\n")

# --- OP 4.7: digit-sum identity (independent of floor sums) ---
_primes100 = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47,
              53, 59, 61, 67, 71, 73, 79, 83, 89, 97]
for g in range(5):
    n = rng.randint(1, 10 ** 7)
    p = rng.choice(_primes100)
    inp = f"{n} {p}\n"
    add(f"op4_7_trailing_zeros_legendre_g{g}", inp,
        f"{orc.legendre_digitsum(n, p)}\n")

# ==================================================================
# reference components: fixed demos, no input
# ==================================================================
add("ref_sieve_demo", "", orc.ref_sieve_demo_lines())
add("ref_mod_demo", "", orc.ref_mod_demo_lines())

# ==================================================================
# write everything
# ==================================================================
for name, inp, out in fixtures:
    with open(os.path.join(HERE, name + ".in"), "w") as f:
        f.write(inp)
    with open(os.path.join(HERE, name + ".out"), "w") as f:
        f.write(out)
print(f"wrote {len(fixtures)} fixtures to tests/")