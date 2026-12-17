# Chapter 10 · Common Problem-Solving Patterns

> **Goal.** By the end of this chapter you will be able to look at a
> problem statement and — within two minutes, before writing any code —
> name the *shape* of its solution: two pointers, sliding window, prefix
> sums plus a hash map, event sweep, greedy by end time, meet in the
> middle, prefix-XOR trie, subset enumeration, coordinate compression.
> You will leave knowing that **every pattern is a compressed theorem** —
> a proof you only have to run once — together with the **precondition**
> that licenses it, and the reflex to check that precondition before the
> pattern fires. The chapter's thesis: **pattern recognition is not
> magic; it is constraint-reading plus precondition-checking, and it can
> be drilled.**

Chapters 6–9 gave you structures and techniques: trees, heaps, graphs,
DP, modeling. This chapter does something different. It catalogs the
*recurring shapes* that solutions take in contests — the handful of
moves that, across years of CSES and ICPC problems, cover the majority
of medium-difficulty problems. Not because those shapes are magic, but
because each one is a **theorem with a trigger**:

- the sliding window is the theorem *"if validity is downward-closed and
  the quantity is monotone in both endpoints, one sweep visits every
  candidate window"* — triggered by contiguous-subarray problems with
  **positive** values;
- the greedy by end time is the theorem *"in any optimal solution, the
  first choice can be swapped for the earliest-finishing compatible
  choice"* — triggered by interval-selection problems;
- meet in the middle is the theorem *"2⁴⁰ is too many, 2²⁰ is not, and
  every full solution splits into two half-solutions that must sum to
  the target"* — triggered by subset problems with n ≤ 40.

Recognition is knowing the theorem. **Correctness is checking the
trigger.** Nearly every pattern-shaped wrong answer in contest history
is a pattern applied after its precondition quietly died: negatives
appeared and the window's monotonicity was gone; the array wasn't sorted
and the two-pointer walk skipped the optimum; n was 45 instead of 40 and
the enumeration was always going to TLE. This chapter teaches both
halves — the pattern *and* its precondition — because a pattern without
its trigger is a loaded gun pointed at your verdict.

The second half of the chapter's engine is **the constraint budget**,
which Chapter 9 §9.2 introduced and this chapter puts to work on sight.
Constraints are not decoration; they are the pattern selector:

| Constraint you see | What it buys you | Pattern family |
|---|---|---|
| n ≤ 20 | 2²⁰ ≈ 10⁶ subsets | subset enumeration |
| n ≤ 40 | 2²⁰ per half | **meet in the middle** |
| n ≤ 2·10⁵, values ≤ 10⁹ | O(n log n) | sort + sweep, two pointers, greedy |
| n ≤ 2·10⁵, answers counted | O(n) with a hash map | prefix sums + counting |
| values ≤ 10⁹ but only n of them | sort + binary search | coordinate compression |
| "all values positive" | monotone windows | two pointers / sliding window |

Memorize that table. Half of pattern recognition is reading the n and
asking *what complexity does it afford*, then asking *which patterns
live at that complexity*.

**Code for this chapter** lives in `code/ch10_patterns/`. Every program
is a complete, tested solution you can compile and run:

```bash
cd code/ch10_patterns
./run_tests.sh        # compiles all 27 programs, runs 78 tests
```

The harness is the Chapter 7/8/9 runner: 78 exact-diff fixtures (every
official example of every cited problem is committed), two stress
scripts cross-checking all 23 solutions against oracles that share no
code with them — 300 random instances each, with brute forces that
enumerate subsets, permutations, and endpoint stabbing sets — and the
whole suite passes under AddressSanitizer + UndefinedBehaviorSanitizer.
There are no special judges in this chapter: every problem here has a
unique numeric answer, so every fixture is an exact diff. The harness
earned its keep three times during development, all three times on
*expected values* rather than solution code: the first draft of the
Minimum Arrows fixture claimed one arrow could stab three intervals
when the third needed an arrow of its own (recomputation said 2, not 1
— the fixture was fixed before it was ever committed); the fixture
generator's self-test — which asserts every oracle against the
official examples before the generator will trust it — is what caught
an off-by-one in my first brute-force gondola oracle, which had paired
the heaviest child with someone but then recursed over an interval
that still contained the paired child; and the Balanced Bits base
fixture went in hand-computed as 4 on [1, 0, 0, 1] when the true count
is 3 — the fourth candidate, [0, 0, 1], holds two 0s against a single
1, and the exact-diff run caught it the moment the solution was
compiled against the fixture. All three belong in §10.8's pitfall
list, where they are pitfall material: **expected values are as
bug-prone as code, so they get verified too — by a second derivation,
not by confidence.**

---

## 10.1 The recognition loop 🟢

### 10.1.1 What a "pattern" is, precisely

A pattern is not a code snippet you memorize. It is a triple:

1. **A theorem.** A statement about when a shortcut is correct — the
   exchange argument, the monotonicity claim, the counting identity.
2. **A precondition.** The hypothesis of that theorem, stated so
   concretely you can check it against the input in seconds ("all
   a_i > 0", "sort by end time", "n ≤ 40").
3. **A template.** The 10–20 lines of code that implement the theorem
   once the precondition holds — the same skeleton you will see
   hundreds of times, with the validity test and the update being the
   only parts that change.

When a problem "looks like" a pattern, what actually happened is that
its constraints and statement matched the *trigger* of a theorem you
have internalized. The skill is bidirectional: statement → theorem
(recognition), and theorem → precondition check (discipline). Teams
that only do the first half write correct-looking code that fails on
the one input where the hypothesis broke.

### 10.1.2 The loop: five moves, in order

1. **Budget.** Read n and the value limits. What is the largest
   complexity the judge will accept? (n ≤ 2·10⁵ ⇒ about n log n;
   n ≤ 20 ⇒ 2ⁿ is affordable; n ≤ 40 ⇒ 2^(n/2) is the ceiling.)
2. **Shortlist.** From the statement's *shape* — contiguous subarray?
   intervals? subsets? XOR? pairs with a target? — pick 2–3 candidate
   patterns from the decision table below.
3. **Check preconditions.** For each candidate, say aloud the theorem's
   hypothesis and verify it against the actual input. "Positives? Yes.
   Contiguous? Yes. Maximize length? Yes." If a hypothesis fails, the
   candidate is dead — move on, don't patch it.
4. **Hand-test.** Run the surviving candidate on the official example
   and one adversarial case you invent (all equal? empty? target just
   missed?). If the pattern reproduces both, confidence is high.
5. **Implement the template.** Type the skeleton from memory, adapting
   only the validity test and the accumulator. If you cannot type the
   skeleton from memory, you do not own the pattern yet — that is a
   practice note, not a contest note (fix it in training, Chapter 20).

### 10.1.3 The decision table

Shape of the statement → patterns worth shortlisting. This is the
chapter's map; every row is developed in a section below.

| Statement shape | Shortlist | Section |
|---|---|---|
| longest/shortest **contiguous** run with a monotone property | sliding window | §10.2 |
| **pairs** or extremes on a sorted-able array | converging two pointers | §10.2 |
| count/decide **subarray sums** (any signs) | prefix sums + hash map | §10.3 |
| maximum **overlap / occupancy** over time | event sweep (+1/−1) | §10.3 |
| pick maximum **non-overlapping intervals** | greedy by end time | §10.4 |
| match two sorted lists under a window | greedy two-pointer matching | §10.4 |
| **subset sum** with n ≈ 25…45 | meet in the middle | §10.5 |
| **XOR** over subarrays or subsets | prefix-XOR trie / linear basis | §10.6 |
| split/enumerate with n ≤ 20 | subset enumeration | §10.6 |
| huge coordinates, **few distinct values** | coordinate compression | §10.7 |

Two rows deserve a note. First, the subarray-sum row splits by sign:
**positive values license the window; any signs force prefix sums +
hash map.** The split is the precondition check in action, and CSES
poses both halves back to back (P10.2 and P10.4) precisely to test
whether you notice. Second, "n ≈ 25…45" in the meet-in-the-middle row
is deliberate: below 25 plain enumeration is simpler, above 45 no
2^(n/2) trick saves you. The constraint is telling you something
specific, and learning to hear it is the whole game.

### 10.1.4 The budget arithmetic, worked

Let's cash the constraint table out in actual operations, because
recognition is only useful if the budget survives contact with the
judge's 1.00 s limit (≈ 10⁸ simple operations in C++):

- n = 2·10⁵: O(n²) = 4·10¹⁰ — dead. O(n log n) ≈ 3.5·10⁶ — trivial.
  Anything that *sorts* is affordable; anything quadratic is not.
- n = 20: 2²⁰ ≈ 10⁶ masks, each O(n) to score → 2·10⁷ — comfortable.
- n = 40: 2⁴⁰ ≈ 10¹² — dead by two orders of magnitude. But 2²⁰ per
  half, twice, plus a sort of 10⁶ sums → ≈ 4·10⁷ — comfortable. That
  gap (10¹² vs 10⁷) is exactly what meet in the middle buys you, and
  it is why n ≤ 40 is the pattern's natural habitat.
- values ≤ 10⁹ with n ≤ 2·10⁵: you cannot array-index by value
  (10⁹ slots), but you can sort n values (2·10⁵ log) and binary-search
  — the compression move of §10.7.

### 10.1.5 A five-minute demo

Here is a problem this chapter does **not** solve — Concert Tickets
(CSES 1091): m tickets with prices, n customers with maximum prices;
each customer buys the most expensive ticket they can afford. Budget:
n, m ≤ 2·10⁵ ⇒ O((n+m) log(n+m)).
Shape: "match each customer to a ticket under a threshold" — that is
the Apartments shape (§10.4) with the window collapsed to one side.
Shortlist: sort tickets descending, binary-search each customer's
limit in the remaining tickets, erase. Preconditions: threshold only
(one-sided) — satisfied; no matching *count* required, just answers —
satisfied. Template: `multiset` + `upper_bound`. Total: ten lines.

Notice what the loop did *not* do: it did not start coding. It spent
the first two minutes on budget and shape, and the code was the last
ten percent. That order is the chapter's discipline in miniature, and
it is why the pattern sections below always lead with the theorem and
the precondition, and only then show code.

---

## 10.2 Two pointers & sliding window 🟡

The name covers a family of two flavors that are constantly confused,
so separate them first:

- **Converging two pointers**: pointers start at the two *ends* of a
  sorted array and move inward. The move rule comes from an exchange
  argument ("the extreme pair is either the answer or can be improved
  by fixing one side"). Examples: Ferris Wheel (P10.1), Apartments
  (P10.7), closest-pair-sum (OP 10.1).
- **Sliding window**: pointers bound a *contiguous* subarray of the
  original array; the right end expands, the left end shrinks while the
  window is invalid (or, for minimum-length problems, while it is still
  valid). Examples: Playlist (P10.3), Subarray Sums I (P10.2),
  shortest-run (OP 10.2).

The two flavors share a name and nothing else. Converging pointers
need sortedness and an exchange argument; sliding windows need
contiguity and a monotone validity test. Mixing them up is the classic
beginning-of-chapter mistake.

### 10.2.1 The sliding window's theorem, stated properly

**Theorem (window sweep).** Let V(W) be a validity predicate on
contiguous windows W = [l..r] such that every subwindow of a valid
window is valid (*downward closure*), and let the quantity we maintain
be monotone in the window ends as we extend (*extending r can only
help; extending l can only hurt*, or vice versa). Then for each r, the
maximal valid window ending at r is found by shrinking l until V holds,
and sweeping r over the array visits every candidate window exactly
once — O(n) total.

Downward closure is the quiet hypothesis. Playlist's "all ids distinct"
has it: a subwindow of an all-distinct window is all-distinct. Sums with
**positive** values have the companion property that the window sum is
monotone in both ends — extend right, sum grows; extend left, sum
shrinks. That monotonicity is what lets Subarray Sums I (P10.2) shrink
on overshoot without ever missing a window: if [l..r] overshoots x,
then every window [l'..r] with l' < l overshoots too (it only contains
more positive mass), so l can advance safely.

**The precondition that kills it: negative values.** With negatives,
extending left can *increase* the sum, monotonicity dies, and the
shrink-on-overshoot rule skips valid windows. CSES knows this is the
trap: P10.2 (positives, window) and P10.4 (any signs, prefix sums +
hash map) are consecutive problems in the set, and the pair is a
precondition-checking exam. When you see "subarray sum" the first
question is always: **what are the signs?**

### 10.2.2 The converging-pointer theorem

**Theorem (extreme pairing).** On a sorted array, if the objective
decomposes as f(a[l], a[r]) and f is monotone in each argument toward
the middle, then the pair achieving the optimum can be found by
converging from the ends, moving whichever end's contribution is
limiting.

Ferris Wheel is the cleanest instance: the heaviest remaining child
either rides alone or with someone; if it rides with someone, putting
it with the *lightest* remaining child is never worse (the lightest
child fits in every gondola the heavy one fits in — an exchange
argument). So pair the extremes greedily and the two-pointer walk is
exact. Container With Most Water (the reference implementation below)
is the same shape: the area is capped by the shorter wall, so moving
the shorter wall inward is the only move that can possibly help.

### 10.2.3 Reference implementations

Two templates, both committed and tested:

`ref_two_pointers.cpp` — Container With Most Water, the canonical
converging walk:

```cpp
int l = 0, r = n - 1;
long long best = 0;
while (l < r) {
    best = max(best, min(h[l], h[r]) * (long long)(r - l));
    if (h[l] < h[r]) ++l;      // the shorter wall bounds the area: move it
    else --r;
}
```

The move rule is the theorem: the area is `min(h[l], h[r]) · (r − l)`.
Moving the *taller* wall inward keeps the min the same (still the
shorter wall) but shrinks the width — never an improvement. Moving the
*shorter* wall inward can only lower the min — so why move it at all?
Because the pair (l, r) has already been scored, and every pair
involving the shorter wall with anything between l and r has width
smaller than (l, r) and height capped by the same shorter wall — all
already dominated. Each step discards a family of pairs that cannot
beat the current best. That domination argument is the whole proof,
and it is worth internalizing: **two pointers work when each step can
prove a whole family of candidates dominated.**

Verified on the classic example `[1, 8, 6, 2, 5, 4, 8, 3, 7]` → 49
(the committed fixture).

`ref_sliding_window.cpp` — longest subarray with at most k distinct
values, the canonical expand/shrink walk:

```cpp
unordered_map<int, int> freq;
int distinct = 0, l = 0, best = 0;
for (int r = 0; r < n; ++r) {
    if (freq[a[r]]++ == 0) ++distinct;
    while (distinct > k) {              // invalid: shrink from the left
        if (--freq[a[l]] == 0) --distinct;
        ++l;
    }
    best = max(best, r - l + 1);
}
```

Note the two bookkeeping details that every window solution needs:
the frequency map is updated *incrementally* (only the entering and
leaving elements change it — that is why the sweep is O(n) and not
O(n·k)), and `distinct` is derived from the map rather than recomputed.
Verified on `[1, 2, 1, 3, 2, 7, 4, 2]` with k = 2 → 3 (the window
[1, 2, 1]), checked by an O(n²) oracle that enumerates every window.

#### Problem P10.1 — Ferris Wheel 🟢

> Source: [CSES 1090](https://cses.fi/problemset/task/1090) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch10_patterns/p10_1_ferris_wheel.cpp`.

**Definition.** n children want Ferris-wheel gondolas. Each gondola
holds one or two children, with total weight at most x. Minimize the
number of gondolas.

**Input.** First line: n and x. Second line: n integers p₁…pₙ (weights).
**Output.** One integer: the minimum number of gondolas.
**Constraints.** 1 ≤ n ≤ 2·10⁵; 1 ≤ x ≤ 10⁹; 1 ≤ pᵢ ≤ x.

**Example** (official).
```
Input:            Output:
4 10              3
7 2 3 9
```
(The optimal pairing: {9} alone — it fits with nobody (9+2 = 11, 9+3
= 12, 9+7 = 16 all exceed 10); {2, 7} together — 9 ≤ 10; {3} alone.
Three gondolas. The lower bound: total weight 21, each gondola holds
at most 10, so ⌈21/10⌉ = 3 is optimal.)

**Solution.** Converging two pointers on the sorted weights. The
heaviest remaining child rides; the lightest remaining child joins it
if the pair fits, otherwise the lightest rides alone (it fits alone
because pᵢ ≤ x is guaranteed). Formally: in an optimal pairing, the
heaviest child h is either alone or paired with some c; replacing c
with the lightest remaining child ℓ keeps feasibility (ℓ ≤ c, so
ℓ + h ≤ c + h ≤ x) and cannot increase the gondola count — the
exchange argument that licenses the walk.

```cpp
sort(p.begin(), p.end());
int l = 0, r = n - 1, gondolas = 0;
while (l <= r) {
    ++gondolas;                            // the heaviest rides
    if (l < r && p[l] + p[r] <= x) ++l;    // the lightest joins iff it fits
    --r;
}
```

O(n log n) for the sort, O(n) for the walk. Note the loop invariant:
`l <= r` (not `<`) — a single remaining child still needs a gondola,
and the `l < r` guard inside prevents the last child from being "paired
with itself". The stress script checks 300 random instances (n ≤ 8)
against a recursive pairing oracle that tries every way the heaviest
child can be paired. Fixtures: the official example, one child heavier
than everything (rides alone), and six children of weight 2 with x = 4
(every pair fits → three gondolas).

#### Problem P10.2 — Subarray Sums I 🟢

> Source: [CSES 1660](https://cses.fi/problemset/task/1660) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch10_patterns/p10_2_subarray_sums_i.cpp`.

**Definition.** Count the subarrays (contiguous, non-empty) of an array
of **positive** integers whose sum equals x.

**Input.** First line: n and x. Second line: n integers a₁…aₙ.
**Output.** One integer: the number of such subarrays.
**Constraints.** 1 ≤ n ≤ 2·10⁵; 1 ≤ x, aᵢ ≤ 10⁹.

**Example** (official).
```
Input:            Output:
5 7               3
2 4 1 2 7
```
(The three: [2, 4, 1], [7], and [4, 1, 2].)

**Solution.** The window of §10.2.1 in its purest form. All values are
positive, so the window sum is monotone in both ends: extend right to
grow it, shrink left to cut it. Sweep r; on overshoot, advance l until
the sum is ≤ x; count a hit when the sum equals x exactly.

```cpp
long long sum = 0;
int l = 0;
long long count = 0;
for (int r = 0; r < n; ++r) {
    sum += a[r];
    while (sum > x && l <= r) { sum -= a[l]; ++l; }
    if (sum == x) ++count;
}
```

Two details carry the proof. First, the shrink loop's guard `l <= r`:
an element can exceed x (aᵢ and x are independent in the constraints),
in which case any window containing it overshoots; the shrink loop
empties the window to the empty state (l = r + 1, sum = 0), the guard
stops it from running off the array, and the empty window correctly
fails `sum == x` (x ≥ 1). Second, why no window is missed: when l
advanced past index v, it was because [v..r] overshot x; since all
values are positive, every window starting before v and ending at r
contains [v..r] and therefore also overshoots. The sweep is exact.
O(n) total — each index is added once and removed at most once.

The stress script checks 300 random instances against an O(n²)
window-sum oracle. Fixtures: the official example, an unreachable
target (→ 0), and a case where only a single element hits the target.
**Precondition check, spoken aloud:** positive values ✓ (the statement
says so), contiguous ✓, target fixed ✓. If the statement had allowed
negatives, this pattern is dead on arrival — go to P10.4.

#### Problem P10.3 — Playlist 🟡

> Source: [CSES 1141](https://cses.fi/problemset/task/1141) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch10_patterns/p10_3_playlist.cpp`.

**Definition.** Given the ids of n songs in playlist order, find the
length of the longest consecutive run of songs with all-distinct ids.

**Input.** First line: n. Second line: n integers k₁…kₙ (ids).
**Output.** One integer: the length of the longest such run.
**Constraints.** 1 ≤ n ≤ 2·10⁵; 1 ≤ kᵢ ≤ 10⁹.

**Example** (official).
```
Input:            Output:
8                 5
1 2 1 3 2 7 4 2
```
(The winning run is songs 3–7: ids 1, 3, 2, 7, 4 — all distinct,
length 5. Every other length-5 window contains a duplicate.)

**Solution.** The sliding window of §10.2.3 with a frequency map as
the validity test. The window is valid iff no id appears twice; adding
k[r] can only break validity, and it breaks it by exactly one
duplicate, so the shrink loop runs until that duplicate leaves the
window:

```cpp
unordered_map<int, int> freq;
int l = 0, best = 0;
for (int r = 0; r < n; ++r) {
    ++freq[k[r]];
    while (freq[k[r]] > 1) { --freq[k[l]]; ++l; }
    best = max(best, r - l + 1);
}
```

Why shrink on `freq[k[r]] > 1` and not on some global "any duplicate"
test: the *only* possible violation after adding k[r] is a second
copy of k[r] (the window was valid before the add, and all other
counts are unchanged). Testing the new element's count alone is both
correct and O(1) per step. The maximal valid window ending at r is
exactly [l..r] after the shrink, by the downward-closure theorem —
and since validity here is "distinct ids", every subwindow of a valid
window is valid ✓.

O(n) with a hash map; ids up to 10⁹ rule out array indexing (that
would be coordinate compression's job, §10.7, if the id space were
smaller — here a map is the right tool). `freq.reserve(2n)` keeps the
map from rehashing mid-sweep. The stress script checks 300 random
instances (ids from a pool of 4, so duplicates are dense) against an
O(n²) all-distinct-window oracle. Fixtures: the official example, all
five songs the same id (→ 1), and all-distinct ids (→ n).

### 10.2.4 The family's failure modes

Three ways this family breaks, all worth drill time:

1. **Negatives in a sum window.** Monotonicity gone; the sweep skips
   valid windows. CSES 1661 (§10.3) is the corrected version.
2. **Maximizing something non-monotone.** "Longest window with sum
   exactly x" is fine with positives (P10.2); "longest window with sum
   at least x" is fine too (OP 10.2); but "longest window whose sum is
   closest to x from *above*" with positives can need both a
   shrink-on-valid and a keep-extending phase — the window template
   still works, but you must decide *which* direction shrinking helps
   and prove it. If you cannot state the monotonicity in one sentence,
   do not write the loop.
3. **Two pointers on an unsorted array for a pair problem.** Converging
   pointers require sortedness (or a value-domain argument). "Find two
   elements summing to x in an unsorted array" is a hash-map problem,
   not a two-pointer problem — sort first if you must, but notice that
   you paid n log n for the privilege.

---

## 10.3 Prefix sums & cumulative tricks 🟡

The prefix-sum trick is the oldest move in competitive programming, and
this chapter's version is the one that solves *counting* problems: the
identity

```
sum(i..j) = P[j+1] - P[i]        where P[k] = a[0] + ... + a[k-1], P[0] = 0
```

turns "is there a subarray with sum x?" into "are there two prefix
values differing by x?" — a *pair* question, and pair questions are
where hash maps and sorted arrays live. Once you see subarray sums as
differences of prefixes, a whole family of problems opens: count them
(P10.4), decide them, find extremes of them, count those divisible by
n, count those equal to zero… all the same identity with a different
join.

### 10.3.1 The counting idiom

To count subarrays with sum exactly x, sweep the right end j and, for
each, ask: how many earlier prefixes i satisfy P[i] = P[j+1] − x? A
hash map from prefix value to how many times it occurred answers that
in O(1). The complete algorithm is twelve lines, and two details make
or break it:

- **Seed the map with `seen[0] = 1`.** The empty prefix sums to 0;
  without the seed, subarrays starting at index 0 are silently
  dropped.
- **Query before insert.** When processing prefix j, only prefixes
  i ≤ j are legal partners; inserting after querying enforces that
  automatically and prevents counting i = j (the empty subarray).

### 10.3.2 Cumulative tricks beyond subarrays

The same "precompute the aggregate once, answer each position in O(1)"
shape covers equilibrium points (OP 10.3: left sum vs right sum, with
`right = total − left − a[i]`), running occupancy (P10.5, below), and
the whole difference-array family (apply O(1) range updates, read off
the prefix at the end). The recognition trigger is the same every
time: **the answer at position i depends on everything before or
after i, and the dependence is additive.** When you see it, precompute
the aggregate; never re-sum inside a loop.

#### Problem P10.4 — Subarray Sums II 🟡

> Source: [CSES 1661](https://cses.fi/problemset/task/1661) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch10_patterns/p10_4_subarray_sums_ii.cpp`.

**Definition.** Count the subarrays of an array of integers (negative
values allowed) whose sum equals x.

**Input.** First line: n and x. Second line: n integers a₁…aₙ.
**Output.** One integer: the number of such subarrays.
**Constraints.** 1 ≤ n ≤ 2·10⁵; −10⁹ ≤ x, aᵢ ≤ 10⁹.

**Example** (official).
```
Input:            Output:
5 7               2
2 -1 3 5 -2
```
(The two subarrays summing to 7: [−1, 3, 5] and the whole array
[2, −1, 3, 5, −2] = 7. The solution's prefix walk below verifies
both.)

**Solution.** The window of §10.2 is dead on arrival — negatives kill
window monotonicity (§10.2.1) — so this is the prefix-counting idiom
of §10.3.1:

```cpp
unordered_map<long long, long long> seen;
seen.reserve(n * 2);
seen[0] = 1;                              // the empty prefix
long long pref = 0, count = 0;
for (int i = 0; i < n; ++i) {
    long long a; cin >> a;
    pref += a;
    auto it = seen.find(pref - x);        // earlier prefixes equal to pref - x
    if (it != seen.end()) count += it->second;
    ++seen[pref];
}
```

O(n) expected time. Prefix values range over ±2·10¹⁴ (n · max|aᵢ|),
so the map is keyed by `long long` — an `int` key would wrap and count
garbage. The stress script checks 300 random instances (n ≤ 9, mixed
signs) against an O(n²) window enumerator. Fixtures: the official
example, and a target-0 case ([1, −1, 0] → 3: the subarrays [1, −1],
[1, −1, 0], and [0]).

The example's arithmetic, walked through: P = [0, 2, 1, 4, 9, 7]. For
each prefix P[j], we need an earlier P[i] = P[j] − 7: P[4] = 9 needs
P[i] = 2 → i = 1 ✓ (subarray a[1..3] = [−1, 3, 5] = 7); P[5] = 7 needs
P[i] = 0 → i = 0 ✓ (subarray a[0..4] = the whole array = 7). Two
hits — matching the official output, and the same two subarrays the
example paragraph names.

#### Problem P10.5 — Restaurant Customers 🟡

> Source: [CSES 1619](https://cses.fi/problemset/task/1619) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch10_patterns/p10_5_restaurant_customers.cpp`.

**Definition.** n customers each arrive at time aᵢ and leave at time
bᵢ. What is the maximum number of customers present simultaneously?

**Input.** First line: n. Next n lines: aᵢ and bᵢ.
**Output.** One integer: the maximum simultaneous occupancy.
**Constraints.** 1 ≤ n ≤ 2·10⁵; 1 ≤ aᵢ < bᵢ ≤ 10⁹; **all times are
distinct** (the statement guarantees it).

**Example** (official).
```
Input:            Output:
3                 2
5 8
2 4
3 9
```
(At time 3.5 two customers are inside: the one here from 2–4 and the
one from 3–9.)

**Solution.** The event sweep — the cumulative trick of §10.3.2 with
the aggregate being "people inside". Turn each stay into two events:
+1 at arrival, −1 at departure. Sort all 2n events by time and sweep a
running counter, tracking its maximum. The counter is exactly the
occupancy between events, and the maximum is attained at some arrival
(occupancy only rises there), so sweeping arrivals suffices.

```cpp
vector<pair<long long, int>> events;      // (time, delta)
for each stay (a, b):  events.push_back({a, +1});  events.push_back({b, -1});
sort(events.begin(), events.end(), [](const auto& u, const auto& v) {
    if (u.first != v.first) return u.first < v.first;
    return u.second > v.second;           // arrivals before leaves on ties
});
int cur = 0, best = 0;
for (auto [t, d] : events) { cur += d; best = max(best, cur); }
```

O(n log n). The tie-break (arrivals first) is defensive: the statement
guarantees all times distinct, so ties never occur — but writing the
convention down costs one comparator line and removes a whole family
of "what if" doubts. (Some versions of this problem allow equal times;
the arrival-first convention then counts a customer leaving at t and
another arriving at t as momentarily overlapping, which is the
standard reading. If a judge ever states "a customer leaving at time t
freees the seat for one arriving at t", flip the comparator — and say
so in a comment.) The stress script checks 300 random instances
(distinct times by construction) against an oracle that counts
occupancy at every arrival instant directly. Fixtures: the official
example, a nested stay (1–10 containing 2–3 → 2), and back-to-back
stays (1–4, 5–9 → 1).

### 10.3.3 Variants of the idiom: what a bucket stores

The counting idiom of §10.3.1 has exactly one degree of freedom:
**what each bucket stores.** The grouping, the sweep, the `seen[0] = 1`
seed, and the query-before-insert order never change — only the payload
does, and the payload is chosen by the question:

| Question about subarrays | Payload per bucket | Behavior |
|---|---|---|
| how many exist | count `cnt[r]` | grows with every member — each new prefix pairs with all earlier ones |
| the longest one | first-occurrence index `first[r]` | frozen at first arrival — later starts are strictly dominated |
| all pairs, or the best difference inside a bucket | the members themselves | every prefix lands in exactly one bucket, so still O(n) total |
| the winner itself, not just its size | (min value, the index that achieved it) | value and index written in lockstep — a hit yields sum, l, r at once |

The count variant never materializes a bucket. The map holds
`residue → how many prefixes so far`, and that is sufficient because
the number of pairs inside a bucket depends only on its size: a bucket
ending with m members holds C(m,2) = m(m−1)/2 pairs, which the sweep
accumulates as 0 + 1 + 2 + … + (m−1) — each arrival contributes the
number of members already waiting. Membership is ephemeral: every
prefix is looked at once, adds +1 to its bucket's counter, and is
forgotten. In technical language, `cnt[r]` is a sufficient statistic
for the question asked — storing members would be paying for
information the question cannot use.

The "longest" variant swaps the payload to the first-occurrence index,
and two facts make a single integer enough. **Later starts are
dominated:** fix a bucket whose members sit at prefix indices
m₁ < m₂ < …; for any future endpoint j of the same residue, the
candidate from m₁ is longest (same end, earliest start), so m₂, m₃ …
can never win — they are *used* when they arrive but never *stored
over* the first. **The last member needs no storage:** every candidate
is evaluated at the moment its right endpoint arrives; at that moment
one endpoint is the present (the loop variable j) and the other is the
past (`first[r]` — the one thing the present cannot recompute). The
bucket's last member is, by definition, a step whose residue is r, and
the sweep visits every position exactly once — so the bucket's maximum
is caught automatically, when it arrives as "now." (Answering only
*after* the sweep would require storing `last[r]` as well and computing
`last[r] − first[r]`; during the sweep, the timing collapses one
endpoint into the loop variable. The fatal move is overwriting
`first[r]` with a later arrival — that reports end − late_start.)

Two corollaries are worth saying out loud, because both surprise the
first time. **Nothing is invalidated:** the sweep never extends a
subarray it has found — candidates are frozen at birth, and a new
element only adds candidates. Sliding-window logic mutates one window
and extension can invalidate it (that is why windows need monotonicity,
§10.2.1); this idiom mutates nothing, so negative values are harmless.
**The present consults only its own bucket:** the lookup key is
computed from the present prefix's residue, so pairing across residues
is impossible by construction — a step whose residue is not r
contributes nothing to bucket r, correctly, because such a pair's sum
would not be divisible by k. Completeness in one breath: every valid
subarray is proposed exactly once — at its right endpoint, through the
bucket of that endpoint's residue — and no invalid pairing is ever
proposed.

**Worked example.** a = [3, 2, 5, 1], k = 5. Prefixes P = [0, 3, 5,
10, 11]; residues mod 5 are [0, 3, 0, 0, 1]:

| j | a[j−1] | P[j] | residue | bucket action |
|---|---|---|---|---|
| 0 | — | 0 | 0 | seed: `first[0] = 0` |
| 1 | 3 | 3 | 3 | new bucket: `first[3] = 1` |
| 2 | 2 | 5 | 0 | hit → best = 2 − 0 = 2 → `[3, 2]`, sum 5 |
| 3 | 5 | 10 | 0 | hit → best = 3 − 0 = 3 → `[3, 2, 5]`, sum 10 |
| 4 | 1 | 11 | 1 | new bucket: `first[1] = 4` — bucket 0 is *not* consulted: 11 mod 5 = 1, not 0, so no subarray ending here can be divisible |

Longest = 3, the subarray `[3, 2, 5]`. The counting variant on the same
input: bucket 0 holds three prefixes (P[0], P[2], P[3]) → C(3,2) = 3
pairs → answer 3 (`[3, 2]`, `[3, 2, 5]`, `[5]`). Both answers are 3 —
a coincidence of this input, not a rule: two questions, two payloads.
And the seed is load-bearing here too: drop `first[0] = 0` and the
length-3 answer vanishes (its start *is* the empty prefix), collapsing
the output to 1.

```cpp
// Longest subarray with sum divisible by k — §10.3.1's idiom with the
// payload changed to the first-occurrence index. O(n) expected.
unordered_map<long long, int> firstIdx;
firstIdx[0] = 0;                            // P[0] = 0: the empty prefix, index 0
long long pref = 0, best = 0;
for (int j = 1; j <= n; ++j) {              // pref = P[j] after the add
    pref += a[j - 1];
    long long r = ((pref % k) + k) % k;
    auto it = firstIdx.find(r);
    if (it == firstIdx.end()) firstIdx[r] = j;         // record ONLY the first
    else best = max(best, (long long)j - it->second);  // use, never overwrite
}
```

The `if/else` asymmetry is the whole variant: a repeated residue is
*used* but never *stored over*, which is what keeps the earliest start
alive. §10.8's traps apply unchanged — sign-normalized residues, 64-bit
prefix and answer accumulators — and the seed keeps its job: without
it, every subarray starting at element 0 is lost. Verified against an
O(n²) rescan on 300 random instances in two regimes (dense small k,
and large values with k up to 10⁹), plus the all-zeros and
negative-residue cases; the worked example's two answers were hand-
traced and machine-checked. OP 10.10 poses this variant as an
exercise, OP 10.11 works the table's third row — the running-minimum
payload for the best difference inside a bucket — and OP 10.13 the
table's fourth row: the same minimum carrying the index that achieved
it, so a hit yields the winning subarray itself.

### 10.3.4 The family's failure modes

1. **Forgetting the `seen[0] = 1` seed.** Every subarray starting at
   index 0 vanishes from the count. The official example of P10.4
   exposes it — its second hit (the whole array, sum 7) starts at
   index 0 — dropping the answer from 2 to 1; the zero-target fixture
   exposes it too.
2. **Query-after-insert.** The query must see only *earlier* prefixes,
   so insert happens after querying. Insert first and, when x = 0, the
   query finds the prefix you just inserted — counting the empty
   subarray (i = j is not a subarray). Order is part of the algorithm.
3. **int overflow in prefixes.** n = 2·10⁵ values of 10⁹ sum to
   2·10¹⁴ — beyond `int` by five orders of magnitude. Prefix sums,
   pair sums, and subset sums in this chapter are `long long` or they
   are wrong.
4. **Sweeping without sorting.** The event sweep's correctness is
   "process events in time order"; if the events arrive in input order,
   the counter is meaningless. Sort is not optional.

---

## 10.4 Greedy patterns & when they're valid 🟡

A greedy algorithm is a sequence of choices, each locally best, with
no backtracking. The question that decides whether it is *correct* is
always the same: **can every locally best choice be swapped into an
optimal solution without losing optimality?** When yes — via an
*exchange argument* — the greedy is provably correct; when no, no
amount of experimenting will save it, and only a counterexample will
tell you so. Chapter 11 is devoted to building these arguments
formally; this section installs the two greedy shapes that cover most
contest intervals, plus the validity checklist.

### 10.4.1 Shape one: earliest finish (activity selection)

To select as many non-overlapping intervals as possible, sort by end
time and take every interval that starts at or after the last chosen
end. The exchange argument: in any optimal solution, the first-selected
interval can be replaced by the interval ending earliest among those
compatible with the rest, without decreasing the count (it ends no
later, so it conflicts with no more of the future). Iterate. The
greedy's picks are then a subset of some optimal solution of the same
size — hence optimal.

### 10.4.2 Shape two: extreme matching on sorted lists

To match two sorted lists under a window condition (each applicant
accepts apartment sizes within k of their desire), sort both and walk:
if the current apartment is too small for the current applicant
(bⱼ < aᵢ − k), it is too small for every later applicant too (their
desires only grow), so discard the apartment; if it is too big
(bⱼ > aᵢ + k), the current applicant fits none of the remaining
apartments (all are ≥ bⱼ), so discard the applicant; otherwise match
and consume both. Every skip discards something provably unusable;
the walk is maximum matching in O(n + m) after sorting.

### 10.4.3 The validity checklist

Before committing to a greedy in a contest, run three checks:

1. **Can you state the exchange?** One sentence: "take any optimal
   solution; its first choice can be swapped for the greedy's because
   ___." If the blank will not fill, the greedy is probably wrong.
2. **Does the choice interact with the future?** Greedy fails when
   taking the locally best option constrains later options in a
   non-uniform way (this is where DP takes over — Chapter 8's whole
   territory). Interval selection by *end* time works because ending
   earlier only frees the future; selection by *start* time or by
   *duration* does not — try to break those with a nested-interval
   counterexample and you will.
3. **Hunt your own counterexample first.** Before coding, spend two
   minutes on the adversarial shapes: all intervals nested; all
   identical; one huge + many tiny; ties everywhere. If the greedy
   survives those by hand, confidence is high; if one kills it, you
   saved an implementation.

#### Problem P10.6 — Movie Festival 🟢

> Source: [CSES 1629](https://cses.fi/problemset/task/1629) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch10_patterns/p10_6_movie_festival.cpp`.

**Definition.** n movies with start and end times; watch as many
entirely as possible (a movie watched from its start to its end; the
next may start at the same instant the previous ended).

**Input.** First line: n. Next n lines: aᵢ and bᵢ (start, end).
**Output.** One integer: the maximum number of movies.
**Constraints.** 1 ≤ n ≤ 2·10⁵; 1 ≤ aᵢ < bᵢ ≤ 10⁹.

**Example** (official).
```
Input:            Output:
3                 2
3 5
4 9
5 8
```
(Watch [3, 5] then [5, 8]: the second starts exactly when the first
ends — allowed.)

**Solution.** Shape one, §10.4.1, verbatim: sort by end time, take
every movie starting at or after the last chosen end.

```cpp
sort(movies.begin(), movies.end(), [](const auto& u, const auto& v) {
    if (u.second != v.second) return u.second < v.second;
    return u.first < v.first;
});
int count = 0;
long long last_end = -1;                  // times are >= 1, so -1 is safe
for (auto [s, e] : movies)
    if (s >= last_end) { ++count; last_end = e; }
```

The exchange argument in one sentence: *in an optimal schedule, the
first movie watched can be replaced by the movie ending earliest —
it ends no later, so everything compatible after it stays compatible.*
Note the sort key: **end time, not start time, not duration.** Sorting
by start time fails on nested intervals (the short movie inside a long
one gets skipped forever); sorting by duration fails on a classic
counterexample (a long movie that blocks three short ones). The
sentinel `last_end = -1` is safe because times are ≥ 1; a cleaner
variant uses `last_end = 0` with the same guarantee, or an explicit
first-iteration flag. O(n log n).

The stress script checks 300 random instances (n ≤ 6, small times)
against a brute force that tries every subset in every ordering.
Fixtures: the official example, a nested case ([1, 100] blocking [2, 3]
and [4, 5] → 2, the answer is the two short movies, not the long
one), and a touching chain (1–2, 2–3, 3–4, 4–5 → 4, exercising the
`>=` boundary).

#### Problem P10.7 — Apartments 🟡

> Source: [CSES 1084](https://cses.fi/problemset/task/1084) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch10_patterns/p10_7_apartments.cpp`.

**Definition.** n applicants with desired sizes aᵢ, m apartments with
sizes bⱼ, tolerance k. An applicant accepts an apartment of size in
[aᵢ − k, aᵢ + k]. Maximize the number of matched pairs.

**Input.** First line: n, m, k. Second line: the aᵢ. Third line: the
bⱼ.
**Output.** One integer: the maximum number of matches.
**Constraints.** 1 ≤ n, m ≤ 2·10⁵; 0 ≤ k ≤ 10⁹; 1 ≤ aᵢ, bⱼ ≤ 10⁹.

**Example** (official).
```
Input:            Output:
4 3 5             2
60 45 80 60
30 60 75
```
(Sorted desires 45, 60, 60, 80 vs sorted sizes 30, 60, 75, k = 5:
size 30 is below every window floor (45 needs ≥ 40) — discarded;
60 matches one of the two applicants who desired 60; 75 lands in the
window of the applicant with desire 80 ([75, 85]) — the second match.
Two.)

**Solution.** Shape two, §10.4.2: sort both lists and walk with three
decisions:

```cpp
sort(a.begin(), a.end());
sort(b.begin(), b.end());
int i = 0, j = 0, matched = 0;
while (i < n && j < m) {
    if (b[j] < a[i] - k)      ++j;   // too small for i — and for every
                                     // later applicant (desires only grow)
    else if (b[j] > a[i] + k) ++i;   // too big for i — and every remaining
                                     // apartment is >= b[j], so i fits none
    else { ++matched; ++i; ++j; }    // match; consume both
}
```

Each skip is justified by monotonicity, and the two justifications are
not symmetric — state them separately:

- **bⱼ < aᵢ − k (apartment too small): discard the apartment.** Both
  lists are sorted and the current applicant has the smallest remaining
  desire, so every later applicant desires ≥ aᵢ and their window
  floors are ≥ aᵢ − k > bⱼ. No remaining applicant can ever use this
  apartment; skipping it loses nothing.
- **bⱼ > aᵢ + k (apartment too big): discard the applicant.** The
  remaining apartments are bⱼ…bₘ₋₁, all ≥ bⱼ > aᵢ + k, so this
  applicant fits *none* of them; skipping them loses nothing. (Note
  what this is **not**: it is not "later applicants can't use it" —
  they can, and the walk will find that out when it reaches them.)
- **Otherwise: match.** bⱼ is in the current applicant's window;
  consuming both is forced — the smallest remaining applicant taking
  the smallest remaining apartment that fits can only help the rest
  (the standard exchange for interval matching).

Every step discards or consumes something provably unneeded, so the
walk ends with a maximum matching. O(n log n + m log m).

The stress script checks 300 random instances (n, m ≤ 5) against a
permutation brute force over all injective assignments. Fixtures: the
official example, an empty-window case (k = 0, no exact match → 0),
and an everything-fits case (k = 100 → min(n, m) matches).

### 10.4.4 The family's failure modes

1. **Sorting by the wrong key.** End time for selection; right endpoint
   for stabbing (OP 10.4); smallest-first for matching. Each key has a
   one-line exchange argument; pick the key whose argument you can
   state.
2. **Greedy where DP is required.** "Minimum arrows" (OP 10.4) is
   greedy-able because intervals are 1-dimensional and the exchange
   works; "minimum points stabbing intervals *with weights*" is not —
   that is where the greedy dies and Chapter 8's DP (or LP duality)
   takes over. The checklist item "does the choice interact with the
   future non-uniformly?" is the detector.
3. **Tie-break amnesia.** When times can be equal, the comparator must
   encode the convention (arrival before departure; end-then-start).
   CSES 1619's distinct-times guarantee removes the issue there, but
   the habit of writing the convention down is what saves you on the
   next problem that lacks the guarantee.

---

## 10.5 Divide & conquer, and meet in the middle 🔴

Divide and conquer — split, solve the parts, merge — is a whole
chapter's worth of technique (mergesort, quickselect, segment trees).
This section covers the one divide-and-conquer pattern that deserves
recognition-on-sight status in contests: **meet in the middle**, the
standard answer to subset problems whose n is too big for 2ⁿ but small
enough for 2^(n/2).

### 10.5.1 The budget argument, done properly

Suppose the problem is "choose a subset of n numbers with a given
property" — sums to x, closest to x, at least half the total, whatever.
The brute force enumerates 2ⁿ subsets:

- n = 20: 2²⁰ ≈ 10⁶ — fine, enumerate directly (P10.10's habitat).
- n = 40: 2⁴⁰ ≈ 1.1·10¹² — dead, at 1.00 s and ~10⁸ ops/s that is
  three hours.
- But split the array in half: each half has 20 elements, 2²⁰ ≈ 10⁶
  subset sums each. Two enumerations of a million, one sort of a
  million, a million binary searches: ≈ 4·10⁷ operations —
  comfortable.

The trick's whole content is the observation that **a full solution
decomposes into independent half-solutions, and the two halves can be
joined by searching** rather than enumerated jointly. For subset sums
the join condition is arithmetic: half A contributes s, half B
contributes x − s. So: enumerate all subset sums of each half; sort
one half's list; for each sum of the other, binary-search its
complement. The pattern generalizes to any property where "the two
halves' contributions combine via a searchable relation" — sums,
differences, "at least", "closest to".

### 10.5.2 The subset-sum recurrence, O(1) per mask

Enumerating 2²⁰ sums by re-summing each mask from scratch would be
2²⁰ · 20 ≈ 2·10⁷ — still fine, but there is a cleaner recurrence.
Order masks by their **lowest set bit**:

```cpp
// all subset sums of a[lo..hi), into out[0 .. 2^(hi-lo) - 1]
out.resize(1 << cnt);
out[0] = 0;
for (int mask = 1; mask < (1 << cnt); ++mask) {
    int bit = __builtin_ctz(mask);            // lowest set bit
    out[mask] = out[mask ^ (1 << bit)] + a[lo + bit];
}
```

`mask ^ (1 << bit)` is strictly smaller than mask, so its sum is
already computed; adding one element gives this mask's sum in O(1).
Total: one pass, no inner loop. (`__builtin_ctz` is the GCC/Clang
count-trailing-zeros; the portable fallback is a loop or
`std::countl_zero` from C++20.) This recurrence is worth memorizing —
it is the same one Chapter 8's bitmask DP uses, and it is the engine
under every "enumerate the subsets" program in this book.

#### Problem P10.8 — Meet in the Middle 🔴

> Source: [CSES 1628](https://cses.fi/problemset/task/1628) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch10_patterns/p10_8_meet_in_the_middle.cpp`.

**Definition.** Count the subsets of n numbers whose sum equals x.

**Input.** First line: n and x. Second line: n integers t₁…tₙ.
**Output.** One integer: the number of subsets summing to x.
**Constraints.** 1 ≤ n ≤ 40; 1 ≤ x ≤ 10⁹; 1 ≤ tᵢ ≤ 10⁹.

**Example** (official).
```
Input:            Output:
4 5               3
1 2 3 2
```
(The three subsets: {2, 3} using the **first** 2, {2, 3} using the
**second** 2, and {1, 2, 2}. CSES counts subsets by *position*, not by
value — the two copies of 2 make the first two listed subsets
distinct objects.)

**Solution.** The pattern of §10.5.1 in counting form:

```cpp
int half = n / 2;
vector<long long> left, right;
subset_sums(t, 0, half, left);      // O(1) per mask, §10.5.2
subset_sums(t, half, n, right);
sort(right.begin(), right.end());

long long count = 0;
for (long long s : left) {
    long long need = x - s;
    auto lo = lower_bound(right.begin(), right.end(), need);
    auto hi = upper_bound(right.begin(), right.end(), need);
    count += hi - lo;               // multiplicities counted, not just existence
}
```

Three details:

- **Count, don't just test.** The join is `count += hi - lo` — every
  matching pair (left sum, right sum) is one subset, and duplicate
  sums represent different subsets. A `binary_search` that returns a
  boolean would answer the *decision* version (ref_meet_in_the_middle)
  and undercount here.
- **The empty subset counts.** left and right both contain sum 0 (the
  empty half), so x = 0 is answered "1" — correct for all-positive
  inputs, and the fixture exercises it.
- **Overflow.** Half-sums reach 20 · 10⁹ = 2·10¹⁰ — beyond `int`.
  Everything sum-shaped in this section is `long long`.

O(2^(n/2) · n/2) time, O(2^(n/2)) memory (two million `long long`s ≈
16 MB per half — within the 512 MB limit; at n = 40 this is the
binding resource, not time).

Verification by exhaustive enumeration — the same oracle the stress
script runs on 300 random instances. The 16 subsets of [1, 2, 3, 2],
with sums: 0, 1, 2, 3, 3, 4, **5**, 6, 2, 3, 4, **5**, **5**, 6, 7, 8.
Exactly three fives: {2, 3} with the first copy of 2, {2, 3} with the
second copy, and {1, 2, 2} — matching the official output. Note again
that CSES counts subsets by position: the two "{2, 3}" subsets are
distinct because they use different array cells.

The stress script checks 300 random instances (n ≤ 12, small values so
collisions are dense) against a full 2ⁿ enumeration. Fixtures: the
official example, an unreachable target (→ 0), and x = 0 (→ 1, the
empty subset).

### 10.5.3 The same pattern, optimized: OP 10.6

Closest Subset Sum (§10.9) keeps the split-and-enumerate but swaps the
join: instead of counting exact complements, binary-search the
*nearest* right-sum to x − s and check both neighbors. Decision →
count → optimize: three flavors of one pattern, and the closest
flavor is the one contests actually ask for. The reference
implementation `ref_meet_in_the_middle.cpp` is the decision flavor
(YES/NO via `binary_search`) — the simplest of the three, and the
template underneath the other two.

### 10.5.4 When the pattern does NOT apply

- **No decomposable join.** "Maximum independent set in a general
  graph" has no half-split join condition; MITM does not extend.
- **n > 45.** n = 45 already means ~2²² ≈ 4·10⁶ sums per half plus a
  four-million-element sort; n = 50 gives 2²⁵ ≈ 3·10⁷ per half —
  borderline at best under a 1.00 s limit. When the constraint says
  n ≤ 60, the intended solution is usually DP over values or
  something else entirely.
- **Negative numbers with "closest to x".** The pattern still works
  (sums are still computable per half), but the *bounds* for pruning
  weaken; prune with per-half min/max sums before searching.

---

## 10.6 Bit manipulation 🟡

Bit tricks come in three contest flavors, and the recognition trigger
for each is one word in the statement:

1. **"XOR of a subarray/range"** → prefix-XOR array + (usually) a
   binary trie. P10.9.
2. **"XOR of a chosen subset"** → linear basis over GF(2). OP 10.7.
3. **"enumerate subsets" with n ≤ 20-ish** → bitmask loops, the
   §10.5.2 recurrence. P10.10.

A fourth flavor — masks *as DP states* — is Chapter 8 §8.7's territory
(Elevator Rides), and the two chapters rhyme: there, the mask records
"which items are done"; here, the mask IS the item set being scored.

### 10.6.1 XOR facts worth having cold

- x ⊕ x = 0; x ⊕ 0 = x; ⊕ is associative and commutative.
- a ⊕ b = (a | b) & ~(a & b) — the bit-level definition, useful when
  proving things about carries (XOR addition = addition without
  carry).
- **Prefix-XOR identity**: xor(i..j) = P[j+1] ⊕ P[i], where P is the
  prefix-XOR array with P[0] = 0. This is §10.3's difference identity
  with + replaced by ⊕ — and because ⊕ is its own inverse and is
  symmetric, the "earlier index" bookkeeping that prefix *sums* need
  (i < j) disappears for prefix *XORs*: maximizing xor(i..j) over all
  i ≤ j is the same as maximizing P[u] ⊕ P[v] over all unordered pairs
  of prefix values. That symmetry is the whole trick of P10.9.

#### Problem P10.9 — Maximum Xor Subarray 🟡

> Source: [CSES 1655](https://cses.fi/problemset/task/1655) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch10_patterns/p10_9_maximum_xor_subarray.cpp`.

**Definition.** Find the maximum XOR of any contiguous subarray.

**Input.** First line: n. Second line: n integers x₁…xₙ.
**Output.** One integer: the maximum subarray XOR.
**Constraints.** 1 ≤ n ≤ 2·10⁵; 0 ≤ xᵢ ≤ 10⁹.

**Example** (official).
```
Input:            Output:
4                 13
5 1 5 9
```
(The subarray [1, 5, 9]: 1 ⊕ 5 = 4, 4 ⊕ 9 = 13. The closest
competitor is [5, 9] = 12; the single element 9 and the whole array
(5 ⊕ 1 ⊕ 5 ⊕ 9 = 8) come after.)

**Solution.** Prefix XORs plus a binary trie — the reference
implementation `ref_binary_trie.cpp` is the trie in isolation (build
once, answer q max-XOR queries); P10.9 feeds it prefix values instead
of input values:

```cpp
trie.insert(0);                        // P[0] = 0
long long pref = 0, best = 0;
for (int i = 0; i < n; ++i) {
    cin >> x;  pref ^= x;
    best = max(best, (long long)trie.query_max_xor((int)pref));
    trie.insert((int)pref);
}
```

The trie query walks from the top bit down, at each step preferring
the child whose bit is *opposite* to the query's current bit — taking
that child sets the result's bit to 1, and a 1 in a high bit dominates
every lower bit combined. O(bits) per query, 30 bits for values < 2³⁰
(the constraints cap at 10⁹ < 2³⁰; XOR of two such values is still
< 2³⁰, so `int` never overflows). Total O(n log(max)).

Why insert-then-query ordering matters: when querying P[j], the trie
must contain exactly P[0..j−1] — the *earlier* prefixes — so the pair
(i, j) is oriented correctly. With prefix sums the orientation mattered
for legality (i < j); with prefix XORs the value is symmetric, but the
trie still must not contain P[j] itself when querying it (that would
answer 0 for the empty subarray and could overcount in other
variants). Insert after query, always.

The stress script checks 300 random instances (n ≤ 12, values < 64)
against an O(n²) subarray-XOR scan. Fixtures: the official example,
all-zeros (→ 0), and a single element (→ that element).

### 10.6.2 The linear basis: subsets without enumeration

When the question is "maximum XOR over *any subset*" (not contiguous),
the tool is a **linear basis over GF(2)** — n numbers, at most 30
basis vectors, and every subset-XOR expressible as a combination of
them. Build it by Gaussian elimination: reduce each input against the
basis's leading bits; if it reduces to 0 it was redundant, otherwise it
becomes a new basis vector with its leading bit. Then maximize greedily
from the highest bit down: take a basis vector whenever XORing it in
strictly increases the result.

**OP 10.7 (Maximum XOR Subset)** carries the full statement and sketch
in §10.9. The complexity contrast is the lesson: n = 2·10⁵
subset-XOR maximization is O(n · 30) with the basis, versus 2ⁿ by
enumeration — a factor of 10¹². The basis is "meet in the middle" in
linear algebra's clothing: instead of splitting the *set*, you compress
its *span*.

### 10.6.3 Subset enumeration as the algorithm itself

#### Problem P10.10 — Apple Division 🟡

> Source: [CSES 1623](https://cses.fi/problemset/task/1623) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch10_patterns/p10_10_apple_division.cpp`.

**Definition.** Split n apples into two groups minimizing the
difference of the groups' total weights.

**Input.** First line: n. Second line: n integers p₁…pₙ (weights).
**Output.** One integer: the minimum difference.
**Constraints.** 1 ≤ n ≤ 20; 1 ≤ pᵢ ≤ 10⁹.

**Example** (official).
```
Input:            Output:
5                 1
3 2 7 4 1
```
(Group {2, 3, 4} = 9 vs {1, 7} = 8; difference 1.)

**Solution.** The constraint IS the algorithm: n ≤ 20 means 2²⁰ ≈ 10⁶
subsets, and the budget swallows them. Enumerate every subset by
bitmask; a subset with sum s leaves total − s on the other side, so
the difference is |total − 2s|:

```cpp
long long best = total;                    // empty subset: difference = total
for (int mask = 1; mask < (1 << n); ++mask) {
    long long s = 0;
    for (int i = 0; i < n; ++i)
        if (mask & (1 << i)) s += p[i];
    best = min(best, llabs(total - 2 * s));
}
```

O(2ⁿ · n) = 2·10⁷ — comfortable. Two optimization notes for the
purist: the inner re-summing loop can be replaced by the §10.5.2
lowest-bit recurrence (O(1) per mask), and by the symmetry
s ↔ total − s (a mask and its complement give the same difference)
only half the masks need scoring — neither is necessary at n = 20,
and the straightforward version is what is committed: clarity over
constant factors when the budget allows.

The stress script checks 300 random instances (n ≤ 11) against a full
2ⁿ enumeration. Fixtures: the official example, one apple (difference
= its weight — cannot be split), and two equal apples (→ 0).

### 10.6.4 Seeds of bit DP

The masks in this section are *enumerated*, not *stored as states*.
The moment a problem asks "which items are still available?" as part
of a larger optimization (traveling salesman over ≤ 20 cities,
Elevator Rides, assignment with a small second dimension), the mask
becomes a DP dimension — Chapter 8 §8.7. The recognition trigger is
the same (n ≤ 20-ish, subsets matter); the difference is whether the
mask is scored once (enumerate) or carried through transitions (DP).

---

## 10.7 Coordinate compression & offline processing 🟡

Two moves that share a philosophy: **when the value space is huge but
the number of *relevant* values is small, shrink the space first, then
solve the small problem.**

### 10.7.1 Coordinate compression

The template: collect all values that will ever be indexed (array
elements, query bounds, anything), sort + unique them, and replace each
original value by its index via `lower_bound`. From then on, the
domain is O(n) instead of 10⁹, and array-based structures (counting,
prefix sums over values, Fenwick trees — Chapter 13) become possible.

**OP 10.5 — Range Count Queries** (full statement in §10.9): n values
up to 10⁹, q queries [L, R]: how many values fall in each range?
Compression's purest form: sort the values once; every query is two
binary searches, `upper_bound(R) − lower_bound(L)`. O((n + q) log n).
The committed program is the template in its smallest useful form; the
same skeleton powers rank queries, "count distinct values in a range"
preprocessing, and offline sweeps.

Two compression rules that bite:

- **Compress the queries too.** If the structure is indexed by
  compressed values, the query bounds must be mapped through the same
  compression (and rounded: L maps to the first index ≥ L, R to the
  last index ≤ R — `lower_bound`/`upper_bound` again).
- **Keep duplicates.** `unique` collapses equal values; if the problem
  counts *occurrences*, keep the sorted array with duplicates and
  binary-search it (as OP 10.5 does), or store counts per compressed
  value.

### 10.7.2 Offline processing

The companion move: when the judge does not require answers in
interaction or online order, **reorder the work**. Sort queries by
coordinate and sweep (the event sweep of P10.5 is an offline sweep);
sort operations so that each data structure is touched in a favorable
order; batch queries by the object they concern. The recognition
trigger: "no interactivity required, and the queries share a
coordinate or an object." Offline costs nothing asymptotically in most
cases and unlocks sweeping, divide-and-conquer over time, and
sqrt-decomposition later (Chapter 13).

The chapter's two sweep problems are both offline processing in
disguise: Restaurant Customers sorts 2n events; Maximum Xor Subarray
sorts nothing but processes prefixes in index order, querying a
structure that only grows — the "only grows" property is what makes
the single sweep exact.

---

## 10.8 Chapter pitfalls checklist

The chapter's bugs, in the order they will bite you:

1. **Window on negatives.** Sliding windows need monotone validity;
   negative values kill monotonicity and the sweep silently skips
   valid windows. Trigger check: "are all values positive?" If not,
   go to prefix sums + hash map (P10.4). This is the single most
   common pattern failure in the book's problem corpus.
2. **Unverified expected values.** Two of this chapter's own fixture
   drafts were wrong — one arrow claimed where two were needed, and a
   brute-force oracle that recursed over an interval still containing
   the element it had just paired. Both were caught by second
   derivations (recomputation, and the generator's official-example
   asserts) before commit. Your hand-computed answers deserve the same
   treatment: compute them twice, by different methods, or not at all.
3. **Two-pointer loop bounds.** `while (l <= r)` vs `while (l < r)`
   decides whether the last remaining element gets processed; the
   `l < r` guard inside the loop body prevents pairing an element with
   itself. Off-by-one here is an off-by-one in the answer, not a
   cosmetic bug.
4. **Greedy without a stated exchange.** If you cannot fill the blank
   in "its first choice can be swapped for the greedy's because ___,"
   do not ship the greedy. And when you do have an exchange, check the
   sort key: end time for selection, right endpoint for stabbing —
   start time and duration have one-line counterexamples (§10.4.4).
5. **The `seen[0] = 1` seed and query-before-insert.** Forget the seed
   and every subarray starting at index 0 vanishes; insert before
   query and the empty subarray gets counted (or pairs double-count).
   Both are one-line fixes that change the answer by a handful —
   exactly the kind of failure that survives a glance at the official
   example and dies on the hidden tests.
6. **int overflow in anything sum-shaped.** Prefix sums reach
   2·10¹⁴ (n = 2·10⁵, |aᵢ| = 10⁹); MITM half-sums reach 2·10¹⁰;
   pair counts reach 2·10¹⁰. Every accumulator in this chapter is
   `long long`; so should yours be, by default.
7. **MITM: counting vs deciding.** `count += hi − lo` counts
   multiplicities; `binary_search` answers only existence. The
   official example of P10.8 has duplicate sums — a decision-style
   join returns the wrong count on it. And the empty subset counts:
   x = 0 must answer 1, not 0.
8. **Trie ordering and bit width.** Query before insert (the trie must
   hold exactly the earlier prefixes), and size the bit loop for the
   maximum possible value: 30 bits covers everything < 2³⁰ > 10⁹. A
   31-bit loop on 30-bit values wastes time; a 29-bit loop on values
   near 10⁹ loses the top bit and answers wrong.
9. **Sweeping unsorted events.** The event sweep's correctness is
   "process in time order" — input order is not time order. And write
   the tie convention down (arrivals before departures), even when the
   statement guarantees distinct times: the guarantee can change, and
   the comment is free.
10. **Compression that forgets the queries.** Compressing the array's
    values but not the query bounds (or dropping duplicates when the
    problem counts occurrences) produces answers that are right for
    the fixture and wrong for the hidden tests. Map every endpoint
    through the same `lower_bound`/`upper_bound` pair.

---

## 10.9 Practice problems

### Real problems (cited)

All ten have complete solutions and official-example fixtures in
`code/ch10_patterns/` — run `./run_tests.sh` to see them pass. Solve
them in this order; the sequence is the chapter, and P10.2/P10.4 are a
pair (the precondition exam), while P10.8 is the one that punishes a
decision-style join.

| # | Problem | Source | Tag | Chapter section |
|---|---|---|---|---|
| P10.1 | [Ferris Wheel](https://cses.fi/problemset/task/1090) | CSES 1090 | 🟢 | §10.2 |
| P10.2 | [Subarray Sums I](https://cses.fi/problemset/task/1660) | CSES 1660 | 🟢 | §10.2 |
| P10.3 | [Playlist](https://cses.fi/problemset/task/1141) | CSES 1141 | 🟡 | §10.2 |
| P10.4 | [Subarray Sums II](https://cses.fi/problemset/task/1661) | CSES 1661 | 🟡 | §10.3 |
| P10.5 | [Restaurant Customers](https://cses.fi/problemset/task/1619) | CSES 1619 | 🟡 | §10.3 |
| P10.6 | [Movie Festival](https://cses.fi/problemset/task/1629) | CSES 1629 | 🟢 | §10.4 |
| P10.7 | [Apartments](https://cses.fi/problemset/task/1084) | CSES 1084 | 🟡 | §10.4 |
| P10.8 | [Meet in the Middle](https://cses.fi/problemset/task/1628) | CSES 1628 | 🔴 | §10.5 |
| P10.9 | [Maximum Xor Subarray](https://cses.fi/problemset/task/1655) | CSES 1655 | 🟡 | §10.6 |
| P10.10 | [Apple Division](https://cses.fi/problemset/task/1623) | CSES 1623 | 🟡 | §10.6 |

### Original problems (written for this book)

Every OP below has a complete, tested solution committed beside the
chapter (`op10_1_closest_pair_sum.cpp` … `op10_12_balanced_bits.cpp`,
with fixtures in `tests/` and oracle checks in `stress_tests/`). Every
example below was verified numerically before publication — each one
is a committed fixture, and each solution is cross-checked against an
independent oracle on 300 random instances.

#### OP 10.1 — Closest Pair Sum · two pointers on a sorted array 🟢

**Definition.** Given n ≥ 2 integers and a target t, find the pair
(i < j) whose sum is closest to t, and report the smallest absolute
difference |aᵢ + aⱼ − t|.

**Input.** First line: n and t. Second line: n integers (|aᵢ|, |t| ≤
10⁹).
**Output.** One integer: the minimum |sum − t|.

**Example.**
```
Input:            Output:
4 10              1
8 1 3 6
```
(8+1 = 9 and 3+6 = 9 are both one away from 10; no pair hits it
exactly.)

*Sketch.* Sort, then converge: if the current sum is below t only the
left pointer can raise it, if above only the right can lower it — each
move proves a family of pairs dominated (§10.2.2), and an exact hit
breaks early. O(n log n). Verified against an O(n²) pair scan on 300
random instances with mixed signs; fixtures include the exact-hit case
(10 0 1, target 10 → 0) and a negative-target case (−7 −2 3 4, target
−5 → 1).

#### OP 10.2 — Shortest Run · sliding window on positives 🟢

**Definition.** Given n positive integers and a target s, find the
length of the shortest contiguous subarray whose sum is at least s, or
−1 if none exists.

**Input.** First line: n and s. Second line: n positive integers
(aᵢ ≤ 10⁹, s ≤ 10⁹).
**Output.** One integer: the shortest length, or −1.

**Example.**
```
Input:            Output:
5 7               1
2 4 1 2 7
```
(the single 7; the window [2, 4, 1] also sums to 7 but is longer).

*Sketch.* The minimum-length window of §10.2: expand right, and while
the window meets the target record its length and shrink from the left
looking for a shorter one. The −1 case falls out naturally when the
target is never met. O(n). Verified against an O(n²) window scan on
300 random instances, including targets above the total sum; fixtures:
the example above, [1, 2, 3, 4] target 5 → 2 ([2, 3]), and an
impossible case → −1.

#### OP 10.3 — Equilibrium Indices · prefix against suffix 🟢

**Definition.** An index i (0-based) is an equilibrium point if the sum
of everything left of it equals the sum of everything right of it —
aᵢ itself belongs to neither side. Count the equilibrium indices.

**Input.** First line: n. Second line: n integers (|aᵢ| ≤ 10⁹).
**Output.** One integer: the number of equilibrium indices.

**Example.**
```
Input:            Output:
3                 1
1 -1 0
```
(i = 2: left sum 1 + (−1) = 0, right sum — nothing — 0.)

*Sketch.* One total plus a running left prefix; the right side at i is
`total − left − a[i]`, checked in O(1) per index. O(n). The
off-by-one discipline is the whole problem: a[i] is in neither side,
so the right side subtracts it. Verified against an O(n²) sum oracle
on 300 random signed instances; fixtures include an array with no
equilibrium (1 7 3 6 5 → 0) and the example above.

#### OP 10.4 — Minimum Arrows · greedy interval stabbing 🟡

**Definition.** n intervals [l, r] on a line; shoot arrows at integer
points so that every interval contains at least one arrow. Minimize
the number of arrows.

**Input.** First line: n. Next n lines: l and r (1 ≤ l < r ≤ 10⁹).
**Output.** One integer: the minimum number of arrows.

**Example.**
```
Input:            Output:
3                 2
1 10
2 3
4 5
```
(An arrow at 3 stabs [1, 10] and [2, 3]; [4, 5] needs a second arrow,
at 5. One arrow cannot stab all three — the first draft of this
chapter's fixture claimed it could, and the recomputation caught it.)

*Sketch.* Sort by right endpoint; whenever an interval starts after
the last arrow's position, shoot a new arrow at this interval's right
end — the earliest legal point, by the same exchange argument as
Movie Festival (§10.4.1): any point stabbing the earliest-ending
interval can be moved to that interval's right end without losing
coverage. This is the dual of activity selection: maximum disjoint =
minimum stabbing for interval graphs. O(n log n). Verified against an
endpoint-subset stabbing oracle (try every subset of endpoints — an
optimal stabbing set can be assumed to sit on endpoints) on 300 random
instances; fixtures include the all-disjoint case (three separate
intervals → three arrows).

#### OP 10.5 — Range Count Queries · compression by sorting 🟡

**Definition.** Given n values (each up to 10⁹) and q queries [L, R],
count how many values fall in each range.

**Input.** First line: n and q. Second line: n integers. Next q lines:
L and R (1 ≤ L ≤ R ≤ 10⁹).
**Output.** q lines: one count per query, in order.

**Example.**
```
Input:            Output:
5 2               3
1 3 3 7 10        1
1 3
5 9
```
([1, 3] contains 1, 3, 3 — duplicates counted; [5, 9] contains 7.)

*Sketch.* The value domain is huge but the values are few: sort once,
and every query becomes two binary searches, `upper_bound(R) −
lower_bound(L)`. O((n + q) log n). Duplicates are kept (the sorted
array is not `unique`d — the problem counts occurrences). Verified
against a linear-count oracle on 300 random instances; fixtures
include a query above every value → 0.

#### OP 10.6 — Closest Subset Sum · meet in the middle, optimized 🟡

**Definition.** Given n ≤ 40 positive integers and a target x, find
the subset whose sum is closest to x — the empty subset (sum 0) is
allowed — and report the smallest |sum − x|.

**Input.** First line: n and x. Second line: n positive integers
(total ≤ 4·10¹⁰).
**Output.** One integer: the minimum |subset sum − x|.

**Example.**
```
Input:            Output:
4 5               0
1 2 3 2
```
(1+2+2 = 5 exactly. And for a gap case: 1 2 4 with x = 100 → 93,
since the best subset sum is 7.)

*Sketch.* P10.8's split-and-enumerate with an optimize join: sort the
right half's sums; for each left sum s, binary-search the right sums
closest to x − s and check both neighbors (the closest complement is
always one of the two neighbors of the insertion point). O(2^(n/2) ·
n). Decision → count → optimize: the three flavors share one skeleton.
Verified against a full 2ⁿ enumeration on 300 random instances
(n ≤ 12); all sums in `long long`.

#### OP 10.7 — Maximum XOR Subset · the linear basis 🟡

**Definition.** Given n integers (< 2³⁰), choose any subset and
maximize its XOR.

**Input.** First line: n. Second line: n integers (0 ≤ xᵢ < 2³⁰).
**Output.** One integer: the maximum subset XOR.

**Example.**
```
Input:            Output:
4                 15
8 4 2 1
```
(8 ⊕ 4 ⊕ 2 ⊕ 1 = 15 — every element taken. And 5 3 7 → 7: the single
element 7 beats every mixture.)

*Sketch.* Build a linear basis over GF(2) by Gaussian elimination —
reduce each value against the basis's leading bits; nonzero remainder
becomes a new basis vector, zero means redundant. At most 30 vectors
span every subset XOR. Then maximize greedily from the top bit down:
take a basis vector whenever XORing it in strictly increases the
result. O(n · 30 + 30²) — against 2ⁿ by enumeration, a factor of
10¹² at n = 40. CSES 3191 (Maximum Xor Subset) is the same problem.
Verified against a full 2ⁿ enumeration on 300 random instances; the
greedy's correctness is the standard basis argument: the basis spans
the reachable set, and high bits dominate.

#### OP 10.8 — K-th Smallest Pair Sum · bisect the answer, greedy count 🟡

**Definition.** Given n integers, report the k-th smallest value of
aᵢ + aⱼ over all pairs i < j.

**Input.** First line: n and k. Second line: n integers (1 ≤ k ≤
n(n−1)/2, aᵢ ≤ 10⁹).
**Output.** One integer: the k-th smallest pair sum.

**Example.**
```
Input:            Output:
4 2               6
1 3 5 7
```
(The six pair sums are 4, 6, 8, 8, 10, 12; the second smallest is 6.)

*Sketch.* The predicate "at least k pairs have sum ≤ X" is monotone in
X, so binary-search X over [a₀+a₁, aₙ₋₂+aₙ₋₁] (sorted array); each
test counts pairs with sum ≤ X in O(n) with two pointers — if the
extreme pair a[l]+a[r] fits, every pair (l, l+1…r) fits, so add r−l
and advance l; otherwise a[r] is too big even for the smallest
element, retreat r. The smallest X passing the test is exactly the k-th
smallest sum (the count jumps only at actual sum values). O(n log(max
sum)). This is Chapter 6 §6.3.2's bisect-the-answer with a greedy
counting check instead of a feasibility check — the two patterns
shaking hands. Verified against a sorted all-pairs-sums list on 300
random instances (n ≤ 30, small values so sums repeat densely —
duplicate sums are exactly where off-by-one k conventions die);
fixtures include k = 1 (smallest) and k = max (largest).

#### OP 10.9 — Divisible by K · residue buckets of the prefix sum 🟡

**Definition.** Given n integers (negatives allowed), count the
CONTIGUOUS subarrays whose sum is divisible by k.

**Input.** First line: n and k. Second line: n integers (1 ≤ n ≤
2·10⁵, |aᵢ| ≤ 10⁹, 1 ≤ k ≤ 10⁹).
**Output.** One integer: the number of such subarrays.

**Example.**
```
Input:            Output:
5 5               2
2 -1 3 5 -2
```
(The two subarrays: [−1, 3, 5, −2] = 5 and the single [5]. The whole
array is 7, so it misses.)

*Sketch.* P10.4's counting idiom with the key changed: a subarray
(i, j] sums to P[j] − P[i], which k divides exactly when the two prefix
sums land in the same residue bucket mod k — so sweep the prefixes into
a hash map of residue → count and add the bucket's count before
inserting. CSES 1662 (Subarray Divisibility) asks the same question
with k pinned to the array length n; an arbitrary k, as here, is the
general form. Three traps, all silent: C++ `%` keeps the dividend's
sign, so negative prefixes need `((prefix % k) + k) % k`; both the
prefix (±2·10¹⁴) and the answer (up to n(n+1)/2 ≈ 2·10¹⁰ — all zeros,
k = 1) are `long long`, and an `int` return type narrows the answer
with no warning; and the `cnt[0] = 1` seed with query-before-insert
(§10.8, pitfalls 5–6) is what keeps subarrays starting at index 0
alive. The map itself stays `int`-keyed: residues live in [0, k−1].
O(n). Verified against an O(n²) signed window-sum scan on 300 random
instances with mixed signs; fixtures include the example above, the
seed case ([0, 0], k = 3 → 3: without the seed every subarray starting
at index 0 vanishes), a zero-padded case ([2, 0, 0], k = 3 → 3), and a
negative-residue case ([−6, 2, −7], k = 7 → 1: the hit is prefix −11,
whose raw remainder −4 only becomes the matching 3 after `+ k`
normalization). The "longest" variant — same buckets, payload changed
to a first-occurrence index — is developed in §10.3.3, with the
worked example and the bucket-payload table; OP 10.10 and OP 10.11
below turn that table's second and third rows into exercises.

#### OP 10.10 — Longest Divisible Subarray · first-occurrence bucket 🟢

**Definition.** Given n integers (negatives allowed) and a modulus k,
find the length of the longest CONTIGUOUS subarray whose sum is
divisible by k, or 0 if no such subarray exists.

**Input.** First line: n and k. Second line: n integers (1 ≤ n ≤
2·10⁵, |aᵢ| ≤ 10⁹, 1 ≤ k ≤ 10⁹).
**Output.** One integer: the length of the longest such subarray, or 0.

**Example.**
```
Input:            Output:
5 5               4
2 -1 3 5 -2
```
(−1 + 3 + 5 − 2 = 5, length 4; the single [5] is divisible too, but
shorter.)

*Sketch.* OP 10.9's buckets with §10.3.3's second payload: each
residue bucket stores the FIRST-OCCURRENCE prefix index of its
residue, frozen at first arrival — a later prefix with the same
residue has the same endpoint but a later start, so it is strictly
dominated and is used when it arrives but never stored over. That
`if/else` asymmetry is the whole variant. Traps, all silent: the seed
`first[0] = 0` (the empty prefix) is what keeps subarrays starting at
index 0 alive; overwriting the stored index reports end − late_start
(§10.3.3's fatal move); and C++ `%` keeps the dividend's sign, so
negative prefixes need `((prefix % k) + k) % k`. The prefix reaches
±2·10¹⁴ (`long long`); the length itself never exceeds n, and the map
stays `int`-keyed since residues live in [0, k−1]. O(n). Verified
against an O(n²) signed window-scan on 300 random instances in two
regimes (dense small k; large values with k up to 10⁹); fixtures
include the example above, the seed case ([5, 1], k = 5 → 1: without
the seed even a one-element subarray starting at index 0 vanishes), a
negative-residue case ([−3, 1, 2, 2], k = 6 → 3: the hit is prefix
−3, whose raw remainder −3 only becomes 3 after `+ k` normalization),
and a no-hit case ([1, 2], k = 7 → 0).

#### OP 10.11 — Maximum Divisible Subarray · running-minimum bucket 🟡

**Definition.** Given n integers (negatives allowed) and a modulus k,
find the MAXIMUM sum of a CONTIGUOUS subarray whose sum is divisible
by k; print 0 if no subarray sum is divisible by k.

**Input.** First line: n and k. Second line: n integers (1 ≤ n ≤
2·10⁵, |aᵢ| ≤ 10⁹, 1 ≤ k ≤ 10⁹).
**Output.** One integer: the maximum such sum, or 0.

**Example.**
```
Input:            Output:
5 5               5
2 -1 3 5 -2
```
(The divisible subarrays are [−1, 3, 5, −2] = 5 and the single [5] =
5; the whole array sums to 7.)

*Sketch.* §10.3.1's idiom with §10.3.3's third-row payload — the best
difference inside a bucket. For a fixed right endpoint, the best
divisible subarray ending there is P[j] − (smallest earlier prefix
with the same residue), so each residue bucket stores the RUNNING
MINIMUM of its members' prefix VALUES, and the sweep is OP 10.9's
verbatim: seed `smallest[0] = 0`, query, then update. Three traps,
all silent: storing elements instead of the minimum VALUE fabricates
sums no subarray has; the query fires BEFORE the min-update, or every
prefix pairs with itself and a phantom 0 leaks into the max; and
"none found" must stay distinguishable from "the best sum is
negative" — start at `LLONG_MIN` and map to 0 only at the very end,
because an accumulator initialized to 0 can never print a negative
answer. Prefixes and sums reach ±2·10¹⁴: `long long` everywhere, the
map key stays `int`. O(n). Verified against an O(n²) signed
window-scan on 300 random instances in two regimes (dense small k;
large values with k up to 10⁹); fixtures include the example above,
the negative-answer case ([−10, 3], k = 5 → −10), the whole-array
case ([3, −1, 2], k = 4 → 4), and a no-hit case ([1, 2], k = 7 → 0).

#### OP 10.12 — Balanced Bits · counting after a mapping 🟡

**Definition.** Given n bits (0s and 1s), count the CONTIGUOUS
subarrays containing an equal number of 0s and 1s.

**Input.** First line: n. Second line: n integers, each 0 or 1
(1 ≤ n ≤ 2·10⁵).
**Output.** One integer: the number of balanced subarrays.

**Example.**
```
Input:            Output:
4                 3
1 0 0 1
```
(Three: [1, 0], [0, 1], and [1, 0, 0, 1]. The window [0, 0, 1] looks
balanced but holds two 0s against one 1 — that near-miss is why this
example's expected value was re-derived before publication.)

*Sketch.* Not a residue problem — a counting problem after a
mapping. Send 0 → −1 and keep 1 → +1: a subarray is balanced exactly
when its mapped sum is 0, i.e. when its two endpoint prefixes are
EQUAL. The bucket key is therefore the mapped prefix VALUE, not a
residue; since |prefix| ≤ n the keys are bounded, so a fixed array of
size 2n+1 replaces the hash map; the payload is the count of earlier
prefixes with that value, and the sweep is OP 10.9's verbatim: seed
cnt[0] = 1 — the empty prefix counts as one seen prefix — query
before insert. Two traps: the query must fire at EVERY step, not only
when the prefix is 0, because pairs meet at any value (an
`if (prefix == 0)` guard silently drops every pair that meets
elsewhere); and the answer reaches n²/4 = 10¹⁰ on alternating bits at
n = 2·10⁵ (every even-length window is balanced) — well past `int`
range, so `long long`. O(n). Verified against an O(n²) mapped
window-count on 300 random instances; fixtures include the example
above, the single-bit case ([0] → 0), the all-same case ([0, 0, 0] →
0), and the alternating case ([1, 0, 1] → 2).

#### OP 10.13 — Maximum Divisible Span · (value, index) pair 🟡

**Definition.** Given n integers (negatives allowed) and a modulus k,
find the maximum-sum CONTIGUOUS subarray whose sum is divisible by k,
and report the winner: its sum, then its 0-based inclusive endpoints
`l` and `r`. Ties on the sum prefer the smaller `r`, then the smaller
`l`. If no subarray sum is divisible by k, report `0 -1 -1`.

**Input.** First line: n and k. Second line: n integers (1 ≤ n ≤
2·10⁵, |aᵢ| ≤ 10⁹, 1 ≤ k ≤ 10⁹).
**Output.** Three integers on one line: `sum l r` — or `0 -1 -1`.

**Example.**
```
Input:            Output:
4 5               5 0 1
3 2 -1 4
```
([3, 2] = 5 and [2, −1, 4] = 5 tie on the sum; the tie-break takes
the smaller right endpoint, r = 1.)

*Sketch.* §10.3.3's table gets its fourth row: OP 10.11's running
minimum now also carries the index that achieved it — a (value,
index) pair, written in lockstep on every update — so a hit yields
the winning subarray itself, not just its size. The sweep is OP
10.11's — seed, query, then update — with three changes. The seed
becomes `{0, −1}`: the empty prefix consumed no elements, so its
stored index is −1, and a hit on a stored index j reconstructs the
subarray as l = j + 1, r = i — every consumer of the payload must
remember the +1. The query yields three things (sum, l, r) at once,
and the best-so-far is stamped only when the candidate is a strict
new maximum; strictness is also what makes both tie-breaks free —
each iteration proposes exactly one candidate and r = i grows, so
equal sums automatically keep the smaller r, and the strict-`<`
min-update already stores the earliest index for the "then smaller
l" clause. Three traps, all silent: using the stored index directly
as l leaks the seed's −1 into the answer (l = −1 on a one-element
hit); stamping the endpoints on every hit instead of only on
improvement pairs the best sum with a later, weaker hit's endpoints;
and value and index must move together on every write — a payload
whose fields can disagree reports sums no subarray has. Prefixes and
sums reach ±2·10¹⁴: `long long` everywhere, the map key stays
`int`. O(n). Verified against an O(n²) enumeration applying the
tie-break rule literally on 300 random instances in two regimes
(dense small k; large values with k up to 10⁹); fixtures include the
example above, the seed probe ([5], k = 5 → `5 0 0`), the tie case
([5, 0] → `5 0 0`: the single [5] beats the whole array on the
smaller r), the negative-answer case ([−10, 3] → `−10 0 0`), and a
no-hit case ([1, 2], k = 7 → `0 -1 -1`).

---

## 10.10 Where this chapter leads

The patterns here are the vocabulary; the grammar comes next.
**Chapter 11** takes the greedy arguments this chapter used as
one-line exchanges and builds them into full proof technique — the
exchange argument formalized, induction and contradiction added, and
the counterexample-driven habit ("hunt your own greedy first") turned
into a drill. When a problem resists every pattern in §10.1's table,
Chapter 11 is where you learn whether it resists *greedy* in
particular, and why.

**Chapter 13** (Advanced Data Structures) collects what coordinate
compression and offline processing grow into: Fenwick trees and
segment trees indexed by compressed coordinates, offline sweeps that
sort queries against data, and sqrt decomposition — the same
"shrink the space, then solve the small problem" philosophy of §10.7,
with more machinery.

And the meta-lesson is the one to drill in training (Chapter 20):
every pattern in this chapter is a template you should be able to type
from memory *and* a precondition you should be able to state aloud in
one sentence. Recognition gets you the first draft in two minutes;
the precondition check is what makes the draft correct. The teams that
lose to pattern problems are never the teams that didn't know the
pattern — they are the teams that applied it after the precondition
had died.

*End of chapter. Code: `code/ch10_patterns/` — 27 programs (4 reference
implementations + 10 cited-problem solutions + 13 original problems),
78/78 tests passing under `./run_tests.sh`, all exact-diff (no special
judges in this chapter; every official example of every cited problem
is a committed fixture), and 2 stress scripts cross-checking all 23
solutions against oracles that share no code with them — subset
enumeration, permutation matching, endpoint-subset stabbing, event
sweeps re-derived from scratch — 300 random instances each. The full
suite passes under AddressSanitizer + UndefinedBehaviorSanitizer. Two
development-time errors — a wrong fixture expected value (Minimum
Arrows, one arrow claimed where two were needed) and an off-by-one in
the brute-force gondola oracle caught by the generator's official-
example self-test — are recounted in §10.8, pitfall 2.*
