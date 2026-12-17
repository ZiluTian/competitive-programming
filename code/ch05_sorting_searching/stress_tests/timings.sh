#!/usr/bin/env bash
# Max-constraint timing check for the Ch. 5 harness.
set -u
cd "$(dirname "$0")/.."
B=build
mkdir -p /tmp/ch05_timing
t() { # t <label> <program> <input-file>
    local s=$(date +%s%N)
    ./$B/$2 < "$3" > /dev/null
    local e=$(date +%s%N)
    echo "$1: $(( (e - s) / 1000000 )) ms"
}

# p5_1: n = 2*10^5, values up to 10^9
python3 -c "
import random
rng = random.Random(7)
print(200000)
print(' '.join(str(rng.randint(1, 10**9)) for _ in range(200000)))
" > /tmp/ch05_timing/p51.in
t "p5_1 n=2e5" p5_1_distinct_numbers /tmp/ch05_timing/p51.in

# p5_2: n = 2*10^5, values in [1, 10] with x = 10^9 -> GUARANTEED impossible
# (max pair sum 20): every i scans an empty/miss bucket — the worst case.
python3 -c "
import random
rng = random.Random(7)
print(200000, 10**9)
print(' '.join(str(rng.randint(1, 10)) for _ in range(200000)))
" > /tmp/ch05_timing/p52.in
t "p5_2 n=2e5 impossible" p5_2_sum_two_values /tmp/ch05_timing/p52.in

# p5_3: n = 5000 -> O(n^2) = 2.5*10^7 two-pointer steps.  Values in [1,100]
# with x = 10^9 -> GUARANTEED impossible (max triple sum 300): full scan.
python3 -c "
import random
rng = random.Random(7)
print(5000, 10**9)
print(' '.join(str(rng.randint(1, 100)) for _ in range(5000)))
" > /tmp/ch05_timing/p53.in
t "p5_3 n=5000 O(n^2)" p5_3_sum_three_values /tmp/ch05_timing/p53.in

# p5_4: n = 1000 -> 5*10^5 pairs.  Values in [1, 10] with x = 10^9 make the
# target GUARANTEED impossible (max 4-value sum is 40), so every pair lookup
# misses: the worst case for the hash path.
python3 -c "
import random
rng = random.Random(7)
print(1000, 10**9)
print(' '.join(str(rng.randint(1, 10)) for _ in range(1000)))
" > /tmp/ch05_timing/p54.in
t "p5_4 n=1000 impossible" p5_4_sum_four_values /tmp/ch05_timing/p54.in

# p5_5: n = 2*10^5 ranges
python3 -c "
import random
rng = random.Random(7)
seen = set()
out = []
while len(out) < 200000:
    x = rng.randint(1, 10**9 - 2)
    y = x + rng.randint(1, 10**9 - x)
    if (x, y) not in seen:
        seen.add((x, y)); out.append((x, y))
print(200000)
for x, y in out: print(x, y)
" > /tmp/ch05_timing/p55.in
t "p5_5 n=2e5 ranges" p5_5_nested_ranges_check /tmp/ch05_timing/p55.in

# p5_6: n = 2*10^5 ranges, two Fenwick passes
python3 -c "
import random
rng = random.Random(7)
seen = set()
out = []
while len(out) < 200000:
    x = rng.randint(1, 10**9 - 2)
    y = x + rng.randint(1, 10**9 - x)
    if (x, y) not in seen:
        seen.add((x, y)); out.append((x, y))
print(200000)
for x, y in out: print(x, y)
" > /tmp/ch05_timing/p56.in
t "p5_6 n=2e5 Fenwick" p5_6_nested_ranges_count /tmp/ch05_timing/p56.in

# p5_7: n = 2*10^5, k = 1 (answer = sum; ~48 binary-search iterations)
python3 -c "
import random
rng = random.Random(7)
print(200000, 1)
print(' '.join(str(rng.randint(1, 10**9)) for _ in range(200000)))
" > /tmp/ch05_timing/p57.in
t "p5_7 n=2e5 k=1" p5_7_array_division /tmp/ch05_timing/p57.in
# and k = n/2 (mid-range answer, same iteration count)
python3 -c "
import random
rng = random.Random(7)
print(200000, 100000)
print(' '.join(str(rng.randint(1, 10**9)) for _ in range(200000)))
" > /tmp/ch05_timing/p57b.in
t "p5_7 n=2e5 k=1e5" p5_7_array_division /tmp/ch05_timing/p57b.in

# p5_8: x = 10^9, n = 2*10^5 set/multiset ops
python3 -c "
import random
rng = random.Random(7)
print(10**9, 200000)
print(' '.join(str(p) for p in rng.sample(range(1, 10**9), 200000)))
" > /tmp/ch05_timing/p58.in
t "p5_8 n=2e5 ordered set" p5_8_traffic_lights /tmp/ch05_timing/p58.in

# p5_9: n = 2*10^5 customers, all overlapping (worst heap churn)
python3 -c "
import random
rng = random.Random(7)
print(200000)
for _ in range(200000):
    a = rng.randint(1, 10**9)
    print(a, a + rng.randint(0, 10**6))
" > /tmp/ch05_timing/p59.in
t "p5_9 n=2e5 heap" p5_9_room_allocation /tmp/ch05_timing/p59.in

# p5_10: n = 2*10^5, k = 10^9 -> n Fenwick kth queries
echo "200000 1000000000" > /tmp/ch05_timing/p510.in
t "p5_10 n=2e5 k=1e9" p5_10_josephus_two /tmp/ch05_timing/p510.in

# op5_1: n = 2*10^5 sorted, 2*10^5 queries
python3 -c "
import random
rng = random.Random(7)
a = sorted(rng.randint(1, 10**9) for _ in range(200000))
print(200000, 200000)
print(' '.join(map(str, a)))
print(' '.join(str(rng.choice(a)) for _ in range(200000)))
" > /tmp/ch05_timing/op51.in
t "op5_1 n=2e5 q=2e5" op5_1_first_last_occurrence /tmp/ch05_timing/op51.in

# op5_2: same scale
python3 -c "
import random
rng = random.Random(7)
a = sorted(rng.randint(1, 10**9) for _ in range(200000))
print(200000, 200000)
print(' '.join(map(str, a)))
for _ in range(200000):
    L = rng.randint(1, 10**9); R = L + rng.randint(0, 10**8)
    print(L, R)
" > /tmp/ch05_timing/op52.in
t "op5_2 n=2e5 q=2e5" op5_2_range_count /tmp/ch05_timing/op52.in

# op5_3: n = 2*10^5 stalls, c = 2*10^5 -> ~30 greedy passes
python3 -c "
import random
rng = random.Random(7)
print(200000, 200000)
print(' '.join(str(p) for p in rng.sample(range(0, 10**9), 200000)))
" > /tmp/ch05_timing/op53.in
t "op5_3 n=2e5 c=2e5" op5_3_aggressive_cows /tmp/ch05_timing/op53.in

# op5_4: n = 2*10^5, D = 1 -> ~30 greedy day-count passes
python3 -c "
import random
rng = random.Random(7)
print(200000, 1)
print(' '.join(str(rng.randint(1, 10**9)) for _ in range(200000)))
" > /tmp/ch05_timing/op54.in
t "op5_4 n=2e5 D=1" op5_4_min_ship_capacity /tmp/ch05_timing/op54.in

# op5_5: n = 2*10^5 records with string comparator
python3 -c "
import random
rng = random.Random(7)
print(200000)
for i in range(200000):
    print(f'p{i:07d}', rng.randint(0, 20), rng.randint(0, 10**6), rng.randint(0, 50))
" > /tmp/ch05_timing/op55.in
t "op5_5 n=2e5 comparator" op5_5_leaderboard /tmp/ch05_timing/op55.in

# op5_6: n = 10^5, k = max -> ~31 count passes x n binary searches (heaviest)
python3 -c "
import random
rng = random.Random(7)
n = 100000
print(n, n * (n - 1) // 2)
print(' '.join(str(rng.randint(1, 10**9)) for _ in range(n)))
" > /tmp/ch05_timing/op56.in
t "op5_6 n=1e5 k=max" op5_6_kth_pair_sum /tmp/ch05_timing/op56.in

# op5_7: n = 2*10^5 rotated array
python3 -c "
import random
rng = random.Random(7)
n = 200000
base = list(range(1, n + 1))
rot = rng.randrange(n)
a = base[rot:] + base[:rot]
print(n)
print(' '.join(map(str, a)))
print(rng.choice(a))
" > /tmp/ch05_timing/op57.in
t "op5_7 n=2e5 rotated" op5_7_rotated_search /tmp/ch05_timing/op57.in
