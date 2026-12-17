#!/usr/bin/env bash
# Max-constraint timing check for the Ch. 4 harness.
set -u
cd "$(dirname "$0")/.."
B=build
mkdir -p /tmp/ch04_timing
t() { # t <label> <program> <input-file>
    local s=$(date +%s%N)
    ./$B/$2 < "$3" > /dev/null
    local e=$(date +%s%N)
    echo "$1: $(( (e - s) / 1000000 )) ms"
}

# p4_1: full 10^6 sieve + 10^5 queries at max value
python3 -c "
import random
rng = random.Random(7)
print(100000)
for _ in range(100000): print(rng.randint(1, 10**6))
" > /tmp/ch04_timing/p41.in
t "p4_1 sieve+1e5 queries" p4_1_divisor_count /tmp/ch04_timing/p41.in

# p4_2: n = 10^12
echo 1000000000000 > /tmp/ch04_timing/p42.in
t "p4_2 n=1e12 blocks" p4_2_divisor_sum /tmp/ch04_timing/p42.in

# p4_3: worst case — all values 1, full downward harmonic scan
python3 -c "
print(200000)
print(' '.join(['1'] * 200000))
" > /tmp/ch04_timing/p43.in
t "p4_3 worst scan (2e5 ones)" p4_3_max_gcd_pair /tmp/ch04_timing/p43.in
# and the realistic max: 2e5 random values <= 1e6
python3 -c "
import random
rng = random.Random(7)
print(200000)
print(' '.join(str(rng.randint(1, 10**6)) for _ in range(200000)))
" > /tmp/ch04_timing/p43b.in
t "p4_3 random 2e5 vals" p4_3_max_gcd_pair /tmp/ch04_timing/p43b.in

# p4_4: n = 1e5 factor pairs (k up to 1e9)
python3 -c "
import random
rng = random.Random(7)
primes = [2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,999983,99991]
print(100000)
for _ in range(100000):
    print(rng.choice(primes), rng.randint(1, 10**9))
" > /tmp/ch04_timing/p44.in
t "p4_4 1e5 pairs" p4_4_divisor_analysis /tmp/ch04_timing/p44.in

# p4_7: k=20 first primes, n=1e18 (DFS worst case)
python3 -c "
primes=[2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71]
print('1000000000000000000 20')
print(' '.join(map(str, primes)))
" > /tmp/ch04_timing/p47.in
t "p4_7 k=20 n=1e18" p4_7_prime_multiples /tmp/ch04_timing/p47.in

# p4_8/p4_9: 1e6 factorial tables + 1e5 queries
python3 -c "
import random
rng = random.Random(7)
print(100000)
for _ in range(100000):
    a = rng.randint(0, 10**6); print(a, rng.randint(0, a))
" > /tmp/ch04_timing/p48.in
t "p4_8 table+1e5 queries" p4_8_binomial_coefficients /tmp/ch04_timing/p48.in
echo 1000000 > /tmp/ch04_timing/p49.in
t "p4_9 n=1e6" p4_9_bracket_sequences /tmp/ch04_timing/p49.in

# op4_1: 10^7 SPF sieve + 1e5 queries
python3 -c "
import random
rng = random.Random(7)
print(100000)
for _ in range(100000): print(rng.randint(1, 10**7))
" > /tmp/ch04_timing/op41.in
t "op4_1 sieve1e7+1e5 queries" op4_1_spf_factorize /tmp/ch04_timing/op41.in

# op4_3: 2e6 factorial table + query
echo "1000000 1000000 500000 500000" > /tmp/ch04_timing/op43.in
t "op4_3 table 2e6" op4_3_grid_path_avoid /tmp/ch04_timing/op43.in

# op4_4: m = prime near 1e12 (worst trial division) + n=1e18
echo "1000000000000000000 999999999989" > /tmp/ch04_timing/op44a.in
t "op4_4 m~1e12 prime" op4_4_coprime_count /tmp/ch04_timing/op44a.in
python3 -c "
primes=[2,3,5,7,11,13,17,19,23,29,31]   # 11 primes: most any m<=10^12 has
m=1
for p in primes: m*=p
print('1000000000000000000', m)
" > /tmp/ch04_timing/op44b.in
t "op4_4 11-prime m, n=1e18" op4_4_coprime_count /tmp/ch04_timing/op44b.in

# op4_5: k=10, n=1e18
echo "10
1 2 3 4 5 6 7 8 9 10
1 1 2 3 5 8 13 21 34 55
1000000000000000000" > /tmp/ch04_timing/op45.in
t "op4_5 k=10 n=1e18" op4_5_recurrence_matrix /tmp/ch04_timing/op45.in

# p4_10: n=1e18
echo 1000000000000000000 > /tmp/ch04_timing/p410.in
t "p4_10 n=1e18" p4_10_fibonacci /tmp/ch04_timing/p410.in

# p4_5/p4_6: 2e5/1e5 max queries
python3 -c "
import random
rng = random.Random(7)
print(200000)
for _ in range(200000): print(rng.randint(0, 10**9), rng.randint(0, 10**9))
" > /tmp/ch04_timing/p45.in
t "p4_5 2e5 queries" p4_5_exponentiation /tmp/ch04_timing/p45.in
python3 -c "
import random
rng = random.Random(7)
print(100000)
for _ in range(100000): print(rng.randint(0, 10**9), rng.randint(0, 10**9), rng.randint(0, 10**9))
" > /tmp/ch04_timing/p46.in
t "p4_6 1e5 queries" p4_6_exponentiation_tower /tmp/ch04_timing/p46.in