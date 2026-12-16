# Chapter 12 · String Algorithms

> **Goal.** Process and match strings efficiently. By the end of this
> chapter you will be able to answer the six questions a string problem
> can ask — *are these two substrings equal, where does this pattern
> occur, how many stored words start with this prefix, does any of these
> k patterns occur, how many ways can this string be built from a
> dictionary, what is the minimal rotation* — with a structure whose
> cost you can compute before you write a line of code. The thesis of
> the chapter: **strings are where the book's verification discipline
> meets probability.** A wrong greedy is silent (Chapter 11); a wrong
> hash collides silently; a wrong automaton aggregation counts silently.
> Every tool here comes with a safety story — a bound, a mirror, or a
> stress oracle — because a string solution you cannot justify is a
> string solution you cannot trust under a hidden test.

Chapter 11 ended by naming this chapter's three load-bearing ideas:
*"the Z-function's correctness is an invariant argument, KMP's
failure-function is a forcing argument (§11.3.4's descents, in string
form), and polynomial hashing is the chapter's verification ethos turned
probabilistic."* All three are delivered here — §12.4.1 (Z's window
invariant), §12.3.2 (KMP's forcing argument), §12.2.3 (hashing's
safety ladder) — and the chapter's harness practices the probabilistic
half literally: every hashing solution is stress-checked against oracles
that share no code with it, because "no collisions on this input" is a
claim backed by computation, not by proof.

Two earlier chapters hand over tools that turn out to be the right
shape. §6.2.1 generalized prefix sums to *any merge operation with an
inverse you can undo* — polynomial hashing is the same prefix-array
idea over a different algebra (§12.2.1). §10.6 built a trie over bits
whose walk *chooses* bits by an objective — a character trie's walk is
dictated by the query instead, and the tree shape is identical
(§12.5.1). Chapter 9 §9.2's "constraints are clues" gets its sharpest
workout here, because the same question has genuinely different best
answers at different n (§12.1.2).

**Code for this chapter** lives in `code/ch12_string_algorithms/`.
Every program is a complete, tested solution you can compile and run:

```bash
cd code/ch12_string_algorithms
./run_tests.sh        # compiles all 19 programs, runs 224 checks
```

The harness is the Chapter 7–11 runner extended with a sanitizer pass.
It covers 19 programs — four reference components (`ref_kmp`,
`ref_z_function`, `ref_trie`, `ref_aho_corasick`), the nine cited
solutions, and the six OPs — with 112 fixtures run twice (plain `-O2`
and ASan+UBSan): **every official example of every cited problem is
committed**, plus hand-built edge cases and seeded random instances
whose expected outputs come from oracle implementations that share no
code with the C++ solutions. Two stress scripts cross-check all 15
solution programs against those oracles on 300 random instances each.
One problem (P12.9, CSES 1111) accepts *any* longest palindrome rather
than a unique one, so it carries a validity-checker mirror instead of an
exact diff — the same treatment CSES 2195 got in Chapter 16 and the
gas-station start got in Chapter 11.

The harness earned its keep five times during development, and all
five belong in §12.8 as pitfall material: an Aho–Corasick whose root's
missing edges stayed at −1 and sent three programs into
heap-buffer-overflow at once (ASan caught it; a plain build reads the
same out-of-bounds cell and answers garbage, or crashes blaming the
allocator); a segment tree rooted at node 0 whose left child `2·0 = 0`
overwrote the root — silently corrupting every query answer; a
first-position program that reported match *ends* where
the problem asked for *starts* (5 where 3 was expected, off by exactly
|p| − 1); a longest-common-prefix hash that multiplied two 61-bit
values in 64-bit registers and wrapped (§12.2.4); and a special-judge
checker that crashed on its own `import os` and rejected all six of its
fixtures while the binary it was checking was correct. And one idea
died at the design stage before any C++ existed: the planned "longest
common substring via Z" problem was algorithmically wrong — the
counterexample is two lines (§12.4.4). **The discipline — an oracle or
a counterexample — catches wrong ideas, not just wrong
implementations.**

---

## 12.1 Strings as data 🟢

### 12.1.1 What a string problem actually asks

Strip the story out and nearly every contest string problem is one of
six questions about one or two strings:

1. **Equality** — are these two substrings the same? (§12.2)
2. **Occurrence** — where, and how many times, does pattern P occur in
   text T? (§12.3, §12.4)
3. **Prefix structure** — how many stored words start with Q? Can S be
   split into dictionary words? (§12.5)
4. **Multiplicity** — does any of k patterns occur in T, with what
   counts, at what positions? (§12.6)
5. **Reconstruction** — how many ways can S be built from a
   dictionary? (§12.6.3)
6. **Shape** — minimal rotation? longest palindromic substring?
   (§12.7)

The rest of the chapter is a map from question to structure, with the
proof obligations attached. Nothing here needs new machinery beyond
arrays, prefix computation, and trees you have already built — the new
part is *what you store in the nodes* and *what you can claim about it
before you trust the answer*.

### 12.1.2 The constraint decides the tool

Chapter 9 §9.2 taught you to read constraints as clues. For strings the
lesson is sharper than for any other domain, because the same question
has genuinely different best answers at different n:

- **CSES 1731 (Word Combinations):** n ≤ 5000. The O(n²) triangular
  DP is ~12.5·10⁶ inner steps — trivial. The "sophisticated"
  Aho–Corasick solution exists (§12.6.3 shows why it is *not* the
  right choice here), but the constraint **permits** the simpler
  DP-with-hashing, and simpler wins under time pressure.
- **CSES 1753 (String Matching):** n ≤ 10⁶. O(n²) is 10¹² — dead on
  arrival. Only near-linear tools (KMP, Z, hashing) survive.

Before choosing a structure, compute the budget: n × (cost per step)
against ~10⁸ simple operations per second. The decision table below
assumes you have done this arithmetic; §12.6.3 is the worked example of
a constraint vetoing the fancy answer.

### 12.1.3 The chapter's decision table

| Question | Tool | Cost | Section |
|---|---|---|---|
| Is substring A equal to substring B? | polynomial hash (double or 61-bit) | O(1) per query | §12.2 |
| Longest common prefix of two suffixes/ranges | hash + binary search | O(log n) per query | §12.2.4 |
| Dynamic updates + palindrome queries | hash + two segment trees | O(log n) per op | §12.2.5 |
| Where/how many times does P occur in T? | KMP | O(n + m) | §12.3 |
| All borders / all periods of S | KMP failure function | O(n) | §12.3.4 |
| Count strings avoiding/containing P | KMP automaton DP | O(n·m·26) | §12.3.5 |
| Is b a rotation of a? | KMP on a+a | O(n) | §12.3.6 |
| How many stored words start with Q? | trie | O(\|Q\|) per query | §12.5.1 |
| Can S be split into dictionary words? | trie walk + DP | O(n·L) | §12.5.2 |
| Does any of k patterns occur in T? | Aho–Corasick | O(n + Σ\|p\|) | §12.6 |
| Count/first-position of k patterns | AC + suffix-link aggregation | O(n + Σ\|p\|) | §12.6.2 |
| Count ways to build S from dictionary | DP + hash (n small) / AC (n large) | O(n²) / O(n·matches) | §12.6.3 |
| Minimal rotation | two-cursor elimination | O(n) | §12.7.1 |
| Longest palindromic substring | Manacher | O(n) | §12.7.2 |

---

## 12.2 Polynomial hashing 🟡

### 12.2.1 From prefix sums to prefix hashes

§6.2.1 generalized prefix sums to *any merge operation with an inverse
you can undo*. The hash of a string is exactly such a merge: read the
string as a number in base B,

```
H(s) = s[0]·B^(n−1) + s[1]·B^(n−2) + … + s[n−1]     (mod M)
```

and build the prefix array the way §6.2.1 built prefix sums:

```
P[0] = 0
P[i+1] = P[i]·B + s[i]        (mod M)
```

Then any substring's hash falls out with the same subtraction pattern
as a range sum — the "undo" is multiplication by B raised to the
substring length:

```
hash(l, r) = P[r] − P[l]·B^(r−l)     (mod M,  for s[l..r), 0-based)
```

O(1) per substring, O(n) preprocessing. **Worked example.** s = "ab",
B = 131, M = 10⁹+7: P = [0, 97, 97·131 + 98 = 12805]. The range formula
on [1, 2) gives P[2] − P[1]·131 = 12805 − 12707 = 98 — the character
'b' alone. ✓ The machinery recovers single characters, and by
induction anything in between.

Why a modulus at all? Without one the values grow to B^n — astronomically
large, no machine fits them. With M prime and everything reduced mod M,
two 64-bit registers hold the whole state. The price is that H is a
**fingerprint, not an identity**: different strings can share a hash
(a *collision*), and every claim built on hashing inherits that price.
§12.2.3 is the safety story.

### 12.2.2 Substring equality in O(1) — OP 12.1

#### OP 12.1 — Substring equality queries · double hashing 🟢

**Definition.** A static string s (lowercase letters). q queries
(l₁ r₁ l₂ r₂), 1-based inclusive: is s[l₁..r₁] equal to s[l₂..r₂]?

**Input.** Line 1: s. Line 2: q. Then q lines of four integers.
**Output.** q lines: `YES` or `NO`.

**Example.** (committed fixture, oracle-verified)
```
Input:            Output:
abcabca           YES
4                 YES
1 1 4 4           NO
2 3 5 6           NO
2 4 3 5
1 1 3 3
```
(Position 1 'a' vs position 4 'a': YES. s[2..3] = "bc" vs s[5..6] =
"bc": YES. "bca" vs "cab": NO. 'a' vs 'c': NO.)

**Solution.** Two prefix-hash arrays under independent moduli
M₁ = 10⁹+7, M₂ = 998244353 (bases 131, 137); a query is YES iff the
lengths match **and** both moduli agree. The double-modulus idiom is
the classic collision-safety rung: a false positive needs a collision
under *both* mods simultaneously. Full code:
`op12_1_substring_equal.cpp`; the stress script checks 300 instances
against an oracle that compares the substrings directly — no hashing
anywhere in the oracle, so agreement is real evidence.

### 12.2.3 Collision safety: the ladder

A hash buys O(1) comparisons at the price of a small chance of lying.
The chance is controllable, and the control is a ladder you climb in
this order:

1. **Randomize the base, every run.** Seeded from time/entropy, the
   base B is unknown to any input prepared in advance. This is
   non-negotiable in contests with hacks: the anti-hash-test genre
   exists precisely to publish collisions against *fixed* known bases
   (131/137 with 10⁹+7 are the canonical targets).
2. **Size the modulus to the budget.** For a fixed pair of distinct
   strings of length ≤ n, the difference is a nonzero polynomial of
   degree < n, so it has at most n−1 roots: with a uniformly random
   base mod prime M, the collision probability is at most n/M. The
   operational numbers: n = 10⁶ with M = 10⁹+7 gives ~10⁻³ per
   adversarial pair — thin; with the 61-bit Mersenne prime M = 2⁶¹−1
   it gives ~4·10⁻¹³ — enormous margin. One strong hash beats two weak
   ones.
3. **Double-hash when in doubt.** Two independent mods (OP 12.1's
   choice) make a false positive require both to fail; it is the
   standard workhorse when a 61-bit multiply feels risky.
4. **Multiply in `__int128` under the 61-bit prime.** M = 2⁶¹−1 means
   products reach ~2¹²² — they do not fit in 64 bits. Raw
   `unsigned long long` multiplication silently wraps, and the wrap is
   *not* a reduction mod M: it is a different, wrong value. This
   chapter's LCP program shipped that exact bug (§12.2.4, §12.8
   pitfall 2); the fix is the `mulmod` helper with a
   `__uint128_t` product and a two-term reduction.

**The reproducibility trade-off.** This book's committed programs fix
the base (131, 137, or the Mersenne prime with base 131) so that
fixtures are deterministic and a failing test stays failing. In a real
contest, seed randomly per run — the fixtures' job is to test *logic*,
not to defend against adversarial inputs, and the chapter's stress
oracles are the defense against logic bugs.

### 12.2.4 Binary search on a monotone predicate — OP 12.4

#### OP 12.4 — Longest common prefix · hash + binary search 🟡

**Definition.** A static string s; q queries (l₁ r₁ l₂), 1-based: how
many characters do s[l₁..r₁] and the suffix s[l₂..n] have in common at
their start?

**Input.** Line 1: s. Line 2: q. Then q lines of three integers.
**Output.** q lines: one LCP length per query.

**Example.** (committed fixture, oracle-verified)
```
Input:            Output:
abcabca           4
3                 0
1 5 4             5
2 6 1
3 7 3
```
(s[1..5] = "abcab" vs suffix from 4 = "abca": four characters agree,
then the suffix ends — LCP 4. s[2..6] = "bcabc" vs "abcabca": first
characters differ — 0. s[3..7] = "cabca" vs "cabca": 5.)

**Solution.** The predicate "the first L characters agree" is monotone
in L — a common prefix of length L is a common prefix of length L−1 —
so binary-search L with an O(1) prefix-hash comparison as the oracle.
This is §11.7.1's Factory Machines shape exactly: *greedy as feasibility
oracle*, with hashing replacing the counting oracle. The committed
program uses a single 61-bit Mersenne hash (§12.2.3 rung 2: one strong
hash beats two weak ones) — and it is the program that taught the
`__int128` lesson: its first version multiplied two 61-bit values in
64-bit registers, wrapped, and returned wrong LCP lengths on real
fixtures.
O((n + q log n)). Full code: `op12_4_lcp_hash.cpp`.

### 12.2.5 Dynamic strings: point updates + palindrome queries — P12.5

#### Problem P12.5 — Palindrome Queries 🟡

> Source: [CSES 2420](https://cses.fi/problemset/task/2420) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch12_string_algorithms/p12_5_palindrome_queries.cpp`.

**Definition.** A string s supports two operations: set position k to
character x (point update), and answer "is s[a..b] a palindrome?"
(range query).

**Input.** Line 1: n and m (string length, number of operations). Line
2: s. Then m lines: `1 k x` (update) or `2 a b` (query), 1-based.
**Output.** `YES`/`NO` per query, in order.
**Constraints.** 1 ≤ n, m ≤ 2·10⁵.

**Example** (official).
```
Input:            Output:
7 5               YES
aybabtu           NO
2 3 5             YES
1 3 x
2 3 5
1 5 x
2 3 5
```
(s[3..5] = "bab": YES. After setting position 3 to 'x', s[3..5] =
"xbb": NO. After setting position 5 to 'x', s[3..5] = "xbx": YES.)

**Solution.** A substring is a palindrome **iff its hash equals the
hash of its reverse.** So keep two segment trees: one over s, one over
the reversed string. A point update at position k mirrors to position
n−1−k in the reversed tree. A query compares the forward hash of
[a−1, b−1] against the reversed tree's hash of [n−b, n−a] — one
comparison, O(log n).

The merge is **non-commutative**: hash(A ++ B) = hash(A)·B^len(B) +
hash(B), so the tree stores (hash, length) pairs and merges left-to-
right only. This is the book's **first segment tree** — Chapter 13
formalizes the structure (point update, range query, then lazy
propagation); it appears here early because the problem demands it,
and the (hash, length) merge is exactly the non-commutative-monoid
merge Chapter 13 will name. The modulus is the 61-bit Mersenne prime
with the `mulmod` helper (§12.2.3 rung 4); the base is fixed for
reproducible fixtures (§12.2.3's trade-off).

O((n + m) log n). The stress script checks 300 instances against an
oracle that keeps the actual string and compares it with its reverse —
no hashing in the oracle. Fixtures: the official example, single-
character queries, whole-string queries, and update-then-query
sequences where the update *creates* or *destroys* the palindrome.

---

## 12.3 KMP: the failure function 🟡🔴

### 12.3.1 The problem: matching without backtracking

Given text T (length n) and pattern P (length m), find every position
where P occurs in T. The brute-force double loop is O(n·m): 10¹² when
both are 10⁶. Naive matching re-reads text characters it has already
verified. KMP's insight: **the failure function is a memo of what you
already know about the pattern itself**, and it lets the text pointer
move monotonically forward.

### 12.3.2 The failure function, defined by forcing

Let f[i] = the length of the longest **proper** border of the prefix
P[0..i] (the prefix ending at index i, inclusive). Computing f is a
*forcing* argument in the sense of §11.3.4 — you deduce each value from
the previous ones:

- f[0] = 0 (a single character has no proper border).
- Given f[i−1], to compute f[i]: let j = f[i−1] and try character P[i].
  If P[i] equals P[j], the border grew: f[i] = j + 1. If not, you must
  fall back: the borders of P[0..i−1] shorter than f[i−1] are exactly
  the borders of the border itself, so the candidates are enumerated by
  the chain j → f[j−1] → f[f[j−1]−1] → … , and you test each against
  P[i] until one matches — or the chain reaches 0 and f[i] = 0.

That is the whole algorithm, in three lines per step:

```cpp
for (int i = 1; i < n; i++) {
    int j = f[i - 1];
    while (j > 0 && P[i] != P[j]) j = f[j - 1];
    if (P[i] == P[j]) j++;
    f[i] = j;
}
```

The chain walk is amortized linear: f[i] ≤ f[i−1] + 1, so the total
number of chain steps across all i is O(n) — the "current border
length" can only decrease as often as it increased.

**Worked example.** P = "ababc":

```
i:      0 1 2 3 4
P[i]:   a b a b c
f[i]:   0 0 1 2 3
```

- f[1] = 0: "ab" has no proper border.
- f[2] = 1: "aba" has border "a" — from j = f[1] = 0, P[2] = 'a'
  equals P[0] = 'a', so the border grew to 1.
- f[3] = 2: "abab" has border "ab" — grew from j = 1 ('b' == P[1]).
- f[4] = 3: "ababc" has border "abc" — grew from j = 2 ('c' == P[2]).

And a chain walk that actually falls back: P = "aab". Here f[0] = 0
and f[1] = 1 ("aa" has border "a"). For i = 2: j = f[1] = 1; P[2] = 'b'
≠ P[1] = 'a' → fall back: j = f[0] = 0; 'b' ≠ P[0] = 'a' → chain
exhausted, f[2] = 0. Two chain steps, and the fallback *is* the
algorithm: KMP's search loop below consumes exactly this structure.

The KMP search loop, with the text pointer never moving backward:

```
q = 0                                  // characters of P matched
for i = 0 .. n-1:
    while q > 0 and T[i] != P[q]:
        q = f[q-1]                     // fall back, text i is REUSED
    if T[i] == P[q]: q++
    if q == m: match ends at i; q = f[m-1]
```

Every character of T is consumed once; the `while` loop's total
iterations across the whole run is bounded by the total decrease of q,
which is bounded by the total increase, O(n). Total: O(n + m).
`ref_kmp.cpp` packages this loop as a reusable component — its driver
prints the occurrence count and the first 1-based position — and its
fixtures are checked against a Python `str.find` oracle that shares no
code with it.

### 12.3.3 Problem P12.1 — String Matching 🟢

> Source: [CSES 1753](https://cses.fi/problemset/task/1753) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch12_string_algorithms/p12_1_string_matching.cpp`.

**Definition.** Given a text T (n ≤ 10⁶ lowercase letters) and a
pattern P, count the number of occurrences of P in T. Occurrences may
overlap.

**Input.** Line 1: T. Line 2: P.
**Output.** One integer: the number of occurrences.
**Example** (official).
```
Input:                Output:
saippuakauppias       2
pp
```
("pp" occurs at positions 6 and 11, 1-based.)

**Solution.** This is the KMP loop with a counter. The n ≤ 10⁶ budget
kills the O(n²) brute force (§12.1.2's arithmetic: 10¹² steps), and
KMP gives O(n + m) deterministically — no hashing, no collision
probability, no seed. `p12_1_string_matching.cpp` is the committed
solution; `ref_kmp.cpp` is the same loop packaged as a reusable
component with a count + first-position driver.

### 12.3.4 Problems P12.2 / P12.3 — Borders and Periods 🟡

> Sources: [CSES 1732](https://cses.fi/problemset/task/1732),
> [CSES 1733](https://cses.fi/problemset/task/1733) — paraphrased.
> Tested programs: `p12_2_finding_borders.cpp`,
> `p12_3_finding_periods.cpp`.

**Definition (borders).** Find all lengths k < n such that the prefix
of length k equals the suffix of length k of S.

**Definition (periods).** Find all p ≤ n such that S[i] = S[i+p] for
every valid i — equivalently, the string is a chain of copies of its
length-p prefix.

**Input.** One line: S (1 ≤ |S| ≤ 10⁶).
**Output.** Borders/periods in increasing order, space-separated.
**Examples** (official).
```
Input:      Output:        Input:      Output:
abcababcab  2 5            abcabca    3 6 7
```

**Solution.** One failure-function pass gives both:

- **Borders**: the chain f[n−1], f[f[n−1]−1], f[f[f[n−1]−1]−1], …
  enumerates every border length in decreasing order — each link is
  "the longest border of the current border," and the chain stops at 0,
  which is excluded (a border is a *proper* prefix) — reverse for
  increasing order.
- **Periods**: p = n − f[n−1] is the *smallest* period; the full chain
  of borders gives all of them: every border length b corresponds to a
  period n − b (and the chain's implicit end at 0 gives the trivial
  period n itself). The identity "border of length b ⟺ period of
  length n−b" is worth having cold: prefix = suffix of length b means
  the string agrees with its shift by n−b, which is exactly the period
  condition.

The chain walk is amortized O(n) over the whole enumeration because
each f-value is visited at most twice. Both programs run the same
failure-function pass; they differ only in what they print.

### 12.3.5 Problem P12.4 — Required Substring 🔴

> Source: [CSES 1112](https://cses.fi/problemset/task/1112) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch12_string_algorithms/p12_4_required_substring.cpp`.

**Definition.** Count the strings of length n over {A..Z} that **do
contain** the pattern P as a substring. Report the count modulo 10⁹+7.

**Input.** Line 1: n (1 ≤ n ≤ 1000). Line 2: P (1 ≤ |P| ≤ 100,
uppercase letters).
**Output.** One integer: the number of strings containing P.

**Example** (official).
```
Input:    Output:
6         52
ABCDB
```
(The strings containing ABCDB are exactly those of the form ABCDBx
or xABCDB for some character x: 26 + 26 = 52, with no overlap — a
length-6 string cannot have ABCDB starting at both position 1 and
position 2.)

**Solution — complementary counting + KMP-automaton DP.** "Contains
P" resists direct counting: the occurrence positions overlap in
complicated ways and inclusion–exclusion over them is a nightmare.
Its complement is a clean DP: count the strings that **avoid** P
entirely, and subtract from 26ⁿ.

Think of the KMP automaton as a graph: states 0..m (m = |P|), 26
edges out of every state; state j on letter c goes to the longest
prefix of P that is a suffix of (current prefix + c) — computable
from the failure function by the chain walk of §12.3.2. A string
avoids P iff its automaton walk never reaches state m. So restrict
the automaton to states 0..m−1 — delete every edge that lands on m —
and count walks of length n:

```
dp[0][0] = 1
for each of the n positions:
    for each state j < m:  distribute dp[j] along all 26 surviving edges
answer = 26ⁿ − Σ_{j<m} dp[n][j]    (mod 10⁹+7)
```

Cost O(n·m·26) ≤ 1000·100·26 = 2.6·10⁶ inner steps — trivial at
these constraints. Two edges fall out for free: when m > n the answer
is 0 automatically (no walk of length n can reach state m), and the
modulus never needs a negative guard beyond the final subtraction.
(If a variant ever pushes n up to 10⁶ with a small fixed P, the
transitions stop depending on the position, so the DP becomes a
repeated vector–matrix product and fast exponentiation of the
(m+1)×(m+1) transition matrix is the escape hatch; not needed here.)

**Verification.** The committed program builds the goto table from
the failure function. Its oracle computes the same complement but
builds each goto(j, c) by *direct suffix search* — "what is the
longest prefix of P that is a suffix of P[:j] + c?" — a structurally
independent engine; the stress script runs 300 random instances
including the m > n edge. The fixture generator goes one level
deeper: it cross-validates the oracle itself against *pure
enumeration* (every string of length 9 over a 2-letter alphabet —
512 strings, substring check each), so a wrong automaton edge anywhere
in the chain would have to hide from all 512 to survive.

### 12.3.6 Rotation check — OP 12.5

#### OP 12.5 — Is b a rotation of a? · KMP on a+a 🟡

**Definition.** Given strings a and b (lowercase), decide whether b is
a rotation of a.

**Input.** Line 1: a. Line 2: b.
**Output.** `YES` or `NO`.

**Example.** (committed fixture, oracle-verified)
```
Input:    Output:
abcde     YES
cdeab
```
(Is "cdeab" a rotation of "abcde"? Yes: a+a = "abcdeabcde" contains
"cdeab" starting at 0-based position 2.)

**Solution.** Two facts: (1) b is a rotation of a ⟺ |a| = |b| and b
occurs in a+a (start at some offset p and read around the wrap).
(2) "Does b occur in a+a?" is the KMP occurrence question with text
a+a and pattern b. So: run the KMP loop; answer YES iff a match is
found and lengths agree. O(n). The committed program checks the length
condition, then runs the ref-KMP loop on a+a. The stress oracle tries
every rotation of a explicitly (O(n²) for tiny inputs) — agreement is
real evidence.

---

## 12.4 The Z-function 🟡🔴

### 12.4.1 The window invariant

For a string S, the Z-function z[i] = the length of the longest common
prefix of S and S[i..] — equivalently, the length of the longest
substring starting at position i that is also a prefix of S. The
computation is a two-pointer walk with one invariant:

> **Invariant.** The current interval [l, r) — the rightmost-reaching
> occurrence of a prefix found so far — satisfies S[l..r) = S[0..r−l),
> and r is maximal over all prefixes examined.

At position i:

- If i ≥ r: no borrowed information — compare from scratch, O(1) amortized
  per successful character.
- If i < r: z[i] is at least z[i − l] (the pattern at offset i−l inside
  [l, r) matches the prefix, by the invariant); try to extend past r
  with direct comparisons.

The pointer r only moves right, so total comparisons are O(n). This is
the same amortization shape as KMP's failure chain (§12.3.2) and the
two-pointer domination argument of §12.7.1 — one idea, three costumes,
which is why the chapter teaches them together.

`ref_z_function.cpp` computes z[] and puts it to work as an occurrence
finder — its driver prints every 1-based position where the pattern
occurs — and its fixtures are checked against the same Python
`str.find` oracle as ref_kmp's.

### 12.4.2 Use 1: occurrences of P in T, once

Set U = P + '#' + T (the separator '#' is a character outside both
alphabets). Then z[i] ≥ |P| exactly at positions i where T has an
occurrence of P starting at i − |P| − 1. O(n + m) total, deterministic,
no collision probability — the Z-function's occurrence finder is KMP's
equal-status sibling. (For *counting occurrences*, P12.1's KMP loop is
just as good; Z's home ground is the prefix-structure queries of
§12.4.5.)

### 12.4.3 What Z cannot do (yet): many patterns

Z is a single-pattern tool: §12.4.2's occurrence finder takes one P.
For k patterns there are two honest options:

1. **Run it k times.** U = Pⱼ#T for each j: O(k·n) total. Fine when k
   or n is small; dead when a problem gives you both — CSES 2102's
   k ≤ 5·10⁵ against n ≤ 10⁵ is 5·10¹⁰ (§12.1.2's arithmetic).
2. **Build Aho–Corasick** (§12.6) — the structure designed for exactly
   this: one trie, one scan, and it can report *which* patterns end at
   each position, which k independent Z runs cannot.

The tempting shortcut — concatenate Q₁#Q₂#…#Q_k#T and take z once —
does **not** work, and the reason is §12.4.4's bug wearing a different
hat: z[i] compares U[i..] against U's *prefix*, and U's prefix is Q₁
only. The construction would find occurrences of prefixes of Q₁, full
stop. **The same trap, second appearance: a concatenation that "feels
right" is a claim.**

### 12.4.4 The dead idea: longest common substring via Z — and why

The plan for this chapter included an original problem "OP: longest
common substring of two strings via Z", and it died at the design stage
for a reason worth a full paragraph, because the trap is general:

**The idea.** Build U = A + '#' + B, compute z[]. Claim: the LCP of
A and B is max over i in B-part of z[i].

**The bug.** z[i] measures the match between U and U's *prefix*. The
prefix starts at A[0]. So z[i] tells you the longest common substring
of A and B **that starts with A[0]** — nothing more. Counterexample:
A = "xyz", B = "zab". U = "xyz#zab". z at the 'z' of B: compare "zab"
with U's prefix "xyz#…" — first characters 'z' vs 'x' differ, z = 0.
The true LCS ("z", length 1) is missed entirely.

**The repair.** Either try every starting position of A (O(n²) — the
Z function does not save you), or use suffix structures (suffix array
+ LCP, or generalized suffix automaton — a Chapter 13+/outside-scope
tool). **Lesson, and it is the chapter's verification thesis in
embryo:** an implementation plan that "feels right" is a claim, and a
two-line counterexample is what converts it into an algorithm or kills
it. The idea died before a single C++ line existed, because the design
note said "build A#B, take max z" and the counter- example is two
lines. This is the same discipline as Chapter 11's
counterexample hunting, applied to ideas instead of solutions.

### 12.4.5 Where Z actually earns its keep in contests

- **Periodicity**: z[n − p] relates to the smallest period (the twin of
  §12.3.4's border identity; Z sees periods, f sees borders — same
  coin).
- **"Count positions where S[i..] equals a prefix of S"** — the z-array
  itself, O(n).
- **String powers / runs** (advanced): z-based algorithms for finding
  all maximal repetitions; outside ICPC scope but the same tool.

---

## 12.5 Tries: the prefix machine 🟡

### 12.5.1 From the binary trie to the character trie

§10.6 built a trie over bits: each node's two children are the
"next bit is 0" and "next bit is 1" branches, and a *walk down the
tree* answers "what is the best XOR partner for this prefix?" — the
walk **chooses** bits by an objective (greedy maximization). A
character trie is the same tree with 26 children per node instead of 2,
and the walk is **dictated by the query string** instead of choosing:
follow the characters of Q one node at a time; if you fall off the
tree, no stored word has Q as a prefix; if you reach the end of Q,
the node's counters answer the question.

Two node fields do all the work:

- `cnt_end`: how many stored words *end* exactly here.
- `cnt_pass`: how many stored words *pass through* here (end or
  continue) — this is the prefix-count field, and it is what OP 12.3
  queries.

Insertion walks the query-dictated path, creating nodes as needed, and
increments cnt_pass on every node visited plus cnt_end at the final
one. Query walks the same path; falling off means 0. O(|word|) per
operation, and at most Σ|word| + 1 nodes exist in either representation
— the array version pays 26 child slots per node, the map version pays
one entry per existing edge.

`ref_trie.cpp` implements the array version (26 children, both
counters) and is fixture-checked against an oracle that linearly scans
`startswith` per query — deliberately the dumbest possible oracle,
because a trie bug (wrong counter increment, off-by-one in pass counts)
is exactly what a scan catches.

### 12.5.2 OP 12.3 — Prefix counts 🟢

#### OP 12.3 — How many words start with Q? · trie 🟢

**Definition.** n words are stored. q queries Q: how many stored words
have Q as a prefix? (A word is its own prefix.)

**Input.** Line 1: n. Then n lines: the words. Then a line: q. Then q
lines: the queries.
**Output.** q lines: one count per query.

**Example.** (committed fixture, oracle-verified)
```
Input:            Output:
4                 2
car               2
carton            0
dog
digs
3
car
ca
xyz
```
("car" is a prefix of "car" and "carton" → 2. "ca" likewise → 2.
"xyz" matches nothing → 0.)

**Solution.** Exactly §12.5.1: insert all n words (incrementing
cnt_pass along each walk), then each query is one walk reading the
node's cnt_pass (or 0 if the walk falls off). O(Σ|word| + Σ|query|).
The committed program `op12_3_trie_prefix_count.cpp` uses the array
representation; the stress oracle scans `w.startswith(q)` for every
stored word per query — O(n·|q|), painfully simple; a green run is
exactly what correct counters mean.

### 12.5.3 OP 12.2 — Word-break existence · trie walk + DP 🟡

#### OP 12.2 — Can S be split into dictionary words? 🟡

**Definition.** Given a string S and a dictionary of words, decide
whether S can be written as a concatenation of one or more dictionary
words.

**Input.** Line 1: S. Line 2: k. Then k lines: dictionary words.
**Output.** `YES` or `NO`.

**Example.** (committed fixture, oracle-verified)
```
Input:              Output:
pineapplepie        YES
4
pine
apple
pie
platypus
```
("pine" + "apple" + "pie" = the whole string.)

**Solution.** DP over positions with a trie as the transition oracle:
reach[0] = true; reach[i+1] |= reach[i] for every dictionary word
matching S[i..i+|w|) — found by walking the trie from position i,
character by character, and stopping at the first word-end node. The
trie makes the transition test O(|w|) instead of a dictionary scan,
and the DP is O(|S| · maxWordLen) in the worst case — fine for the
problem's scale. (The same decomposition DP as CSES 1731's — §12.6.3
explains why that problem's n ≤ 5000 budget makes the O(n²) counting
form the right choice there; here the trie walk is the upgrade over
scanning the dictionary linearly at every position.) The committed
program `op12_2_word_break.cpp` is stress-tested against a
set-membership reachability DP that builds no trie at all.

### 12.5.4 Compressed tries: a footnote

Radix trees (compressed tries) store only branching nodes and hold a
substring on each edge — useful when the alphabet is huge or memory is
scarce (e.g., storing 10⁶ strings of length 20 with a sparse alphabet).
ICPC problems rarely *require* them; the array trie of §12.5.1 is the
default. Know the name; do not pre-build one.

---

## 12.6 Aho–Corasick: many patterns, one scan 🔴

### 12.6.1 KMP over a trie

Aho–Corasick is what you get when you run KMP on *all patterns at
once*. The machinery is a trie over the k patterns (§12.5's structure),
plus one new pointer per node:

> **Suffix link.** link[v] = the deepest node of the trie representing
> the longest proper suffix of the string spelled by v that is also a
> trie prefix (root if none).

Read that definition next to KMP's failure function: f[i] = the longest
proper border of P[0..i] that is a border *of the same pattern*. Suffix
links are the same idea promoted from "one pattern's prefixes" to "all
patterns' prefixes" — the fallback when the current match dies is
"the longest thing you *could* have been matching instead."

Building the automaton is a BFS over the trie, and it does two things
per node u (in BFS order, so link[u] is final before u is processed):

1. **Real edge** u →c v: set link[v] = nxt[link[u]][c] — the fallback
   for v, looked up in the already-completed automaton of u's fallback.
2. **Missing edge** u —c: replace it with nxt[link[u]][c] — an
   *automaton edge* that jumps to the right fallback state instead of
   dying.

After the build, every state has 26 outgoing edges and the text scan is
the KMP loop with no failure-chain `while`: one table lookup per
character, `v = nxt[v][c]`, O(n + Σ|p|) total.

Two implementation laws, both paid for in blood by this chapter's
harness (§12.8):

- **The root's missing edges point at the root.** Without filling
  `nxt[0][c] = 0`, the formula `link[v] = nxt[link[u]][c]` can store
  −1 (when link[u] is the root and c is unused), and the scan then
  reads `nxt[-1]` — out of bounds. All three AC programs in this
  chapter shipped that bug at once; ASan caught all three as
  heap-buffer-overflow.
- **Seed the BFS with `v > 0`.** Seeding the queue from the root's
  edges must skip the filled-in self-loops: without the `v > 0`
  guard, every missing character pushes the root itself onto the
  queue, and the root then re-expands its own 26 self-loops forever
  — an infinite build loop.

**Correctness, in one invariant.** After consuming text prefix
T[0..i), the scan state v is *the longest string that is both a trie
prefix and a suffix of T[0..i)*. Induction on i: the base case is the
root; the step is exactly the link formula — if no trie prefix ending
at i extends v's successor, the longest candidate must be a suffix of
link[v], which the automaton edge of link[v] already provides. This is
the same invariant shape as KMP's f-values (§12.3.2) and Z's window
(§12.4.1): *the state remembers the longest useful overlap, and the
transition table is precomputed so the memory never needs re-deriving.*

`ref_aho_corasick.cpp` is the component with a counting driver (line
count of overlapping occurrences per pattern); P12.6 and OP 12.6 below
are the same automaton with different answers extracted.

### 12.6.2 One scan, three answers: the suffix-link tree

During the scan, increment `visits[v]` every time the automaton stands
at node v. The question every AC problem asks is: **which patterns
"heard" position i?** Answer: exactly the patterns whose terminal node
lies on v's suffix-link path — i.e., whose terminal node lies in
v's *subtree* in the suffix-link tree (where link points parent-ward).
So every pattern's answer is an aggregate over its subtree, and the
whole chapter's AC family is one traversal — reverse BFS order, so
every node is processed after all of its link-children — with three
different aggregates:

| Aggregate | Traversal update | Problem |
|---|---|---|
| "any visit?" (boolean OR) | `hit[link[u]] \|= hit[u]` | P12.6 — does p occur? |
| "how many visits?" (sum) | `visits[link[u]] += visits[u]` | `ref_aho_corasick` — count |
| "earliest visit?" (min) | `best[link[u]] = min(best[link[u]], best[u])` | OP 12.6 — first position |

One tree, three aggregates, same traversal — the reverse-BFS pass is
Chapter 6's "process in dependency order" applied to the link tree.

**The order law.** Aggregation must run in BFS order, *not* node-ID
order. A suffix link can point to a node created *later*: insert "ab"
then "b", and link["ab"] is the node "b", whose ID is larger than
"ab"'s. Node IDs are insertion order, not link-tree topological order;
BFS order is, because link[v] is always strictly shallower than v.
`ref_aho_corasick.cpp` stores build()'s BFS order in `ac.order` for
exactly this reason — and the "ab"/"b" example above is the
counterexample that kills the naive fix (aggregating in node-ID
order) before you ever need a fixture to find it.

#### Problem P12.6 — Finding Patterns 🟡

> Source: [CSES 2102](https://cses.fi/problemset/task/2102) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch12_string_algorithms/p12_6_finding_patterns.cpp`.

**Definition.** Given a text and k patterns, for each pattern decide
whether it occurs in the text.

**Input.** Line 1: text. Line 2: k. Then k pattern lines.
**Output.** k lines: `YES`/`NO`, in input order.
**Constraints.** 1 ≤ n ≤ 10⁵; 1 ≤ k ≤ 5·10⁵; total pattern length
≤ 5·10⁵.

**Example** (official).
```
Input:        Output:
aybabtu       YES
3             NO
bab           YES
abc
ayba
```

**Solution.** The naive per-pattern scan is O(k·n) = 5·10¹⁰ — dead on
arrival, and this is §12.1.2's constraint arithmetic doing the
vetoing: *the k is as large as the n, so the per-pattern loop cannot
exist.* Aho–Corasick is the answer built for exactly this shape: one
trie over all k patterns (Σ|p| ≤ 5·10⁵ nodes), one scan of the text,
boolean-OR aggregation up the suffix-link tree (§12.6.2's first
row). O(n + Σ|p|) ≈ 6·10⁵ steps. The committed program is the AC
automaton of §12.6.1 with the boolean aggregate; the stress oracle
runs Python `in` per pattern — 300 instances, including deliberately
nested patterns (a pattern that is a prefix of another), the case that
breaks hand-rolled suffix-link reasoning.

#### OP 12.6 — First occurrence of each pattern · suffix-link subtree minimum 🔴

**Definition.** Text + k patterns: for each pattern, print the 1-based
position of its **first** occurrence in the text, or −1 if it never
occurs.

**Input.** Line 1: text. Line 2: k. Then k pattern lines.
**Output.** k lines: first position or −1, in input order.

**Example.** (committed fixture, oracle-verified)
```
Input:        Output:
aybabtu       3
3             -1
bab           1
abc
ayba
```
("bab" first occurs at 1-based positions 3–5, so its first start is
3. "ayba" starts at 1. "abc" never occurs → −1.)

**Solution.** The min-aggregate of §12.6.2's table: record the first
position each state is reached during the scan, propagate minima up
the link tree in reverse BFS order, and read each pattern's terminal
node. O(n + Σ|p|).

**The convention note is the pitfall.** The scan's position is where
a match *ends* (the state after consuming the pattern's last
character); a problem asking for the *start* needs
`start = end − |p| + 1`. Because every occurrence of a pattern has the
same length, the minimal end position corresponds to the minimal start
— so the min-aggregate is still correct, but the conversion is
mandatory. This chapter's first op12_6 version skipped the conversion
and answered 5 / −1 / 4 where the oracle said 3 / −1 / 1 — each answer
off by exactly |p| − 1, the signature of an end/start confusion ("bab"
ends at 5, "ayba" ends at 4). The committed program carries the
conversion and a comment explaining it; the stress oracle is
`text.find` per pattern, start positions, 300 instances including
nested patterns (a pattern that is a prefix of another), the case that
breaks hand-rolled suffix-link reasoning.

#### ref_aho_corasick — the counting driver 🟡

The reference component counts *overlapping* occurrences of each
pattern (the CSES 2103 "Counting Patterns" shape): sum-aggregate,
reverse BFS order, per-terminal answer. Its fixtures are checked
against a `str.find` loop per pattern. Its header comment carries the
order-law warning (§12.6.2) with the "ab"/"b" counterexample inline.

### 12.6.3 Problem P12.7 — Word Combinations: when the constraint vetoes the fancy tool 🟡

#### Problem P12.7 — Counting dictionary decompositions 🟡

> Source: [CSES 1731](https://cses.fi/problemset/task/1731) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch12_string_algorithms/p12_7_word_combinations.cpp`.

**Definition.** Given a string S and a dictionary of k words (each
unique), count the ways to write S as a concatenation of dictionary
words, modulo 10⁹+7.

**Input.** Line 1: S. Line 2: k. Then k dictionary words.
**Output.** One integer: the number of decompositions mod 10⁹+7.
**Constraints.** 1 ≤ n ≤ 5000; 1 ≤ k ≤ 10⁵; total word length ≤ 10⁶.

**Example** (official).
```
Input:        Output:
ababc         2
4
ab
abab
c
cb
```
(The ways: `ab + ab + c` and `abab + c`.)

**Solution — the constraint decides.** This is the chapter's worked
instance of Chapter 9 §9.2's "constraints are clues", and the twist is
that the clue *vetoes* the sophisticated tool. The string-algorithms
textbook answer is Aho–Corasick: build the automaton over the
dictionary, scan S once, and at each position enumerate the dictionary
words ending there via the suffix-link path (each path node's trie
depth gives its start position), feeding a DP. It works — but with
n ≤ 5000 the triangular DP is ~12.5·10⁶ membership tests, and the
committed solution takes the simpler route:

- **dp[0] = 1; dp[i] = Σ dp[j] over all j with s[j..i) a dictionary
  word**, mod 10⁹+7.
- Membership by **double rolling hash**: two independent mods
  (10⁹+7 base 131; 998244353 base 137), dictionary hashes packed into
  one 64-bit key, substring hashes from prefix arrays (§12.2.1). A
  false positive needs a collision under *both* mods simultaneously
  (§12.2.3 rung 3) — and the stress oracle settles the question
  empirically: it tests membership by *exact set membership* (no hash
  anywhere), over 300 random instances, so any collision during the
  stress run would have shown up as a mismatch.

O(n²) time, O(Σ|w|) memory. The AC variant is worth *knowing* — its
suffix-link-path enumeration is the same trick as §12.6.2's aggregates,
read per position instead of once at the end — but at n ≤ 5000 it
costs an automaton plus a per-position path walk to buy savings the
constraint budget has already made optional. **The lesson is the
chapter's thesis in miniature: the constraint budget picks the tool,
and the simpler tool that fits the budget wins under time pressure.**
(If n were 10⁶, the arithmetic flips and AC is the only survivor —
that variant of the problem is the natural sequel.)

---

## 12.7 Two closing shapes 🟡

### 12.7.1 Problem P12.8 — Minimal Rotation 🟡

> Source: [CSES 1110](https://cses.fi/problemset/task/1110) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch12_string_algorithms/p12_8_minimal_rotation.cpp`.

**Definition.** A rotation of a string is obtained by moving some
prefix to the end: "abcde" rotates to "bcdea", "cdeab", …. Find the
lexicographically minimal rotation.

**Input.** One line: s (1 ≤ n ≤ 10⁶).
**Output.** One line: the minimal rotation.
**Example** (official).
```
Input:    Output:
acab      abac
```
(The rotations of "acab": "acab", "caba", "abac", "baca". Minimal:
"abac".)

**Solution — two-cursor elimination.** This is Chapter 11's
counterexample-driven greedy wearing a string costume — the
two-pointer-elimination pattern, §11.4.2's cousin. Maintain two
candidate starts i = 0 and j = 1 and a match count k = 0. Compare
s[(i+k) mod n] with s[(j+k) mod n]:

- If equal: k++ (the two candidates agree so far; keep extending).
- If s[(i+k)] > s[(j+k)]: candidate i cannot win — jump i forward as
  far as possible: i = i + k + 1, reset k = 0.
- Symmetrically if s[(i+k)] < s[(j+k)]: j = j + k + 1, reset k = 0.
- If i meets j, push the loser one step behind the winner and continue.

Each jump skips a prefix already proven dominated, and i + j never
decreases, so the total number of comparisons is O(n). The proof is
the domination argument: if s[i..i+k) = s[j..j+k) but s[i+k] > s[j+k],
then **every** rotation starting in [i, i+k] is lexicographically
greater than the one starting at j — the first k characters tie, and
the (k+1)-th loses — so none of them needs to be examined. This is
exactly the §11.3.4 forcing shape: *the first difference eliminates a
whole region of the search space.* O(n) time, O(1) extra space beyond
the string, and **no hashing** — no collision probability anywhere,
which for a 10⁶-character input with a lexicographic answer is a
real comfort: §12.2's tools compare fingerprints; this algorithm
compares characters. The stress script checks 300 instances against an
oracle that builds all rotations explicitly and takes the minimum —
including periodic-string inputs ("ababab…"), the case where naive
"advance by one" variants degrade to O(n²).

### 12.7.2 Problem P12.9 — Longest Palindrome 🟡 (special judge)

> Source: [CSES 1111](https://cses.fi/problemset/task/1111) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch12_string_algorithms/p12_9_longest_palindrome.cpp`.

**Definition.** Find the longest palindromic substring of S. If there
are several, print **any** of them.

**Input.** One line: S (1 ≤ n ≤ 10⁶).
**Output.** Any longest palindromic substring.

**Example** (official).
```
Input:     Output:
aybabtu    bab
```

**Why the obvious tool dies.** Center expansion — for each of the 2n−1
centers, grow while the arms match — is O(n²): at n = 10⁶ that is up
to 10¹² character comparisons (§12.1.2's arithmetic again). The
string of all-same-characters ("aaaa…a") makes the worst case real,
not theoretical.

**Manacher's algorithm, O(n).** Transform the string so every
palindrome has an odd length and a single center character:

```
s = "aba"   →   t = "#a#b#a#"
```

Every palindrome in s becomes an odd-length palindrome in t (the
separator characters force odd symmetry), so one radius array `rad[i]`
= the largest k with t[i−k+1..i+k−1] a palindrome covers *all*
palindromes, odd and even, uniformly. Now the mirror trick — and note
where it comes from: for the rightmost palindrome reached so far,
[l, r], any center i ≤ r reflects to l+r−i inside [l, r], where the
radius is already known by symmetry. So `rad[i]` *starts* at
`min(rad[l+r−i], r−i+1)` and only the excess beyond r is verified by
direct comparison. This is **§12.4.1's window invariant wearing a
palindrome costume**: the rightmost reach never moves backward, every
borrowed radius is a theorem, and only genuine extensions are computed
— the same amortization as KMP's chain and Z's window, third costume.

Output conversion: a t-palindrome of radius k at center i contains
exactly k−1 original characters; the first original character sits at
t-index (i−k+1) bumped to odd, halved. The committed program carries
the conversion and the header comment deriving it.

**The special judge, and the bugs that were not the solution's.** CSES
accepts *any* maximal-length palindrome, so exact-diff fixtures are
impossible: the harness instead runs a **validity mirror** — the
printed string must be (a) a palindrome, (b) a substring of the input,
(c) of maximal length, where (c) is computed by a center-expansion
oracle that shares no code with Manacher. Same treatment CSES 2195
(Convex Hull, Chapter 16) and the gas-station start (Chapter 11) got.
And here is the twist §12.8 remembers: during development the mirror
rejected **all six** of its fixtures — while the program under test was
correct on every one of them, including the hand-checked input
"babac", whose whole string is *not* a palindrome ("cabab" reversed)
and whose correct output is "bab". The mirror had crashed on its own
missing `import os`; a crashed checker looks exactly like a failing
solution. The binary was right; **the verifier was what failed.**
Verify the verifier.

---

## 12.8 Chapter pitfalls checklist

The chapter's bugs and traps, in the order they will bite you:

1. **Hashing is a spectrum, not a binary** (§12.2.3). The safety
   ladder: randomize the base every run in real contests (anti-hash
   tests target the fixed 131/137 pair); size the modulus to the
   budget (61-bit Mersenne ≫ two 10⁹ mods for one pair); double-hash
   when a single strong hash feels risky. This book's committed
   programs fix the bases so fixtures stay reproducible — the stress
   oracles are the defense against logic bugs, not the base choice.
2. **The 61-bit multiply does not fit in 64 bits** (§12.2.3 rung 4,
   op12_4's actual bug). Under M = 2⁶¹−1 a product reaches ~2¹²².
   Raw `unsigned long long` multiplication silently wraps, and the
   wrap is *not* a reduction mod M — it is a different wrong value.
   The fix is the `mulmod` helper with a `__uint128_t` product. The
   wrap produced wrong LCP lengths on real fixtures; no exception, no
   crash, just wrong answers.
3. **A segment tree rooted at 0 overwrites itself** (p12_5's actual
   bug). Children of node v are 2v and 2v+1; with the root at v = 0,
   the left child *is* the root, and every update to the left half
   corrupts the root. Root at 1. This is the book's first segment
   tree — Chapter 13 makes it a full chapter's tool; the bug is
   committed here so the warning travels with the structure.
4. **Aho–Corasick's root has no missing-edge excuse** (§12.6.1, the
   actual bug in all three AC programs). `nxt[0][c]` must be 0, and
   the BFS queue must be seeded with `v > 0` only. Without the fill,
   `link[v] = nxt[link[u]][c]` stores −1 and the scan reads `nxt[-1]`
   out of bounds — ASan's heap-buffer-overflow caught all three at
   once; a plain build answers garbage or crashes blaming the
   allocator.
5. **Match END ≠ match START** (op12_6's actual bug). The scan's
   position is where a match finishes. Problems asking for first
   occurrence positions need `start = end − |p| + 1`; the min-
   aggregate stays valid because all occurrences share a length, but
   the conversion is mandatory. The signature of forgetting it: every
   answer is off by exactly |p| − 1.
6. **Node IDs are not a topological order** (§12.6.2). Suffix links
   can point to later-created nodes ("ab" then "b" gives
   link["ab"] > id("ab")). Aggregate along build()'s BFS order, never
   along node IDs.
7. **Checkers are code too** (§12.7.2, the p12_9 twist). The
   special-judge validity mirror rejected all six of its fixtures
   because of a missing `import os` — while the binary under test was
   correct. A harness failure has two suspects; clear both before
   touching the solution. (Chapter 11 pitfall 5 said it for oracles;
   it applies to every layer of verification.)
8. **Compute the budget before building the automaton** (§12.6.3).
   CSES 1731's n ≤ 5000 permits an O(n²) DP that beats Aho–Corasick
   on code complexity; CSES 2102's k ≤ 5·10⁵ vetoes any per-pattern
   loop. Same chapter, same tools, opposite conclusions — the
   constraint arithmetic (§12.1.2) is the decider, not the tool's
   sophistication.
9. **A plan that feels right is a claim** (§12.4.4). The chapter's
   planned "longest common substring via Z" problem died to a
   two-line counterexample before any C++ existed: z on A#B only
   captures substrings starting at A[0]. Wrong ideas get killed by
   counterexamples; wrong implementations get killed by oracles; the
   harness is where both die.

---

## 12.9 Practice: drills and extensions

Every drill below is checkable against the harness in
`code/ch12_string_algorithms/` — run `./run_tests.sh` first to see the
224-check baseline you are modifying (112 fixtures, plain + ASan/UBSan;
two stress scripts, 15 programs × 300 instances).

### Real problems (cited)

All nine have complete solutions and official-example fixtures in
`code/ch12_string_algorithms/` — the sequence below is the chapter.

| # | Problem | Source | Tag | Chapter section |
|---|---|---|---|---|
| P12.1 | [String Matching](https://cses.fi/problemset/task/1753) | CSES 1753 | 🟢 | §12.3.3 |
| P12.2 | [Finding Borders](https://cses.fi/problemset/task/1732) | CSES 1732 | 🟡 | §12.3.4 |
| P12.3 | [Finding Periods](https://cses.fi/problemset/task/1733) | CSES 1733 | 🟡 | §12.3.4 |
| P12.4 | [Required Substring](https://cses.fi/problemset/task/1112) | CSES 1112 | 🔴 | §12.3.5 |
| P12.5 | [Palindrome Queries](https://cses.fi/problemset/task/2420) | CSES 2420 | 🟡 | §12.2.5 |
| P12.6 | [Finding Patterns](https://cses.fi/problemset/task/2102) | CSES 2102 | 🟡 | §12.6.2 |
| P12.7 | [Word Combinations](https://cses.fi/problemset/task/1731) | CSES 1731 | 🟡 | §12.6.3 |
| P12.8 | [Minimal Rotation](https://cses.fi/problemset/task/1110) | CSES 1110 | 🟡 | §12.7.1 |
| P12.9 | [Longest Palindrome](https://cses.fi/problemset/task/1111) | CSES 1111 | 🟡 | §12.7.2 |

### Original problems (written for this book)

The six OPs are fully implemented, fixture-tested, and stress-tested
in the harness — unlike a problem list, each one below already has its
answer committed next to it:

| # | Problem | Tag | Chapter section |
|---|---|---|---|
| OP 12.1 | Substring equality queries (double hash) | 🟢 | §12.2.2 |
| OP 12.2 | Word-break existence (trie walk + DP) | 🟡 | §12.5.3 |
| OP 12.3 | Trie prefix counts | 🟢 | §12.5.2 |
| OP 12.4 | LCP via hash + binary search | 🟡 | §12.2.4 |
| OP 12.5 | Rotation check via KMP on a+a | 🟡 | §12.3.6 |
| OP 12.6 | First position via AC subtree minimum | 🔴 | §12.6.2 |

### Drills

1. **Reproduce the AC crash.** Delete the root missing-edge fill
   (`nxt[0][c] = 0`) from `op12_6_ac_first_position.cpp`, rebuild
   under the sanitizer build (`-fsanitize=address`), and run the
   official fixture. Watch the heap-buffer-overflow name the exact
   line; restore the fill; watch it pass. Then do the same to
   `p12_6_finding_patterns.cpp` and notice that *one* mistake shipped
   in three files — grep for the pattern before you trust any AC code
   you did not write.
2. **Reproduce the 61-bit wrap.** Replace `mulmod` in
   `op12_4_lcp_hash.cpp` with a raw `P[lo] * pw[len] % MOD` and run
   the fixture set. Record which fixtures fail and why the failures
   are data-dependent (the wrap only bites when the product exceeds
   2⁶⁴). This is pitfall 2 with the autopsy included.
3. **Hand-compute the failure function.** For S = "aabaabaa", compute
   f[] by hand with the chain rule of §12.3.2, then predict the border
   chain and the period list *before* running `p12_2` / `p12_3`. The
   answers, once you trust your chain walk: f = [0, 1, 0, 1, 2, 3, 4,
   5], borders `1 2 5`, periods `3 6 7 8` (the border chain 5 → 2 → 1
   is the whole drill — if your chain skips a border, the chain walk
   is wrong, not the oracle).
4. **Prove the rotation jump.** Write the complete proof that
   two-cursor elimination never skips the minimal rotation: the
   domination lemma of §12.7.1, plus the termination argument (i + j
   strictly increases; the loop cannot cycle). Then find the input
   where a *broken* variant — one that resets k to 0 without jumping
   i + k + 1 — degrades to O(n²): periodic strings like "abab…ab".
5. **Build the AC version of P12.7.** Implement the suffix-link-path
   DP of §12.6.3 for CSES 1731 and compare it against the committed
   hash DP on code length and on a stress instance with n = 5000 and
   k = 10⁵ dictionary words. The point is not that AC loses — it is
   to feel *where* the constraint budget draws the line, and to have
   both tools in your pocket when n grows.
6. **Manacher under load.** Run `p12_9_longest_palindrome` on
   "a"·10⁶ and on "ab"·500000; predict the radius behavior at the
   all-same-character center (rad grows to 10⁶+1 — the mirror trick
   doing O(1) amortized work per position) before timing it. Then
   verify the answers with the validity mirror, not by eye: the
   special judge accepts ties, and eyeballing ties is how §12.7.2's
   checker bug hid.

**What to solve next.** The CSES String Algorithms nav list already
names the sequels, and this chapter's harness has half of them
implemented: **Counting Patterns** (2103) is `ref_aho_corasick`'s
driver as written; **Pattern Positions** (2104) is OP 12.6 with the
start-position convention; **All Palindromes** (3138) is Manacher plus
a counting pass over the radius array. Beyond those: distinct
substrings (2105) and distinct subsequences (1149) are the gateway to
suffix structures — which is where Chapter 13's data-structure toolkit
and the deterministic answer to §12.4.4's dead idea live.

---

## 12.10 Where this chapter leads

Chapter 11 §11.10 promised this chapter three things, and all three
are delivered: the Z-function proved by an invariant argument
(§12.4.1), KMP's failure function proved by forcing (§12.3.2), and
polynomial hashing as the verification ethos turned probabilistic —
"no collisions on this input" backed by computation rather than proof,
literally: every hashing solution in the harness is stress-checked
against oracles that share no code with it, and §12.6.3 shows the
constraint budget deciding *when* even hashing is overkill.

**Chapter 13 (Advanced Data Structures) picks up two threads from this
chapter and pulls.** The first: p12_5's segment tree was the book's
first — introduced early because CSES 2420 demanded it, and flagged as
such. Chapter 13 makes the structure official: point updates, range
queries, then lazy propagation, and the non-commutative monoid merge
that (hash, length) pairs already performed here. The palindrome-
query trick — keep a second structure over the *reversed* string and
answer with one comparison — is the first specimen of Chapter 13's
real question: *what can a range structure answer, and what must it
store to answer it?* The second thread: the suffix-link tree's
reverse-BFS aggregation (§12.6.2) is a small tree DP; Chapter 13's
Euler-tour + Fenwick techniques are the same idea with bigger
subtrees.

And the chapter's closing loop: §12.4.4's dead idea — longest common
substring, killed by a two-line counterexample — has a deterministic
answer in suffix arrays and LCP arrays (a Chapter 13 optional), and a
probabilistic one in the same hashing tools of §12.2 applied to
suffixes. The counterexample killed the *plan*, not the *problem*;
that is the difference between a wrong idea and a hard one, and it is
the skill this chapter exists to build.
