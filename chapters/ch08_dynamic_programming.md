# Chapter 8 · Dynamic Programming

> **Goal.** By the end of this chapter you will look at a problem that says
> *"count the ways," "minimum number of," "maximum value you can get,"* or
> *"how many arrangements"* and be able to **derive the DP yourself** —
> define the state, prove the transition, choose the order, set the base
> cases — and then *prove to yourself that the state carries enough
> information* for the answer to be recoverable. You will leave with the
> four families that cover most ICPC DPs (1D, knapsack, 2D/grid, interval,
> tree, bitmask) as reusable templates, and with the one habit that
> separates a team that ships DPs from a team that debugs them for an
> hour: **a DP is a proof that the future depends on the past only through
> a small summary — the state.**

Dynamic programming is the most contested territory in competitive
programming. Nearly every ICPC regional has at least one problem whose
intended solution is a DP, and the difference between teams that get it
and teams that don't is rarely raw cleverness — it is **derivation
discipline**. The contestants who ship DPs fast do not memorize
recurrences; they ask the same four questions in the same order every
time, and they refuse to write code until the state is provably enough.

This chapter teaches the questions, then answers them across the six
families that matter:

1. **What is being optimized or counted?** A maximum? A minimum? A count
   mod p? A feasibility flag? The answer decides whether transitions use
   `max`, `min`, `+`, or `||` — and whether the base case is `0`,
   `INF`, or "empty".
2. **What is the state?** The smallest summary of "how much of the
   problem is solved" from which the rest can be finished. Too small and
   the transition lies; too big and the table explodes.
3. **What is the order?** Every state must be computed after everything
   it depends on. Prefixes, budgets, interval lengths, subtree sizes,
   masks — each family has *the* order, and getting it wrong is the
   single most common DP bug.
4. **What are the base cases?** The boundary where the recursion stops.
   Off-by-one base cases are responsible for more silent wrong answers
   than any other DP defect.

**Code for this chapter** lives in `code/ch08_dynamic_programming/`.
Every program is a complete, tested solution you can compile and run:

```bash
cd code/ch08_dynamic_programming
./run_tests.sh        # compiles all 22 programs, runs 86 tests
```

The harness is the Chapter 7 exact-diff runner: every one of the 86
fixtures has a unique answer (counts, minima, maxima — no special judges
needed in this chapter), and every official example of every cited
problem is a committed fixture. Six stress scripts in `stress_tests/`
then cross-check every algorithm against oracles that share no code with
the solutions, 300 random instances each: the three coin DPs against BFS
and composition/multiset enumeration; the knapsack family against full
subset enumeration (including verification that the *reconstructed* item
set is feasible and optimal); LIS against both an O(n²) DP and
subsequence enumeration; grid paths against a DFS counter and the exact
binomial formula on trap-free grids; edit distance against BFS on the
edit graph plus metric-property checks; and the structured family
(stone merging, tree independent set, tree matching, TSP, elevator
rides, rectangle cutting, array description, book shop, removal game)
against merge-sequence brute force, subset and partition enumeration,
permutation enumeration, a memo-less game tree, and a top-down recursion.
The harness earned its keep during development: one real bug — the
elevator's phantom-ride off-by-one — was caught by exactly such a
fixture (§8.7.2).

Difficulty tags: 🟢 easy · 🟡 medium · 🔴 hard.

**Every practice problem is inlined in this chapter.** Each "Problem P8.x"
block contains the full definition (paraphrased, with source attribution
and the original link so you can submit) and its solution, with the tested
reference program named beside it. You never need to leave the chapter to
read a problem or check an idea — and every solution is verified against
the judge's official example, not just eyeballed.

One naming note: this chapter's cited problems keep their CSES titles,
and the twelve P8.x blocks are the complete set of DP-section problems
we use. CSES's own "Dynamic Programming" section contains twenty-three
tasks; we cite the twelve that between them cover every family in this
chapter. The rest are variations you should now be able to derive
yourself — §8.10 lists eight original problems that do exactly that job.

---

## 8.1 The DP mindset: state, transition, order, base cases 🟡

### 8.1.1 When is a problem a DP problem?

A problem yields to dynamic programming when two properties hold:

- **Optimal substructure** (for optimization) or **independent
  subproblems** (for counting): an optimal solution to the whole is
  built from optimal solutions to parts — and for counting, the parts
  combine without interference.
- **Overlapping subproblems**: the parts recur. If every subproblem were
  solved once, you would just write recursion; if the subproblems never
  repeat, memoization buys nothing.

The second property is what separates DP from plain divide-and-conquer.
Fibonacci computed by naive recursion solves the same subproblem
exponentially many times; computed bottom-up, once each. That is the
whole trick: **recognize the repetition, then pay once per distinct
subproblem instead of once per occurrence.**

The practical smell test at the table: if greedy choices feel *almost*
right but you can imagine counterexamples where an early "best" choice
blocks a better later combination, you are looking at a DP. (The coin
problem is the canonical case: greedy takes the biggest coin first and
is wrong — P8.2 shows exactly how.)

### 8.1.2 The four questions, in order

Every DP in this chapter is derived by answering, in this order:

1. **State.** What is the minimal summary of progress from which the
   remainder of the problem is fully determined? Written as
   `dp[...] = <what the number means>`. If you cannot say in one
   sentence what `dp[i][j]` *means*, stop — the recurrence will not save
   you.
2. **Transition.** How does a state at "progress + 1" combine from
   smaller states? This is a *proof*: every way the larger state can be
   reached must be counted/optimized exactly once by the transition.
3. **Order.** A computation order such that every state's inputs are
   final when it is computed. Prefixes go left to right; knapsack budgets
   go upward (unbounded) or downward (0/1); intervals go shortest first;
   trees go children before parents; masks go from fewer bits to more.
4. **Base cases.** The states where the transition has no inputs yet.
   For counting: usually `dp[empty] = 1` (the empty way counts as one
   way). For optimization: usually `0` or `+INF`, and the sentinel must
   be a value the arithmetic can never mistake for real (§8.9, pitfall
   3 — the removal game's negative numbers make this fatal if ignored).

The order of these questions is the discipline. Teams that write the
recurrence first and hunt for a state that fits it end up with states
that are too big (exponential tables) or too small (wrong answers that
pass the sample). State first; everything else follows.

### 8.1.3 Memoization vs tabulation

The same recurrence can be written two ways:

- **Top-down (memoization)**: recursion + a "solved?" map. Write the
  recurrence exactly as the math states it; the map guarantees each state
  is evaluated once. Costs: recursion depth (a 2·10⁵-deep tree DFS
  overflows the default stack — §8.6 uses iterative DFS for precisely
  this reason) and map overhead.
- **Bottom-up (tabulation)**: fill an array in dependency order. Costs:
  you must *prove* the order works, and you allocate the whole table even
  if only part of it is reachable.

Bottom-up is the default in contests: it is faster, stack-safe, and the
order proof is usually one line. Top-down is the right call when the
state space is huge but sparse (only a few states are reachable), when
the recursion is awkward to order, or when you are deriving a new
recurrence and want to test it against brute force before committing.
Both are "DP" — the memoization table *is* the DP array, discovered at
runtime.

There is also a third habit worth forming: **rolling the table**. When a
row only depends on the previous row (grid DPs, edit distance, removal
game), keep two rows and swap. When it only depends on the last few
values (house robber), keep two variables. Memory limits are real at
ICPC, and §8.5.3 shows a problem whose full table is 200 MB — rolling
arrays turn it into O(n).

### 8.1.4 The chapter's decision table

| The question smells like | Family | Typical state | Complexity | Section |
|---|---|---|---|---|
| Ways to build a sum/sequence step by step | 1D DP | `dp[i]` = ways/best for prefix i | O(n · choices) | §8.2 |
| Pick items under a budget | Knapsack | `dp[w]` = best value at budget w | O(n·W) (or O(n·W·log cnt)) | §8.3 |
| Two sequences / a grid / a budget vs a target | 2D DP | `dp[i][j]` = best over prefixes | O(n·m) | §8.4 |
| Merge/split/cut contiguous pieces | Interval | `dp[l][r]` = best over the interval | O(n³) or O(n²) | §8.5 |
| Choices per node of a tree | Tree | `dp[v]` (or `dp[v][taken]`) per node | O(n) | §8.6 |
| n ≤ 20, choose an ordered subset | Bitmask | `dp[mask]` or `dp[mask][last]` | O(2ⁿ · n) or O(2ⁿ · n²) | §8.7 |

The table is a starting point, not a verdict — §8.8 is the section where
we test whether a proposed state is actually sufficient, using CSES 1746
(Array Description) as the case study.

### 8.1.5 A complete walkthrough: climbing stairs

Before any family, one fully worked derivation — the smallest possible
DP, done with all four questions explicit. Reference:
`code/ch08_dynamic_programming/climbing_stairs.cpp`.

**Problem.** You climb a staircase of n steps. Each move takes 1, 2, or
3 steps. How many distinct move sequences reach the top? (1 ≤ n ≤ 60;
the answer fits in `long long` — tribonacci-like growth ≈ 1.84ⁿ.)

**State.** `dp[i]` = number of ways to reach step exactly i. "Reach
step i" is a complete summary of the progress: whatever happened before
does not matter, because the remaining climb depends only on where you
are. (That sentence *is* the state-sufficiency proof; §8.8 generalizes
it.)

**Transition.** The last move was a 1, a 2, or a 3. A sequence reaching
i ends with a move from i−1, i−2, or i−3, and every sequence to those
steps extends uniquely:

```
dp[i] = dp[i-1] + dp[i-2] + dp[i-3]        (terms with i-s < 0 dropped)
```

Each way of reaching i is counted exactly once — classified by its last
move. That "classify by the last decision" move is the single most
common transition pattern in all of DP.

**Order.** `dp[i]` depends only on smaller indices: compute i = 1, 2, …, n.

**Base cases.** `dp[0] = 1`: there is exactly one way to be at the
bottom — do nothing. This is the counting convention (§8.1.2); setting
`dp[0] = 0` instead would make every answer zero, and it is the most
common first-DP bug in existence.

```cpp
vector<long long> dp(n + 1, 0);
dp[0] = 1;
for (int i = 1; i <= n; i++) {
    for (int step = 1; step <= 3; step++) {
        if (i - step >= 0) dp[i] += dp[i - step];
    }
}
cout << dp[n] << "\n";
```

Four values to memorize as sanity checks: n = 1 → 1, n = 2 → 2, n = 3 → 4,
n = 4 → 7. The committed fixtures include n = 60 → 4680045560037375,
independently recomputed. Every later section in this chapter follows the
same five-step derivation; the only thing that changes is the state.

## 8.2 One-dimensional DP 🟢🟡

One-dimensional DPs have a single index that moves forward through the
input: a position in a sequence, a budget, a target sum. They are where
most teams meet DP first, and they contain every structural lesson the
harder families reuse — including the loop-order trap that decides
between the two coin-combination problems (§8.2.3–8.2.4).

### 8.2.1 House robber — take or skip

Reference: `code/ch08_dynamic_programming/house_robber.cpp`.

**Problem.** n houses in a row hold values v₁…vₙ (1 ≤ n ≤ 2·10⁵,
0 ≤ vᵢ ≤ 10⁹). Rob a maximum-total-value set of houses with no two
adjacent.

**State.** `dp[i]` = best total using only the first i houses. **Order:**
i increasing. **Base:** `dp[0] = 0`. **Transition** — the classic
take-or-skip: house i is either skipped (best of the first i−1) or taken
(forced to skip i−1):

```
dp[i] = max(dp[i-1], dp[i-2] + v[i])
```

Only the last two values are ever read, so the reference rolls them into
two variables — O(n) time, O(1) space:

```cpp
long long prev2 = 0, prev1 = 0;           // dp[i-2], dp[i-1]
for (int i = 0; i < n; i++) {
    long long cur = max(prev1, prev2 + v[i]);
    prev2 = prev1;
    prev1 = cur;
}
```

Arithmetic budget: n ≤ 2·10⁵ values of up to 10⁹ means a total up to
2·10¹⁴ — `long long` territory, not `int` (§8.9, pitfall 4). Fixtures:
[2,7,9,3,1] → 12 (take 2+9+1), [1,2,3,1] → 4, [5] → 5. The circular
variant (first and last houses adjacent) is OP 8.1 in §8.10: run the
linear DP twice, excluding one endpoint each time.

### 8.2.2 Longest increasing subsequence

Reference: `code/ch08_dynamic_programming/lis.cpp` — O(n log n) patience
method. But derive the O(n²) DP first; it is the state-sufficiency
lesson in miniature.

**The O(n²) state.** `dp[i]` = length of the longest strictly increasing
subsequence *ending exactly at index i*. Why is "ending at i" enough
information? Because whatever comes after i can only interact with the
past through i's value and i's subsequence length — the rest of the
prefix is irrelevant. That is the state-sufficiency test of §8.1.2,
applied.

```
dp[i] = 1 + max( dp[j] over j < i with a[j] < a[i] ),   or 1 if none
```

Answer: max over all dp[i]. O(n²) fits n ≤ 5000; CSES-scale n ≤ 2·10⁵
does not.

**The O(n log n) upgrade.** Maintain `tails[k]` = the *smallest possible
tail value* of an increasing subsequence of length k+1. The array is
always sorted, so for each new value x, binary search finds the first
tail ≥ x: replace it (x can end a length-k+1 subsequence with a smaller
tail — strictly better for the future), or append if x exceeds all tails
(x extends the longest subsequence found so far). One subtlety the
reference header states bluntly: **`tails` itself is not a subsequence
of the input** — only its length is meaningful. For the actual
subsequence, store parent pointers.

Fixtures: [10,9,2,5,3,7,101,18] → 4 (2,3,7,18), [0,1,0,3,2,3] → 4
(0,1,2,3 — note the duplicate 0s and 3s test the *strictly* increasing
rule: `lower_bound`, not `upper_bound`), [5,4,3,2,1] → 1. The stress
script checks every random input against both an O(n²) DP and full
subsequence enumeration.

### 8.2.3 The coin family: one state, three loop orders

Three CSES problems share the state space "sums from 0 to x built from
coins c₁…cₙ" and differ *only* in what they count and in which loop goes
outside. Learn them as one unit:

| Problem | Counts | Outer loop | Complexity |
|---|---|---|---|
| P8.2 Minimizing Coins | fewest coins (min) | sum | O(n·x) |
| P8.3 Coin Combinations I | **ordered** sequences | sum | O(n·x) |
| P8.4 Coin Combinations II | **unordered** multisets | coin | O(n·x) |

The difference between "ordered" and "unordered" is *the* classic DP
interview question, and the loop order is *the* classic DP bug. P8.3 and
P8.4 below make it concrete; §8.9 pitfall 1 files it under pitfalls.

#### Problem P8.1 — Dice Combinations 🟢

> Source: [CSES 1633](https://cses.fi/problemset/task/1633) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch08_dynamic_programming/p8_1_dice_combinations.cpp`.

**Definition.** Count the ways to construct the sum n by throwing a
standard die (outcomes 1–6) one or more times. Two throw sequences are
different if the sequence of outcomes differs.

**Input.** One integer n.
**Output.** The number of ways modulo 10⁹+7.
**Constraints.** 1 ≤ n ≤ 10⁶.

**Example** (official).
```
Input:            Output:
3                 4
```
(The four ways: 1+1+1, 1+2, 2+1, 3.)

**Solution.** This is §8.1.5's staircase with steps 1–6 instead of 1–3.
State `dp[i]` = number of outcome sequences summing to exactly i;
classify each sequence by its **last throw**:

```cpp
const long long MOD = 1000000007;
vector<long long> dp(n + 1, 0);
dp[0] = 1;
for (int i = 1; i <= n; i++)
    for (int s = 1; s <= 6 && s <= i; s++)
        dp[i] = (dp[i] + dp[i - s]) % MOD;
```

O(n) with a constant of 6 — trivially fast at n = 10⁶. The `dp[0] = 1`
base counts the empty sequence; since n ≥ 1 it never contributes to the
answer, but removing it zeroes everything (pitfall 3). Two more
discipline notes: the counts grow like ≈ 1.98ⁿ (the dominant root of
x⁶ = x⁵ + x⁴ + … + 1), which overflows `long long` (max ≈ 9.2·10¹⁸)
at n = 65 — so for n up to 10⁶ the modulus is not optional, and it
is applied on every addition; and the answer is unique, so the fixture
is an exact diff. The committed fixtures include n = 10⁶, whose expected
value was computed by an independent Python recurrence.

#### Problem P8.2 — Minimizing Coins 🟡

> Source: [CSES 1634](https://cses.fi/problemset/task/1634) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch08_dynamic_programming/p8_2_minimizing_coins.cpp`.

**Definition.** Given coin values c₁…cₙ (each usable any number of
times), produce the sum x using the fewest coins. Print −1 if impossible.

**Input.** First line: n and x. Second line: n distinct positive integers
c₁…cₙ.
**Output.** One integer: the minimum number of coins, or −1.
**Constraints.** 1 ≤ n ≤ 100; 1 ≤ x ≤ 10⁶; 1 ≤ cᵢ ≤ 10⁶.

**Example** (official).
```
Input:            Output:
3 11              3
1 5 7
```
(5+5+1 = 11 with 3 coins.)

**Solution.** This is the **unbounded** knapsack of §8.3 in counting
form: each coin may be reused without limit. State `dp[s]` = fewest coins
summing to exactly s; classify by the **last coin used**:

```
dp[0] = 0;  dp[s] = 1 + min( dp[s - c] over coins c ≤ s ),  INF if none
```

```cpp
const long long INF = 4e18;                 // NOT INT_MAX: we add 1 to it
vector<long long> dp(x + 1, INF);
dp[0] = 0;
for (int s = 1; s <= x; s++)
    for (int coin : c)
        if (coin <= s && dp[s - coin] != INF)
            dp[s] = min(dp[s], dp[s - coin] + 1);
cout << (dp[x] >= (long long)1e18 ? -1 : dp[x]) << "\n";
```

**Why not greedy?** Greedy ("always take the biggest coin that fits")
fails on the official example itself: starting at 11, greedy takes 7,
then four 1s — 5 coins against the optimal 3. Greedy is correct only
for special coin systems (the canonical "money system" question —
Chapter 11's territory). The DP explores all combinations implicitly at
O(n·x) = 10⁸ simple operations, which is the intended solution and fits
the 1.00 s limit in C++. The INF sentinel deserves attention: `dp[s-c]
+ 1` must never overflow, so INF is `4e18` in a `long long`, and the
impossibility test compares against a threshold rather than `== INF`
(the `!= INF` guard above avoids the addition entirely). Fixtures: the
official case, an impossible case ({2}, x=3 → −1), and {2,5}, x=7 → 2.
The stress script checks 300 random instances against a BFS on residues
0…x — an oracle that shares no code with the solution.

#### Problem P8.3 — Coin Combinations I 🟡

> Source: [CSES 1635](https://cses.fi/problemset/task/1635) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch08_dynamic_programming/p8_3_coin_combinations_i.cpp`.

**Definition.** Count the **distinct ordered** ways to produce the sum x
using coins c₁…cₙ, each usable any number of times. Sequences differing
only in order count separately.

**Input.** First line: n and x. Second line: n distinct positive integers.
**Output.** The number of ways modulo 10⁹+7.
**Constraints.** 1 ≤ n ≤ 100; 1 ≤ x ≤ 10⁶; 1 ≤ cᵢ ≤ 10⁶.

**Example** (official).
```
Input:            Output:
3 9               8
2 3 5
```
The statement lists all 8: 2+2+5, 2+5+2, 5+2+2, 3+3+3, 2+2+2+3,
2+2+3+2, 2+3+2+2, 3+2+2+2.

**Solution.** State `dp[s]` = number of ordered sequences summing to s.
Classify by the **last coin** — and here the classification forces the
loop order: for the count at s to be complete, every `dp[s − c]` must
already count *all* sequences, so the **sum index is the outer loop**
(the statement's own enumeration above is the proof that order matters):

```cpp
dp[0] = 1;
for (int s = 1; s <= x; s++)
    for (int coin : c)
        if (coin <= s)
            dp[s] = (dp[s] + dp[s - coin]) % MOD;
```

Note this is P8.1 verbatim with {1,…,6} replaced by the coin set — the
state, transition, and order are identical; only the alphabet changed.
O(n·x) = 10⁸ modular additions, the intended solution. Fixtures: official
(8), {3} alone x=3 → 1, {1,2} x=4 → 5 (the five compositions of 4),
{3,5} x=4 → 0.

#### Problem P8.4 — Coin Combinations II 🟡

> Source: [CSES 1636](https://cses.fi/problemset/task/1636) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch08_dynamic_programming/p8_4_coin_combinations_ii.cpp`.

**Definition.** Count the ways to produce the sum x using coins
c₁…cₙ, each usable any number of times, where **two ways are the same
if they use the same multiset of coins** — order does not matter.

**Input/Output/Constraints.** Identical to P8.3.

**Example** (official — and read this carefully).
```
Input:            Output:
3 9               3
2 3 5
```

**The wording quirk — the example is the spec.** The live CSES statement
for this task says "distinct *ordered* ways", but its official example
counts **unordered multisets**: for {2,3,5}, x = 9 it answers 3, listing
2+2+5, 3+3+3, 2+2+2+3 — and the judge accepts 3. (The ordered count for
that input is P8.3's answer, 8.) This is a known statement bug; the
example and the judge agree, the prose does not. The rule for contests:
**when the statement and the official example disagree, the example and
the judge are the spec** — and if the disagreement survives official
testing, solve the example's interpretation, because that is what the
judge runs. (The USACO Guide stumbles into the same confusion
independently: its page for this task is slugged
"coin-combinations-ii-**ordered**" and
its prose says "ordered ways" — yet its own explanatory example treats
1+3 and 3+1 as the *same* way for coins {1,3,5}, x = 4, and the
solution it presents is the coin-outer unordered count. Two sources
whose prose and judge disagree in the same direction; the judge is
what you submit against.)

**Solution.** Unordered counting changes the *classification*, not the
state: each multiset is counted once by classifying on its **highest-index
coin used** (the last coin in the input's order). Fix that coin type and
build up its multiplicity — which means the **coin loop goes outside**:

```cpp
dp[0] = 1;
for (int coin : c)                       // coin OUTER
    for (int s = coin; s <= x; s++)      // sum INNER
        dp[s] = (dp[s] + dp[s - coin]) % MOD;
```

Why this counts each multiset exactly once: after processing coins
c₁…cᵢ, `dp[s]` counts multisets drawn from the first i coin types. The
inner sum-loop lets coin cᵢ be used 0, 1, 2, … times — each multiplicity
reachable exactly once, because the loop walks s upward and reuses the
*updated* `dp[s − cᵢ]` (which already includes multisets with cᵢ). Every
multiset has a unique highest-index coin, hence a unique place in this
computation. O(n·x), same budget as P8.3.

Fixtures: official (3), {3} x=9 → 1, {1,2} x=4 → 3 ({1·4}, {1,1,2},
{2,2}), {3,5} x=4 → 0.

### 8.2.4 The loop-order contrast, side by side

The two coin-combination problems are the same 6-line program with the
loops swapped:

```cpp
// ORDERED (P8.3): sum outer — dp[s] aggregates ALL sequences ending at s
for (int s = 1; s <= x; s++)
    for (int coin : c)
        if (coin <= s) dp[s] = (dp[s] + dp[s - coin]) % MOD;

// UNORDERED (P8.4): coin outer — dp[s] aggregates multisets of coins seen so far
for (int coin : c)
    for (int s = coin; s <= x; s++)
        dp[s] = (dp[s] + dp[s - coin]) % MOD;
```

Swap the loops and the same code computes the other problem. This is
not a coincidence — it is the general principle that **loop order
encodes the counting classification**: sum-outer classifies by last
element (order matters), coin-outer classifies by element identity
(order does not). The same swap appears in every "combinations vs
permutations" DP you will ever meet, including the subset-counting DPs
of §8.3. When a problem says "order does not matter," reach for the
coin-outer form; when it says "distinct sequences," reach for sum-outer;
and when it says neither — as CSES 1636 did — read the example.

## 8.3 The knapsack family 🟡

Knapsack is the DP family with the highest contest frequency per line
of code: a budget, a set of items with (weight, value), and a choice
per item. Every variant in this chapter is the same skeleton —
`dp[budget] = best value at that budget` — with one decision changed:
may an item be reused, and how many times?

### 8.3.1 0/1 knapsack — each item at most once

Reference: `code/ch08_dynamic_programming/knapsack_01.cpp` (n ≤ 500,
W ≤ 5000, values ≤ 10⁹ — note the `long long` budget: 500 × 10⁹ =
5·10¹¹).

**State.** `dp[i][w]` = maximum value using only the first i items with
total weight at most w. **Transition** — take-or-skip, item i:

```
dp[i][w] = max( dp[i-1][w],                       // skip item i
                dp[i-1][w - wᵢ] + vᵢ  if w ≥ wᵢ ) // take item i
```

**Base.** `dp[0][w] = 0` for all w (no items, no value). **Order:** i
increasing, w arbitrary (row i reads only row i−1 — which is why the
2D table can be rolled to 1D, below). **Answer:** `dp[n][W]`.

The reference also **reconstructs the chosen items**, which pure value
DPs forget to do and contests regularly demand. Walk the table backwards
from (n, W): item i was chosen exactly when `dp[i][w] != dp[i-1][w]`
(its value was strictly needed at that budget); on a choice, subtract
wᵢ from w and continue. Output the 1-based indices in increasing order
(or an empty line if nothing was chosen):

```cpp
int j = W;
vector<int> chosen;
for (int i = n; i >= 1; i--) {
    if (dp[i][j] != dp[i - 1][j]) {   // item i contributes at budget j
        chosen.push_back(i);
        j -= w[i];
    }
}
reverse(chosen.begin(), chosen.end());
```

**The 1D roll — and its direction.** One row suffices because row i
reads only row i−1. Iterating the budget **downward** (w from W to wᵢ)
makes each update read the *previous* row's values still living in the
same array:

```cpp
for (int i = 1; i <= n; i++)
    for (int w = W; w >= w[i]; w--)          // DOWNWARD: 0/1
        dp[w] = max(dp[w], dp[w - w[i]] + v[i]);
```

Downward is not style — it is the 0/1 constraint. Upward iteration
would let `dp[w − wᵢ]` already contain item i, reusing it (that is the
*unbounded* loop, §8.3.3). Direction = multiplicity. Memorize that pair.

Fixtures: items (2,3),(3,4),(4,5) with W=6 → value 8, chosen "1 3";
W=1 with weights 5,6 → 0 and an empty selection; W=5 → 7, "1 2". The
stress script enumerates all 2ⁿ subsets and additionally verifies that
the *printed* indices are feasible and attain the printed value —
reconstruction bugs are silent otherwise.

### 8.3.2 Bounded knapsack — each item type up to cnt times

Reference: `code/ch08_dynamic_programming/bounded_knapsack.cpp`
(n ≤ 100, W ≤ 10⁴, cnt ≤ 10⁴).

The naive fix — an inner loop over "take k copies of item i" — is
O(n · W · cnt) = 100 · 10⁴ · 10⁴ = 10¹⁰, dead. **Binary splitting**
revives 0/1 knapsack: replace cnt copies of (w, v) by items
1, 2, 4, …, 2^(k−1), remainder — O(log cnt) new items such that every
copy count 0…cnt is representable as a subset sum of the pieces
(the binary representation of any number k ≤ cnt uses exactly these
powers). Total items: O(n log cnt) ≈ 100 · 14 = 1400, and the 0/1 DP
runs in O(1400 · 10⁴) = 1.4·10⁷:

```cpp
long long take = 1;                       // binary-split sizes
while (cnt > 0) {
    long long k = min(take, cnt);
    // run one 0/1 item (k*w, k*v) against the budget, downward loop
    for (long long w = W; w >= k * wt; w--)
        dp[w] = max(dp[w], dp[w - k * wt] + k * val);
    cnt -= k;
    take *= 2;
}
```

Fixture: cap 10 with (3,4)×2, (4,5)×1, (5,7)×1 → 13 (two 3-weight
copies + the 4-weight item = weight 10, value 13). The stress script
expands counts into individual items and enumerates all subsets — an
oracle that would catch a splitting scheme that misses some counts.

### 8.3.3 Unbounded knapsack — each item any number of times

Already met twice: P8.2 (fewest coins) and P8.3 (ordered coin
sequences) are unbounded knapsack in min-form and count-form. The
structural fact to internalize: **unbounded = the budget loop runs
upward** (or, equivalently, the item loop is outer and the budget loop
inner ascending — the P8.4 form). The 1D 0/1 loop with the downward
budget is the same array doing a different job:

```cpp
for (int i = 1; i <= n; i++)
    for (int w = w[i]; w <= W; w++)        // UPWARD: unlimited copies
        dp[w] = max(dp[w], dp[w - w[i]] + v[i]);
```

### 8.3.4 Subset sums with `std::bitset`

Reference: `code/ch08_dynamic_programming/subset_sums.cpp`. A reachability
variant: given n coins and a bound X, list every positive sum ≤ X that
some subset of the coins hits (each coin used at most once). The state
is a boolean set, and C++ gives it to you as a bitset:

```cpp
bitset<MAXX> reach;
reach[0] = 1;
for (long long c : coins)
    if (c >= 1 && c <= X) reach |= reach << c;   // one machine-word shift per coin
```

`reach << c` shifts every reachable sum up by c; the OR unions old and
new. O(n · X / 64) — roughly 64× faster than a boolean array loop, and
three lines. The program then prints the reachable positive sums ≤ X in
increasing order (empty line if none). Fixtures: {2,3,5}, X=10 →
"2 3 5 7 8 10"; {1,4,6}, X=8 → "1 4 5 6 7" (10 and 11 exceed the
bound); {5}, X=3 → empty. The stress script checks the printed list
against full subset enumeration.

### 8.3.5 The family in one table

| Variant | Item multiplicity | Budget loop | Complexity | Reference |
|---|---|---|---|---|
| 0/1 | at most once | downward | O(n·W) | `knapsack_01.cpp` |
| Bounded | ≤ cnt per type | binary-split 0/1 | O(n·log(cnt)·W) | `bounded_knapsack.cpp` |
| Unbounded | unlimited | upward | O(n·W) | P8.2 / P8.3 |
| Reachability | at most once | bitset shift | O(n·X/64) | `subset_sums.cpp` |

#### Problem P8.5 — Book Shop 🟡

> Source: [CSES 1158](https://cses.fi/problemset/task/1158) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch08_dynamic_programming/p8_5_book_shop.cpp`.

**Definition.** A book shop sells n different books; book i has price
hᵢ and sᵢ pages. With a budget of x, buy books (each at most once) to
**maximize the total number of pages** purchased.

**Input.** First line: n and x. Second line: n integers h₁…hₙ (prices).
Third line: n integers s₁…sₙ (pages).
**Output.** One integer: the maximum total pages.
**Constraints.** 1 ≤ n ≤ 1000; 1 ≤ x ≤ 10⁵; 1 ≤ hᵢ, sᵢ ≤ 1000.

**Example** (official).
```
Input:                Output:
4 10                  13
4 8 5 3
5 12 8 1
```
(Buy books 1 and 3: prices 4+5 = 9 ≤ 10, pages 5+8 = 13.)

**Solution.** Read the direction carefully — this is the trap in the
problem. The **budget is spent on prices**, and the **value accumulated
is pages**: it is 0/1 knapsack with weight = hᵢ, value = sᵢ, capacity =
x. Teams that invert the roles (spend pages, earn price) solve a
different problem and fail the sample. With the roles right, the
one-dimensional 0/1 loop of §8.3.1 is the whole solution — downward
over the price budget:

```cpp
vector<long long> dp(x + 1, 0);
for (int i = 0; i < n; i++)
    for (int w = x; w >= h[i]; w--)        // budget = price, DOWNWARD = 0/1
        dp[w] = max(dp[w], dp[w - h[i]] + s[i]);
cout << dp[x] << "\n";
```

Complexity O(n·x) = 10⁸ max-additions — on the edge of the 1.00 s
limit, which is the point: n·x = 10⁸ *is* the intended solution (Chapter
3's constraint-reading — there is no faster DP, and the constraints were
chosen to make exactly this loop fit). Value range: total pages ≤ 1000
books × 1000 pages = 10⁶, so `int` would suffice; the reference keeps
`long long` as habit. Fixtures: official
(13); one book, price 5 > budget 1 → 0; prices {2,3} pages {5,7},
budget 5 → 12 (both books, budget spent exactly). The stress script
enumerates all 2ⁿ subsets.

## 8.4 Two-dimensional DP 🟡

2D DPs index two independent dimensions — two sequences, a grid, or a
budget plus a target. The derivation is identical to §8.2 (state,
transition, order, base); only the state grows a second coordinate, and
with it two new hazards: **table memory** (roll rows when you can) and
**two base cases** (one per boundary).

### 8.4.1 Grid paths

The simplest 2D DP: count monotone paths through a grid. Movement is
right/down only, so `dp[i][j]` (paths to cell (i,j)) depends on the cell
above and the cell left — one sweep, row by row:

```
dp[0][0] = 1 (if not a trap)
dp[i][j] = 0                          if cell (i,j) is a trap
          = dp[i-1][j] + dp[i][j-1]   otherwise (missing terms = 0)
```

#### Problem P8.6 — Grid Paths I 🟡

> Source: [CSES 1638](https://cses.fi/problemset/task/1638) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch08_dynamic_programming/p8_6_grid_paths.cpp`.

**Definition.** Count the paths from the upper-left square of an n×n
grid to the lower-right square, moving only right or down, never
entering a square with a trap (`*`).

**Input.** First line: n. Then n lines of n characters: `.` empty,
`*` trap.
**Output.** The number of paths modulo 10⁹+7.
**Constraints.** 1 ≤ n ≤ 1000.

**Example** (official).
```
Input:            Output:
4                 3
....
.*..
...*
*...
```

**Solution.** The recurrence above, with two details that the fixtures
pin down. First, the roll: only the previous row is read, so the
reference keeps one `vector<long long> dp(n)` and overwrites it row by
row — at n = 1000 a full 2D table would be 8 MB (fine) but the roll is
the habit that saves §8.5's 200 MB table. Second, traps: a trap cell
gets `dp = 0` unconditionally, *including* if it is the start or the
end (the official constraints allow a trapped corner — the answer is
then 0, and a solution that special-cases "start is free" gets it
wrong). Modulus on every addition: path counts reach C(1998, 999),
far beyond 64 bits.

```cpp
for (int i = 0; i < n; i++) {
    for (int j = 0; j < n; j++) {
        if (g[i][j] == '*') { dp[j] = 0; continue; }
        if (i == 0 && j == 0) { dp[0] = 1; continue; }
        long long v = dp[j];                    // from above (previous row)
        if (j > 0) v += dp[j - 1];              // from the left
        dp[j] = v % MOD;
    }
}
```

O(n²) = 10⁶ cells. Fixtures: official (3); 1×1 empty → 1; 1×1 trap → 0;
2×2 empty → 2 (right-down, down-right); 2×2 with both off-diagonals
trapped → 0. The stress script checks 300 random grids against a DFS
memo counter, and on trap-free grids against the exact binomial
C(2n−2, n−1) — a formula that shares no code with either.

### 8.4.2 Longest common subsequence

Reference: `code/ch08_dynamic_programming/lcs.cpp` (|s|, |t| ≤ 2000).

**State.** `dp[i][j]` = LCS length of the prefixes s[0..i) and t[0..j).
**Transition** — classify by the last characters:

```
dp[i][j] = dp[i-1][j-1] + 1                  if s[i-1] == t[j-1]
         = max(dp[i-1][j], dp[i][j-1])       otherwise
```

The matched case is a small proof in itself: if the last characters
agree, some optimal LCS uses them matched (any LCS not using the pair
can be extended or transformed to use it without shrinking), so the
problem reduces to the prefixes without them. The mismatched case drops
one character from one side — dropping from both is covered by neither
option being *worse* than the other, and max handles it.

**Base.** `dp[0][j] = dp[i][0] = 0`. **Order:** both indices increasing.
**Answer:** `dp[n][m]`.

The reference also prints **one actual LCS**, which requires a
backtrace from (n, m) with a *fixed tie-break rule* (the reference
prefers moving up on ties) — any fixed rule makes the output
deterministic, which is what a fixture needs; "any LCS" would make the
test flaky. Fixtures: AGGTAB / GXTXAYB → length 4, "GTAB"; ABCDA / ACB
→ 2, "AB" (no length-3 common subsequence exists); ABC / XYZ → 0.

### 8.4.3 Edit distance

#### Problem P8.7 — Edit Distance 🟡

> Source: [CSES 1639](https://cses.fi/problemset/task/1639) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch08_dynamic_programming/p8_7_edit_distance.cpp`.

**Definition.** The edit distance between two strings is the minimum
number of operations to transform one into the other. Allowed operations:
**add** one character, **remove** one character, **replace** one
character. (No transposition — swapping two adjacent characters costs
2, not 1.)

**Input.** Two lines: strings of uppercase letters A–Z.
**Output.** One integer: the edit distance.
**Constraints.** 1 ≤ n, m ≤ 5000.

**Example** (official).
```
Input:            Output:
LOVE              2
MOVIE
```
(Replace L→M giving MOVE, then insert I giving MOVIE.)

**Solution.** State `dp[i][j]` = edit distance between s[0..i) and
t[0..j). Classify by what happens to the **last character of each
string** — the three operations become the three predecessors:

```
dp[i][j] = min( dp[i-1][j] + 1,                        // remove s[i-1]
                dp[i][j-1] + 1,                        // add t[j-1]
                dp[i-1][j-1] + (s[i-1] != t[j-1]) )    // replace (or free match)
```

The match case needs no branch: when the characters are equal, the
replace-cost term is `+0`, and it is always at least as good as the
other two (standard exchange argument — matching equal ends never
hurts). **Base cases are the whole boundary:** `dp[i][0] = i` (erase
everything) and `dp[0][j] = j` (build everything) — two base cases, one
per dimension, and forgetting either is the classic edit-distance WA.

**Memory is the lesson.** n, m ≤ 5000 means a full `int` table is
5000² × 4 B = 100 MB — under the 512 MB limit, but the reference rolls
two rows anyway (row i reads row i−1 and its own left neighbor):

```cpp
vector<int> prev(m + 1), cur(m + 1);
for (int j = 0; j <= m; j++) prev[j] = j;
for (int i = 1; i <= n; i++) {
    cur[0] = i;
    for (int j = 1; j <= m; j++) {
        cur[j] = min({prev[j] + 1, cur[j - 1] + 1,
                      prev[j - 1] + (s[i - 1] != t[j - 1])});
    }
    swap(prev, cur);
}
```

O(n·m) = 2.5·10⁷ with 40 KB of memory. Note the `cur[j-1]` read: the
left neighbor of the *current* row — this is an "in-place-capable" 2D DP
where the row order matters within the row (left to right), unlike the
knapsack's downward roll. Fixtures: official (2); A/A → 0; ABC/AC → 1
(delete B); ABC/CBA → 2 (two substitutions — one is impossible since
equal-length strings differing in two positions need ≥ 2 ops). The
stress script checks 300 random pairs against BFS on the edit graph
(unit-cost edges = the three operations) plus the bounds |n−m| ≤ d ≤
max(n,m) and the triangle inequality against a third string.

### 8.4.4 When 2D is really 1D

Both 2D references above roll to O(min(n,m)) memory, and the pattern is
general: **if row i of the table reads only rows < i (and cells to its
left in row i), you need at most the last row** — two rows and a swap,
or one row scanned in the right direction. The decision rule to carry:
write down exactly which cells the transition reads; if that set fits in
one or two rows, roll. §8.5.3's removal game and §8.5.1's stone merging
show the same trick under interval state, where the unrolled table is
an order of magnitude larger.

## 8.5 Interval DP 🔴

Interval DP covers every problem whose object is a **contiguous stretch**
that gets merged, cut, or played from the ends: stone merging, rectangle
cutting, removal games, palindrome DP, bubble-on-a-line. The state is a
pair of endpoints, `dp[l][r]`, and the derivation has one canonical shape:

- **State.** `dp[l][r]` = answer for the subproblem living on the
  contiguous range [l, r]. (For games: "for the player to move".)
- **Transition.** Split the range at a point k (or take from an end),
  combine the two halves' answers with the cost/structure of joining
  them.
- **Order.** By *increasing interval length*: `dp[l][r]` reads strictly
  shorter intervals. Length is the topological order of the interval
  DAG — there is no other choice that works.
- **Base.** Length 1 (or 0): usually `dp[l][l] = 0` — **unless values
  can be negative, which makes that base wrong** (§8.5.3, P8.9).

### 8.5.1 The canonical merge: stone merging

Reference: `code/ch08_dynamic_programming/interval_dp.cpp` (n ≤ 300).

**Problem.** n piles of stones in a row. One move merges two *adjacent*
piles into one whose size is their sum; the move costs the merged size.
Minimize the total cost of merging everything into one pile.

**The key observation** — the one that makes the transition trivial:
whatever order the inside of an interval is merged in, the **final**
merge of interval [l, r] always costs S(l..r), the total pile sum of the
interval (the two piles being joined at that moment sum to exactly the
interval's total). So:

```
dp[l][r] = min over k in [l, r-1] of  dp[l][k] + dp[k+1][r] + S(l..r)
dp[l][l] = 0
```

The split point k chooses *which pair of sub-merges meets last*; the
`+ S(l..r)` is the invariant final merge. Prefix sums make S O(1):

```cpp
vector<long long> pre(n + 1, 0);
for (int i = 0; i < n; i++) pre[i + 1] = pre[i] + x[i];
auto S = [&](int l, int r) { return pre[r + 1] - pre[l]; };

const long long INF = (long long)4e18;
vector<vector<long long>> dp(n, vector<long long>(n, 0));
for (int len = 2; len <= n; len++)
    for (int l = 0; l + len - 1 < n; l++) {
        int r = l + len - 1;
        dp[l][r] = INF;
        for (int k = l; k < r; k++)
            dp[l][r] = min(dp[l][r], dp[l][k] + dp[k + 1][r] + S(l, r));
    }
```

O(n³) = 2.7·10⁷ at n = 300. Fixtures: [5] → 0 (nothing to merge),
[1,2] → 3, [1,2,3] → 9 (merge 1+2 = 3 costing 3, then 3+3 = 6 costing
6). The stress script enumerates every possible *sequence* of adjacent
merges for n ≤ 6 — a different animal from the interval DP, sharing no
code.

### 8.5.2 Rectangle cutting

#### Problem P8.8 — Rectangle Cutting 🔴

> Source: [CSES 1744](https://cses.fi/problemset/task/1744) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch08_dynamic_programming/p8_8_rectangle_cutting.cpp`.

**Definition.** Given an a×b rectangle, cut it into squares. On each
move, select a rectangle and cut it into two rectangles with integer
side lengths. Minimum number of moves?

**Input.** One line: a and b.
**Output.** One integer: the minimum number of moves.
**Constraints.** 1 ≤ a, b ≤ 500.

**Example** (official).
```
Input:            Output:
3 5               3
```
One optimal sequence: cut 3×5 into 3×3 + 3×2 (move 1); cut 3×2 into
2×2 + 1×2 (move 2); cut 1×2 into 1×1 + 1×1 (move 3). Three squares plus
the 3×3: all squares, three moves.

**Solution.** Interval DP in disguise — the "interval" is a pair of
dimensions. State `dp[i][j]` = min moves to cut an i×j rectangle into
squares. Base: `dp[i][i] = 0` (already a square). Transition: the first
move cuts either horizontally or vertically; try every cut position:

```
dp[i][j] = 1 + min( min over p<i of  dp[p][j] + dp[i-p][j],      // horizontal cut
                    min over q<j of  dp[i][q] + dp[i][j-q] )      // vertical cut
```

Order: increasing i, then increasing j (both dimensions grow — every
term read is strictly smaller in one coordinate). Complexity: Σᵢ Σⱼ (i+j)
≈ a²b/2 + ab²/2 ≈ 1.25·10⁸ at a = b = 500 — the intended budget.

Two optimizations the reference uses, both worth keeping. **Symmetry:**
`dp[i][j] = dp[j][i]` (a cut plan for i×j transposes to one for j×i),
so compute only i ≤ j and mirror — half the states, half the splits.
And the answer for the official example is reproducible by hand from
the small table: dp[1][2] = 1, dp[2][3] = 2 (2×2 + 1×2, then the 1×2),
dp[3][5] = 3 via dp[3][3] + dp[2][3] + 1 = 0 + 2 + 1. Hand-tracing the
small table like this is the cheapest correctness check there is; the
stress script's independent top-down memoized recursion exists to catch
exactly the kind of slip a hand-trace can miss.
Fixtures: official 3×5 → 3; 1×1 → 0; 1×2 → 1; 2×2 → 0; 2×4 → 1 (one
cut into two 2×2 squares — oracle-computed).

### 8.5.3 A game on intervals: Removal Game

#### Problem P8.9 — Removal Game 🟡

> Source: [CSES 1097](https://cses.fi/problemset/task/1097) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch08_dynamic_programming/p8_9_removal_game.cpp`.

**Definition.** A list of n numbers; two players alternate removing
either the first or the last number, adding it to their own score. Both
play to maximize their own score. What is the first player's final score
under optimal play?

**Input.** First line: n. Second line: n integers x₁…xₙ.
**Output.** The first player's maximum score.
**Constraints.** 1 ≤ n ≤ 5000; −10⁹ ≤ xᵢ ≤ 10⁹ — **values can be
negative.**

**Example** (official).
```
Input:            Output:
4                 8
4 5 1 3
```
(P1 opens by taking the 3 from the right end. Whatever P2 does next —
take the 4 and P1 collects the 5, or take the 1 and P1 collects the 5 —
P1's total is 3 + 5 = 8. The stress oracle verifies every small case by
enumerating the entire game tree with no memoization.)

**Solution — the two-player trick.** State `dp[l][r]` = best score the
player *to move* can obtain from x[l..r]. Since the total of the
remaining range is fixed, "opponent maximizes their score" = "opponent
minimizes mine", and the move decomposition writes itself: if I take
x[l], the opponent then plays optimally on x[l+1..r] and takes
`dp[l+1][r]` of its total — so **my** total from that branch is what is
left over:

```
takeL = x[l] + ( S(l+1..r) − dp[l+1][r] )
takeR = x[r] + ( S(l..r-1) − dp[l..r-1] )
dp[l][r] = max(takeL, takeR)
```

Order: increasing interval length (the interval DAG again). The
subtraction "remaining sum minus opponent's best" is the standard way to
collapse a two-player zero-sum recursion into a one-player max — it is
the same idea Sprague–Grundy generalizes in Chapter 15.

**The negative-value trap.** Values can be negative, so the base case is
`dp[l][l] = x[l]` — **never 0**. Initializing a one-element interval to
0 claims the player to move scores nothing from taking the last number,
which is false when that number is positive and silently wrong when it
is negative. The reference's fixtures include [−1,−2,−3] → −4 (P1 takes
−1; P2, maximizing own score, takes −2 leaving P1 with −3; total −4).
Hand-trace the two-element case to see the mechanics: [1,2] → dp[0][0]=1,
dp[1][1]=2, dp[0][1] = max(1 + (2 − 2), 2 + (1 − 1)) = 2 — P1 takes the
2. ✓

**The memory trap.** n = 5000 means 25·10⁶ states; as a full
`long long` table that is 200 MB — inside the 512 MB limit but
needless. Row l of the table is only read through `dp[l+1][r]` and
`dp[l][r-1]` — strictly *shorter* intervals — so the reference keeps two
length-indexed rows (`cur[l]` = dp for the length-len interval starting
at l) and rolls by length: O(n) memory, same O(n²) time. This is §8.4.4's
rolling rule applied to interval state.

Fixtures: official → 8; [5] → 5; [1,2] → 2; [−1,−2,−3] → −4;
[1,5,2,4,3] → 6 (oracle: memo-less game-tree enumeration).

## 8.6 Tree DP 🔴

Tree DP is interval DP with a branching geometry: the subproblems are
subtrees instead of intervals, the "split" is "each child independently",
and the order is **post-order** — children fully processed before their
parent. Root the tree anywhere (node 1, by convention); the rooted tree
is a DAG, and post-order is its topological order.

Two universal lessons come with it:

1. **Recursion depth.** A tree with n = 2·10⁵ can be a path — a
   recursive DFS recurses 2·10⁵ deep and overflows the default stack
   (Chapter 2's UB list). Both tree programs in this chapter use an
   *iterative* DFS: push nodes, record the visit order, then process
   that order backwards. That reversed list is the post-order; every
   subtree's children appear before the subtree root, so the DP is
   stack-safe by construction.
2. **The state usually needs a second coordinate.** "Best in subtree(v)"
   is not enough when v's own status affects its children (chosen/not
   chosen, matched/unmatched). The two-state pattern `dp0`/`dp1` below
   appears in independent set, matching, and dozens of contest variants.

### 8.6.1 Maximum-weight independent set on a tree

Reference: `code/ch08_dynamic_programming/tree_dp.cpp` (n ≤ 2·10⁵,
weights ≤ 10⁹ — the answer reaches 2·10¹⁴, `long long`).

**Problem.** Choose nodes of maximum total weight so no two chosen nodes
are adjacent.

**State.** `dp0[v]` = best total in subtree(v) when v is **not** chosen;
`dp1[v]` = best when v **is** chosen. **Transition** over children c:

```
dp1[v] = w[v] + Σ_c dp0[c]            (v chosen → no child may be chosen)
dp0[v] = Σ_c max(dp0[c], dp1[c])      (v free → each child decides for itself)
```

**Base.** Leaves: dp0 = 0, dp1 = w[v]. **Answer:** max(dp0[root],
dp1[root]). The reference processes the iterative DFS order backwards:

```cpp
for (int i = n - 1; i >= 0; i--) {
    int v = order[i];
    dp1[v] = w[v];
    for (int c : adj[v]) {
        if (c == parent[v]) continue;
        dp0[v] += max(dp0[c], dp1[c]);
        dp1[v] += dp0[c];
    }
}
```

O(n). Fixtures: weights 3 2 5 10 6 on the tree 1–2, 1–3, 2–4, 4–5 → 15
(choose {3, 4}: 5 + 10); star with center 10 → 10 (center beats three
leaves of 1); single node 7 → 7; path 5–1–5 → 10 (both endpoints).

### 8.6.2 Maximum matching on a tree

#### Problem P8.10 — Tree Matching 🔴

> Source: [CSES 1130](https://cses.fi/problemset/task/1130) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch08_dynamic_programming/p8_10_tree_matching.cpp`.
> (CSES files it under Tree Algorithms; it is tree DP.)

**Definition.** Given a tree with n nodes, a **matching** is a set of
edges where each node is an endpoint of at most one edge. Find the
maximum number of edges in a matching.

**Input.** First line: n. Then n−1 lines "a b" (edges).
**Output.** One integer: the maximum matching size.
**Constraints.** 1 ≤ n ≤ 2·10⁵; 1 ≤ a, b ≤ n.

**Example** (official).
```
Input:            Output:
5                 2
1 2
1 3
3 4
3 5
```
(Match {1–2, 3–4}: two edges, no shared endpoint.)

**Solution.** The two-state pattern again, now on "matched or not":
`dp0[v]` = max matching in subtree(v) with v **unmatched to any child**
(it may still be matched to its parent — that case is handled by the
parent); `dp1[v]` = max with v matched to one of its children.

```
dp0[v] = Σ_c max(dp0[c], dp1[c])
dp1[v] = max over children c of [ 1 + dp0[c] + Σ_{c'≠c} max(dp0[c'], dp1[c']) ]
```

Matching v to child c means c is used up (c cannot also match inside its
own subtree — hence `dp0[c]`, c unmatched within its subtree), while
every other child contributes its best. Evaluating "for each c, the sum
without c" naively is O(deg²); the reference reuses `dp0[v]` and takes
the best **swing**:

```cpp
long long base = 0, bestSwing = LLONG_MIN;
bool hasChild = false;
for (int c : adj[v]) {
    if (c == parent[v]) continue;
    hasChild = true;
    long long best = max(dp0[c], dp1[c]);
    base += best;
    bestSwing = max(bestSwing, dp0[c] - best);   // regret of matching c
}
dp0[v] = base;
dp1[v] = hasChild ? base + 1 + bestSwing : -1;   // -1 = "v can't match down"
```

Because `dp1[v] = dp0[v] + 1 + max_c (dp0[c] − max(dp0[c], dp1[c]))`:
the +1 is the edge (v,c), and the swing term is the *regret* — how much
child c's subtree loses by being forced into dp0 instead of its best.
Pick the child with the smallest regret. A leaf has no child, so
dp1 = −1 (a sentinel below every dp0 ≥ 0; the final max never picks it).
Answer: max(dp0[1], dp1[1]). Iterative DFS, O(n).

Fixtures: official → 2; n = 1 (no edges) → 0; star K₁,₄ → 1 (match the
center to one leaf); path 1–2–3 → 1. The stress script enumerates all
2^(n−1) edge subsets on random trees up to n = 8 and keeps the largest
vertex-disjoint subset — an oracle with no DP in it at all.

## 8.7 Bitmask DP 🔴

Bitmask DP is what you reach for when n is small enough to enumerate
*subsets* — n ≤ 20 or so — but the problem has ordering or grouping
structure that plain subset enumeration hides. A **mask** is an integer
whose bit i means "element i is already used": the state space is the
2ⁿ subsets of a set, and "order" enters by building masks one element
at a time, so the mask itself encodes *which* elements are in, not the
order they entered (unless you add an explicit "last element" dimension
— Held–Karp, below).

Two facts make masks work as a DP order:

- `mask | (1 << i)` is always **greater** than `mask`, so iterating
  masks in increasing integer order processes every state after all its
  predecessors. No topological sort needed — the integers are already
  sorted.
- Memory is 2ⁿ entries: n = 20 → 10⁶ (fine); n = 25 → 3·10⁷ entries
  times the per-state size (usually too much — and if the *time* is
  2ⁿ·n², n = 20 is already the practical ceiling at 1.00 s).

### 8.7.1 Held–Karp: travelling salesman on subsets

Reference: `code/ch08_dynamic_programming/bitmask_tsp.cpp` (n ≤ 18).

**Problem.** Minimum-cost cycle visiting every city exactly once and
returning to the start, given a symmetric distance matrix.

**State.** `dp[mask][i]` = minimum distance of a path that starts at
city 0, visits exactly the cities in `mask`, and ends at city i. The
mask says *which* cities are used; `i` says *where we are* — both are
needed, because the future cost depends on the current city (which
cities remain is in the mask, but the distance to them is not).

**Base.** `dp[{0}][0] = 0`; everything else INF. **Transition** — extend
the path by one city j ∉ mask:

```
dp[mask | (1<<j)][j] = min( dp[mask | (1<<j)][j], dp[mask][i] + d[i][j] )
```

**Answer.** Close the cycle: min over i of `dp[full][i] + d[i][0]`
(n = 1 → 0). Complexity O(2ⁿ · n²) = 2¹⁸ · 324 ≈ 8.5·10⁷ at n = 18.

```cpp
vector<vector<long long>> dp(1 << n, vector<long long>(n, INF));
dp[1][0] = 0;
for (int mask = 1; mask < (1 << n); mask++) {
    if (!(mask & 1)) continue;              // every path starts at city 0
    for (int i = 0; i < n; i++) {
        if (!(mask >> i & 1) || dp[mask][i] == INF) continue;
        for (int j = 0; j < n; j++) {
            if (mask >> j & 1) continue;
            int nxt = mask | (1 << j);
            dp[nxt][j] = min(dp[nxt][j], dp[mask][i] + d[i][j]);
        }
    }
}
```

Fixtures: the 4-city unit cycle (matrix rows 0 1 2 1 / 1 0 1 2 / 2 1 0 1
/ 1 2 1 0) → 4; two cities 5 apart → 10; one city → 0; the 3-city
triangle → 6. The stress script checks every random instance against
(n−1)! permutation enumeration.

### 8.7.2 The state-sufficiency masterclass: Elevator Rides

#### Problem P8.11 — Elevator Rides 🔴

> Source: [CSES 1653](https://cses.fi/problemset/task/1653) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch08_dynamic_programming/p8_11_elevator_rides.cpp`.

**Definition.** n people want to ride an elevator to the top. Each ride
can carry any group whose total weight is at most x. What is the minimum
number of rides?

**Input.** First line: n and x. Second line: n integers w₁…wₙ.
**Output.** One integer: the minimum number of rides.
**Constraints.** 1 ≤ n ≤ 20; 1 ≤ x ≤ 10⁹; 1 ≤ wᵢ ≤ x.

**Example** (official).
```
Input:            Output:
4 10              2
4 8 6 1
```
(Ride 1: {4, 6} = 10 ≤ 10. Ride 2: {8, 1} = 9 ≤ 10.)

**The naive DP and why it dies.** The obvious state is `dp[mask]` =
minimum rides to carry exactly the people of `mask`; the obvious
transition enumerates the **last ride** as a submask s ⊆ mask with
weight(s) ≤ x:

```
dp[mask] = 1 + min over valid submasks s of  dp[mask \ s]
```

That is O(3ⁿ) — at n = 20, 3.5·10⁹ submask steps, or ≈ 1.7·10⁹ even
with the standard symmetry reduction (fix the first ride to contain
person 0, halving the pair count) — against a 1.00 s limit. Dead. The
escape is not a faster enumeration; it is a **smaller state**.

**The pair state.** Notice that when building a solution person by
person, everything the *future* needs to know about the *past* is:

1. how many rides are already used, and
2. how much room is left in the ride currently being loaded.

So define `dp[mask]` = the **lexicographic minimum** of the pair
(rides used, weight of the last ride) over all ways to carry exactly
`mask`, where "lexicographic" compares rides first and last-ride weight
second. Transition — add person i ∈ mask on top of `dp[mask \ {i}]` =
(r, last):

```
if last + w[i] <= x:   (r,     last + w[i])    // i joins the open ride
else:                  (r + 1, w[i])           // i starts a new ride
```

Keep the minimum pair. O(2ⁿ · n) = 2·10⁷ at n = 20. Answer:
`dp[full].rides`.

**Why one pair per mask cannot lose the optimum** (the proof this
chapter exists for). Compare two ways of carrying the same mask:
(r₁, l₁) and (r₂, l₂) with (r₁, l₁) lexicographically smaller.

- *Fewer rides always dominates.* Any completion of the problem from
  state (r₂, l₂) — a sequence of future rides carrying the remaining
  people — is also available from (r₁, l₁): the future rides depend only
  on *which* people remain (mask) and the open ride's load, and r₁ ≤ r₂
  means the total is ≤ whatever (r₂, l₂) could achieve.
- *Equal rides ⇒ smaller load leaves more room.* If r₁ = r₂ and
  l₁ ≤ l₂, then any future ride-joining sequence feasible from l₂ is
  feasible from l₁: a ride's load only grows, so "last + w ≤ x" holds
  at every step from the smaller load too. (The combine step is
  monotone in the pair order — that is the formal content of this
  sentence.)
- *Every reachable pair is represented.* The transition computes exactly
  the pairs reachable by adding one person, and by induction over masks
  every way of carrying a mask produces a pair ≥ (in lex order) the
  stored one, which by the two bullets above can simulate it. Hence the
  stored pairs contain an optimal continuation for the full mask. ∎

Note the lexicographic order is essential: comparing *loads* first
would keep a 1-ride state with a heavy last ride over a 2-ride state
with a light one — and the second bullet only licenses comparing loads
*after* ride counts tie.

**The off-by-one that the tests caught.** The base is `dp[0] = (0, 0)`:
zero people, zero rides, zero load. But "load 0" must not be read as
"there is an open ride with room for anything" — the first person must
**start** a ride, not join one. Treating dp[0] as an open empty ride
makes every answer come out exactly one ride short (a real bug found
during this chapter's development by the fixture `1 5 / 3` → expected 1,
got 0; the reference's transition special-cases `r == 0`). Base cases
are not decoration: this one *is* the semantics of "no ride yet".

Fixtures: official → 2; one person → 1; {2,3,4}, x = 10 → 1 (sum 9);
{3,3,3}, x = 5 → 3 (nobody shares); {4,3,2,5}, x = 6 → 3 (oracle:
partition enumeration). The stress script checks 300 random instances
against full set-partition enumeration — the only oracle that needs no
DP insight at all.

### 8.7.3 When bitmask DP is (and is not) the tool

Reach for masks when **all** of these hold: n ≲ 20–22; the objective
decomposes over *subsets* (paths, groupings, coverings, assignments);
and no polynomial alternative exists (matching, flow, bipartite
structure — Chapter 14). When n is larger but the structure is a path
through *all* n elements in some order, permutation DP (dp over
(position, set-of-used) — the same masks with an extra dimension) is
the fallback up to n ≈ 18–20; beyond that, Chapter 10's meet in the
middle splits the work at 2^(n/2).

## 8.8 From problem to proof: state sufficiency 🟡

Every DP in this chapter passed one test before it was coded: **the
state carries exactly the information the future needs — no more, no
less.** This section makes that test explicit, then runs it on the
chapter's cleanest example.

The formal name for the property is the *Markov property*: given the
state, the distribution (or value) of everything that follows is
independent of how the state was reached. Contest translation:

> **Sufficiency test.** Suppose two different histories of the problem
> lead to the same state value. Can you always finish both histories
> with the same optimal result, using only the state? If yes, the state
> is sufficient. If you can exhibit two histories with the same state
> but different optimal continuations, the state is too small — add the
> dimension that distinguishes them.

Two failure modes, mirror images:

- **Too small.** "Count arrays" with state `dp[i]` (ways for the first i
  entries) cannot enforce |xᵢ − xᵢ₋₁| ≤ 1, because the constraint looks
  at xᵢ₋₁ — information the state threw away. Fix: track the last value.
  The LIS O(n²) DP is the same correction in reverse: "best so far" is
  too small (its future depends on the last value); "best *ending at
  i*" (§8.2.2) is exactly right.
- **Too big.** Tracking the entire chosen set "to be safe" turns an
  O(n·m) DP into a 2ⁿ enumeration. Every dimension you add must earn
  its place by passing the sufficiency test — and the complexity check
  (states × transitions ≤ ~10⁸) is where over-sized states die.

### 8.8.1 Array Description

#### Problem P8.12 — Array Description 🟡

> Source: [CSES 1746](https://cses.fi/problemset/task/1746) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch08_dynamic_programming/p8_12_array_description.cpp`.

**Definition.** An array of n integers, each between 1 and m, has the
property that the absolute difference between adjacent values is at
most 1. You are given a *description* of the array in which some values
are written as 0 ("unknown"). Count the arrays consistent with the
description.

**Input.** First line: n and m. Second line: n integers x₁…xₙ
(0 = unknown; known values satisfy 1 ≤ xᵢ ≤ m).
**Output.** The number of consistent arrays modulo 10⁹+7.
**Constraints.** 1 ≤ n ≤ 10⁵; 1 ≤ m ≤ 100; 0 ≤ xᵢ ≤ m.

**Example** (official).
```
Input:            Output:
3 5               3
2 0 2
```
(x₂ ∈ {1, 2, 3}: every value within 1 of both 2s.)

**Solution — with the sufficiency proof.** State: `dp[v]` = number of
valid prefixes processed so far whose **current value is v** (one row,
rolled — §8.4.4). Is "current value" enough? The only constraint in the
problem is *between adjacent entries*: whether xᵢ₊₁ may follow the
prefix depends on xᵢ alone — not on x₁…xᵢ₋₁. Two prefixes of the same
length ending in the same value v have identical feasible continuations
(both must place values within 1 of v, matching the given description
from here on). That is the Markov property, verified: the state is
sufficient, and it is minimal (dropping v breaks the constraint; adding
more history changes nothing).

Transition — for each allowed value v at position i (allowed = the
given xᵢ if known, otherwise all of 1…m), sum the prefixes that can
reach it:

```
dp'[v] = Σ over u with |u − v| ≤ 1 of dp[u]
```

Since |u − v| ≤ 1 means u ∈ {v−1, v, v+1}, the inner sum has at most
three terms — the whole DP is O(n·m) = 10⁷:

```cpp
vector<long long> dp(m + 2, 0);
for (int v = 1; v <= m; v++)
    dp[v] = (x[0] == 0 || x[0] == v) ? 1 : 0;
for (int i = 1; i < n; i++) {
    vector<long long> ndp(m + 2, 0);
    for (int v = 1; v <= m; v++) {
        if (x[i] != 0 && x[i] != v) continue;
        long long s = dp[v];
        if (v > 1) s += dp[v - 1];
        if (v < m) s += dp[v + 1];
        ndp[v] = s % MOD;
    }
    dp = move(ndp);
}
```

Base case: position 0 gets 1 for every value the description allows
(there is no adjacency constraint at the first entry). Answer: the sum
of dp over all v, mod 10⁹+7. The modulus is mandatory: the count grows
roughly like mⁿ (100^(10⁵) — astronomical), and even n = 90 overflows
`long long` for m = 2.

Fixtures: official → 3; n=1, x=0, m=5 → 5 (any value); {1,2,3} given →
1 (only itself); {1,0}, m=3 → 2 (x₂ ∈ {1,2}); {1,0,3}, m=3 → 1 (x₂ is
forced to 2 — the "trap" fixture where a wrong adjacency window gives
0 or 2); {0,3,0,0}, m=5 → 27 (oracle: full enumeration of all 5⁴
arrays). The stress script checks 300 random small cases against
brute-force enumeration of every array.

### 8.8.2 The four-step self-proof, compiled

Collect the chapter's method into the checklist to run at the table
before writing any DP code:

1. **State in one sentence.** "dp[…] = the best/number of … such that
   …". If the sentence needs two paragraphs, the state is wrong.
2. **Ask the future what it needs.** "To extend this state by one step,
   what must I know about the past?" Add exactly those dimensions —
   and no others. (Elevator: rides + last load. Array Description: the
   current value. TSP: the set + the current city.)
3. **Hunt your own counterexample.** Try to build two histories with
   the same state and different optimal continuations. If you can, the
   state is too small; if every dimension you add passes the same hunt,
   it is minimal. (This is what the stress scripts do mechanically —
   §8.8's oracles are the automation of step 3.)
4. **Budget check.** states × transitions ≤ ~10⁸ simple ops for the
   1.00 s limit; 2ⁿ states need n ≤ 20–22; table bytes ≤ memory limit
   (roll rows when the transition reads only previous ones).

A DP that passes all four is a proof that happens to be executable.
That is what "derive the DP yourself" means.

## 8.9 Chapter pitfalls checklist

1. **Loop order encodes the classification.** Sum-outer coin DP counts
   *ordered* sequences (P8.3); coin-outer counts *unordered multisets*
   (P8.4). Same six lines, swapped loops, different problem — and the
   wrong swap still passes neither sample, so it fails loudly here but
   fails *quietly* in hybrids. Decide the classification first, then
   pick the loops (§8.2.4).
2. **1D knapsack direction = multiplicity.** Budget loop downward →
   each item used at most once (0/1); upward → unlimited copies
   (unbounded). Running 0/1 upward silently solves the unbounded
   problem and over-values everything; the sample where every item
   fits once will not catch it (§8.3.1).
3. **Base cases and sentinels.** Counting DPs: `dp[empty] = 1`, not 0
   (the empty way counts). Optimization DPs: `INF` must survive the
   arithmetic — `4e18` in `long long`, never `INT_MAX` with `+1`
   additions, and guard `dp[s-c] != INF` before adding. Game DPs with
   possibly negative values: `dp[l][l] = x[l]`, *never* 0 (P8.9 — the
   fixture [−1,−2,−3] → −4 exists for exactly this).
4. **Overflow budgets.** Counts: mod 10⁹+7 on *every* addition (and
   remember subtraction would need `+ MOD`; addition-only DPs never
   do). Sums: `long long` — house robber and tree IS reach 2·10¹⁴,
   knapsack values 5·10¹¹. Unmodded growth: dice-combination-style
   counts overflow 64 bits at n = 65 (§8.2.3).
5. **Full tables at n = 5000 are 100–200 MB.** Removal Game's
   `long long` table is 200 MB; edit distance's `int` table is 100 MB.
   Both fit 512 MB — but rolling rows/lengths turns either into O(n)
   for free, and judges with tighter limits (or `int`-only memories)
   will not (§8.4.4, §8.5.3).
6. **Recursive tree DFS at n = 2·10⁵ overflows the stack.** A path-shaped
   tree recurses n deep. Both tree programs use iterative DFS (visit
   order recorded, processed backwards = post-order). Raising the stack
   limit is a contest hack; the iterative form is the habit (§8.6).
7. **The empty state is not an open container.** Elevator Rides'
   `dp[0] = (0 rides, 0 load)` must not be read as "a ride with room
   for anyone" — the first person *starts* a ride. Treating it as open
   undercounts every answer by exactly one; a committed fixture caught
   it during development (§8.7.2).
8. **Pair-state dominance is lexicographic.** Elevator's `dp[mask]`
   compares (rides, last-load) with rides *first*. Comparing loads
   first keeps a heavy one-ride state over a light two-ride state and
   breaks the sufficiency proof (§8.7.2).
9. **Read which line is the budget.** Book Shop spends *price* and
   accumulates *pages* — inverting the roles solves a different
   problem, and the official example (13, not 8) is the two-line
   detector (P8.5).
10. **When statement and example disagree, the judge is right.** CSES
    1636's prose says "ordered", its example and judge count unordered
    multisets (3, not 8). Solve the example's interpretation; note the
    quirk in your team's shared notes so nobody "fixes" it mid-contest
    (P8.4).
11. **Edit distance: two base cases, no transposition.** `dp[i][0] = i`
    and `dp[0][j] = j` — forgetting either zeroes half the table. And
    swapping two adjacent characters costs 2 (two substitutions), not
    1; d(ABC, CBA) = 2, not 1 (§8.4.3).
12. **Grid traps include the corners.** A trapped start or end cell
    means answer 0; code the trap test *before* the start-cell base
    case, or the corner special-case wins and the DP reports paths
    through a trap (§8.4.1).
13. **Interval order is by length, and the final merge is counted
    once.** `dp[l][r]` reads strictly shorter intervals — iterating
    (l, r) in index order instead reads unfinished cells. And in stone
    merging the `+ S(l..r)` term belongs to the *last* merge only;
    adding interval sums inside recursive sub-merges double-counts
    (§8.5).
14. **Value-only DPs lose the solution.** Knapsack asks *which* items:
    walk the table backwards (`dp[i][w] != dp[i-1][w]` ⇔ item i chosen)
    or store parent pointers. LCS-as-string needs a backtrace with a
    *fixed* tie-break rule so the output is deterministic and testable
    (§8.3.1, §8.4.2).
15. **States that are too big are bugs too.** Tracking "everything
    chosen so far" to be safe turns O(n·m) into 2ⁿ. Run the §8.8.2
    checklist — state in one sentence, what the future needs, your own
    counterexample, the budget — before coding, and stress the result
    against brute force (§8.8).

## 8.10 Practice problems

### Real problems (cited)

All twelve have complete solutions and official-example fixtures in
`code/ch08_dynamic_programming/` — run `./run_tests.sh` to see them
pass.

| # | Problem | Source | Tag | Chapter section |
|---|---|---|---|---|
| P8.1 | [Dice Combinations](https://cses.fi/problemset/task/1633) | CSES 1633 | 🟢 | §8.2 |
| P8.2 | [Minimizing Coins](https://cses.fi/problemset/task/1634) | CSES 1634 | 🟡 | §8.2 |
| P8.3 | [Coin Combinations I](https://cses.fi/problemset/task/1635) | CSES 1635 | 🟡 | §8.2 |
| P8.4 | [Coin Combinations II](https://cses.fi/problemset/task/1636) | CSES 1636 | 🟡 | §8.2 |
| P8.5 | [Book Shop](https://cses.fi/problemset/task/1158) | CSES 1158 | 🟡 | §8.3 |
| P8.6 | [Grid Paths I](https://cses.fi/problemset/task/1638) | CSES 1638 | 🟡 | §8.4 |
| P8.7 | [Edit Distance](https://cses.fi/problemset/task/1639) | CSES 1639 | 🟡 | §8.4 |
| P8.8 | [Rectangle Cutting](https://cses.fi/problemset/task/1744) | CSES 1744 | 🔴 | §8.5 |
| P8.9 | [Removal Game](https://cses.fi/problemset/task/1097) | CSES 1097 | 🟡 | §8.5 |
| P8.10 | [Tree Matching](https://cses.fi/problemset/task/1130) | CSES 1130 | 🔴 | §8.6 |
| P8.11 | [Elevator Rides](https://cses.fi/problemset/task/1653) | CSES 1653 | 🔴 | §8.7 |
| P8.12 | [Array Description](https://cses.fi/problemset/task/1746) | CSES 1746 | 🟡 | §8.8 |

Solve them in that order — the sequence is the chapter: counting on a
prefix, min/count over coins, budgets, grids and string pairs, intervals,
trees, subsets, and finally the state-sufficiency proof. P8.8, P8.10,
and P8.11 are the three that punish an underived state; P8.4 is the one
that punishes reading the statement instead of the example.

### Original problems (written for this book)

Every example below was verified numerically before publication (the
brute-force checks are quoted in the solution sketches).

#### OP 8.1 — House Robber, Circular Street · take-or-skip with a ring 🟡

**Definition.** n houses stand in a *circle*: house 1's neighbors are
house 2 and house n. Values v₁…vₙ as usual; maximize the robbed total
with no two adjacent houses robbed.

**Input.** First line n ≤ 2·10⁵; second line n integers (0 ≤ vᵢ ≤ 10⁹).
**Output.** One integer: the maximum total.

**Example.**
```
Input:            Output:
4                 4
2 1 1 3
```
(Rob houses 2 and 4: 1 + 3 = 4. Houses 1 and 4 are adjacent, so 2 + 3
is forbidden — the circle changes the answer from the linear problem's
5.)

*Sketch.* Run the linear DP (§8.2.1) twice — once on v₁…vₙ₋₁, once on
v₂…vₙ — and take the max; every circular selection excludes at least
one endpoint, so neither run loses an optimum and neither allows the
wrap-around pair. Guard n = 1 (answer v₁) and n = 2 (max(v₁, v₂)).
Brute force over all 16 subsets of the example confirms 4.

#### OP 8.2 — Forbidden Stairs · constrained 1D counting 🟢

**Definition.** You climb n steps taking 1 or 2 steps at a time. Some
steps are *forbidden*: you may never land on them (step 0 and step n are
always allowed). Count the climb sequences.

**Input.** First line n and k (number of forbidden steps); then k
forbidden step numbers.
**Output.** The number of ways modulo 10⁹+7.

**Example.**
```
Input:            Output:
5 1               2
2
```
(The two ways: 1+2+2 — landing on steps 1, 3, 5 — and 1+2+1+1 — landing
on 1, 3, 4, 5. Every other composition of 5 passes through step 2.)

*Sketch.* `dp[i] = 0` if step i is forbidden, else `dp[i] = dp[i-1] +
dp[i-2]`, `dp[0] = 1`. Full enumeration of all 1/2 sequences for the
example confirms 2.

#### OP 8.3 — Bounded Knapsack, small counts · binary splitting drill 🟡

**Definition.** Each item type i has weight wᵢ, value vᵢ, and at most
cᵢ copies. Maximize total value within capacity W.

**Input.** First line n and W; then n lines "w v c".
**Output.** One integer: the maximum value.

**Example.**
```
Input:            Output:
2 8               11
2 3 3
3 4 2
```
(Ratio-greedy loses: three 2-weight copies fill weight 6 for value 9
and nothing else fits. The optimum mixes: one 2-weight copy plus two
3-weight copies — weight 2+3+3 = 8, value 3+4+4 = 11.)

*Sketch.* Two routes that must agree: the naive O(n·W·c) loop over copy
counts (fine when Σc is small), and binary splitting into 0/1 items
(§8.3.2) for large counts. The committed reference is the splitting
version; the stress script expands counts to individual items and
enumerates all subsets.

#### OP 8.4 — Stone Merging, Maximum Score · the mirrored interval 🔴

**Definition.** As in §8.5.1 — merge two *adjacent* piles at a time,
each merge costs the merged size — but now you want to **maximize** the
total cost paid, not minimize it.

**Input.** First line n ≤ 300; second line n integers (1 ≤ xᵢ ≤ 10⁹).
**Output.** One integer: the maximum total merge cost.

**Example.**
```
Input:            Output:
4                 22
4 1 2 3
```
(Minimum is 19 — merge 1+2 = 3, then 3+3 = 6, then 4+6 = 10:
3+6+10. The maximum is 22, from a different order: merge 4+1 = 5
(score 5), then 5+2 = 7 (score 7), then 7+3 = 10 (score 10):
5+7+10 = 22. Neither extreme is what a quick greedy heuristic hands
you — which is exactly why both answers were brute-forced over all
merge sequences before publication.)

*Sketch.* Same interval DP, `min` → `max`, base `dp[l][l] = 0`:
`dp[l][r] = max over k of dp[l][k] + dp[k+1][r] + S(l..r)`. The
invariant "the final merge of an interval costs S(l..r)" is unchanged —
it does not care about the optimization direction. Verified value for
the example: 22 (brute force over all merge sequences; the min-side
counterpart for the same input is 19, and [1,2,3] gives max 11 vs min
9).

#### OP 8.5 — Tree Independent Set, Forced Root · the second state is an answer 🔴

**Definition.** Maximum-weight independent set on a tree (as §8.6.1),
**except node 1 must be chosen**.

**Input.** First line n ≤ 2·10⁵; second line n weights (0 ≤ wᵢ ≤ 10⁹);
then n−1 edges.
**Output.** One integer: the maximum total weight.

**Example.**
```
Input:            Output:
4                 14
4 10 4 10
1 2
2 3
3 4
```
(Path 1–2–3–4. Unconstrained, the optimum is {2, 4} = 20; forcing node
1 caps the answer at {1, 4} = 4 + 10 = 14.)

*Sketch.* The two-state DP already contains it: the forced answer is
simply `dp1[root]` — no code change beyond reading a different cell.
If node 1 is forced, `dp0[root]` becomes meaningless (−INF), which is
the same statement in DP clothing. Verified by subset enumeration: 14.

#### OP 8.6 — TSP Path, no return · Held–Karp with a different close 🔴

**Definition.** Visit every city exactly once starting from city 0,
*without* returning. Minimize total distance (symmetric matrix as in
§8.7.1).

**Input.** First line n ≤ 18; then n lines of n integers (the distance
matrix, zero diagonal).
**Output.** One integer: the minimum path cost.

**Example.**
```
Input:            Output:
4                 65
0 10 15 20
10 0 35 25
15 35 0 30
20 25 30 0
```
(Path 0→1→3→2: 10 + 25 + 30 = 65. The *cycle* version of the same
matrix — §8.7.1's fixture family — answers 80.)

*Sketch.* Held–Karp verbatim minus the closing edge: answer = min over
i of `dp[full][i]` instead of `+ d[i][0]`. The state needs no change —
the mask and the last city were always the sufficient summary; only the
*answer extraction* differed. Verified against permutation enumeration:
65.

#### OP 8.7 — Longest Palindromic Subsequence · interval DP on one string 🟡

**Definition.** The longest subsequence of s that is a palindrome
(reads the same forwards and backwards). Subsequence, not substring —
deletions allowed.

**Input.** One line: s (1 ≤ |s| ≤ 5000, any characters).
**Output.** One integer: the length of the longest palindromic
subsequence.

**Example.**
```
Input:            Output:
BBABCBCAB         7
```
(BCBCB — length 7.)

*Sketch.* Interval DP over *one* string: `dp[i][j]` = LPS length of
s[i..j]. Base `dp[i][i] = 1`, `dp[i][j] = 0` for i > j. Transition:
if s[i] == s[j], `dp[i][j] = dp[i+1][j-1] + 2` (the matching ends wrap
the inside — the same exchange argument as LCS's match case); else
`max(dp[i+1][j], dp[i][j-1])` (drop one end). Order: decreasing gap
j−i. O(n²) time. At n = 5000 the full `int` table is 25·10⁶ entries
= 100 MB — inside a 512 MB limit; if yours is tighter, roll by interval
length as in §8.5.3 (the transition reads only shorter intervals).
Verified: 7.

#### OP 8.8 — Minimum Coins, Reconstructed · when the DP must print the coins 🟡

**Definition.** As P8.2 (fewest coins summing to x, or −1), but print
the coins used — one per line or space-separated — in non-increasing
order, when an optimal solution exists.

**Input.** First line n and x; second line n distinct coin values.
**Output.** The multiset of coins in one optimal solution (any optimal
multiset), space-separated, non-increasing; or −1.

**Example.**
```
Input:            Output:
3 11              5 5 1
1 5 7
```

*Sketch.* Two routes. (a) P8.2's DP plus a parent array: `from[s] =`
the coin that achieved `dp[s]`; walk s = x downwards. (b) BFS over sums
0…x where each layer is "one more coin" — the first time x is reached
is optimal by construction, and parents give the multiset. Both are
O(n·x); BFS is the easier invariant to trust under contest pressure
because the layer structure *is* the optimality proof. Reconstruction
is pitfall 14 in the flesh: a value-only DP cannot answer this problem
at all. Verified: {1,5,7}, x = 11 → 3 coins {5,5,1} (BFS oracle).

## 8.11 Where this chapter leads

- **Chapter 9's modeling is this chapter's outer loop.** Every DP in
  this chapter started from a *state* that reframed the problem:
  "budget" for Book Shop, "mask" for Elevator, "current value" for
  Array Description. Chapter 9 is where those reframings are taught as
  a general skill — reducing an unfamiliar statement to a familiar
  structure — and DP is the reduction it returns to most often.
- **Chapter 11 decides when you can skip the DP.** Greedy is DP's
  faster cousin *when an exchange argument proves it safe*. P8.2's
  counterexample (greedy takes 7 then four 1s: 5 coins against 3) is
  the classic "greedy almost works" problem; Chapter 11 teaches the
  proof that separates canonical coin systems from the ones that need
  §8.2's table.
- **Chapter 12's string algorithms are the linear-time alternative.**
  LCS and edit distance are O(n·m) DPs; for special cases (exact
  matching, periodicity) Chapter 12's KMP/Z-function and suffix
  structures do better — and when a string problem *does* need the DP,
  you now know which state carries the prefix information.
- **Chapter 13's structures upgrade the 1D DPs.** LIS's O(n log n)
  patience method (§8.2.2) is a DP maintained on a sorted array; its
  cousin — *counting* increasing subsequences — needs a Fenwick tree
  over values (§8.2.2's state, queried instead of scanned). Every
  "dp[i] = f(range of earlier dp values)" pattern becomes a segment
  tree query in Chapter 13.
- **Chapter 14's graphs are DPs with cycles removed.** Longest path on
  a DAG is literally this chapter's prefix DP in topological order;
  tree DP (§8.6) is the same idea on the tree DAG of Chapter 7. When
  the graph has cycles, the DP order breaks — and that is exactly where
  Chapter 14's flow and matching machinery begins (general-graph
  matching, which tree matching avoids, is blossom-land).
- **Chapter 15's advanced DPs are this chapter's machinery on new
  states.** Digit DP is a positional DP over digits; expectation DP is
  the same max/sum transitions with probabilities instead of counts;
  permutation DP adds a position dimension to §8.7's masks; and
  Sprague–Grundy (§8.5.3's removal game, generalized) turns the
  minimax into arithmetic on Grundy numbers. None is needed for the
  cited problems; all are an afternoon on top of §8.1's four questions.
- **The team note (Chapter 17).** A DP is the ideal two-person problem:
  one derives the state aloud while the second hunts counterexamples
  (§8.8.2, step 3 — the human stress test), then they swap for the
  implementation. The habit this chapter's harness models — code,
  fixtures from official examples, then an independent brute-force
  oracle — is the same habit at contest scale, with a pen instead of a
  stress script.

The takeaway is the one this chapter was built around: **the state is
the proof.** Transition, order, and base cases are mechanics you can
recover under pressure; whether the summary you chose carries enough
information to finish the problem is the one thing that must be decided
before the first line of code — and the one thing the four questions of
§8.1.2 exist to settle.

*End of chapter. Code: `code/ch08_dynamic_programming/` — 22 programs
(10 reference implementations + 12 cited-problem solutions), 86/86
tests passing under `./run_tests.sh` (all exact-diff — every cited
problem has a unique answer, so no special-judge mirrors are needed),
and 6 stress scripts × 300 random instances cross-checking every
algorithm against oracles that share no code with the solutions (BFS on
residues, composition/multiset enumeration, subset enumeration with
reconstruction verification, merge-sequence brute force, memo-less
game-tree enumeration, partition/permutation/edge-subset enumeration,
top-down memoized recursion, full-array enumeration, BFS on the edit
graph). Every official example of every cited problem is a committed
test fixture; one real bug — the elevator's phantom-ride off-by-one —
was caught by exactly this machinery during the chapter's development
(§8.7.2).*
