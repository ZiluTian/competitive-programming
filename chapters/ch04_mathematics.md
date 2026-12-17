# Chapter 4 · Mathematics for Competitive Programming

> **Goal.** Build the number-theory and combinatorics toolkit that
> shows up in a third of every contest's problem set. By the end of
> this chapter you will be able to: count divisors of every number up
> to 10<sup>6</sup> with one vote-sieve loop; sum σ(i) up to
> n = 10<sup>12</sup> in O(√n) divisor blocks; factorize 10<sup>7</sup>
> queries in O(log x) each with a smallest-prime-factor table; compute
> a<sup>b</sup> mod m, a<sup>b<sup>c</sup></sup> mod m, and the number of
> solutions of a·x ≡ b (mod m) with binary exponentiation, Fermat's
> little theorem, and extended Euclid; evaluate C(n, k) in O(1) from
> factorial tables; count with inclusion–exclusion — balanced brackets,
> multiples of a prime set, integers coprime to m; jump to the
> 10<sup>18</sup>-th term of any linear recurrence with
> matrix exponentiation; and compute an exact expected value from state
> differences instead of simulation. The thesis of the chapter:
> **every technique here is a way of trading LOOP LENGTH for
> STRUCTURE — the constraint tells you which structure the problem has,
> and once you name it, the loop disappears.**

This is the book's mathematics chapter, and mathematics earns its
place at the front of any toolkit tour: it is the cheapest place in
competitive programming to buy speedups. A wrong data structure costs
you an asymptotic class; a wrong number-theory identity costs you the
problem. But the chapter's
real subject is smaller and more practical than "number theory": it is
the READING OF CONSTRAINTS. Every problem in this chapter hands you a
number — 10<sup>6</sup>, 10<sup>12</sup>, 10<sup>18</sup>, k ≤ 20 — and
that number is a statement about which algorithm the problem author
intended. §4.1 systematizes the translation; the rest of the chapter
supplies the structures.

Two forward references, both cashed later. Chapter 5's binary search
will return here in disguise: divisor-block decomposition (§4.3) is
binary search on the quotient ⌊n/d⌋, and "the first d that works" in
P4.3 is a scan with a monotone predicate. And Chapter 15 §15.4
builds the full expectation machinery (linearity, tail sums,
independence); this chapter's §4.9 is its seed — one coin-flipping
problem whose exact answer is the INTEGER 2<sup>k+1</sup> − 2, proved
with nothing but state differences. If Chapter 4 feels like a
toolbox tour, that is the point: the tools get used, over and over,
in every chapter after this one.

**Code for this chapter** lives in `code/ch04_mathematics/`.
Every program is a complete, tested solution you can compile and run:

```bash
cd code/ch04_mathematics
./run_tests.sh        # compiles all 19 programs, runs 290 checks
```

The harness is the same runner the rest of the book uses — 19
programs: two reference components (`ref_sieve`, `ref_mod`), the ten
cited solutions, and the seven original problems (OPs) — with 145
fixtures run twice (plain `-O2` and ASan+UBSan, 290 checks total):
**every official example of every cited problem is committed**, plus
hand-built edge cases and seeded random instances whose expected
outputs come from oracle implementations that share no code with the
C++ solutions. The oracle families are chosen per problem type,
because "independent" has to mean a DIFFERENT ALGORITHM, not a
different spelling of the same one:

- **Divisor tables** (§4.2–§4.4): the oracle enumerates divisors by
  trial division up to √x — the vote sieve's answer, computed the slow
  way. The σ-sum oracle at n = 10<sup>12</sup> uses exact big-integer
  block arithmetic, a route pinned against per-i enumeration for every
  n ≤ 300 at generation time — before any scale fixture may trust it.
  The divisor-analysis
  oracle has THREE routes that must agree on every small instance:
  full divisor enumeration, a halving-identity geometric series
  (σ(p<sup>2t+1</sup> = (1 + p<sup>t+1</sup>)·σ(p<sup>t</sup>), a
  different derivation from the closed form), and an exact
  big-int-integer product exponent p<sup>d(N)·k/2</sup> — the
  exact-exponent ground truth the C++ solution's reduce-mod-2(p−1)
  route is checked against at k = 10<sup>9</sup>, where enumeration
  is impossible. (§4.11's drill shows even that check has a blind
  spot: a parity-broken version passes every committed fixture, and
  only the stress suite's deterministic scale iteration catches it.)
- **Modular arithmetic and combinatorics** (§4.5–§4.7): Python's
  `pow` and `math.comb` (exact big integers, C-implemented, zero
  shared code with the C++ loops), exact-route tower evaluation while
  b<sup>c</sup> ≤ 10<sup>7</sup>, and a balance DP cross-check for
  every drawn bracket count ≤ 60.
- **Recurrences and expectations** (§4.8–§4.9): the linear-recurrence
  oracle is KITAMASA — polynomial exponentiation x<sup>n</sup> mod the
  characteristic polynomial — an algorithm with no matrices in it
  whatsoever, cross-checked against naive DP on every random
  recurrence the suites generate — the fixture instances plus 100
  stress recurrences — and used alone at the k = 10,
  n = 10<sup>18</sup> scale.
  The coin-flip oracle is exact-rational Gauss elimination
  (`fractions.Fraction`) on the state system, which pins the closed
  form 2<sup>k+1</sup> − 2 for k ≤ 8 before the closed form is trusted
  at k = 60. The Legendre oracle is the base-p digit-sum identity
  (n − s<sub>p</sub>(n))/(p − 1) — independent of the floor-sum loop
  the solution runs.
- **Inclusion–exclusion** (§4.7): direct counting over [1, n] for
  small n, plus full subset enumeration for the IE formula itself —
  two oracles that must agree before either is used at scale.

No special-judge checkers were needed: all 19 programs produce
deterministic output (integers, or fixed-format factorization lines),
so the runner's checker mode stays unused.

The harness and the pre-verification both earned their keep during
development, and the stories belong in §4.10 — but the headline one
first, because it is the chapter's namesake bug. The committed
prime-multiples solution (P4.7) originally added each inclusion–
exclusion subset's term at EVERY node of the subset-sum DFS instead
of only at the leaves. A subset's product persists at every node
from the moment its LAST (largest-indexed) element is taken until
the leaf — k − j nodes for a subset whose largest element sits at
index j — so it was counted k − j times, a count that depends on
WHERE the subset's largest prime sits, not on its size. The official
example caught it instantly: n = 20, primes {2, 5} printed **22**
instead of 12 ({2} alone contributed +10 twice — its largest prime
is at index 0 — while {5} and {2,5} contributed once each:
20 + 4 − 2). The fix — accumulate only when `i == k` — is one
line, and the committed fixture suite now pins the official example
plus random instances against BOTH a direct counter and full subset
IE. **A wrong idea and a wrong placement of the same idea are both
caught by an independent oracle; only seeds catch what you did not
think to test.**

---

## 4.1 The constraint compass for math problems 🔴

### 4.1.1 Constraints are statements about algorithms

A math problem's constraint line is not decoration. When the author
writes n ≤ 10<sup>6</sup>, they are telling you the intended solution
runs in roughly n·log(n) or n operations — the size of a sieve, a
precomputed table, or a single pass. When they write n ≤ 10<sup>12</sup>
with a SINGLE query, they are telling you the intended solution is
O(√n) or better — a formula, a block decomposition, a square-root
loop. When they write n ≤ 10<sup>18</sup>, every linear iteration is
dead on arrival and the answer must come from a closed form or a
logarithmic-step algorithm (binary exponentiation, matrix power,
Euclid).

The working rule of thumb from the complexity chapter (10<sup>8</sup>
simple operations per second on a 1-second limit) turns each constraint
into a budget:

| Constraint fingerprint | Budget | Intended structure |
|---|---|---|
| n ≤ 10<sup>6</sup>…10<sup>7</sup>, precompute OK | ~10<sup>8</sup> ops | sieve / table up to n |
| n ≤ 10<sup>5</sup>…10<sup>6</sup>, many queries | O(1) per query | precompute + answer table |
| n ≤ 10<sup>12</sup>, single query | ~10<sup>6</sup> steps | O(√n): divisor blocks, ⌊n/d⌋ structure |
| n ≤ 10<sup>18</sup>, single query | ~60 steps | closed form / log-step (pow, matrix, Euclid) |
| k ≤ 20…25 distinct primes | 2<sup>k</sup> ≤ 3·10<sup>7</sup> | inclusion–exclusion over subsets |
| values ≤ 10<sup>6</sup>, n ≤ 2·10<sup>5</sup> | harmonic sum | count array + multiples scan |
| modulus 10<sup>9</sup>+7 (prime) | — | Fermat inverses, exponent reduction |
| a<sup>b</sup> with b astronomically large | — | reduce b modulo φ(m) (carefully) |
| "expected value", fair coin | — | often an EXACT integer; state differences |

### 4.1.2 The compass applied: every problem in this chapter

Run the fingerprint over the ten cited problems and the chapter's map
falls out:

- **P4.1 Counting Divisors** (n ≤ 10<sup>5</sup> queries, x ≤
  10<sup>6</sup>): values small, many queries → precompute a divisor-
  count table up to 10<sup>6</sup>, answer O(1). The vote sieve, §4.2.
- **P4.2 Sum of Divisors** (n ≤ 10<sup>12</sup>, ONE query): single
  huge query → no table can exist; the answer must come from reordering
  the sum. Divisor blocks, §4.3.
- **P4.3 Common Divisors** (n ≤ 2·10<sup>5</sup> values ≤ 10<sup>6</sup>):
  values small → count array; "largest gcd of a pair" → scan candidate
  divisors downward, §4.3.
- **P4.4 Divisor Analysis** (n ≤ 10<sup>5</sup> factor pairs, k ≤
  10<sup>9</sup>): the number itself is given as a factorization, and
  k ≤ 10<sup>9</sup> means NO divisor can ever be enumerated — every
  answer must be a product over primes. §4.4.
- **P4.5/P4.6 Exponentiation** (a, b ≤ 10<sup>9</sup>, 10<sup>5</sup>
  queries): binary exponentiation, and for the tower a<sup>b<sup>c</sup></sup>
  the exponent itself must be reduced modulo φ — Fermat, §4.5.
- **P4.7 Prime Multiples** (n ≤ 10<sup>18</sup>, k ≤ 20 primes): the
  k ≤ 20 fingerprint — 2<sup>20</sup> ≈ 10<sup>6</sup> subsets fit the
  budget; inclusion–exclusion with product pruning, §4.7.
- **P4.8 Binomial Coefficients** (a ≤ 10<sup>6</sup>, 10<sup>5</sup>
  queries): factorial + inverse-factorial tables, O(1) per query, §4.6.
- **P4.9 Bracket Sequences** (n ≤ 10<sup>6</sup>): one value up to
  10<sup>6</sup> → the same factorial tables; the count is a Catalan
  number via reflection, §4.7.
- **P4.10 Fibonacci Numbers** (n ≤ 10<sup>18</sup>): the 10<sup>18</sup>
  fingerprint — matrix exponentiation, 60 squarings, §4.8.

And the OPs repeat the lesson on new ground: OP 4.1 (x ≤ 10<sup>7</sup>,
many queries → SPF table), OP 4.3 (n, m ≤ 10<sup>6</sup> → factorial
table up to 2·10<sup>6</sup>), OP 4.4 (n ≤ 10<sup>18</sup>, m ≤
10<sup>12</sup> → factor m by trial division to √m = 10<sup>6</sup>,
then IE over ≤ 12 distinct primes), OP 4.5 (k ≤ 10, n ≤ 10<sup>18</sup>
→ companion-matrix power), OP 4.7 (n ≤ 10<sup>18</sup> → Legendre's
floor-sum, O(log<sub>p</sub> n) terms).

### 4.1.3 The habit under the habit

Three reflexes do most of the work:

1. **Ask what the largest number you must EVER touch is.** Not the
   answer — the answer may be a 300-digit number mod 10<sup>9</sup>+7.
   The largest INTERMEDIATE quantity: a product of two values < 10<sup>9</sup>
   (fits `long long`, overflows `int`), a power p<sup>i</sup> that must
   be compared against n without forming it (guard with `pw > n / p`),
   a factorial that must be reduced mod p BEFORE multiplying.
2. **Ask whether the answer is a COUNT, a SUM, or a PRODUCT of
   independent choices.** Counts and products over primes factor into
   per-prime pieces (§4.4, §4.7); sums over divisors reorder into
   per-quotient pieces (§4.3); expectations linearize into per-event
   pieces (§4.9, and Chapter 15).
3. **Ask whether some quantity is MONOTONE or PERIODIC.** ⌊n/d⌋ takes
   O(√n) distinct values and d runs in blocks (§4.3). Exponents live
   mod φ(m) (§4.5). Linear recurrences live in a k-dimensional state
   that repeats eventually — matrix power jumps the repetition (§4.8).

---

## 4.2 Counting divisors: the vote sieve 🟢

### 4.2.1 Reference component: ref_sieve

Every divisor table in this chapter — divisor counts, divisor sums,
the smallest-prime-factor table of §4.4 — is built from ONE loop shape:
**every d votes for each of its multiples.** The reference component
`ref_sieve.cpp` builds three tables from that shape and prints them on
a demo scale (everything ≤ 1000), so the tables themselves become
fixtures:

```cpp
// Divisor table: every d votes for each of its multiples.
for (int d = 1; d <= N; d++)
    for (int m = d; m <= N; m += d) {
        divcount[m]++;               // d | m: one more divisor
        sigma[m] += d;               // d | m: add d to the sum
    }

// Smallest-prime-factor table: prime-first pass, first voter wins.
for (int i = 2; i <= N; i++)
    if (spf[i] == 0)                 // i has no smaller prime factor
        for (int j = i; j <= N; j += i)
            if (spf[j] == 0) spf[j] = i;
```

The committed demo output (fixture `ref_sieve_demo`, oracle-checked
against direct enumeration) is worth staring at, because the rows are
the chapter in miniature:

```
primes<=50: 2 3 5 7 11 13 17 19 23 29 31 37 41 43 47
divcount 1..20: 1 2 2 3 2 4 2 4 3 4 2 6 2 4 4 5 2 6 2 6
sigma 1..20: 1 3 4 7 6 12 8 15 13 18 12 28 14 24 24 31 18 39 20 42
factor 12: 2 2 3 1
factor 360: 2 3 3 2 5 1
factor 997: 997 1
factor 1000: 2 3 5 3
```

Read the rows as questions the same loop answers differently:
- "How many numbers voted for v?" → `divcount[v]` (v = 12: six voters
  1, 2, 3, 4, 6, 12 → 6 divisors ✓).
- "What do the voters sum to?" → `sigma[v]` (v = 12: 1+2+3+4+6+12 =
  28 ✓).
- "Who voted FIRST?" → with the d = 1 pass removed (the separate
  prime-first pass above), `spf[v]` is v's smallest prime factor —
  360 = 2<sup>3</sup>·3<sup>2</sup>·5 factorizes in four divisions.
- "Is v its own first voter?" → v is prime (the `primes<=50` row).

The build cost is the harmonic sum Σ N/d ≈ N·ln N ≈ 1.4·10<sup>7</sup>
steps at N = 10<sup>6</sup> — a few milliseconds. The SPF variant is
cheaper still in practice — its outer loop runs over PRIMES only, so
the work is Σ N/p over primes p ≤ N ≈ N·ln ln N ≈ 3·10<sup>6</sup> steps
at N = 10<sup>6</sup> — and the inner guard keeps the FIRST voter. Both
are O(1) per query afterward.

One implementation note the reference component gets right on purpose:
the d = 1 "vote" would mark EVERY cell with spf = 1, so the SPF table
is built in its own prime-first pass instead of sharing the divisor
loop. Sharing the loop is the kind of shortcut that looks free and
costs a debugging hour — the fixtures pin the separation.

### 4.2.2 Problem P4.1 — Counting Divisors 🟢 (the table IS the solution)

> Source: [CSES 1713](https://cses.fi/problemset/task/1713) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch04_mathematics/p4_1_divisor_count.cpp`.

**Definition.** For each query x, print the number of divisors of x.

**Input.** Line 1: n (number of queries). Then n lines, each one x.
**Output.** One line per query: the number of divisors of x.
**Constraints.** 1 ≤ n ≤ 10<sup>5</sup>; 1 ≤ x ≤ 10<sup>6</sup>.

**Example** (official).
```
Input:            Output:
3                 5
16                2
17                6
18
```
(16 = 2<sup>4</sup>: divisors 1, 2, 4, 8, 16 → 5. 17 is prime → 2.
18 = 2·3<sup>2</sup>: 1, 2, 3, 6, 9, 18 → 6.)

**Solution.** §4.2.1 verbatim: build `divcount` up to 10<sup>6</sup>
with the vote loop, answer each query in O(1). The committed program
is the whole reference loop plus query reading — no factorization, no
√x loops, no per-query work at all. 10<sup>5</sup> queries × O(1) =
instant; the 1.4·10<sup>7</sup>-step build dominates and runs in
milliseconds.

The alternative — factor each x by trial division to √x and multiply
(k<sub>i</sub> + 1) over the factorization — is O(10<sup>5</sup>·10<sup>3</sup>)
= 10<sup>8</sup> modulo operations: it passes, but it does the same
work 10<sup>5</sup> times over. The table pays for itself the moment
n·√max exceeds the build cost, which here it does by a factor of ~7.

**Pitfall.** The classic trap in divisor counting is the PERFECT
SQUARE: trial-division implementations that count `d` and `x/d` as two
divisors without checking `d * d == x` overcount squares by one
(16 would answer 6 instead of 5). The vote sieve has no such trap —
every divisor votes exactly once, including √x — which is one reason
tables are the safer default when the range allows them. The second
trap is `int` overflow in the trial-division variant: `d * d <= x`
with `d` an `int` overflows once d > 46340, silently. (The committed
program never forms `d * d` at all.)

### 4.2.3 OP 4.7 — Legendre's formula: prime factors of n! 🟡

> Original problem written for this book. Tested program:
> `code/ch04_mathematics/op4_7_trailing_zeros_legendre.cpp`.

**Definition.** Given n (up to 10<sup>18</sup>) and a prime p (up to
10<sup>9</sup>), print the exponent of p in n! — the largest e with
p<sup>e</sup> | n!.

**Input.** One line: `n p`. **Output.** The exponent.

**Worked example.** v<sub>5</sub>(20!): 20/5 = 4 multiples of 5,
20/25 = 0 multiples of 25 → **4**. (Fixture
`op4_7_trailing_zeros_legendre_edge_20_5`.)

**The formula.** Count, for each i ≥ 1, how many of 1…n are divisible
by p<sup>i</sup>: that is ⌊n/p<sup>i</sup>⌋. Every multiple of p
contributes one factor of p; every multiple of p<sup>2</sup>
contributes ONE MORE; every multiple of p<sup>3</sup> one more still.
So

    v_p(n!) = ⌊n/p⌋ + ⌊n/p²⌋ + ⌊n/p³⌋ + ...

until p<sup>i</sup> > n. O(log<sub>p</sub> n) terms — 27 terms at
most for p = 2, n = 10<sup>18</sup>.

**Worked example, scale.** v<sub>2</sub>(10<sup>18</sup>!) =
10<sup>17</sup> + 10<sup>16</sup> + ... + 2<sup>59</sup>... — the
committed program prints **999999999999999976** (fixture
`..._edge_max`), and the independent digit-sum identity
v<sub>p</sub>(n!) = (n − s<sub>p</sub>(n))/(p − 1), where
s<sub>p</sub>(n) is the sum of n's base-p digits, gives the same
number — the stress suite checks every random instance against the
digit-sum route, which shares no code with the floor-sum loop.

**The overflow discipline.** The loop must stop multiplying once
p<sup>i</sup> would exceed n, but "p<sup>i+1</sup> > n" cannot be
tested by forming p<sup>i+1</sup> — for p near 10<sup>9</sup> that
product overflows `long long` SILENTLY (wraps to something small or
negative, and the loop runs forever or reads garbage). The committed
guard tests the division instead:

```cpp
long long e = 0, pw = p;
while (pw <= n) {
    e += n / pw;
    if (pw > n / p) break;           // pw * p would exceed n
    pw *= p;
}
```

`pw > n / p` is exactly "pw·p > n" without ever forming pw·p (integer
division truncation makes the two equivalent for positive values).

**Why trailing zeros are this problem.** The number of trailing zeros
of n! in base 10 is min(v<sub>2</sub>(n!), v<sub>5</sub>(n!)) — and
v<sub>2</sub> ≥ v<sub>5</sub> always (every second number is even,
only every fifth is a multiple of 5), so trailing zeros = v<sub>5</sub>(n!)
and the classic "Trailing Zeros" problems are this formula at p = 5.
The general-p version is the one worth owning: it also answers "what
is the largest power of 3 in C(2n, n)?" via Legendre on the factorial
ratio (v<sub>3</sub>((2n)!/(n!)²) = v<sub>3</sub>((2n)!) −
2·v<sub>3</sub>(n!)), which is Kummer's theorem's computational core.

**Pitfall.** Two, both silent. (1) The overflow guard above — testing
`pw * p <= n` directly is the bug, not the fix. (2) Assuming p is
prime: the floor-sum formula counts the exponent of p in n! only for
PRIME p; for composite p = ab the formula ⌊n/p⌋ + ... does not give
v<sub>p</sub> (the factors a and b interleave). The problem constraint
says prime; the program trusts it; a solution that does NOT trust it
must factor p first.---

## 4.3 Reordering sums: divisor blocks and the gcd scan 🟡

Section 4.2 bought speed with a table — the fingerprint there was "many
small queries". This section handles the opposite fingerprint: ONE
enormous query. n ≤ 10<sup>12</sup> with a single number on the input
line means no table can exist (10<sup>12</sup> cells is terabytes) and
no per-number loop can run (10<sup>12</sup> iterations is hours). The
only remaining move is to REORDER the computation — and the chapter's
two reordering problems are the canonical pair: P4.2 reorders a double
sum so the divisor, not the number, is the outer loop; P4.3 reorders a
pairwise question into a per-candidate scan. Both are the constraint
choosing the algorithm before you start thinking: the 10<sup>12</sup>
fingerprint eliminates every O(n) idea on sight.

### 4.3.1 Problem P4.2 — Sum of Divisors 🟡 (blocks of constant quotient)

> Source: [CSES 1082](https://cses.fi/problemset/task/1082) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch04_mathematics/p4_2_divisor_sum.cpp`.

**Definition.** Compute σ(1) + σ(2) + ⋯ + σ(n) mod 10<sup>9</sup>+7,
where σ(i) is the sum of all divisors of i.

**Input.** One integer n. **Output.** The sum modulo 10<sup>9</sup>+7.
**Constraints.** 1 ≤ n ≤ 10<sup>12</sup>.

**Example** (official).
```
Input:            Output:
5                 21
```
(σ(1..5) = 1, 3, 4, 7, 6 — the divisors of 4 are 1, 2, 4 — and
1 + 3 + 4 + 7 + 6 = 21.)

**Solution, move 1: swap the summation order.** The sum
Σ<sub>i≤n</sub> σ(i) counts every pair (d, i) with d | i exactly once.
Grouping by i gives σ(i) per number; grouping by d instead, each
d ≤ n contributes itself to each of its ⌊n/d⌋ multiples:

    Σ_{i=1}^n σ(i)  =  Σ_{d=1}^n d · ⌊n/d⌋.

Same terms, new order — and now the summand depends on d only through
the quotient ⌊n/d⌋, which is the ingredient for move 2.

**Move 2: divisor blocks.** The quotient ⌊n/d⌋ takes only O(√n)
distinct values, and d runs through CONTIGUOUS blocks on which it is
constant: the block with quotient q starts at l and ends at
r = n/q — the largest d whose quotient is still q. Inside a block the
contribution is q·(l + (l+1) + ⋯ + r) = q·(l+r)(r−l+1)/2. The loop
jumps l = r + 1 every step, so the total work is O(√n) ≈ 2·10<sup>6</sup>
iterations at n = 10<sup>12</sup>. The committed loop, verbatim:

```cpp
for (long long l = 1; l <= n; ) {
    long long q = n / l;              // quotient of this block
    long long r = n / q;              // largest d with floor(n/d) == q
    long long len = (r - l + 1) % MOD;
    long long mid = (l + r) % MOD;
    long long tri = mid * len % MOD * INV2 % MOD;
    ans = (ans + (q % MOD) * tri) % MOD;
    l = r + 1;
}
```

**A hand-checkable block table.** n = 10: the quotients ⌊10/d⌋ for
d = 1..10 are 10, 5, 3, 2, 2, 1, 1, 1, 1, 1 — five blocks:

| Block | d range | q = ⌊10/d⌋ | Σd inside block | contribution q·Σd |
|---|---|---|---|---|
| 1 | [1, 1] | 10 | 1 | 10 |
| 2 | [2, 2] | 5 | 2 | 10 |
| 3 | [3, 3] | 3 | 3 | 9 |
| 4 | [4, 5] | 2 | 9 | 18 |
| 5 | [6, 10] | 1 | 40 | 40 |

Total: 10 + 10 + 9 + 18 + 40 = **87** — and the direct sum
σ(1)+⋯+σ(10) = 1+3+4+7+6+12+8+15+13+18 is also 87. The committed
program prints 87 for input 10 (a §4.11 drill makes you run it).

**Overflow discipline.** The triangular number (l+r)(r−l+1)/2 reaches
~n²/2 = 5·10<sup>23</sup> at n = 10<sup>12</sup> — two orders of
magnitude past `long long`. The committed code never forms it: both
factors are reduced mod MOD before multiplying (l + r ≤ 2·10<sup>12</sup>
fits in `long long` comfortably; after reduction, mid·len < MOD² ≈
10<sup>18</sup> fits), q is reduced before its multiplication (q runs
to 10<sup>12</sup>, tri to ~10<sup>9</sup> — their product would be
10<sup>21</sup> unreduced), and the division by 2 is a multiplication
by INV2 = 500000004 = (MOD+1)/2, the modular inverse of 2. Integer
division by 2 AFTER reducing would be wrong: the reduced product can
be odd even when the true product is even, and truncation eats the
remainder.

**Scale.** The committed gscale fixture pins n = 10<sup>12</sup> →
**146462362**. The oracle computes the same sum with the same block
identity in exact big integers — a route pinned against per-i divisor
enumeration for every n ≤ 300 at generation time, before any scale
fixture was allowed to trust it (the pin loop lives in
`tests/make_fixtures.py`). Measured: 13 ms.

**Pitfalls.** Three, all silent. (1) Forming the triangular number
before reducing — the product overflows and the wrapped value looks
plausible. (2) `/ 2` instead of `* INV2` after reduction (§4.3.1 above).
(3) Forgetting `q % MOD`: q reaches 10<sup>12</sup> while tri stays
below MOD, and their unreduced product overflows `long long`. The
committed fixtures — official example, n = 1, n = 10, n = 10<sup>12</sup>,
plus seeded randoms against the exact-integer oracle — pin all three.

**Where the block boundary comes from.** r = n/q is "the largest d with
⌊n/d⌋ = q" — a boundary of a monotone predicate, the same shape as
Chapter 5's binary search on the answer. Here the boundary has a closed
form; when a problem's predicate is monotone but its boundary is not,
Chapter 5 supplies the search. The two chapters are one idea at two
levels of trust.

### 4.3.2 Problem P4.3 — Common Divisors 🟡 (reorder the question)

> Source: [CSES 1081](https://cses.fi/problemset/task/1081) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch04_mathematics/p4_3_max_gcd_pair.cpp`.

**Definition.** Given n integers, print the LARGEST gcd of any pair of
them.

**Input.** Line 1: n. Line 2: the n integers. **Output.** One integer:
the maximum pair gcd. **Constraints.** 2 ≤ n ≤ 2·10<sup>5</sup>;
1 ≤ x<sub>i</sub> ≤ 10<sup>6</sup>.

**Example** (official).
```
Input:            Output:
5                 7
3 14 15 7 9
```
(gcd(14, 7) = 7 — the pair (14, 7) maximizes; no pair beats it.)

**Solution.** The pairwise check is O(n²) = 4·10<sup>10</sup> gcd
computations — dead on arrival against the 2·10<sup>5</sup>
fingerprint. Reorder the question: instead of "which pair has the
largest gcd?", ask "for a candidate d, how many array elements are
divisible by d?" Build a count array cnt[v] (values ≤ 10<sup>6</sup>
index it directly), and for each candidate compute
multiples(d) = cnt[d] + cnt[2d] + cnt[3d] + ⋯.

The load-bearing fact, stated precisely: if TWO elements are both
divisible by d, their gcd is a multiple of d, hence ≥ d. So
"multiples(d) ≥ 2" is SUFFICIENT for a pair with gcd ≥ d to exist.
(It is not necessary — the pair (6, 6) has gcd 6 ≥ 4 while 4 divides
neither 6 — and that gap is exactly why the scan direction matters.)
Scan d DOWNWARD from 10<sup>6</sup>: at d = G, the true maximum pair
gcd, the predicate holds (the maximizing pair is itself two multiples
of G); for any d > G it cannot (two multiples of d would have gcd
≥ d > G, contradicting maximality). So the first qualifying d,
scanning downward, is exactly G.

On the official input: cnt[3] = cnt[7] = cnt[9] = cnt[14] = cnt[15] =
1, everything else 0. Descending: d = 15 → one multiple; d = 14 →
one; d = 9 → cnt[9] + cnt[18] + ⋯ = one; … d = 7 → cnt[7] + cnt[14]
= 2 ✓ — the answer, and the scan stops.

Cost: the downward scan is the harmonic sum Σ<sub>d=1..10⁶</sub>
10<sup>6</sup>/d ≈ 1.4·10<sup>7</sup> steps, and the early break
inside the multiples loop makes typical runs far cheaper. Measured:
11 ms on the worst input shape (2·10<sup>5</sup> copies of the value
1 — every candidate d ≥ 2 finds nothing, the full harmonic scan runs)
and 7 ms on 2·10<sup>5</sup> random values ≤ 10<sup>6</sup>.

**Pitfalls.** (1) The sort-and-scan-adjacent-gcds heuristic is WRONG,
and the counterexample is small: for {6, 10, 14, 15, 21} the sorted
adjacent gcds are gcd(6,10) = 2, gcd(10,14) = 2, gcd(14,15) = 1,
gcd(15,21) = 3 — maximum **3** — while the true answer is 7, from the
NON-adjacent pair (14, 21). The maximizing pair need not be close in
sorted order; only the multiples-scan sees every pair implicitly.
(2) The n ≥ 2 constraint is load-bearing: d = 1 always qualifies
(every element is a multiple of 1, and n ≥ 2 gives count ≥ 2), which
is why the program's downward scan is guaranteed to terminate with an
answer. (3) A map-based count array would make each multiples(d) lookup
O(log) per hit and push the harmonic scan past the limit for no
reason — the constraint "values ≤ 10<sup>6</sup>" is the author handing
you a 4 MB direct-index array.

---

## 4.4 Factorization: first voters and unmaterializable numbers 🟡

Section 4.2's vote sieve asked "WHO voted for v?" and counted the
votes. This section asks two sharper questions. "WHO VOTED FIRST?"
turns the same loop shape into a factorization machine: the smallest
prime that divides v is recorded as its smallest prime factor (SPF),
and every factorization becomes a sequence of divisions (OP 4.1).
"What if the number itself can never be written down?" is the
10<sup>9</sup>-exponent fingerprint: when N = Π p<sub>i</sub><sup>k_i</sup>
has a million digits, every answer must be a FORMULA evaluated in
logarithmic steps — products over primes, never lists of divisors
(P4.4).

### 4.4.1 OP 4.1 — SPF factorization 🟢

> Original problem written for this book. Tested program:
> `code/ch04_mathematics/op4_1_spf_factorize.cpp`.

**Definition.** Factor each query x (1 ≤ x ≤ 10<sup>7</sup>) into
primes. Print one line per query as `p1 e1 p2 e2 ...` — primes
ascending, exponents ≥ 1, space-separated; x = 1 prints `1` (the empty
factorization).

**Input.** Line 1: q. Then q lines, each one x. **Output.** One
factorization line per query. **Constraints.** 1 ≤ x ≤ 10<sup>7</sup>
per query; q as supplied (the timing harness runs 10<sup>5</sup>
queries).

**Worked examples** (committed fixtures, oracle-checked):
```
Input:            Output:
1                 2 7 5 7            (10^7 = 2^7 * 5^7)
10000000

Input:            Output:
1                 1                  (x = 1: no primes)
1

Input:            Output:
1                 9999991 1          (9999991 is prime)
9999991
```
And the `ref_sieve` demo (§4.2.1) shows the same machine at demo
scale: 360 → `2 3 3 2 5 1` (2³·3²·5), 997 → `997 1`,
1000 → `2 3 5 3`.

**Solution.** The SPF table from §4.2.1's prime-first pass — the same
"every multiple votes" loop, keeping the FIRST voter — then peel: for
each x, read p = spf[x], divide out every copy of p counting the
exponent, and repeat on the remainder. Each peel removes one distinct
prime, so at most log₂(x) ≈ 24 peels per query at 10<sup>7</sup>, and
in practice far fewer. The committed program measures **112 ms** for
the full 10<sup>7</sup> build plus 10<sup>5</sup> queries — the
heaviest program in the chapter, still under an eighth of a 1-second
limit.

**Pitfalls.** (1) x = 1: spf[1] = 0 (no voter ever claims it), so the
program special-cases it to print `1`. (2) The prime-first pass is not
cosmetic: sharing the divisor loop (d starting at 1) would set
spf[v] = 1 for every v, and the peel loop would then be an INFINITE
LOOP — `x % 1 == 0` is always true and `x /= 1` never shrinks x. The
fixtures pin x = 1, a prime, and the maximal composite; a shared-loop
version hangs on the first query instead of failing loudly. (3) Memory:
`int spf[10⁷+1]` is 40 MB — fine against a 512 MB limit, fatal against
a 64 MB one. The constraint fingerprint ("x ≤ 10<sup>7</sup>, many
queries") is the author telling you the table is the intended solution;
the memory limit confirms it fits.

### 4.4.2 Problem P4.4 — Divisor Analysis 🔴 (three formulas, one parity trick)

> Source: [CSES 2182](https://cses.fi/problemset/task/2182) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch04_mathematics/p4_4_divisor_analysis.cpp`.

**Definition.** The number N is given by its prime factorization
N = p₁<sup>k₁</sup> · p₂<sup>k₂</sup> ⋯ pₙ<sup>kₙ</sup>. Print, mod
10<sup>9</sup>+7, three space-separated numbers: the NUMBER of
divisors of N, the SUM of its divisors, and the PRODUCT of all its
divisors.

**Input.** Line 1: n. Then n lines, each `p_i k_i`. **Output.**
`count sum product` mod 10<sup>9</sup>+7. **Constraints.** 1 ≤ n ≤
10<sup>5</sup>; p<sub>i</sub> ≤ 10<sup>6</sup> prime; k<sub>i</sub> ≤
10<sup>9</sup>. N itself can carry ~10<sup>6</sup> digits — it can
never be written down.

**Example** (official).
```
Input:            Output:
2                 6 28 1728
2 2
3 1
```
(N = 2²·3¹ = 12. Divisors: 1, 2, 3, 4, 6, 12. Count 6; sum
1+2+3+4+6+12 = 28; product 1·2·3·4·6·12 = 1728.)

**Solution — count and sum are textbook.**

- **Count:** each divisor chooses its exponent of p<sub>i</sub>
  independently from {0, 1, …, k<sub>i</sub>}, so
  d(N) = Π (k<sub>i</sub> + 1).
- **Sum:** the product Π<sub>i</sub> (1 + p<sub>i</sub> +
  p<sub>i</sub>² + ⋯ + p<sub>i</sub><sup>k_i</sup>) expands to exactly
  one term per divisor (one exponent chosen from each factor), so
  σ(N) = Π<sub>i</sub> (p<sub>i</sub><sup>k_i+1</sup> − 1)/(p<sub>i</sub>
  − 1). Each quotient is evaluated mod 10<sup>9</sup>+7 with fast
  exponentiation for the numerator and a Fermat inverse for the
  denominator — p<sub>i</sub> − 1 < MOD and MOD is prime, so every
  allowed p<sub>i</sub> is invertible.

**The product is where the chapter's hardest trick lives.** In
Π<sub>d|N</sub> d, the exponent of p<sub>i</sub> is d(N)·k<sub>i</sub>/2:
divisors pair as d ↔ N/d, each pair's p<sub>i</sub>-exponents sum to
k<sub>i</sub>, so the average exponent per divisor is k<sub>i</sub>/2,
and there are d(N) divisors. Check on the official example: exponent
of 2 = 6·2/2 = 6 → 2⁶ = 64; exponent of 3 = 6·1/2 = 3 → 3³ = 27;
64·27 = **1728** ✓.

But d(N) = Π(k<sub>i</sub>+1) is astronomically large, and Fermat says
exponents may be reduced mod p−1 = 10<sup>9</sup>+6. The /2 is the
trap: reducing d(N) mod 10<sup>9</sup>+6 destroys the parity
information the halving needs — (d·k<sub>i</sub>/2) mod (p−1) is NOT
in general ((d mod (p−1))·k<sub>i</sub>)/2, because after reduction
modulo an odd number the reduced value can be ODD, and halving an odd
number truncates. The committed fix buys the parity bit back: track

    dmod = d(N) mod 2(p−1),        2(p−1) = 2000000012, fits long long

and halve AFTER reducing mod the even modulus:

```cpp
const long long P2 = 2 * (MOD - 1);   // 2000000012
...
dmod = dmod * ((k[i] + 1) % P2) % P2;     // d(N) mod 2(p-1)
...
long long R = dmod * (k[i] % P2) % P2;    // = d*k_i mod 2(p-1); even
prod = prod * pw(p[i], R / 2) % MOD;      // exponent < p-1
```

Why this is exact: dmod·k<sub>i</sub> ≡ d(N)·k<sub>i</sub> (mod
2(p−1)), and d(N)·k<sub>i</sub> is ALWAYS even — if d(N) is odd then
every k<sub>i</sub>+1 is odd, i.e. every k<sub>i</sub> is even, so
d·k<sub>i</sub> is even in both parities. A residue of an even number
modulo an even modulus is even, so R is even, R/2 is an exact integer,
and R/2 ≡ d·k<sub>i</sub>/2 (mod p−1) — precisely the reduction Fermat
licenses.

**Scale.** The committed gscale fixture pairs two near-10<sup>6</sup>
primes with exponents 10<sup>9</sup>−1 and 10<sup>9</sup>:
`(999983, 999999999), (99991, 1000000000)` → **`42 121633077
606905807`**. The count hand-checks: d(N) = 10<sup>9</sup>·(10<sup>9</sup>+1)
≡ (−7)·(−6) = 42 (mod 10<sup>9</sup>+7), since 10<sup>9</sup> ≡ −7.
Sum and product are pinned by independent oracle routes — an exact
big-integer product exponent (d(N)·k/2 computed in Python's unbounded
integers, then reduced) and a halving-identity geometric series
σ(p<sup>2t+1</sup>) = (1 + p<sup>t+1</sup>)·σ(p<sup>t</sup>),
σ(p<sup>2t</sup>) = σ(p<sup>2t−1</sup>) + p<sup>2t</sup> — a different
derivation from the closed form the C++ code uses. Every small fixture
instance is additionally pinned against FULL DIVISOR ENUMERATION (the
oracle lists every divisor and sums/multiplies them directly).
Measured: 31 ms for 10<sup>5</sup> factor pairs.

**The odd-count corner, worked.** N = 2² (fixture
`p4_4_divisor_analysis_edge_odd_2_2`): divisors 1, 2, 4 → count 3,
sum 7, product 8. Here d(N) = 3 is ODD — the parity case the doubled
modulus exists for: d·k/2 = 3·2/2 = 3 → 2³ = 8 ✓. Note that the naive
"reduce mod p−1, then halve" route also happens to give 3 at this
size (d = 3 < p−1, nothing was reduced) — and it ALSO passes the
gscale fixture, where d ≈ 10<sup>18</sup> exceeds p−1 = 10<sup>9</sup>+6
but the dropped bit happens to cancel on that instance (verified: the
broken route diverges from the committed one on ZERO of the ten
committed p4_4 fixtures). The trick's correctness is the parity
theorem above, not any fixture; §4.11's drill hands you the instance
that separates them.

**Pitfalls.** (1) The parity trap above — the most beautiful bug class
in this chapter, and the one that fooled its own fixtures: the wrong
version (reduce mod p−1, then halve) passes EVERY committed p4_4
fixture, gscale included, because on those instances the dropped
parity bit cancels. What catches it: the stress suite's deterministic
both-primes scale iteration, where the broken product is an exact
negation mod P (625524543 + 374475464 = 10<sup>9</sup>+7), and the
hand-built instance in §4.11's drill. "Passes the scale fixture" is
not "the reduction is validated" — know which check carries the
weight.
(2) Computing the count as Π(k<sub>i</sub>+1) without reducing: each
factor is up to 10<sup>9</sup>+1 and there can be 10<sup>5</sup> of
them — the product overflows after three factors. The committed code
reduces every factor mod MOD as it goes. (3) The geometric-series
inverse `pw(p[i] - 1, MOD - 2)` assumes p<sub>i</sub> − 1 ≢ 0 (mod
MOD) — guaranteed by p<sub>i</sub> ≤ 10<sup>6</sup>, but a solution
that accepts larger primes would invert 0 and print garbage. Check the
constraint before trusting the inverse.---

## 4.5 Modular arithmetic: the toolbox and two exponentiations 🟡

Nearly every hard counting problem in this chapter lives modulo
10<sup>9</sup>+7 — the modulus exists because the answers don't fit in
64 bits, and the fingerprint is immediate: the statement says "print
the answer modulo 10<sup>9</sup>+7" and the constraints make the raw
value impossible to form. This section builds the toolbox once, as a
reference component, then spends it on the chapter's two exponentiation
problems — the plain one and the tower.

### 4.5.1 The reference toolbox — `ref_mod.cpp` 🟢

> Reference component for this chapter. Demo pinned by fixture
> `tests/ref_mod_demo.out` (the oracle recomputes every line
> independently — Python's `pow`, exact big integers).

Five operations, each with exactly one discipline attached:

- **`pw(a, b)` — binary exponentiation**, O(log b). Write b in binary;
  a<sup>b</sup> is the product of a<sup>2^i</sup> over the set bits.
  The committed loop reduces after every multiplication, so it never
  forms a product above MOD². The demo pins the corners: 2<sup>10</sup>
  = 1024, 0<sup>0</sup> = 1, 3<sup>0</sup> = 1, 123<sup>123</sup> =
  921450052. Note what the loop does NOT do: it never special-cases
  b = 0 — the accumulator starts at 1 and the loop body never runs, so
  0<sup>0</sup> = 1 falls out by construction. That is the convention
  CSES states, and §4.5.2 needs it twice.
- **`mulmod(a, b, m)` — (a·b) mod m for m up to ~9·10<sup>18</sup>, via
  `__int128`.** The demo's line is the whole argument:
  (4·10<sup>9</sup>)<sup>2</sup> mod (10<sup>18</sup>+7) =
  999999999999999895. The true product is 1.6·10<sup>19</sup> — twice
  the int64 maximum 9.22·10<sup>18</sup> — and a plain `long long`
  multiplication would wrap SILENTLY to a plausible-looking number.
  Why the standard MOD = 10<sup>9</sup>+7 problems don't need this:
  MOD² ≈ 10<sup>18</sup> < 9.2·10<sup>18</sup>, a 9× margin. That
  margin is a fact about THIS modulus, not a law of arithmetic — the
  moment a statement uses a 10<sup>18</sup>-scale modulus, `__int128`
  is the difference between a right answer and a wrapped one.
- **`inv_ext(a, m)` — the inverse via extended Euclid**, for ANY m with
  gcd(a, m) = 1. The demo pins both worlds: inv 3 mod 10<sup>9</sup>+7
  = 333333336 and inv 6 mod 35 = 6 (6·6 = 36 ≡ 1 — check it), and
  inv 2 mod 4 = **−1**: 2 has no inverse mod 4 because gcd(2, 4) = 2 ≠
  1. The −1 is the function refusing to lie.
- **`inv_fermat(a, p)` — a<sup>p−2</sup> mod p**, prime modulus only.
  The demo prints it next to the extended-Euclid answer for the same
  input: both give 333333336 for 3 mod 10<sup>9</sup>+7 — two routes,
  one answer, and the agreement is itself a check. Fermat's route needs
  the primality of p; the Euclid route doesn't. Reach for Fermat when
  the modulus is the famous prime and you have factorials to invert;
  reach for Euclid when m is arbitrary (as in §4.5.3's congruence).
- **`comb(a, b)` — the factorial table**, fact[i]·invfact[j]·
  invfact[i−j]. The demo builds it for MAXN = 100 and pins C(5,3) =
  10, C(8,1) = 8, C(9,5) = 126, and C(100,50) mod 10<sup>9</sup>+7 =
  538992043. §4.6 is this line, scaled to 10<sup>6</sup> and turned
  into a problem.

### 4.5.2 Problem P4.5 — Exponentiation 🟢

> Source: [CSES 1095](https://cses.fi/problemset/task/1095) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch04_mathematics/p4_5_exponentiation.cpp`.

**Definition.** For each query, compute a<sup>b</sup> mod 10<sup>9</sup>+7.

**Input.** Line 1: n. Then n lines, each `a b`. **Output.** One value
per line. **Constraints.** n ≤ 2·10<sup>5</sup>; 0 ≤ a, b ≤ 10<sup>9</sup>;
the problem states the convention 0<sup>0</sup> = 1.

**Example** (official).
```
Input:            Output:
3                 81
3 4               256
2 8               921450052
123 123
```

**Solution.** The committed program IS the toolbox's `pw`, verbatim:
reduce a mod MOD once, then walk b's bits. Each query costs ~30
modular multiplications (b ≤ 10<sup>9</sup> has 30 bits); 2·10<sup>5</sup>
queries land at **35 ms** measured. The 0<sup>0</sup> = 1 convention
needs no special case — the loop returns the accumulator's 1 when b = 0
by construction, and the fixture `p4_5_exponentiation_edge_zero_zero`
(input `0 0` → output `1`) pins it. The sibling edges pin the rest:
`0 7` → 0 (zero base, positive exponent) and `1000000000 0` → 1 (the
convention at the constraint boundary).

**Pitfalls.** (1) The 0<sup>0</sup> convention is a JUDGE decision, not
a mathematical truth — different problems state it differently (some
say 0<sup>0</sup> = 0, some exclude it). Read the statement; here it is
1, and the fixture is the evidence you read it right. (2) Reducing a
mod MOD before the loop is habit, not necessity here (a ≤ 10<sup>9</sup>
< MOD) — but the tower in the next section has a base that can be 0 and
an exponent reduced mod a COMPOSITE, and the habit is what keeps that
program honest. (3) The 9× margin argument above: with MOD ≈ 10<sup>9</sup>
plain `long long` multiplication is safe; if you ever paste this code
under a 10<sup>18</sup>-scale modulus, swap in `mulmod` — the wrapped
product does not announce itself.

### 4.5.3 Problem P4.6 — Exponentiation II: the tower 🔴

> Source: [CSES 1712](https://cses.fi/problemset/task/1712) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch04_mathematics/p4_6_exponentiation_tower.cpp`.

**Definition.** For each query, compute a<sup>(b^c)</sup> mod
10<sup>9</sup>+7 — an exponentiation TOWER: the exponent is itself an
exponentiation.

**Input.** Line 1: n. Then n lines, each `a b c`. **Output.** One value
per line. **Constraints.** n ≤ 10<sup>5</sup>; 0 ≤ a, b, c ≤
10<sup>9</sup>; 0<sup>0</sup> = 1.

**Example** (official).
```
Input:            Output:
3                 2187
3 7 1             50625
15 2 2            763327764
3 4 5
```
(3<sup>7¹</sup> = 3<sup>7</sup> = 2187; 15<sup>2²</sup> = 15<sup>4</sup>
= 50625; 3<sup>4⁵</sup> = 3<sup>1024</sup> mod 10<sup>9</sup>+7 =
763327764.)

**The fingerprint that kills the naive route.** The exponent e =
b<sup>c</sup> reaches (10<sup>9</sup>)<sup>(10⁹)</sup> — a number with
~9·10<sup>9</sup> digits. Computing it exactly is not slow; it is
IMPOSSIBLE, and the failure mode is not an error message, it is a hang
while the machine tries to allocate. This is the chapter's first
oracle-hang lesson, and it lives in the test harness too: the oracle
`tower_exact_oracle` computes b<sup>c</sup> exactly ONLY while
`c * b.bit_length() <= 30` — it bounds the digit count BEFORE
materializing anything, so the oracle itself can never hang on a scale
instance. An unguarded exact route is how oracle suites die.

**The theorem that replaces it.** MOD = 10<sup>9</sup>+7 is PRIME, so
for gcd(a, MOD) = 1 Fermat gives a<sup>MOD−1</sup> ≡ 1, and therefore
a<sup>e</sup> ≡ a<sup>e mod (MOD−1)</sup> (mod MOD). Since a ≤ 10<sup>9</sup>
< MOD, gcd(a, MOD) ≠ 1 happens only for a = 0. The committed program
handles every case with one formula plus one special case:

```cpp
if (b == 0 && c > 0) {          // e = 0^c = 0  ->  a^0 = 1
    cout << 1 << '\n';
    continue;
}
long long e = pw_mod(b, c, PHI) + PHI;   // PHI = MOD - 1
cout << pw_mod(a, e, MOD) << '\n';
```

Three things in those three lines are worth naming.

**(i) The inner modulus is composite — and that is fine.** b<sup>c</sup>
is reduced mod MOD−1 = 10<sup>9</sup>+6 = 2·500000003, which is NOT
prime. `pw_mod` does not care: it is binary exponentiation, valid in
any modulus. The reduction target for an exponent is a place where you
apply Fermat ONCE (on the outer exponentiation), never a place where
you need the inner ring to be a field. Confusing the two — trying to
"fix" the composite inner modulus — is a classic dead end.

**(ii) The `+ PHI` shift is insurance — and under these constraints it
is provably never needed, which the drills make you verify.** For
a ≥ 1 the shift multiplies the answer by a<sup>MOD−1</sup> = 1 (Fermat
again), changing nothing. For a = 0 it forces the exponent to be at
least MOD−1 ≥ 1, so 0<sup>e′</sup> = 0 — correct for every true
exponent e ≥ 1. The shift only MATTERS when b<sup>c</sup> ≡ 0 (mod
PHI) with b<sup>c</sup> > 0 — and that requires PHI | b<sup>c</sup>,
i.e. 2·500000003 | b<sup>c</sup>; 500000003 is prime (verified), so b
would have to be a multiple of 10<sup>9</sup>+6 itself, impossible for
b ≤ 10<sup>9</sup>. Empirical confirmation: deleting the `+ PHI`
changes ZERO of the committed tower fixtures (§4.11 drill 5). Keep the
shift anyway: it costs one addition, it makes the formula case-free,
and it is the difference between correct and wrong the day a variant
of the problem allows b = 10<sup>18</sup>. Knowing WHICH of your
defenses is load-bearing is the skill the drill teaches.

**(iii) The 0<sup>0</sup> corner falls out of the same formula.** For
b = 0, c = 0 the special case does NOT fire (it requires c > 0): e =
pw<sub>mod</sub>(0, 0, PHI) + PHI = 1 + PHI, and a<sup>1+PHI</sup> =
a·a<sup>PHI</sup> = a for a ≥ 1 (Fermat), 0 for a = 0. The true answer
is a<sup>0⁰</sup> = a<sup>1</sup> = a ✓. The strict `c > 0` in the
special case is what keeps 0<sup>0</sup> = 1 working through the
formula instead of through a branch.

**Scale.** The gscale fixtures run four queries of fully random
10<sup>9</sup>-scale triples per file; the committed gscale0 first
instance `(82058683, 771466351, 996068603)` → **954908324**, pinned by
the oracle's two routes (exact-while-small, generalized-Euler
structure). Measured: 10<sup>5</sup> queries in **32 ms**.

**Pitfalls.** (1) Computing b<sup>c</sup> exactly, then reducing — the
hang above. (2) Applying Fermat without checking gcd(a, MOD): legal
here only because a ≤ 10<sup>9</sup> < MOD, and the a = 0 corner is
handled by the special case plus the shift; a variant with a ≥ MOD
would need the case split done properly. (3) Reducing the exponent mod
MOD instead of MOD−1 — Fermat's group has order p−1, not p; the
off-by-one passes no test that has an even exponent. (4) Writing the
special case as `b == 0` without the `c > 0` guard — that would answer
1 for (a, 0, 0), but the convention says 0<sup>0</sup> = 1, so the true
answer is a<sup>1</sup> = a, not 1 (unless a = 1). The fixtures pin
every corner; the committed code passes all of them.

### 4.5.4 OP 4.2 — The linear congruence 🟡

> Original problem written for this book. Tested program:
> `code/ch04_mathematics/op4_2_linear_congruence.cpp`.

**Definition.** Given a, b, m, solve a·x ≡ b (mod m) for x in [0, m).
Print the NUMBER of solutions and the SMALLEST one, or −1 if none.
Constraints: 0 ≤ a, b ≤ 10<sup>9</sup>; 1 ≤ m ≤ 10<sup>9</sup>.

**Examples** (committed fixtures, oracle-verified):
```
Input:            Output:        Input:            Output:
4 2 6             2 2            0 0 5             5 0
6 3 9             3 2            0 1 5             -1
6 6 12            6 1            3 3 1             1 0
```
(4x ≡ 2 (mod 6): x ∈ {2, 5} — two solutions, smallest 2. The a = 0 row:
0·x ≡ 0 (mod 5) holds for ALL five residues — count 5, smallest 0;
0·x ≡ 1 (mod 5) has none — the image of x ↦ 0·x mod m is just {0}.)

**Solution.** Extended Euclid does all the work. With g = gcd(a, m):

- Solutions exist **iff g | b** — the image of x ↦ a·x (mod m) is
  exactly the multiples of g (this is the same "voters" picture as the
  sieve: a·x mod m cycles through the gcd's multiples and nothing else).
- When they exist there are exactly **g solutions** mod m, spaced m/g
  apart — so the count printed first is g itself.
- The smallest is x₀ = (b/g)·inv(a/g, m/g) mod (m/g). The elegance:
  the extended-Euclid call on (a, m) returns x with a·x + m·y = g, i.e.
  a·x ≡ g (mod m); divide by g and that SAME x is the inverse of a/g
  mod m/g — no second Euclid call needed.

Every edge row above is the same formula: a = 0 gives g = m (solutions
exist iff m | b, and then all m residues work — count m, smallest 0);
m = 1 gives one solution, x = 0. The program reduces a, b mod m and
normalizes signs before the call, so negative inputs behave.

**Pitfalls.** (1) Printing only the smallest solution when the problem
asks for the count (or vice versa) — the output format IS part of the
theorem here: "exactly g solutions" is the statement's real content.
(2) Forgetting that g | b is a NECESSARY condition: the (0, 1, 5) row
is a = 0, g = 5, 5 ∤ 1 → −1, and a solver that skips the divisibility
test prints "5 something" nonsense. (3) Integer overflow in (b/g)·x₀:
b/g ≤ 10<sup>9</sup>, x₀ < m/g ≤ 10<sup>9</sup> — their product reaches
10<sup>18</sup>, inside `long long` but NOT inside `int`; the committed
program is `long long` throughout. (4) The count is g, NOT the number
of solutions in some other range — mod m, exactly g. If a problem asks
for solutions in [0, N) with N < m, the count rescales; know which
range you're counting in.

---

## 4.6 Binomial coefficients: a table, and one subtraction 🟡

The fingerprint pair for this section: MANY queries (n ≤ 10<sup>5</sup>)
of a binomial-looking question, with the top argument up to
10<sup>6</sup>. Per-query computation — Pascal's triangle, a product of
k terms, a DP — is dead against 10<sup>5</sup> × 10<sup>12</sup>-scale
work. The table wins: build factorials and INVERSE factorials once,
then every query is three multiplications. The section's second problem
shows the other combinatorial move of the chapter — count everything,
subtract the forbidden part — with the subtraction done in modular
arithmetic.

### 4.6.1 Problem P4.8 — Binomial Coefficients 🟡

> Source: [CSES 1079](https://cses.fi/problemset/task/1079) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch04_mathematics/p4_8_binomial_coefficients.cpp`.

**Definition.** For each query, compute C(a, b) mod 10<sup>9</sup>+7.

**Input.** Line 1: n. Then n lines, each `a b`. **Output.** One value
per line. **Constraints.** n ≤ 10<sup>5</sup>; 0 ≤ b ≤ a ≤ 10<sup>6</sup>.

**Example** (official).
```
Input:            Output:
3                 10
5 3               8
8 1               126
9 5
```

**Solution.** The identity C(a, b) = a! · (b!)<sup>−1</sup> ·
((a−b)!)<sup>−1</sup> turns each query into table lookups. The table
has two halves:

```cpp
fact[0] = 1;
for (int i = 1; i <= MAXN; i++) fact[i] = fact[i - 1] * i % MOD;
invfact[MAXN] = pw(fact[MAXN], MOD - 2);          // ONE exponentiation
for (int i = MAXN; i >= 1; i--) invfact[i - 1] = invfact[i] * i % MOD;
```

The downward walk is the trick worth internalizing: i! = i·(i−1)!, so
((i−1)!)<sup>−1</sup> = i·(i!)<sup>−1</sup> — each inverse factorial is
ONE multiplication from the next, instead of a fresh 30-step modular
exponentiation. One Fermat call seeds the walk; the walk costs O(1) per
entry. Each query is then three multiplications and two reductions;
the whole program (table + 10<sup>5</sup> queries) measures **26 ms**.

**Pitfalls.** (1) The Pascal-DP-per-query reflex: filling a triangle
per query is O(a·b) = up to 10<sup>12</sup> cells — four orders of
magnitude past the limit before a single query is answered. The
fingerprint (many queries, big a) is the author telling you the table
is the intended solution. (2) Inverting each fact[i] with a fresh
exponentiation: 10<sup>6</sup> × 30 multiplications — it happens to
pass, and it is still the wrong habit; the downward walk is the same
mathematics at O(1) per entry, and it is what scales when the table is
rebuilt per test case. (3) The three-factor product a!·b!<sup>−1</sup>·
(a−b)!<sup>−1</sup>: unreduced it is ~10<sup>27</sup>; the committed
code reduces after each multiplication (`x % MOD * y % MOD`), which is
the discipline for ANY chain of modular products. (4) b > a or b < 0:
the constraints forbid it, but the committed C-lambda returns 0 for
free — guard clauses that cost nothing and make the program total.

### 4.6.2 OP 4.3 — Grid paths around an obstacle 🟡

> Original problem written for this book. Tested program:
> `code/ch04_mathematics/op4_3_grid_path_avoid.cpp`.

**Definition.** Count monotone lattice paths from (0, 0) to (n, m)
using only RIGHT and UP steps that NEVER visit the forbidden cell
(fx, fy). Constraints: 0 ≤ n, m ≤ 10<sup>6</sup>; 0 ≤ fx ≤ n;
0 ≤ fy ≤ m.

**Examples** (committed fixtures):
```
Input:            Output:        Input:            Output:
2 2 1 1           2              1 1 1 1           0
1 1 0 1           1              0 0 0 0           0
```

**Solution.** One subtraction — the chapter's complement pattern, the
same shape as §4.7's inclusion–exclusion at its smallest:

- total paths = C(n + m, n) — choose which of the n+m steps are RIGHT;
- paths THROUGH the obstacle = C(fx + fy, fx) · C((n−fx) + (m−fy),
  n−fx) — a path through a fixed cell splits independently into "there"
  and "from there", and independent choices MULTIPLY;
- answer = total − through (mod 10<sup>9</sup>+7).

The first fixture, worked: n = m = 2, obstacle (1, 1). Total = C(4, 2)
= 6. Through = C(2, 1)·C(2, 1) = 4. Answer 2 — and enumerating the six
paths confirms it: the only survivors are UURR (hugging the top edge)
and RRUU (hugging the bottom); the other four all step through (1, 1).
The table runs to n + m ≤ 2·10<sup>6</sup> — twice the P4.8 table, and
the build is the same downward-walk code. Measured: **20 ms**.

The three degenerate fixtures are the lesson: obstacle at the END
(1, 1, 1, 1) → 0, obstacle at the START side (1, 1, 0, 1) → 1, obstacle
AT the single-cell grid (0, 0, 0, 0) → 0. No special cases anywhere in
the code — when the obstacle is the start or the end cell, "through"
equals "total" (C(fx+fy, fx) = 1 there, and the complementary factor
is C(n+m, n) = total), so the subtraction gives 0 for free. A solution
that hand-codes those cases is solving a harder problem than the
formula does.

**Pitfalls.** (1) The modular subtraction: (total − through) can be
negative after reduction — the committed code does
`(total - through + MOD) % MOD`, and omitting the +MOD is the classic
negative-residue bug in C++ (where % keeps the sign of the dividend).
(2) Table size: n + m, not n or m — the paths' length is the sum, and
the factorial table must reach it. (3) The obstacle is INSIDE the grid
by constraint, which is what makes "through" a real split with no
boundary cases; a variant allowing outside obstacles would need the
guard, and this problem's constraints are what let the formula stay
clean. (4) Counting paths WITH the obstacle as "through" and calling
it done — the question is paths that AVOID it; read the verb.---

## 4.7 Inclusion–exclusion: "at least one" and "none of" 🔴

The fingerprint pair of this section: a SMALL set of objects (k ≤ 20
primes; a parity condition over n/2 pairs) and a count over an ENORMOUS
range (n ≤ 10<sup>18</sup>). You cannot enumerate the range, and you
cannot enumerate the "bad" set directly — but the bad set here is a
UNION over few generators, and unions of few sets have exactly one
standard weapon: inclusion–exclusion, the alternating sum over the
2<sup>k</sup> subsets. With k ≤ 20 that is a million subsets in the
worst case — and pruning makes the real count a small fraction of
that. The section's second problem is the same weapon fired at a
bijection instead of a union: count everything, subtract the invalid
by reflection.

### 4.7.1 Problem P4.7 — Prime Multiples 🔴

> Source: [CSES 2185](https://cses.fi/problemset/task/2185) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch04_mathematics/p4_7_prime_multiples.cpp`.

**Definition.** Count the integers in [1, n] divisible by at least one
of the k given distinct primes.

**Input.** Line 1: `n k`. Line 2: the k primes. **Output.** One
integer. **Constraints.** k ≤ 20; the primes are distinct; n ≤
10<sup>18</sup>.

**Example** (official).
```
Input:            Output:
20 2              12
2 5
```
(⌊20/2⌋ + ⌊20/5⌋ − ⌊20/10⌋ = 10 + 4 − 2 = 12: ten multiples of 2,
four of 5, and the two multiples of 10 counted twice get subtracted
once.)

**Solution.** Inclusion–exclusion over the 2<sup>k</sup> subsets S of
the primes:

    |divisible by some p|  =  Σ_{S ≠ ∅} (−1)^{|S|+1} · ⌊n / ∏S⌋

— odd-sized subsets add, even-sized subtract. The committed program
searches the subset lattice with a DFS that carries (index, product,
parity) and PRUNES hard:

```cpp
void dfs(int i, long long prod, int parity) {
    if (i == (int)a.size()) {
        if (prod > 1)                    // non-empty subset contributes
            ans += (parity ? n / prod : -(n / prod));
        return;
    }
    dfs(i + 1, prod, parity);              // skip a[i]
    if (a[i] <= n / prod)                  // prod * a[i] <= n, no overflow
        dfs(i + 1, prod * a[i], parity ^ 1);
}
```

Two disciplines in six lines. **(i) The guard is division-form.**
`a[i] <= n / prod` tests "prod·a[i] ≤ n" WITHOUT forming the product —
the same overflow-safe pattern as the Legendre loop (§4.2.3) and the
block sums (§4.3.1). And it is not just overflow hygiene, it is the
pruning: once prod > n, ⌊n/prod⌋ = 0 and every superset's quotient is
0 too, so the whole subtree is dead — the DFS never visits it.
**(ii) The term is added ONLY at leaves** (`i == k`) — which is the
chapter's first real committed bug, and §4.11 drill 4 reproduces it:
the first version accumulated the term at EVERY node. After a subset's
LAST prime (its largest index j) is decided, the subset's product
persists along the skip-only path down to the leaf — at nodes
i = j+1, …, k — so node-accumulation counts each subset k − j times,
a count that depends on WHERE the subset's largest prime sits, not on
its size. On the official example {2} (largest prime at index 0) is
counted twice, {5} and {2,5} once each: 2·10 + 4 − 2 = **22** instead
of 12 (verified: the broken version outputs 22). The empty
subset is excluded by the `prod > 1` check — including it would add
±⌊n/1⌋ = ±n and wreck the alternating sum.

**Scale.** The gscale fixture is n = 10<sup>18</sup> with the first 20
primes → **872202319624080142**. Measured: **4 ms** — pruning beats
the 2<sup>20</sup> ≈ 10<sup>6</sup> node bound by a wide margin,
because products of three or four of these primes already exceed
10<sup>18</sup> and kill their subtrees. The oracle cross-check is a
DIFFERENT ALGORITHM, not a different spelling: the stress suite counts
directly (every x in [1, n] with n ≤ 300 tested for divisibility) and
the generator pins IE-against-direct on the official instance
(both = 12) before any fixture is written.

**Pitfalls.** (1) The leaf-vs-node bug — the real one; a subset lives
at many nodes, and only leaves are subsets. (2) Forming prod·a[i]
before testing it: with primes near 10<sup>9</sup> and n near
10<sup>18</sup>, one extra multiplication wraps and the "pruned"
subtree turns out to have been very much alive with garbage. (3) Sign
convention errors: "at least one" ADDS odd subsets; the complement
question ("none of", §4.7.3) starts at +n and SUBTRACTS odd ones —
same tree, opposite signs, and mixing them up prints n − answer or
2n − answer, both plausible. (4) Assuming the primes are small or the
subset count is the bound: the work bound is 2<sup>k</sup> ONLY
without pruning; with pruning it is the number of subsets whose
product stays ≤ n, which at n = 10<sup>18</sup>, k = 20 is far smaller
— the measured 4 ms is the evidence.

### 4.7.2 Problem P4.9 — Bracket Sequences I 🟡

> Source: [CSES 2064](https://cses.fi/problemset/task/2064) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch04_mathematics/p4_9_bracket_sequences.cpp`.

**Definition.** Count the balanced bracket sequences of length n,
modulo 10<sup>9</sup>+7.

**Input.** One integer n. **Output.** One integer. **Constraints.**
1 ≤ n ≤ 10<sup>6</sup>.

**Example** (official — the statement itself lists the five sequences).
```
Input:            Output:
6                 5
```
(The five: `()()()`, `()(())`, `(())()`, `((()))`, `(()())`.)

**Solution.** Odd n has no balanced sequence — pairs cannot split
evenly — so the answer is 0, and the committed program checks `n % 2`
FIRST rather than letting a truncated n/2 index the table silently.
For even n the count is the Catalan number C<sub>n/2</sub>, and the
derivation the committed code names is REFLECTION (André's): encode a
sequence as a lattice path — `(` is +1, `)` is −1 — so sequences with
n/2 of each symbol are paths of n steps ending at 0, and a sequence is
balanced exactly when the path never dips below 0. The INVALID paths
(dipped to −1 at least once) biject with the paths having n/2 + 1
opens and n/2 − 1 closes: reflect the prefix up to the FIRST touch of
level −1 — the reflected prefix ends at +1 instead of −1, so the whole
path ends two higher than 0, at opens − closes = +2, i.e. n/2 + 1 opens
and n/2 − 1 closes (verified by enumeration at n = 4: the four invalid
sequences map bijectively onto the four 3-open/1-close sequences). By
symmetry C(n, n/2+1) = C(n, n/2−1), so:

    answer = C(n, n/2) − C(n, n/2 + 1)   (mod 10^9+7)

— total minus invalid, the complement pattern of §4.6.2 one level up,
evaluated from P4.8's factorial table. Hand-check at n = 6: C(6,3) −
C(6,4) = 20 − 15 = 5 ✓. Scale: n = 10<sup>6</sup> → **213941567**,
measured **10 ms** (table build dominates). The oracle is a balance
DP — dp over position × balance, O(n²) — which is hopelessly slow at
10<sup>6</sup> but perfect at the drawn counts ≤ 60, where the
generator pins DP-against-formula (including catn<sub>dp</sub>(6) =
catn<sub>mod</sub>(6) = 5) before the scale fixture is written.

**The exact-vs-mod trap — the chapter's second real committed bug.**
The first draft of the generator asserted that the EXACT Catalan number
(Python big integers) equals the modular answer for every fixture
length. It failed at length 38: C<sub>19</sub> = 1767263190 exceeds
10<sup>9</sup>+7 (while C<sub>18</sub> = 477638700 still fits —
verified: length 38's modular answer is 767263183, its exact value
1767263190). The assert was wrong, not the code: a modular answer is
NOT an exact answer, and a cross-route check must compare within one
world — exact against exact, modular against modular. The lesson
generalizes past this bug: every time two routes "disagree," first ask
whether they were ever promised to live in the same ring.

**Pitfalls.** (1) Odd n → 0 must be checked before any table indexing
(a truncated n/2 would silently answer C(n/2, ...) garbage). (2) The
modular subtraction needs +MOD before % (same negative-residue trap as
§4.6.2). (3) The O(n²) balance DP is dead at n = 10<sup>6</sup> — the
fingerprint (single query, n up to 10<sup>6</sup>) is the author
pointing at the closed form; the DP survives only as the oracle at
small scale. (4) The exact-vs-mod comparison trap above — when in
doubt, compare routes in the same ring.

### 4.7.3 OP 4.4 — Counting integers coprime to m 🟡

> Original problem written for this book. Tested program:
> `code/ch04_mathematics/op4_4_coprime_count.cpp`.

**Definition.** Count x in [1, n] with gcd(x, m) = 1. Constraints:
1 ≤ n ≤ 10<sup>18</sup>; 1 ≤ m ≤ 10<sup>12</sup>.

**Examples** (committed fixtures):
```
Input:                Output:     Input:                Output:
10 6                  3           10 1                  10
3 6                   1           1000000000000000000 200560490130
                                                  152852151388986039
```
(The (10, 6) row: primes {2, 3}; 10 − ⌊10/2⌋ − ⌊10/3⌋ + ⌊10/6⌋ = 10 −
5 − 3 + 1 = 3 — the survivors are {1, 5, 7}. The m = 1 row: no prime
factors at all, and the answer is n, which the empty subset alone
produces.)

**Solution.** Two moves. **(i) Factor m** — and the constraint is the
invitation: m ≤ 10<sup>12</sup> means trial division up to √m ≤
10<sup>6</sup>, and whatever survives the division loop is prime (any
composite leftover would have a factor ≤ its own square root, which
the shrinking-t loop `d * d <= t` has already excluded). Crucially,
gcd(x, m) = 1 depends only on WHICH primes divide m, not on their
powers — 12 = 2²·3 and 6 = 2·3 exclude exactly the same x. So the
factorization collapses to a set of DISTINCT primes, k of them.
**(ii) Inclusion–exclusion over that set**, the complement of P4.7's
question: start at ans = n (the empty subset: ⌊n/1⌋), then every
non-empty subset S contributes (−1)^|S|·⌊n/∏S⌋ — odd subsets
SUBTRACT (they over-counted), even ones add back. Same DFS shape as
§4.7.1, same division-form overflow guard, same leaf-only
accumulation; only the signs flip.

**The bound that makes it fast: k ≤ 11.** The product of the first 11
primes is 200560490130 ≤ 10<sup>12</sup>, while the first 12 primes
multiply to 7420738134810 > 10<sup>12</sup> (verified) — so an m ≤
10<sup>12</sup> has AT MOST 11 distinct prime factors. That is the
worst-case subset count 2<sup>11</sup> = 2048, and the committed
scale fixture (n = 10<sup>18</sup>, m = 200560490130 — exactly the
11-prime worst case) runs in **1 ms**; a prime m near 10<sup>12</sup>
(one factor, no subsets at all) runs in 3 ms including the trial
division. The Euler φ connection is worth naming: at n = m the formula
collapses to φ(m) = m·Π(1 − 1/p) — inclusion–exclusion IS the
totient's definition, generalized from "coprime within one block" to
"coprime within any range." The oracle cross-check is the direct
count: every x in [1, 300] tested with a real gcd against m, pinned
equal to the IE route at generation time.

**Pitfalls.** (1) Factoring by trial division and FORGETTING the
leftover: if t > 1 after the loop, t itself is a prime factor — miss
it and the largest prime of m never enters the IE, over-counting by
⌊n/t⌋-ish. (2) Using m's prime POWERS in the subsets: the question
depends on distinct primes only; a subset product of 4 when 2 | m
double-counts. (3) The sign convention — this is the COMPLEMENT of
§4.7.1; start at +n and subtract odd subsets, and the (10, 6) hand
computation above is the audit. (4) The k bound is 11, not 12 — the
primorial fact above; a solution that allocates "up to 15 primes for
m ≤ 10<sup>12</sup>" is not wrong, just guessing, and the guesses in
this chapter are always pinned by a fixture before they ship.

---

## 4.8 Matrix exponentiation: linear recurrences at 10<sup>18</sup> 🟡

The fingerprint: a recurrence given by a FEW terms (Fibonacci: two;
the OP: ten) and an index up to 10<sup>18</sup>. A linear DP is O(n) —
10<sup>18</sup> iterations is a lifetime past any limit. But the state
transition is LINEAR, and linear maps compose by matrix multiplication:
the n-th state is the (n−k+1)-th POWER of a fixed matrix, and powers
are binary exponentiation wearing a 2×2 (or k×k) costume. This is the
same loop as `pw` — same bit-walk, same accumulator — with matrix
multiplication as the ring operation.

### 4.8.1 Problem P4.10 — Fibonacci Numbers 🟡

> Source: [CSES 1722](https://cses.fi/problemset/task/1722) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch04_mathematics/p4_10_fibonacci.cpp`.

**Definition.** Compute F<sub>n</sub> mod 10<sup>9</sup>+7, with
F<sub>0</sub> = 0, F<sub>1</sub> = 1.

**Input.** One integer n. **Output.** One integer. **Constraints.**
0 ≤ n ≤ 10<sup>18</sup>.

**Example** (official).
```
Input:            Output:
10                55
```

**Solution.** The state vector [F<sub>i</sub>, F<sub>i−1</sub>]ᵀ
advances by M = [[1, 1], [1, 0]]: row one computes F<sub>i</sub> +
F<sub>i−1</sub> = F<sub>i+1</sub>, row two copies F<sub>i</sub> forward.
Iterating from [F<sub>1</sub>, F<sub>0</sub>]ᵀ = [1, 0]ᵀ gives the
standard identity

    Mⁿ = [[F_{n+1}, F_n], [F_n, F_{n−1}]]

so F<sub>n</sub> is ANY of the three non-diagonal entries — the
committed program reads the symmetric [0][1]. M is symmetric, so its
powers are symmetric, and [0][1] = [1][0] = F<sub>n</sub> for every
n ≥ 1; the committed code's n = 0 special case (printing 0) documents
the intent even though M⁰ = I would give [0][1] = 0 = F<sub>0</sub>
anyway. The power is computed by the `pw` bit-walk: accumulator R
starts at the identity, every set bit of n multiplies R by the running
square of M — 60 squarings of 8 multiplications each for n ≤
10<sup>18</sup>. Measured: **1 ms**. Fixtures pin n = 0, 1, 2 (the
sequence's start), the official n = 10 → 55, and n = 10<sup>18</sup> →
**209783453**. The oracle cross-check is naive DP: the generator
asserts the oracle's fast Fibonacci route equals a term-by-term linear
recurrence on every drawn n before any fixture is written.

**Pitfalls.** (1) Multiplication ORDER: matrices do not commute; the
committed code is consistent (R = R·M, M = M·M — powers of ONE matrix
commute with each other, which is why the bit-walk is legal at all),
but a variant mixing A·B and B·A mid-loop is silently wrong. (2) The
inner-loop reduction: entries stay < MOD, products stay < 10<sup>18</sup>
(inside int64), and the committed `mul` reduces after every term
accumulation — with k-row matrices and k terms per entry, the
unreduced sum would reach k·10<sup>18</sup>. (3) Reading the wrong
entry: Mⁿ's FOUR entries are F<sub>n+1</sub>, F<sub>n</sub>, F<sub>n</sub>,
F<sub>n−1</sub> — off-by-one here is an off-by-one in the ANSWER, and
the n = 1, 2, 10 fixtures are what pin the reading. (4) n = 0: harmless
via the identity, but the special case makes the convention visible —
same discipline as the 0<sup>0</sup> corner in §4.5.

### 4.8.2 OP 4.5 — The general recurrence 🔴

> Original problem written for this book. Tested program:
> `code/ch04_mathematics/op4_5_recurrence_matrix.cpp`.

**Definition.** A k-term linear recurrence a<sub>i</sub> =
c<sub>1</sub>·a<sub>i−1</sub> + ⋯ + c<sub>k</sub>·a<sub>i−k</sub>,
given the initial values a<sub>0</sub>..a<sub>k−1</sub> and an index n;
output a<sub>n</sub> mod 10<sup>9</sup>+7. Constraints: 1 ≤ k ≤ 10;
0 ≤ c<sub>i</sub>, a<sub>i</sub> ≤ 10<sup>9</sup>; 0 ≤ n ≤ 10<sup>18</sup>.

**Examples** (committed fixtures):
```
Input:                          Output:
3                               81
1 1 1
0 0 1
10
2                               209783453
1 1
0 1
1000000000000000000
```
(The first is tribonacci — a<sub>i</sub> = a<sub>i−1</sub> +
a<sub>i−2</sub> + a<sub>i−3</sub> from 0, 0, 1: the sequence runs
0, 0, 1, 1, 2, 4, 7, 13, 24, 44, **81** — hand-addable, and the
fixture pins it. The second is Fibonacci at 10<sup>18</sup>, and its
output is EXACTLY P4.10's output for the same n: the generalization
subsumes the specific, and the two committed programs agree —
cross-program agreement is a fixture class of its own.)

**Solution.** The COMPANION MATRIX: row zero holds the coefficients,
the subdiagonal is ones, and the state v<sub>i</sub> =
[a<sub>i</sub>, a<sub>i−1</sub>, ..., a<sub>i−k+1</sub>]ᵀ advances by
v<sub>i+1</sub> = M·v<sub>i</sub>. Starting from
v<sub>k−1</sub> = [a<sub>k−1</sub>, ..., a<sub>0</sub>]ᵀ:

    v_n = M^(n−k+1) · v_{k−1}

The exponent **n − k + 1** is the chapter's cleanest off-by-one: each
M application advances the state index by exactly one, and the starting
state v<sub>k−1</sub> sits at index k−1, so reaching v<sub>n</sub>
takes n − (k−1) = n − k + 1 steps. At n = k the exponent is exactly 1
(v<sub>k</sub> = M·v<sub>k−1</sub>) — the boundary the fixtures pin.
The
answer is row zero of M<sup>n−k+1</sup> dotted with
[a<sub>k−1</sub>, ..., a<sub>0</sub>]. n < k is answered directly from
the given prefix (the fixture `edge_prefix`: n = 1 → a<sub>1</sub> =
1) — the matrix route assumes n ≥ k, and matpow with a negative
exponent is an infinite loop, so the branch is load-bearing. Cost:
O(k³ log n) ≈ 6·10<sup>4</sup> operations at k = 10 — measured **1 ms**
for the k = 10, n = 10<sup>18</sup> gscale fixture, which uses
coefficients 1..10 on the initial values 1, 1, 2, 3, 5, 8, 13, 21, 34,
55 and answers **816742832**.

**The chain of trust for that scale number.** Enumeration and naive DP
are both dead at n = 10<sup>18</sup>, so the fixture's expected value
comes from the oracle's KITAMASA route — a different algorithm
again: express x<sup>n</sup> mod the characteristic polynomial
(by repeated squaring on polynomials) and read a<sub>n</sub> as a
fixed linear combination of the initial values. Kitamasa is itself
pinned against naive DP on EVERY recurrence the suites generate — the
fixture instances plus the 100 stress iterations — so the trust chain
is: naive DP (ground truth, small n) ⇒ Kitamasa (validated everywhere
DP runs) ⇒ the k = 10, n = 10<sup>18</sup> fixture ⇒ the C++
companion-matrix program (validated against the fixture). Three
algorithms, one answer, no shared code — the harness discipline of
§4.0 applied at the scale where only theorems remain.

**Pitfalls.** (1) The exponent n − k + 1, above — feed M<sup>n</sup>
and every answer is shifted by k−1 states; the n = k boundary fixture
(where the exponent is exactly 1) is what pins it. (2) n < k must
branch to the prefix BEFORE matpow sees a negative exponent. (3) c<sub>i</sub>
and a<sub>i</sub> reach 10<sup>9</sup>: reduce both mod MOD before use
(the committed code stores `c[j] % MOD` and reduces each dot-product
term) — unreduced, k = 10 terms of 10<sup>18</sup> products overflow.
(4) Trusting the matrix route for n < k or for recurrences with
n-dependent coefficients: the companion matrix is for FIXED linear
recurrences with constant coefficients; a variant with time-varying
c<sub>i</sub> needs a product of DIFFERENT matrices, and the
exponent trick becomes a segment-tree product — a different chapter's
tool.---

## 4.9 Probability and expectation: state differences and the exact integer 🟡

The fingerprint of this section is devious: the problem says
EXPECTED, the constraint is small (k ≤ 60), and the answer is an
INTEGER. Two reflexes die here. The first is simulation — averaging
sampled runs produces a decimal approximation of a rational number,
and the judge wants the exact value. The second is treating
expectation as a probability problem at all: the section's problem
needs neither independence nor linearity, only algebra on the defining
equations of the expectation. (Linearity is where the probability
machinery earns its keep — Chapter 15 §15.4's dice and lottery
problems, committed programs over there, decompose expectations into
indicators and tail sums. This chapter meets expectation through its
algebraic cousin: the same object, computed by solving, not by
splitting.)

### 4.9.1 OP 4.6 — Expected flips until k consecutive heads 🟡

> Original problem written for this book. Tested program:
> `code/ch04_mathematics/op4_6_heads_run.cpp`.

**Definition.** A fair coin is flipped repeatedly. Output the
EXPECTED NUMBER OF FLIPS until k heads appear in a row, as an exact
integer. Constraints: 1 ≤ k ≤ 60.

**Examples** (committed fixtures, oracle-verified):
```
Input:            Output:        Input:                 Output:
1                 2              60                     2305843009213693950
3                 14
```
(The small-k run is 2, 6, 14, 30, 62, 126, 254, 510 for k = 1..8 —
each is 2<sup>k+1</sup> − 2, which is the theorem the program proves
by construction; k = 60 → 2<sup>61</sup> − 2 =
2305843009213693950.)

**The derivation IS the code.** Let E<sub>j</sub> be the expected
additional flips given the current head-run has length j, with
E<sub>k</sub> = 0. One flip, then heads extends the run and tails
resets it:

> E<sub>j</sub> = 1 + ½·E<sub>j+1</sub> + ½·E<sub>0</sub>   (j < k)

E<sub>0</sub> appears on BOTH sides — the system is
self-referential, and iterating it to convergence is glacially slow at
k = 60 (Chapter 15 §15.4.5 quantifies the rate: 1 −
2<sup>−k</sup>). The committed program never solves the system; it
subtracts its way out, in three steps:

- **(i) One equation gives the first difference.** The j = 0 equation
  alone: E<sub>0</sub> = 1 + ½E<sub>1</sub> + ½E<sub>0</sub>, so
  **E<sub>0</sub> − E<sub>1</sub> = 2**.
- **(ii) Consecutive equations halve the difference.** For
  0 ≤ j ≤ k−2, subtracting the (j+1)-st equation from the j-th gives
  E<sub>j</sub> − E<sub>j+1</sub> = ½(E<sub>j+1</sub> −
  E<sub>j+2</sub>) — each successive difference is TWICE the one
  before: 2, 4, 8, …, i.e. E<sub>j</sub> − E<sub>j+1</sub> =
  2<sup>j+1</sup>.
- **(iii) The differences telescope.** Summing j = 0..k−1:
  E<sub>0</sub> − E<sub>k</sub> = Σ 2<sup>j+1</sup>, and E<sub>k</sub>
  = 0, so **E<sub>0</sub> = 2<sup>k+1</sup> − 2**.

The program is step (iii) verbatim — `e += 1LL << (j + 1)` for
j = 0..k−1, the geometric sum 2<sup>1</sup> + 2<sup>2</sup> + … +
2<sup>k</sup>. Hand-check at k = 3: differences 2, 4, 8 sum to 14 =
2<sup>4</sup> − 2 ✓, and the values plug back into the defining
equations: E<sub>2</sub> = 1 + (0 + 14)/2 = 8, E<sub>1</sub> = 1 +
(8 + 14)/2 = 12, E<sub>0</sub> = 1 + (12 + 14)/2 = 14 ✓.

**The integer budget.** At k ≤ 60 the answer reaches 2<sup>61</sup> −
2 — a quarter of int64's range, with the budget computed BEFORE the
type was chosen. No modular arithmetic appears anywhere in the
program: this is the chapter's one answer that is exact in 64 bits,
the mirror image of §4.7.2's exact-vs-mod trap — when the value fits,
the ring question disappears, and the constraint (k ≤ 60) is what
proves it fits.

**The trust chain.** The oracle `heads_expectation_linear` solves the
defining system by exact-rational (Fraction) linear algebra — an
independent derivation — and pins it against the closed form
`heads_expectation_closed` for every k ≤ 8, the fixture range; the
stress suite then checks every drawn k ≤ 60 against the closed form.
The small-k agreement between linear solve and closed form is what
licenses the closed form at k = 60, where the linear solve is no
longer run. Three routes, one integer: program (sum of differences),
oracle (linear solve), oracle (closed form) — the harness discipline
of §4.0 applied to a proof by algebra.

**The pairing with Chapter 15.** OP 15.5 (Chapter 15 §15.4.5) is the
same problem solved the other way: an affine-coefficient decomposition
E<sub>j</sub> = c<sub>j</sub> + d<sub>j</sub>·E<sub>0</sub>, resolved
in one backward pass, with the closed form as ITS oracle and
exact-Fraction Gauss elimination as the cross-check. Two chapters, two
derivations of the same integer, complementary harnesses — Chapter 15
validates its program against the closed form AND the linear system;
Chapter 4 validates the linear system against the closed form and the
program against both. The k = 3 → 14 fixture is committed in BOTH
directories. When the same answer is reachable by independent routes
in two codebases, agreement is evidence and disagreement is a bug
report.

**Pitfalls.** (1) Fixed-point iteration on the self-referential
system: correct in the limit, wrong at six decimals in practice —
solve the system exactly or derive the closed form; do not average
your way there. (2) Choosing the type after the loop: the budget
(2<sup>61</sup> − 2 at k = 60, a quarter of int64) must be computed
before `long long` is declared — a variant with k ≤ 90 would need
big integers or a modulus, and the statement's constraint is what
tells you which world you are in. (3) Assuming integrality
generalizes: the integer answer here is a THEOREM about THIS problem;
a biased-coin variant is rational, and "print an integer" is a promise
the constraints keep — read it per problem, not per pattern.
(4) Reaching for independence: none is needed here, and when you DO
use linearity (Chapter 15 §15.4), it never requires it either.

---

## 4.10 Chapter pitfalls checklist

The chapter's bugs and traps, in the order they will bite you — the
first five are this chapter's actual development bugs, each caught by
a different layer of the harness: the first by the official-example
fixture on the spot, the second by the GENERATOR before any fixture
was written, the third by a guard written after watching an oracle
route nearly hang the suite, the fourth by the stress suite ALONE —
the one bug no fixture had thought to write — and the fifth by the
chapter's own comment audit. Items 6–14 are classic traps, flagged as
such and anchored to the section where the chapter defuses them.

1. **The term added at every node** (§4.7.1, p4_7's actual bug).
   The first inclusion–exclusion DFS accumulated `ans += ±⌊n/prod⌋`
   at every node with prod > 1 instead of only at leaves. A subset's
   product persists along the skip-only path after its last prime is
   decided, so each subset was counted k − j_last times — on the
   official example, {2} twice, {5} and {2,5} once: **22** instead of
   12. The fixture caught it on the first run. Lesson: a DFS node is
   not a subset — the node is a PARTIAL decision, and the subset is
   complete only at the leaf. (§4.11 drill 4 reproduces it, including
   why the tempting size-based overcount formula is itself wrong.)
2. **The exact-vs-mod assert** (§4.7.2, the generator's actual bug).
   The first generator draft asserted that the EXACT Catalan number
   equals the modular answer for every fixture length. It failed at
   length 38: C<sub>18</sub> = 477638700 fits under 10<sup>9</sup>+7,
   C<sub>19</sub> = 1767263190 does not, and the length-38 modular
   answer is 767263183. The assert was wrong, not the code. Lesson:
   a cross-route check must compare within ONE ring — exact against
   exact, modular against modular; "they disagree" usually means they
   were never promised to live in the same world.
3. **The oracle that could hang** (§4.5.3, harness design). The tower
   oracle's exact route computes b<sup>c</sup> only while
   `c * b.bit_length() <= 30` — bounding the DIGIT COUNT before
   materializing anything, so the oracle itself can never hang on a
   scale instance. An unguarded exact route is how oracle suites die:
   the first 10<sup>9</sup>-scale draw would have the generator
   building a ~9·10<sup>9</sup>-digit integer. Lesson: every exact
   oracle needs a digit-count budget, and the budget is a multiplication
   of the inputs' sizes, checked BEFORE the power is formed.
4. **The parity trick its own fixtures could not see** (§4.4.2,
   caught by the stress suite ALONE). Reducing the divisor product mod
   p−1 instead of mod 2(p−1) and then halving passes EVERY committed
   p4_4 fixture — gscale included, where d(N) ≈ 10<sup>18</sup>
   exceeds p−1 and the parity bit should be load-bearing. What
   separates the builds: the stress suite's deterministic both-primes
   scale instance, where the broken product is an exact negation mod P
   (625524543 + 374475464 = 10<sup>9</sup>+7, because 999983 is a
   quadratic NON-residue), and the hand-built instance in §4.11
   drill 1. Lesson: "passes the scale fixture" is not "the reduction
   is validated" — know which check carries the weight, and build the
   instance that isolates a theorem's hypothesis when the fixtures do
   not.
5. **The comments that claimed what the code did not do** (the
   chapter's own audit). Five header comments made claims the code
   could not back, and each was fixed to what was verified: p4_3's
   header asserted an "iff" the algorithm only uses in one direction;
   p4_4's claimed "300 random factorizations" where the truth is 100
   per stress run plus every fixture instance; op4_6's claimed a
   linear-solve validation the suite does not run at scale (now: the
   exact-rational solve pins k ≤ 8, the stress suite checks drawn
   k ≤ 60 against the closed form); p4_9's reflection description had
   the open/close counts mirrored (the image has n/2 + 1 opens and
   n/2 − 1 closes — verified by enumeration at n = 4); and p4_7's
   leaf-vs-node comment used a size-based overcount formula that the
   official example refutes (item 1). Plus ref_mod's header listed
   `inv_fermat` before the function existed — fixed by writing the
   function, not the comment. Lesson: a comment is an assertion, and
   assertions are testable — every claim in a header of this book was
   either backed by a run or corrected until it was.
6. **Silent overflow** (§4.5.1). int64 multiplication wraps without
   a sound. With MOD = 10<sup>9</sup>+7 the products stay under MOD²
   ≈ 10<sup>18</sup>, a 9× margin under 9.2·10<sup>18</sup> — a fact
   about THIS modulus. The moment a statement uses a
   10<sup>18</sup>-scale modulus, `__int128` (ref_mod's `mulmod`) is
   the difference between a right answer and a wrapped one, and the
   wrapped answer looks perfectly plausible.
7. **Halving a modular residue** (§4.4.2). `x / 2` is not modular
   division; dividing a residue by 2 means multiplying by
   2<sup>−1</sup> = (P+1)/2 = 500000004 — and the exponent case is
   worse still: p4_4's product exponent d(N)·k/2 cannot be reduced
   mod p−1 at all, because halving an exponent is only legal with the
   parity bit intact (track mod 2(p−1)). Item 4 is this trap at
   chapter scale.
8. **Fermat's little theorem needs a PRIME modulus** (§4.5.1).
   `inv_fermat(a, p) = a<sup>p−2</sup>` is valid only for prime p;
   `inv_ext` (extended Euclid) is valid for any m with gcd(a, m) = 1
   and REFUSES otherwise — the demo's `inv 2 mod 4 = -1` is the
   function telling the truth. Reach for Fermat with the famous prime;
   reach for Euclid with an arbitrary modulus.
9. **0<sup>0</sup> = 1 is a judge decision** (§4.5.2, §4.5.3). Not a
   mathematical truth — statements differ (some say 0, some exclude
   the case). CSES 1095 states 0<sup>0</sup> = 1, the fixture pins
   it, and the tower's (a, 0, 0) corner falls out of the formula via
   the strict `c > 0` guard in the special case. Read the statement;
   the fixture is the evidence you read it right.
10. **The max-gcd pair is not adjacent in sorted order** (§4.3.2).
    {6, 10, 14, 15, 21}: the best adjacent pair gives gcd 3, but
    gcd(14, 21) = 7 — the true maximum, and 14 and 21 are not
    neighbors (15 sits between them). Program-verified. Any "sort and
    scan neighbors" shortcut for the maximum gcd pair is wrong; the
    committed solution reorders the QUESTION instead (which d divides
    at least two elements).
11. **The matrix exponent is n − k + 1, and n < k must branch first**
    (§4.8.2). Each companion-matrix application advances the state
    index by one, and the starting state sits at index k−1. Feed
    M<sup>n</sup> and every answer shifts by k−1 states. And
    matpow with a negative exponent is an infinite loop — the n < k
    prefix branch is load-bearing, not cleanup.
12. **Modular subtraction needs +MOD** (§4.6.2, §4.7.2). C++'s `%`
    keeps the sign of the dividend: (total − through) can print
    negative. The committed code does
    `(total - through + MOD) % MOD` in both places the pattern
    appears.
13. **The division-form overflow guard is also the pruning**
    (§4.2.3, §4.7.1, §4.7.3). `a[i] <= n / prod` tests
    prod·a[i] ≤ n WITHOUT forming the product — and once prod > n,
    every superset's quotient is 0 too, so the whole subtree dies.
    The guard is not hygiene bolted onto the algorithm; at n = 10<sup>18</sup>
    it IS the algorithm's speed (P4.7 measures 4 ms against a
    2<sup>20</sup> node bound).
14. **The empty subset is ±n** (§4.7.1, §4.7.3). Inclusion–exclusion
    runs over NON-EMPTY subsets: p4_7 excludes the empty product with
    `prod > 1`; op4_4 starts the sum AT n (the empty subset's
    ⌊n/1⌋) and subtracts odd subsets. Including the empty subset
    twice, or flipping the start, adds or removes ±n — a plausible-
    looking answer that is off by exactly the range size. And the
    sign convention flips between "at least one" (add odd) and "none
    of" (subtract odd): same tree, opposite signs.

---

## 4.11 Practice: drills and extensions

Every drill below is checkable against the harness in
`code/ch04_mathematics/` — run `./run_tests.sh` first to see the
290-check baseline you are modifying (145 fixtures, plain `-O2` +
ASan/UBSan; two stress scripts — cited seed 151515 and OP seed 353535,
100 instances each — covering all 17 answer-producing programs; the
two reference components are fixture-tested against expected outputs
computed independently in `tests/oracles.py`
(`ref_sieve_demo_lines`, `ref_mod_demo_lines`)).

### Real problems (cited)

All ten have complete solutions and official-example fixtures in
`code/ch04_mathematics/` — the sequence below is the chapter.

| # | Problem | Source | Tag | Chapter section |
|---|---|---|---|---|
| P4.1 | [Counting Divisors](https://cses.fi/problemset/task/1713) | CSES 1713 | 🟢 | §4.2.2 |
| P4.2 | [Sum of Divisors](https://cses.fi/problemset/task/1082) | CSES 1082 | 🟡 | §4.3.1 |
| P4.3 | [Common Divisors](https://cses.fi/problemset/task/1081) | CSES 1081 | 🟡 | §4.3.2 |
| P4.4 | [Divisor Analysis](https://cses.fi/problemset/task/2182) | CSES 2182 | 🔴 | §4.4.2 |
| P4.5 | [Exponentiation](https://cses.fi/problemset/task/1095) | CSES 1095 | 🟢 | §4.5.2 |
| P4.6 | [Exponentiation II](https://cses.fi/problemset/task/1712) | CSES 1712 | 🔴 | §4.5.3 |
| P4.7 | [Prime Multiples](https://cses.fi/problemset/task/2185) | CSES 2185 | 🔴 | §4.7.1 |
| P4.8 | [Binomial Coefficients](https://cses.fi/problemset/task/1079) | CSES 1079 | 🟡 | §4.6.1 |
| P4.9 | [Bracket Sequences I](https://cses.fi/problemset/task/2064) | CSES 2064 | 🟡 | §4.7.2 |
| P4.10 | [Fibonacci Numbers](https://cses.fi/problemset/task/1722) | CSES 1722 | 🟡 | §4.8.1 |

### Original problems (written for this book)

The seven OPs are fully implemented, fixture-tested, and stress-tested
in the harness — each one below already has its answer committed next
to it:

| # | Problem | Tag | Chapter section |
|---|---|---|---|
| OP 4.1 | SPF factorization of 10<sup>7</sup> queries | 🟢 | §4.4.1 |
| OP 4.2 | The linear congruence a·x ≡ b (mod m) | 🟡 | §4.5.4 |
| OP 4.3 | Grid paths around an obstacle | 🟡 | §4.6.2 |
| OP 4.4 | Counting integers coprime to m | 🟡 | §4.7.3 |
| OP 4.5 | The general k-term recurrence at 10<sup>18</sup> | 🔴 | §4.8.2 |
| OP 4.6 | Expected flips until k consecutive heads | 🟡 | §4.9.1 |
| OP 4.7 | Legendre's formula: prime factors of n! | 🟡 | §4.2.3 |

### Drills

1. **The parity trick its own fixtures could not see.** In
   `p4_4_divisor_analysis.cpp`, change
   `const long long P2 = 2 * (MOD - 1);` to
   `const long long P2 = MOD - 1;` — reduce the divisor product mod
   p−1, then halve. Predict before running: the gscale fixture, where
   d(N) ≈ 10<sup>18</sup> exceeds p−1 = 10<sup>9</sup>+6, fails — the
   dropped parity bit is load-bearing exactly there. Run the harness:
   it PASSES. The broken build diverges on ZERO of the ten committed
   p4_4 fixtures, gscale included (verified). The separating instance
   is hand-built: one prime, `999983 1000000000`. Committed output
   `1000000001 227229345 593697337`; broken output `1000000001
   227229345 406302670` — count and sum agree, the product differs,
   and 593697337 + 406302670 = 10<sup>9</sup>+7. The dropped bit
   shifted the exponent by exactly (p−1)/2 = 500000003, and since
   999983 is a quadratic NON-residue mod P, p<sup>(P−1)/2</sup> = −1:
   the broken product is the exact negation. Swap in 99991 — a
   quadratic residue — and the two builds AGREE: the flip is
   invisible. The stress suite's deterministic both-primes scale
   instance `(999983, 10⁹), (99991, 999999999)` separates them the
   same way: 625524543 vs 374475464, again summing to
   10<sup>9</sup>+7. Restore; observe the committed outputs. Lesson:
   know which check carries the weight — and when a trick's
   correctness is a theorem, hand-build the instance that isolates
   the theorem's hypothesis instead of waiting for a fixture to
   happen to contain it.
2. **The assert that compared across rings.** Write the assert the
   first generator draft actually wrote: for every fixture length,
   the EXACT Catalan number (Python big integers) equals the modular
   answer. Predict before running: it holds for small lengths and
   fails somewhere. The first divergence is length 38 —
   C<sub>18</sub> = 477638700 still fits under 10<sup>9</sup>+7,
   C<sub>19</sub> = 1767263190 does not — and the length-38 modular
   answer is 767263183 (verified). The assert was wrong, not the
   code. Lesson: compare routes within one ring; a modular answer is
   not an exact answer, and a "disagreement" between them is a
   category error, not a bug.
3. **The block table by hand, and the constraint compass in
   milliseconds.** Hand-compute Σ<sub>d=1..n</sub> d·⌊n/d⌋ for n = 5
   (5 + 4 + 3 + 4 + 5 = 21) and n = 10 (10 + 10 + 9 + 8 + 10 + 6 + 7
   + 8 + 9 + 10 = 87) — both are committed p4_2 fixture values; the
   program agrees (feed it `5` and `10`). Then run the n = 10<sup>12</sup>
   case: 146462362, measured **13 ms** — where the naive
   per-i enumeration would iterate 10<sup>12</sup> times. The hand
   computation IS the reordering: each divisor d contributes to
   σ(i) once per multiple i ≤ n, that is ⌊n/d⌋ times, each worth d —
   and grouping equal ⌊n/d⌋ values is the block decomposition of
   §4.3.1. Lesson: do the reorder by hand once at n = 10, then let
   the timing show you the constraint compass at n = 10<sup>12</sup>:
   the problem that is impossible by enumeration is trivial by
   structure.
4. **The leaf-vs-node bug, with the size formula refuted.** Move the
   accumulation in `p4_7_prime_multiples.cpp` out of the leaf block
   (`if (i == k)`) to the top of `dfs()` — accumulate at every node
   with prod > 1. Predict before running: the official example prints
   **22** instead of 12 — and understand the mechanism before
   running, because the obvious explanation is itself wrong. The
   overcount factor is NOT the subset's size: after a subset's LAST
   prime (largest index j) is decided, its product persists along the
   skip-only path down to the leaf — at nodes i = j+1, …, k — so it
   is counted k − j times. On the official example {2} (largest prime
   at index 0) counts twice, {5} and {2,5} (largest at index 1) once
   each: 2·10 + 4 − 2 = 22 ✓. A size-based formula — "a subset of
   size s is counted (k−s+1) times", the one an earlier comment of
   this program claimed — predicts 2·10 + 2·4 − 2 = 26 here, and is
   refuted by the same instance. Restore; observe 12. Lesson: a DFS
   node is a PARTIAL decision, not a subset — and when a comment (or
   an intuition) offers a clean formula for a buggy count, test it
   against an instance where the clean formula and the trace disagree.
5. **The insurance that never fires — and why you keep it anyway.**
   Delete the `+ PHI` from
   `long long e = pw_mod(b, c, PHI) + PHI;` in
   `p4_6_exponentiation_tower.cpp`. Predict before running: some
   fixture fails — the shift must be load-bearing somewhere under
   b, c ≤ 10<sup>9</sup>. Run the harness: ZERO divergences
   (verified). The reason is arithmetic: the shift matters only when
   b<sup>c</sup> ≡ 0 (mod PHI) with b<sup>c</sup> > 0, i.e.
   2·500000003 | b<sup>c</sup>; 500000003 is prime (verified), so b
   would have to be a multiple of 10<sup>9</sup>+6 — impossible for
   b ≤ 10<sup>9</sup>. Under these constraints the shift is PROVABLY
   never needed; it is insurance for a variant allowing b = 10<sup>18</sup>.
   Restore it. Lesson: knowing which of your defenses is
   load-bearing is the skill — a defense that never fires under the
   constraints is still worth its one addition, but you should be
   able to say WHY it is there, and what would make it fire.

**What to solve next.** The most valuable drill in this chapter is
still in-house: re-solve the three 🔴 problems (P4.4 Divisor
Analysis, P4.6 Exponentiation II, P4.7 Prime Multiples) and OP 4.5
from scratch, against the committed fixtures, without reading the
solutions — then run the five drills above and watch the harness tell
you the truth. The CSES problem set has three more problems in this
chapter's toolkit, each verified live against the problem set — and
each is the §4.1 compass pointing somewhere new:

| Problem | Source | What it asks for |
|---|---|---|
| [Trailing Zeros](https://cses.fi/problemset/task/1618) | CSES 1618 | n ≤ 10⁹; the trailing zeros of n! in decimal. Example: 20 → 4. Since v₂(n!) ≥ v₅(n!) always, only p = 5 matters: ⌊20/5⌋ + ⌊20/25⌋ = 4 — OP 4.7's Legendre loop with ONE prime, and the division-form guard of §4.7.1 keeping n/p^i under flow at n = 10⁹ |
| [Two Knights](https://cses.fi/problemset/task/1072) | CSES 1072 | n ≤ 10⁴; for each k = 1..n, the number of ways to place two knights on a k×k board so they do not attack. Example: input 8 prints 8 lines — 0, 6, 28, 96, 252, 550, 1056, 1848. The count is C(k², 2) − 4(k−1)(k−2): all placements minus the attacking pairs (the 3×3 board: 36 − 8 = 28 ✓) — the §4.6.2 complement pattern, with the forbidden set counted by geometry instead of inclusion–exclusion |
| [Counting Grids](https://cses.fi/problemset/task/2210) | CSES 2210 | n ≤ 10⁹; black/white n×n grids up to ROTATION, mod 10⁹+7. Example: 4 → 16456. Burnside's lemma over the four rotations: average the fixed-colorings per symmetry — this chapter's counting toolkit (powers of 2, modular division by the group order) meeting a group action, the natural next step after §4.7's "count the orbits of a small group by hand" |

---

## 4.12 Where this chapter leads

- **Chapter 5 makes the block decomposition explicit.** §4.3.1's
  divisor-block sums are binary search on a monotone predicate in
  disguise: ⌊n/d⌋ takes only O(√n) distinct values, the blocks are
  contiguous ranges of d, and each block's right endpoint is a
  boundary search. Chapter 5 (Sorting, Searching & Binary Search)
  generalizes the pattern — searching on the ANSWER instead of an
  index — and the precompute-then-query structure of this chapter's
  sieve (§4.2), SPF table (§4.4), and factorial tables (§4.6) is the
  same "pay once, query in O(1)" economy Chapter 5's prefix sums and
  offline techniques live in.
- **Chapter 3's compass, applied.** §4.1's constraint compass is
  Chapter 3's thesis — constraints are statements about algorithms —
  executed on number theory. Every section here opens with the
  constraint that kills the naive route: 10<sup>12</sup> kills
  enumeration (blocks), 10<sup>18</sup> kills the recurrence loop
  (matrix powers), k ≤ 20 buys the 2<sup>20</sup> subset lattice
  (inclusion–exclusion), m ≤ 10<sup>12</sup> buys trial division
  (coprime counts). The compass is not chapter-specific; it is the
  book's first habit.
- **Chapter 8's state design, taken to logarithmic depth.** The
  recurrence matrix (§4.8) is a DP state vector —
  [a<sub>i</sub>, …, a<sub>i−k+1</sub>] — with the companion matrix
  as the transition, and binary exponentiation is the depth: the same
  state the DP would visit n times, visited log n times. Chapter 8's
  grammar (name the state, write the transition) is exactly what
  OP 4.5 encodes; the Kitamasa route of §4.8.2 is the same state
  information in polynomial clothing.
- **Chapter 15 continues both threads.** Expectation: OP 4.6 ↔
  OP 15.5 is the same integer by two derivations, with complementary
  harnesses. Counting: this chapter's binomials and
  inclusion–exclusion are the substrate for Chapter 15's Mahonian
  rows and digit-DP counts — and the harness discipline (oracles
  sharing no code, fixtures pinning every official example, the
  stress suite catching what fixtures missed — §4.10 item 4) is
  Chapter 15's discipline too.
- **What this chapter deliberately leaves out.** The Chinese
  Remainder Theorem, Miller–Rabin, Pollard's rho, Möbius inversion,
  and Euler's theorem in general form — none appears, because the
  cited constraints never demand them: m ≤ 10<sup>12</sup> factors
  by trial division (§4.7.3), k ≤ 20 needs no Möbius, and every
  modulus here is the famous prime 10<sup>9</sup>+7, where Fermat
  does everything Euler would. The compass cuts both ways: a
  technique you cannot motivate from a constraint is a technique you
  should not carry into a contest without one. When you DO meet
  them — a composite modulus inside a tower, a 10<sup>18</sup>-scale
  m to factor, coprime counts over an enumerated range — the standard
  references (cp-algorithms' number-theory section is the book's
  usual signpost) cover them, and this chapter's toolkit is the
  prerequisite for each.

The takeaway is the chapter's thesis in one sentence: **the
constraint tells you which structure the problem has, and every
technique here is the structure wearing a costume** — a sieve of
votes, a block of equal quotients, a factorial table, a subset
lattice, a bit-walk over an exponent, a matrix power, a telescoping
difference. Name the structure first; the code is short once the
structure is named. And when the structure is a theorem — the parity
bit, the ring an answer lives in, the budget an integer needs — the
harness is how you find out whether you actually have it.

*End of chapter. Code: `code/ch04_mathematics/` — 19 programs
(2 reference components + 10 cited-problem solutions + 7 original
problems), 290/290 tests passing under `./run_tests.sh` (145 fixtures
× plain `-O2` + ASan/UBSan), and 2 stress scripts × 100 instances
(cited seed 151515, OP seed 353535) cross-checking every
answer-producing program against oracles that share no code with it —
full divisor enumeration and halving-identity geometric series for
the divisor sums, exact big-int products for the parity trick, naive
DP and Kitamasa's polynomial powers for the recurrences,
exact-rational linear solves for the expectations, direct gcd tests
for the coprime counts, grid DP for the path counts, and `math.comb`
against the factorial tables. Every official example of every cited
problem is a committed test fixture.*