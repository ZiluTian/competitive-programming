# Chapter 5 · Sorting, Searching & Binary Search

> **Goal.** Master the search techniques that unlock a huge fraction of
> every problem set. By the end of this chapter you will be able to:
> rank anything by any mix of keys with a comparator that is a legal
> total order; turn "are these equal?" into "are these neighbours equal?"
> with one sort; count the occurrences of a value, or of everything in a
> window, with two bounds; answer "which two (three, four) elements sum
> to x?" at every scale the constraints allow; search a half-open
> interval for the first or last value satisfying a monotone predicate
> without ever looping forever; turn "minimize the maximum subarray sum"
> and "maximize the minimum stall distance" into the same predicate
> search; split the search space of a rotated array with one comparison;
> run the bounds family inside ordered sets and heaps while they update;
> and answer order-statistic questions — "which child is the t-th alive
> one?" — by binary lifting down a Fenwick tree. The thesis of the
> chapter: **every technique here is a way of ASKING LESS. Sorting asks
> "are these equal?" once per neighbour instead of once per pair. Binary
> search asks "which side?" log n times instead of scanning. Binary
> search on the answer converts "find the best value" into "find the
> boundary of a yes/no question that never flips back" — and the entire
> craft is knowing which monotone question your problem is hiding.**

This is the book's workhorse chapter. Sorting and searching is the
largest single block of the CSES problem set for good reason: it is the
technique layer beneath half of everything else. Chapter 4's divisor
blocks (§4.3.1) are binary search on the quotient in disguise; Chapter
6's monotonic stacks are ordered-set reasoning in place; Chapter 13's
Fenwick-over-ranks (§13.6) is the bounds family lifted onto values
instead of positions. The three moves of this chapter — sort to create
order, bounds to locate, predicates to skip — are not three tricks.
They are one idea at three scales: **replace a scan with a question
whose answer is decided by one comparison.**

Three forward references, all cashed inside this chapter. Chapter 6
§6.5 builds the Fenwick tree that §5.7 rides for order statistics;
Chapter 13 §13.6 runs the same tree over RANKS instead of positions —
P5.6 and P5.10 here are the position-axis and value-axis versions of
P13.5's machine. Chapter 15 §15.7 owns the reals: ternary search,
precision loops, and the discipline of searching on floating-point
answers — §5.4.5 below is a bridge, not a second treatment, because
the integer discipline of §5.3–§5.4 is the prerequisite and the reals
are where it gets harder. And Chapter 11 owns PROOFS: every greedy
feasibility check in §5.4 ("fill each part greedily; counting parts
greedily is optimal") is an exchange argument waiting to be written —
this chapter states them, Chapter 11 proves them.

**Code for this chapter** lives in `code/ch05_sorting_searching/`.
Every program is a complete, tested solution you can compile and run:

```bash
cd code/ch05_sorting_searching
./run_tests.sh        # compiles all 19 programs, runs 350 checks
```

The harness is the same runner the rest of the book uses — 19
programs: two reference components (`ref_bounds`, `ref_binary_search`),
the ten cited solutions, and the seven original problems (OPs) — with
175 fixtures run twice (plain `-O2` and ASan+UBSan, 350 checks total):
**every official example of every cited problem is committed**, plus
hand-built edge cases and seeded random instances whose expected
outputs come from oracle implementations that share no code with the
C++ solutions. The four problems whose judges accept ANY valid
solution (CSES's "you may print any of them") get validity checkers —
`tests/p5_2_sum_two_values.check.py` and friends — that re-derive
ground truth by brute-force enumeration and reject anything the
solution claims; those 44 checker-only fixtures run in place of diffs.
The oracle families, per problem type, because "independent" has to
mean a DIFFERENT ALGORITHM:

- **Sum-of-k and order questions** (§5.1–§5.2): Python set vs
  sort-and-compare-neighbours for distinct counts; O(n²)/O(n³)/O(n⁴)
  full enumeration for the two/three/four-value validators; O(n²)
  pairwise containment for both nested-ranges problems.
- **Predicate searches** (§5.3–§5.4): an O(n²k) DP over
  (prefix, parts) for Array Division against the solution's binary
  search + greedy; exhaustive candidate-distance scans for Aggressive
  Cows; linear capacity scans for Min Ship Capacity; generate-every-
  pair-sum-and-sort for the k-th pair sum. Each oracle is the problem
  solved the slow way, on purpose.
- **Structured searches** (§5.6–§5.7): recompute-the-longest-gap-
  from-scratch for Traffic Lights against the incremental ordered set;
  a sweep max-overlap for Room Allocation against the min-heap; a
  literal circle-pointer simulation for Josephus II against the
  Fenwick binary lifting. The Josephus oracle is the one whose
  independence matters most: the solution's recurrence
  `(i + k) mod (m − 1)` is exactly the kind of formula that looks
  right and is wrong off-by-one, so the oracle simulates the circle
  with a list and a pointer and shares nothing.

The stress suites (seed 151515 for the cited problems, 353535 for the
OPs, 100 instances each) caught one real bug this chapter's fixtures
had not thought to write — §5.5.2 tells the whole story, and §5.9
drill 1 makes you reproduce it. That is the harness working as
designed: fixtures pin what you imagined; stress wanders where you
did not.

## 5.1 What sorting buys: comparators, ties, adjacency 🟢

### 5.1.1 The comparator contract

`std::sort` does not know what your data means. It knows one thing: a
boolean function `comp(a, b)` that answers "does a come before b?", and
it trusts that function to be a **strict weak order**:

- `comp(a, a)` is false for every a — no element precedes itself;
- `comp(a, b)` and `comp(b, a)` are never both true — the relation is
  antisymmetric;
- if `comp(a, b)` and `comp(b, c)` are both true, so is `comp(a, c)` —
  the relation is transitive.

Break any clause and the sort has **undefined behavior**. Not "wrong
answer" — undefined: the library's introsort may loop forever, read
out of bounds, crash, or silently return a partially sorted mess, and
WHICH of those happens depends on the input, the library version, and
the compiler. The classic break is `<=` where `<` is meant:

```cpp
// BROKEN: equal elements compare "less than" themselves.
sort(v.begin(), v.end(), [](const Rec &a, const Rec &b) {
    return a.score <= b.score;   // comp(a, a) == true
});
```

With `<=`, `comp(a, a)` is true for every a — the first clause above is
violated, and introsort's partitioning step, which assumes an element
never compares less-than-or-equal to its own pivot value, has no
guarantees left. The second classic is a comparator that is not
transitive because it compares only ONE key of a multi-key record with
mixed directions (`a.solves > b.solves || a.penalty < b.penalty` —
neither key alone orders, and the disjunction is not transitive).

**Stability.** `std::sort` is UNSTABLE: equal elements may come out in
any order. `std::stable_sort` guarantees that equal elements keep
their INPUT order (it is a merge sort; the guarantee is part of the
standard, not an implementation detail). When does the difference
matter? Exactly when your comparator leaves records EQUAL — when the
sort key is not a total order. Two remedies, in order of preference:

1. **Make the order total.** Append tie-break keys until no two records
   can compare equal. Then "equal" never happens, stable and unstable
   sort agree, and the output is a function of the DATA alone — the
   same input always ranks the same way, on any machine. This is the
   chapter's default: a leaderboard whose records can tie on every
   numeric key must tie-break on something (name, id, insertion index)
   or the ranking is implementation-defined.
2. **Or use `std::stable_sort`** and accept O(n log n) time with extra
   memory for the input-order guarantee. Use this when the tie-break
   key is expensive or nonexistent and the input order is meaningful
   ("records sorted by date, then re-sorted by priority, keeping date
   order within each priority").

**Sorting by key** is the workhorse move underneath everything else in
this chapter: pairs compare lexicographically, so
`sort(v.begin(), v.end())` on `vector<pair<long long, int>>` sorts by
value with positions as tie-break — and a three-field struct compares
by a hand-written comparator the same way. §5.1.4's nested ranges and
§5.6.2's room allocation are both "sort by the right key, then sweep".

### 5.1.2 OP 5.5 — The leaderboard: a total-order comparator 🟢

> Original problem written for this book. Tested program:
> `code/ch05_sorting_searching/op5_5_leaderboard.cpp`.

**Definition.** Rank n contestants by (solves DESCENDING, penalty
ASCENDING, time ASCENDING, name ASCENDING lexicographic) and print the
ranking.

**Input.** n, then n lines `name solves time penalty`.
**Output.** n lines — the names in rank order.

**Worked example** (fixture `op5_5_leaderboard_hand`). Five records:
alice (10 solves, 100 time, 5 penalty), bob (10, 90, 3), carol (12,
200, 9), dave (10, 90, 3), eve (7, 50, 1). Carol wins on solves.
Among the 10-solve group, bob and dave are IDENTICAL on every numeric
key — penalty 3, time 90 — so only the name tie-break separates them:
bob before dave. Alice's penalty 100 puts her last in the group. The
ranking is **carol, bob, dave, alice, eve** — and it is unique: no two
records compare equal, so `std::sort` (unstable) and `std::stable_sort`
must agree, and so must any correct implementation.

**The comparator.** Every branch returns a strict `<`, never `<=`:

```cpp
sort(r.begin(), r.end(), [](const Rec &a, const Rec &b) {
    if (a.solves != b.solves) return a.solves > b.solves;
    if (a.penalty != b.penalty) return a.penalty < b.penalty;
    if (a.time != b.time) return a.time < b.time;
    return a.name < b.name;
});
```

Read the structure: each key is consulted ONLY when the previous keys
tie, and each branch is a strict comparison in one direction. That is
a lexicographic order built from total orders on each key — itself a
total order. The name key is what makes the whole thing total; drop
it and bob/dave compare equal, and the output order between them is
whatever introsort feels like.

**Pitfall.** The direction of a tie-break is part of the SPECIFICATION,
not a detail. Flip the name key to `>` and the committed output becomes
carol, DAVE, BOB, alice, eve — a different ranking of identical data,
which is exactly what a wrong-direction tie-break looks like in
production (§5.9 drill 3 makes you run it). The same lesson, at scale,
is P5.5's: the DESCENDING-end tie-break there is not decoration, it is
what makes the containment sweeps exact.

### 5.1.3 Problem P5.1 — Distinct Numbers 🟢 (the sort IS the answer)

> Source: [CSES 1621](https://cses.fi/problemset/task/1621) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch05_sorting_searching/p5_1_distinct_numbers.cpp`.

**Definition.** For n integers, count the distinct values among them.

**Input.** Line 1: n. Line 2: n integers.
**Output.** One integer — the number of distinct values.
**Constraints.** 1 ≤ n ≤ 2·10<sup>5</sup>; 1 ≤ x<sub>i</sub> ≤
10<sup>9</sup>.

**Example** (official).
```
Input:            Output:
5                 2
2 3 2 2 3
```
(The values are {2, 3, 2, 2, 3} — two distinct.)

**Solution.** After sorting, the distinct values are exactly the
positions where `a[i] != a[i - 1]` (plus position 0, which always
starts a new run):

```cpp
sort(a.begin(), a.end());
int distinct = 1;
for (int i = 1; i < n; ++i)
    if (a[i] != a[i - 1]) ++distinct;
```

The sort costs O(n log n) and turns "are these equal?" — a hash-set
lookup, or an O(n) scan per element — into "is the NEIGHBOUR equal?",
the cheapest comparison there is. A `std::set<int>` of insertions also
works (O(n log n), worse constants, and it never shows you the sorted
array for the next problem to use); the point of the committed program
is that the SORT is the reusable move — P5.2, P5.3, P5.4, §5.6, and
§5.7 all sort first and then ask their real question.

**Pitfall.** None in the algorithm — which is the lesson. When the
question is "how many distinct", the instinct to hash is fine at
n = 2·10<sup>5</sup>, but the sorted array is what every FOLLOW-UP
question needs (ranges, two-sums, prefix counts). Sort first; the
hash set buys nothing the sort does not already give you, cheaper.

### 5.1.4 Problem P5.5 — Nested Ranges Check 🟡 (the tie-break IS the algorithm)

> Source: [CSES 2168](https://cses.fi/problemset/task/2168) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch05_sorting_searching/p5_5_nested_ranges_check.cpp`.

**Definition.** Given n ranges [x, y] (no two identical), for each
range print whether it CONTAINS some other range, and whether some
other range CONTAINS it.

**Input.** Line 1: n. Then n lines `x y`.
**Output.** Line 1: for each range (input order), 1 if it contains
another range, else 0. Line 2: 1 if some other range contains it, else
0.
**Constraints.** 1 ≤ n ≤ 2·10<sup>5</sup>; 1 ≤ x < y ≤ 10<sup>9</sup>;
no range appears twice.

**Example** (official).
```
Input:            Output:
4                 1 0 0 0
1 6               0 1 0 1
2 4
4 8
3 6
```
(Range 0 = [1,6] contains [2,4] → first line 1. Range 1 = [2,4] is
contained by [1,6] → second line 1 at position 1. Range 2 = [4,8]
contains nothing and is contained by nothing — [1,6] does not reach
8. Range 3 = [3,6] is contained by [1,6].)

**The comparator is the algorithm.** Range [a,b] contains [c,d] iff
a ≤ c and d ≤ b. Sort by **(start ascending, end DESCENDING)**. In
that order two facts make the whole problem two sweeps:

- For any j after i: start<sub>j</sub> ≥ start<sub>i</sub>, and among
  equal starts, end<sub>j</sub> < end<sub>i</sub> (descending tie-break).
  So i contains some later range iff min(end<sub>j</sub> over j > i) ≤
  end<sub>i</sub> — a SUFFIX MINIMUM of ends.
- For any j before i: start<sub>j</sub> ≤ start<sub>i</sub>, and among
  equal starts, end<sub>j</sub> > end<sub>i</sub>. So some earlier
  range contains i iff max(end<sub>j</sub> over j < i) ≥ end<sub>i</sub>
  — a PREFIX MAXIMUM of ends.

```cpp
sort(r.begin(), r.end(), [](const Range &p, const Range &q) {
    if (p.a != q.a) return p.a < q.a;
    return p.b > q.b;                    // DESCENDING on ties — load-bearing
});
```

Two O(n) sweeps (suffix-min array, running prefix-max) give both
output lines in O(n log n) total. The descending-end tie-break is what
makes equal starts behave: [2,4] and [2,9] — the WIDER one comes
first, contains the narrower one, and the prefix-max test sees it.
With an ascending tie-break the test would be wrong: [2,4] would come
first, the prefix max before it would not include 9, and [2,4] would
answer 0 for "contained" while [2,9] would answer 0 for "contains" —
both wrong, both silently.

**Pitfall.** Two. (1) The tie-break direction — above; it is the
difference between the committed output and a wrong one on the
n = 2 equal-start fixture (`p5_5_nested_ranges_check_edge_equal_start`,
ranges [3,9] and [3,5] → `1 0` / `0 1`). (2) The containment test
itself: "contains" is a ≤ a AND b ≤ b style two-sided test — a single
comparison (`a ≤ c`) answers "starts no later", not "contains". The
checker problems' validators re-derive both lines by O(n²) pairwise
containment, so a one-sided test fails the stress suite, not just a
fixture.

## 5.2 The bounds family: the shape of every lookup 🟢

### 5.2.1 Reference component: ref_bounds

> Tested program: `code/ch05_sorting_searching/ref_bounds.cpp`; pinned
> by fixture `tests/ref_bounds_demo.out` — whose every line the
> generator (`tests/make_fixtures.py`) recomputes with local
> hand-rolled bisects, deliberately NOT Python's `bisect` module, so
> the pinned demo matches the hand-rolled C++ loops it pins.

Before any problem uses it, the bounds family gets its own reference
component, because every search in this chapter is one of its four
shapes. On the fixed sorted array **v = {1, 2, 2, 2, 3, 5, 5, 7}**:

```
x=2 lo=1 hi=4 cnt=3 present=1
x=4 lo=5 hi=5 cnt=0 present=0
x=7 lo=7 hi=8 cnt=1 present=1
x=8 lo=8 hi=8 cnt=0 present=0
[2,5] cnt=6
[1,1] cnt=1
[6,6] cnt=0
[4,6] cnt=2
equal_range(2) = [1,4)
hand-rolled agrees
```

Four contracts, pinned:

1. `lower_bound(x)` — the FIRST index with `v[i] >= x`. (x=2 → index
   1; x=4 → index 5, the first 5; x=8 → index 8, one past the end.)
2. `upper_bound(x)` — the FIRST index with `v[i] > x`. (x=2 → index
   4, past the last 2.)
3. `count(x) = upper_bound(x) − lower_bound(x)` — and `present =
   (lo != hi)`: a value exists iff the two bounds DIFFER. This is the
   single most useful identity in the family, and the one beginners
   get backwards ("is `lower_bound(x)` the position of x?" — no; it
   is the position where x's run STARTS, and it may be past the end).
4. `equal_range(x)` packages the two iterators as `[lo, hi)` — the
   run of x's, one call.

The component also runs HAND-ROLLED versions of both bounds (the
OP 5.1 loops below) and `assert`s they agree with the STL on every
query — the fixture would fail otherwise. The library's contract and
the hand-rolled loop are the same machine; §5.2.2 makes you build the
machine once so the contract never feels magical.

### 5.2.2 OP 5.1 — First and last occurrence, by hand 🟢

> Original problem written for this book. Tested program:
> `code/ch05_sorting_searching/op5_1_first_last_occurrence.cpp`.

**Definition.** Given a SORTED array (duplicates allowed) and q query
values, report the 1-based FIRST and LAST position of each value, or
`-1 -1` if absent.

**Input.** n q, then n sorted integers, then q query values.
**Output.** q lines `first last` (1-based), or `-1 -1`.

**Worked example** (fixture `op5_1_first_last_occurrence_hand`):
array {1, 2, 2, 2, 3, 5, 5, 7}, queries 2, 4, 1, 7, 3 → `2 4`,
`-1 -1`, `1 1`, `8 8`, `5 5`.

**The two loops.** Both boundaries are the same loop with a different
predicate:

```cpp
// first index with a[idx] >= key:
int lo = 0, hi = int(a.size());      // invariant: answer in [lo, hi)
while (lo < hi) {
    int mid = lo + (hi - lo) / 2;
    if (a[mid] >= key) hi = mid;     // mid satisfies: it MAY be the answer
    else               lo = mid + 1; // mid fails: answer is RIGHT of it
}
return lo;                           // lo == hi == first satisfying index
```

`first_gt` is the same loop with `a[mid] > key`. The first occurrence
of x is `first_ge(x)`; the last is `first_gt(x) − 1`; x is present iff
`fb < n && a[fb] == x`. Read the invariant out loud: **[lo, hi) always
contains the answer; hi only shrinks, lo only rises; the loop ends
exactly when one candidate is left.** That is the whole of §5.3's
discipline in its simplest costume — which is why OP 5.1 exists: the
drill every binary-search user should run once, until the invariant is
reflex.

**Pitfall.** The off-by-one family, all three of them. (1) `hi = n`
not `hi = n - 1` — the half-open interval's hi is ONE PAST the last
index; closing it to n−1 makes `lower_bound` unable to ever return n
("past the end"), and every presence check breaks. (2) Returning `lo`
vs `lo - 1` — the loop returns the first SATISFYING index (or n if
none); the last satisfying index is `hi - 1` of the upper-bound loop.
(3) Checking presence with `a[fb] == x` WITHOUT the `fb < n` guard —
reading one past the end when x is larger than everything (the
x=8 query above: fb = 8 = n; `a[8]` is out of bounds). The committed
program checks `fb == n || a[fb] != x` in that order — short-circuit
evaluation is load-bearing. The stress suite checks every random
instance against Python's `bisect` module, which shares no code with
either loop.

### 5.2.3 OP 5.2 — Counting a value range 🟢

> Original problem written for this book. Tested program:
> `code/ch05_sorting_searching/op5_2_range_count.cpp`.

**Definition.** Given a SORTED array and q queries [L, R], count how
many elements lie in [L, R].

**Input.** n q, then n sorted integers, then q lines `L R`.
**Output.** q lines — the count for each query.

**The identity.**

```cpp
auto lo = lower_bound(a.begin(), a.end(), L);  // first >= L
auto hi = upper_bound(a.begin(), a.end(), R);  // first > R
cout << (hi - lo);
```

`lower_bound(L)` is the first index that could be in the window;
`upper_bound(R)` is the first index that CANNOT (it is > R). Everything
between lies in [L, R]. Two binary searches, O(log n) each, and the
count is an iterator difference. The degenerate windows fall out for
free: L = R counts occurrences of one value (the `equal_range` shape);
L > R (if a problem ever allowed it) gives `hi ≤ lo`, a non-positive
"count" — callers must either guarantee L ≤ R or clamp.

**Worked example** (fixture `op5_2_range_count_hand`): same array
{1,2,2,2,3,5,5,7}; queries (2,2) → 3, (1,2) → 4, (4,6) → 2, (5,7) →
3, (0,100) → 8.

**Pitfall.** Mixing the two bounds: `upper_bound(L) − lower_bound(R)`
counts the COMPLEMENT of the window inside [L, R] — a signature bug
that produces plausible positive numbers. The rule: **the LEFT edge of
the window pairs with `lower_bound` (the first index that is ≥), the
RIGHT edge with `upper_bound` (the first index that is >)** — "the
window is [first ≥ L, first > R)".

### 5.2.4 Problem P5.2 — Sum of Two Values 🟢 (bounds as partner lookup)

> Source: [CSES 1640](https://cses.fi/problemset/task/1640) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch05_sorting_searching/p5_2_sum_two_values.cpp`. The judge
> accepts ANY valid pair; the local harness checks validity with
> `tests/p5_2_sum_two_values.check.py` (brute-force O(n²) existence).

**Definition.** Given n integers and a target x, find two positions
whose values sum to x — or IMPOSSIBLE.

**Input.** Line 1: n x. Line 2: n integers.
**Output.** Two 1-based positions (any valid pair), or IMPOSSIBLE.
**Constraints.** 1 ≤ n ≤ 2·10<sup>5</sup>; 1 ≤ x, a<sub>i</sub> ≤
10<sup>9</sup>.

**Example** (official).
```
Input:            Output:
4 8               2 4        (any valid pair accepted)
2 7 5 1
```
(2 + 7 = 8 at positions 1 and 2 — or 5 + 1 at 3 and 4; the judge takes
either, the checker validates whatever is printed.)

**Solution.** Sort (value, position) pairs; for each i, the partner
must equal x − a<sub>i</sub>; binary-search the sorted array for that
value's [lower_bound, upper_bound) run and pick any index in it that
is NOT i itself:

```cpp
sort(v.begin(), v.end());
for (int i = 0; i < n; ++i) {
    long long need = x - v[i].first;
    auto lo = lower_bound(v.begin(), v.end(), make_pair(need, INT_MIN));
    auto hi = upper_bound(v.begin(), v.end(), make_pair(need, INT_MAX));
    for (auto it = lo; it != hi; ++it)
        if (it != v.begin() + i) { /* print both positions; done */ }
}
```

The pair comparison is the §5.1.1 lexicographic trick: `make_pair(need,
INT_MIN)` is ≤ every stored pair with value `need`, so `lower_bound`
lands on the run's first element; `INT_MAX` does the mirror job for
`upper_bound`. The bucket scan is O(run size) in the worst case but
exits at the first DIFFERENT position — and a valid pair, if one
exists, is found by the first i whose partner-run contains another
position. Total O(n log n).

The two-pointer route (l = 0, r = n−1 moving inward) is equally valid
and is what P5.3 uses; the bounds route is committed here because it
shows the LOOKUP form of binary search — the same machine as OP 5.1/5.2
— on the problem that motivates the chapter's title.

**Pitfall.** The same-element partner: positions must be DISTINCT, and
"distinct" means POSITION, not value. The array {3, 3, 3, 3, 3} with
x = 6 has valid pairs (positions 1 and 2) — a solution that finds the
partner by VALUE and forgets to exclude i itself answers IMPOSSIBLE or
reports "2 2". The committed code excludes by iterator identity
(`it != v.begin() + i`); the fixture `p5_2_sum_two_values_edge_dup` is
exactly the all-equal case, and §5.9 drill 5 breaks the bounds here
(`lower_bound` for both ends → every run empty → IMPOSSIBLE for every
input, the dup fixture included).

### 5.2.5 Problem P5.3 — Sum of Three Values 🟢 (the two-pointer ladder)

> Source: [CSES 1641](https://cses.fi/problemset/task/1641) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch05_sorting_searching/p5_3_sum_three_values.cpp`. Any valid
> triple accepted; validated by
> `tests/p5_3_sum_three_values.check.py` (O(n³) brute force).

**Definition.** Given n integers and a target x, find three DISTINCT
positions whose values sum to x — or IMPOSSIBLE.

**Input.** Line 1: n x. Line 2: n integers.
**Output.** Three 1-based positions (any valid triple), or IMPOSSIBLE.
**Constraints.** 1 ≤ n ≤ 5000; 1 ≤ x, a<sub>i</sub> ≤ 10<sup>9</sup>.

**Example** (official).
```
Input:            Output:
4 8               1 3 4      (any valid triple accepted)
2 7 5 1
```
(2 + 5 + 1 = 8.)

**Solution.** The chapter's pattern one level up: fix the FIRST
element, and the remaining "find two summing to a target" is P5.2's
question on the sorted suffix — answered by TWO POINTERS instead of
bounds, because here the target moves with i and a linear sweep beats
a log-factor lookup:

```cpp
for (int i = 0; i < n; ++i) {
    long long need2 = x - v[i].first;
    int l = i + 1, r = n - 1;
    while (l < r) {
        long long s = v[l].first + v[r].first;
        if (s == need2) { /* print; done */ }
        if (s < need2) ++l;
        else           --r;
    }
}
```

Why the two pointers are CORRECT, not just fast: the suffix is sorted,
so if `v[l] + v[r] < need2`, then `v[l]` paired with ANYTHING at or
left of r is still too small — l can never be part of a solution and
may advance; symmetrically r retreats when the pair is too big. Every
step eliminates at least one candidate, so the sweep is O(n) per i and
O(n²) total — at most n² = 2.5·10<sup>7</sup> steps for n = 5000,
comfortably inside the 1-second limit. The l/r cursors never cross i
(the search range starts at i+1), so the three positions are distinct
by construction.

**Pitfall.** The duplicate triple: the same trap as P5.2, one level
up — three DISTINCT positions. Two pointers on the suffix (i+1..n−1)
make it structural: l and r are different indices, and both differ
from i. A solution that searches the WHOLE array for each i (rather
than the suffix) must exclude i, l, and r explicitly — and the
committed fixtures' impossible cases (sum unreachable) plus the random
instances, validated by O(n³) enumeration, are what catch it.

### 5.2.6 Problem P5.4 — Sum of Four Values 🟡 (trade a loop for a table)

> Source: [CSES 1642](https://cses.fi/problemset/task/1642) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch05_sorting_searching/p5_4_sum_four_values.cpp`. Any valid
> quadruple accepted; validated by
> `tests/p5_4_sum_four_values.check.py` (O(n⁴) brute force).

**Definition.** Given n integers and a target x, find four DISTINCT
positions whose values sum to x — or IMPOSSIBLE.

**Input.** Line 1: n x. Line 2: n integers.
**Output.** Four 1-based positions (any valid quadruple), or
IMPOSSIBLE.
**Constraints.** 1 ≤ n ≤ 1000; 1 ≤ x, a<sub>i</sub> ≤ 10<sup>9</sup>.

**Example** (official).
```
Input:            Output:
8 15              2 4 6 7    (any valid quadruple accepted)
3 2 5 8 1 3 2 3
```
(values 2, 8, 3, 2 at positions 2, 4, 6, 7 — sum 15.)

**Solution.** The pair-sum table is Chapter 4's thesis — trade LOOP
LENGTH for STRUCTURE — executed on arrays. Build EVERY pair's sum once
— O(n²) = about 5·10<sup>5</sup> pairs for n = 1000 — into a hash map
from sum to the list of pairs achieving it. Then for each candidate
pair (k, l), the other two must sum to x − a<sub>k</sub> − a<sub>l</sub>;
one hash lookup finds them:

```cpp
for (int i = 1; i <= n; ++i)
    for (int j = i + 1; j <= n; ++j)
        bucket[a[i] + a[j]].push_back({i, j});

for (int k = 1; k <= n; ++k)
    for (int l = k + 1; l <= n; ++l) {
        long long need = x - a[k] - a[l];
        auto it = bucket.find(need);
        if (it == bucket.end()) continue;
        for (auto [i, j] : it->second)
            if (i != k && i != l && j != k && j != l) { /* print */ }
    }
```

O(n²) expected time. Why a VECTOR of pairs per sum, not one: the
stored pair may share an index with (k, l), and positions must be
distinct — scanning the sum's bucket for the first DISJOINT pair is
always correct (if any quadruple exists, the complementary pair is in
the bucket), at the cost of a slow worst case on adversarial
all-equal inputs; n ≤ 1000 keeps even that harmless.

**Pitfall.** The disjointness test, twice over: the bucket's pairs must
be checked against BOTH k and l on BOTH sides (`i != k && i != l && j
!= k && j != l` — four comparisons; missing any one reports a
quadruple that reuses a position). And the int64 discipline: a<sub>i</sub>
≤ 10<sup>9</sup> means pair sums reach 2·10<sup>9</sup> — inside
`int`'s 2.1·10<sup>9</sup> ceiling by only 7%, no margin to spare —
and x − a<sub>k</sub> − a<sub>l</sub> can be negative; the bucket's
keys are `long long` throughout, so no ceiling arithmetic is ever
needed. The
timing suite's impossible-target instance (values in [1,10], x =
10<sup>9</sup>: max four-sum 40) runs the full 5·10<sup>5</sup>-lookup
worst case in 7 ms.

## 5.3 The binary search loop: half-open intervals and two shapes 🟡

### 5.3.1 Reference component: ref_binary_search

> Tested program:
> `code/ch05_sorting_searching/ref_binary_search.cpp`; pinned by
> fixture `tests/ref_binary_search_demo.out`, recomputed in
> `tests/oracles.py` with Python's `math.isqrt`.

The reference for the loop itself is a pure predicate — no array, no
data: "the smallest k ≥ 0 with k·k ≥ N" (the ceiling square root),
computed by half-open binary search on [0, 2·10<sup>9</sup>] for N in
{0, 1, 2, 3, 8, 9, 10, 15, 16, 17, 10<sup>18</sup>} — the 0/1 corners,
the perfect squares, and the just-above/just-below neighbours of each:

```cpp
long long ceil_sqrt(long long N, long long LIM) {
    long long lo = 0, hi = LIM;             // invariant: answer in [lo, hi]
    while (lo < hi) {
        long long mid = lo + (hi - lo) / 2; // round DOWN: mid < hi
        if (mid * mid >= N) hi = mid;       // mid satisfies: answer is mid or left
        else                lo = mid + 1;   // mid fails: answer is right
    }
    return lo;
}
```

Every printed answer is self-checked by the program itself: k·k ≥ N
and (k−1)² < N — the two boundary facts that define "smallest k with
k·k ≥ N". The search bound LIM = 2·10<sup>9</sup> is chosen so that
mid·mid ≤ 4·10<sup>18</sup> < the int64 max 9.2·10<sup>18</sup>: no
overflow, but only a factor-of-2 margin — which is exactly why the
bound is 2·10<sup>9</sup> and not larger. A predicate whose evaluation
multiplies (k·k, i·i, capacity·count) needs its search range chosen so
the PRODUCT cannot overflow; that is the component's quiet lesson.

### 5.3.2 The invariant, the two shapes, and the rounding rule

Everything in binary search is the OP 5.1 loop wearing different
clothes. Write the invariant down, every time:

> **[lo, hi) always contains the answer. hi only shrinks, lo only
> rises. When lo == hi, the single survivor IS the answer.**

From that one invariant, two shapes — and which shape you need is
decided by the DIRECTION of the predicate's monotonicity:

**Shape 1 — FIRST-TRUE (feasibility is a SUFFIX).** The predicate is
false for small values and true for large ones: P(x) = "capacity x
suffices", "C works for the split", "count(X) ≥ k". The feasible set
is a suffix of the number line; the answer is its LEFT edge:

```cpp
while (lo < hi) {
    long long mid = lo + (hi - lo) / 2;   // round DOWN
    if (P(mid)) hi = mid;                 // feasible: answer is mid or LEFT
    else        lo = mid + 1;             // infeasible: answer is RIGHT
}
// lo == hi == first feasible value
```

Round DOWN is what makes `hi = mid` safe: mid < hi always (integer
division), so hi strictly decreases and the loop terminates. The
infeasible branch MUST be `lo = mid + 1` — never `lo = mid`. Why the
pairing matters is not folklore: with round-down mid and `lo = mid`,
the loop hangs whenever mid is infeasible and mid == lo — lo never
moves. Verified, not asserted: changing `ref_binary_search`'s
infeasible branch to `lo = mid` makes the program finish the N = 0
case and then hang forever on N = 1 (timeout-killed, exit 124) — and
because stdout is block-buffered when piped, not even the completed
first line appears. The program produces NOTHING and never stops.
Round-down mid pairs only with `lo = mid + 1`.

**Shape 2 — LAST-TRUE (feasibility is a PREFIX).** The predicate is
true for small values and false for large ones: "can we place c cows
with gaps ≥ d?", "is distance d achievable?". The feasible set is a
prefix; the answer is its RIGHT edge:

```cpp
while (lo < hi) {
    long long mid = lo + (hi - lo + 1) / 2;  // round UP: mid > lo
    if (P(mid)) lo = mid;                    // feasible: answer is mid or RIGHT
    else        hi = mid - 1;                // infeasible: answer is LEFT
}
// lo == hi == last feasible value
```

Round UP is the mirror of round down: mid > lo always, so `lo = mid`
is safe (lo strictly increases) and the infeasible branch must be
`hi = mid - 1` — never `hi = mid`. Mixing the halves of the two
recipes (round-down mid with `lo = mid`, or round-up mid with
`hi = mid`) is the infinite-loop bug class; each mismatch is a
one-line experiment away (§5.9 drill list).

**The overflow-safe midpoint.** `lo + (hi - lo) / 2` instead of
`(lo + hi) / 2`: at this chapter's scales (int64 values up to about
2·10<sup>9</sup>, sums up to 2·10<sup>14</sup>) the naive midpoint
cannot overflow int64 — the sum of two values ≤ 2·10<sup>14</sup> is
far under 9.2·10<sup>18</sup>. The habit is cheap insurance for ranges
that approach LLONG_MAX (a predicate over 64-bit ids, a geometric
search whose hi is doubled until it exceeds the answer), and every
committed program uses it, so the habit never has to be remembered
under pressure.

### 5.3.3 When binary search applies: the monotonicity reflex

Binary search needs ONE thing: a predicate P(x) whose truth value is
monotone — once false-then-true (Shape 1) or true-then-false (Shape 2)
as x grows. Three sources of monotonicity cover nearly every contest
use:

1. **Threshold structure.** P(x) = "x ≥ T" for some unknown T — the
   bounds family of §5.2 is this shape with T a value in the data.
2. **Resource monotonicity.** More capacity never hurts: bigger
   shipping capacity, bigger split limit, bigger cow distance... wait,
   cow distance is the MIRROR (bigger distance = harder to place) —
   which is exactly why Aggressive Cows is Shape 2 and Array Division
   is Shape 1 (§5.4). The question is never "is it binary search?" but
   "which direction does feasibility move as the resource grows?".
3. **Counting monotonicity.** The number of objects satisfying a
   condition grows as the condition loosens: count(≤ X) is
   non-decreasing in X, so "count(X) ≥ k" is a Shape-1 predicate even
   though nothing in the problem mentions feasibility at all (OP 5.6).

The anti-pattern is just as important: if P is NOT monotone — if it
goes false-true-false — binary search is invalid, and ternary search
does not rescue it either (ternary search needs UNIMODALITY, one peak;
false-true-false has two). Chapter 15 §15.7 owns that territory: the
unimodal discipline, the precision loop, and the proof obligations
that come with searching on the reals. This chapter's rule: **if you
cannot name which way the predicate flips and why, you do not have a
binary search — you have a scan wearing a costume.**

## 5.4 Binary search on the answer: optimization as a predicate 🟡

The four programs of this section share one transformation. The
problem asks for an OPTIMAL VALUE — minimize the maximum subarray sum,
maximize the minimum stall distance, minimize the shipping capacity,
find the k-th smallest pair sum. None of them can be computed directly
by searching an array: the answer is not IN the data, it is a property
OF the data. The transformation is the same every time:

> **Guess a value C. Ask: "is C feasible?" — a question answerable in
> O(n) or O(n log n) by greedy or counting. Feasibility is monotone in
> C. Binary search C over the value range; the boundary IS the
> answer.**

The search range comes from two boundary facts per problem: what is
PROVABLY infeasible (one value below the answer) and what is PROVABLY
feasible (one value above it). Get those two facts right and the loop
of §5.3.2 finishes the job.

### 5.4.1 OP 5.3 — Aggressive cows: maximize the minimum distance 🟡

> Original problem written for this book. Tested program:
> `code/ch05_sorting_searching/op5_3_aggressive_cows.cpp`.

**Definition.** n stalls on a line at given positions; place c cows so
that the MINIMUM distance between any two cows is as large as
possible. Print that maximum minimum distance.

**Input.** n c, then n stall positions (unsorted).
**Output.** The largest achievable minimum pairwise distance.

**Worked example** (fixture `op5_3_aggressive_cows_hand`): stalls {1,
2, 4, 8, 9}, c = 3 → **3**. Place at 1, 4, 8: gaps 3 and 4, minimum
3. Distance 4 is infeasible: from stall 1 the next cow needs a stall
≥ 5 — stall 8 — and the third needs ≥ 12: none.

**The move.** The predicate is "can we place c cows with every pairwise
gap ≥ d?" — monotone DECREASING in d (if d works, every smaller d
works): feasible distances are a PREFIX, the answer is the LAST
feasible d — Shape 2, round-up mid. Feasibility is greedy: sort the
stalls, put the first cow in the first stall, then each next cow in
the first stall at least d away from the last placed cow. The greedy
is optimal because placing each cow as far LEFT as possible leaves the
most room for the remaining cows (the exchange argument Chapter 11
writes out in full). Search range [0, max_pos − min_pos]; d = 0 is
always feasible (the invariant's anchor), so the loop's lo starts
feasible.

**Pitfall.** The round-up mid and the `hi = mid - 1` branch — mixing
them with Shape 1's recipe hangs the loop (§5.3.2). And the int64
discipline: positions up to 10<sup>9</sup> make distances up to
10<sup>9</sup> fit int, but the SEARCH RANGE's endpoints are computed
as differences of inputs and the feasibility predicate subtracts
positions — keep everything long long and the class of bugs disappears.

### 5.4.2 OP 5.4 — Min ship capacity: minimize the maximum 🟡

> Original problem written for this book. Tested program:
> `code/ch05_sorting_searching/op5_4_min_ship_capacity.cpp`.

**Definition.** n packages with weights w<sub>i</sub> must be shipped
IN ORDER over at most D days; each day's total weight must not exceed
capacity C. Find the smallest C that works.

**Input.** n D, then n weights (in shipping order).
**Output.** The minimal capacity C.

**Worked example** (fixture `op5_4_min_ship_capacity_hand`): weights
{1, 2, 3, 4}, D = 2 → **6**. Split [1,2,3] | [4]: day loads 6 and 4,
capacity 6 suffices. Capacity 5 forces [1,2] | [3] | [4] — three days.

**The move.** The mirror of OP 5.3. "Can all packages ship in ≤ D days
with capacity C?" is monotone INCREASING in C (bigger capacity never
hurts): feasible capacities are a SUFFIX, the answer is the FIRST
feasible C — Shape 1, round-down mid. Feasibility is a greedy day
count: walk the packages in order, accumulate into the current day,
open a new day whenever the next package would overflow. Two boundary
facts set the range: C < max(w<sub>i</sub>) is infeasible (one package
alone overflows), and C = sum(w<sub>i</sub>) is feasible whenever D ≥
n. And the problem's own shortcut: **if D ≥ n, every package gets its
own day and the answer is exactly max(w<sub>i</sub>)** — the committed
program takes that branch first, and the binary search only runs for
D < n.

**Pitfall.** The D ≥ n branch is not an optimization, it is a
CORRECTNESS fact: without it the search still works, but the search
range [max(w), sum(w)] is only valid because of it. The other classic:
the greedy day count must open the new day BEFORE adding the package
(`days++; cur = v;`), not after — adding first and then splitting
double-counts the package into two days.

### 5.4.3 Problem P5.7 — Array Division 🟡 (the chapter's flagship)

> Source: [CSES 1085](https://cses.fi/problemset/task/1085) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch05_sorting_searching/p5_7_array_division.cpp`.

**Definition.** Divide an array of n positive integers into k contiguous
subarrays so that the MAXIMUM subarray sum is as small as possible;
print that maximum.

**Input.** Line 1: n k. Line 2: n integers.
**Output.** The minimal achievable maximum subarray sum.
**Constraints.** 1 ≤ n ≤ 2·10<sup>5</sup>; 1 ≤ k ≤ n; 1 ≤ x<sub>i</sub>
≤ 10<sup>9</sup> (sum ≤ 2·10<sup>14</sup> → int64 everywhere).

**Example** (official).
```
Input:            Output:
5 3               8
2 4 7 3 5
```
(Split [2,4] | [7] | [3,5]: loads 6, 7, 8 — maximum 8. No 3-way split
beats 8: the largest element is 7, so the answer is ≥ 7, and 7 is
infeasible — [2,4] = 6 fits, but then 7 alone is the next part, and
[3,5] = 8 would overflow it.)

**The move.** Two observations, in order:

1. **MONOTONE PREDICATE.** "Can the array be split into at most k
   parts with every part's sum ≤ C?" is monotone in C: if C works,
   every larger C works (the same split is still valid). Feasible C's
   are a SUFFIX; the answer is the FIRST feasible C — Shape 1.
2. **THE FEASIBILITY CHECK IS GREEDY.** For a fixed C, fill each part
   with as many elements as fit; counting parts greedily is optimal
   because every x<sub>i</sub> ≥ 1 (adding an element never decreases
   a part's sum, so taking the longest possible prefix can only help
   the next part). If the greedy needs more than k parts, C is
   infeasible.

Search range [max(x<sub>i</sub>), sum(x<sub>i</sub>)]: below max(x<sub>i</sub>)
even one element overflows C; at sum(x<sub>i</sub>) one part holds
everything. int64 throughout — the sum reaches 2·10<sup>14</sup>, five
orders of magnitude past int32.

```cpp
while (lo < hi) {
    long long mid = lo + (hi - lo) / 2;   // overflow-safe, round down
    if (feasible(mid)) hi = mid;          // mid works: answer is mid or left
    else               lo = mid + 1;      // mid fails: answer is right of it
}
cout << lo;
```

**Pitfall.** Three, and the first is the chapter's drill. (1) The
feasibility comparison `cur + v > C` is the ENTIRE predicate: flipping
it to `>=` splits one element early, over-counts parts, and makes the
answer 9 instead of 8 on the official example (§5.9 drill 4, verified:
the broken build prints 9; the k=1 and k=n edge fixtures coincidentally
still print their correct answers, 9 and 4 — which is exactly why the
official fixture, and the O(n²k) DP stress oracle, carry the weight).
(2) int32: the sum 2·10<sup>14</sup> is ninety thousand times
int32's 2.1·10<sup>9</sup> ceiling; every intermediate — lo, hi, mid,
cur, the part sums — is long long.
(3) The greedy's "at most k parts" vs the problem's "exactly k parts":
with all x<sub>i</sub> ≥ 1 these are the SAME optimum (any split into
fewer parts can be refined into exactly k parts without increasing any
part's sum), so the feasibility check counts parts and compares to k —
but the equivalence is a theorem, not a whim; the stress oracle is an
exactly-k DP, and it agrees on every instance.

### 5.4.4 OP 5.6 — The k-th smallest pair sum 🟡 (counting as a predicate)

> Original problem written for this book. Tested program:
> `code/ch05_sorting_searching/op5_6_kth_pair_sum.cpp`.

**Definition.** Among all C(n, 2) pairs (i < j) of an array, find the
k-th SMALLEST pair sum (1-indexed).

**Input.** n k, then n integers.
**Output.** The k-th smallest pair sum.
**Scale.** n ≤ 10<sup>5</sup>; k up to C(n,2) ≈ 5·10<sup>9</sup> —
past int32's 2.1·10<sup>9</sup> ceiling, so int64; a<sub>i</sub> ≤
10<sup>9</sup>, so pair sums reach 2·10<sup>9</sup>, which fits int32
by only a 7% margin.

**Worked example** (fixture `op5_6_kth_pair_sum_hand`): {1, 2, 3, 4},
k = 4. The six pair sums are 3, 4, 5, 5, 6, 7 — sorted; the 4th is
**5**.

**The move.** The capstone that fuses §5.2 and §5.4: binary search the
ANSWER X over the value range, and for each candidate X COUNT the
pairs with sum ≤ X. The count is monotone in X (more pairs qualify as
X grows), so "count(X) ≥ k" is a Shape-1 predicate and the answer is
the first X with count(X) ≥ k. Counting is the two-pointer/bounds
trick on the sorted array: for each i, the partners j > i with
a<sub>j</sub> ≤ X − a<sub>i</sub> form a PREFIX of the suffix (i, n);
`upper_bound` finds its end in O(log n). O(n log n) per count, about
31 count passes of 10<sup>5</sup> bound searches at the maximum —
measured 30 ms at n = 10<sup>5</sup>, k = C(n,2).

**Pitfall.** The int64 discipline: k itself (up to 5·10<sup>9</sup>)
and the count accumulator (same scale) are past int32's
2.1·10<sup>9</sup> ceiling — a single `int` there wraps, and the wrap
is silent: the wrapped count is still "a number", so the binary
search converges to a wrong X instead of crashing. The pair sums
(2·10<sup>9</sup>) fit int32 by only 7% — and a naive midpoint
lo + hi reaches 4·10<sup>9</sup>, past it — so keep the whole chain
long long. The search range [a[0]+a[1],
a[n−1]+a[n−2]] (smallest and largest pair sums of the sorted array)
is the two boundary facts; the stress oracle enumerates every pair
sum, sorts, and indexes — O(n² log n) at n ≤ 60, no shared code.

### 5.4.5 The reals and ternary search: the bridge to Chapter 15 §15.7

The same loop searches the REALS — replace "first integer with P(x)"
by "fixed number of iterations shrinking [lo, hi] toward the answer"
and the predicate by a comparison of f(mid) against a threshold — and
the same trick extends to TERNARY search for extrema of unimodal
functions (two mids per step, discard the third of the interval that
cannot contain the peak). Both deserve their own discipline: the
iteration count must be fixed (200 iterations halve any interval
beyond double precision — epsilon comparisons in the loop condition
are a classic hang), unimodality must be REAL (a function with two
peaks breaks ternary search exactly as non-monotonicity breaks binary
search), and the branch direction is decided by the OBJECTIVE
(maximize vs minimize), not by a habit.

That territory — the numerical reference component `ref_numerical`,
the precision-loop proofs, the fence-painting OP that runs all of it —
is **Chapter 15 §15.7**, and this chapter deliberately does not
duplicate it. The division of labor: this chapter owns integer
predicates, bounds, and binary-search-on-answer (§5.3–§5.4 above);
Chapter 15 §15.7 owns the reals and takes the integer discipline as
its prerequisite. When a contest problem asks for a real-valued answer
with 10<sup>−6</sup> precision, come back to §15.7; when it asks for
the smallest feasible integer capacity, you are home.

## 5.5 Structured search: the rotated array 🟡

Every search so far had one of two comforts: the array was sorted
(§5.1–§5.2), or the value space had a monotone predicate (§5.3–§5.4).
OP 5.7 has neither. The array is sorted — then rotated left by an
unknown amount, so [1, 2, 3, 4, 5] became [3, 4, 5, 1, 2]. It is not
globally monotone: the 5 followed by the 1 breaks the order. Yet it
is still searchable, because the rotation leaves a guarantee: the
rotation point splits the array into two ascending runs, and at every
mid of the search, AT LEAST ONE of the two halves is entirely sorted
— and one comparison tells you which. That comparison —
`a[lo] <= a[mid]` — is the structure-recognition move of this
section: the predicate "is the target in the sorted half?" is decided
in O(1), and the search continues in exactly one half. Binary search
without a global invariant: the invariant is LOCAL — the half you
keep is the half that can contain the target, and the half you keep
always has the same shape (a rotation of a sorted array, or fully
sorted).

### 5.5.1 OP 5.7 — Search a rotated sorted array 🟡

> Original problem written for this book. Tested program:
> `code/ch05_sorting_searching/op5_7_rotated_search.cpp`.

**Definition.** A sorted array of DISTINCT values has been rotated
left by an unknown amount; find the 1-based position of a target, or
-1.

**Input.** n, then n distinct integers (a rotation of a sorted
array), then the target x.
**Output.** The 1-based position of x, or -1.
**Scale.** The timing suite runs n = 2·10<sup>5</sup> in 6 ms — the
algorithm is O(log n) whatever the values are.

**Worked examples** (fixtures `op5_7_rotated_search_hand_find` /
`_hand_miss`): array {3, 4, 5, 1, 2}. Target 1 → **4** (the 1-based
position). Target 6 → **-1** (absent; every value is ≤ 5).

**The solution.** One loop, three decisions per step:

```cpp
while (lo < hi) {
    int mid = lo + (hi - lo) / 2;
    if (a[mid] == x) { cout << mid + 1 << "\n"; return 0; }
    if (a[lo] <= a[mid]) {           // left half [lo, mid] sorted
        if (a[lo] <= x && x < a[mid])
            hi = mid;                // target in the sorted left half
        else
            lo = mid + 1;
    } else {                         // right half [mid, hi) sorted
        if (a[mid] < x && x <= a[hi - 1])
            lo = mid + 1;            // target in the sorted right half
        else
            hi = mid;
    }
}
cout << -1 << "\n";
```

Why `a[lo] <= a[mid]` identifies the sorted left half: in a rotated
array of distinct values, the second run's values are all smaller
than the first run's. If the rotation point lies inside [lo, mid],
then a[lo] is a high "tail" value and a[mid] a low "head" value, so
a[lo] > a[mid]; if it lies outside, [lo, mid] is ascending and
a[lo] ≤ a[mid]. (The test needs DISTINCT values — with duplicates,
a[lo] == a[mid] is ambiguous and the problem's classic harder
variant begins. Out of scope here, stated as the spec.)

Given the sorted half, the membership test is an interval check on
its known value range: the left half [lo, mid] holds values in
[a[lo], a[mid]], the right half [mid, hi) holds values in
(a[mid], a[hi−1]]. The kept half always has the same shape, so the
loop's invariant — "the target, if present, is in [lo, hi)" — is
maintained step after step, exactly as in §5.3.

### 5.5.2 The bug the stress suite caught — and the fixtures could not

Here is the chapter's true story, and the reason the harness exists.

The first committed version of the right half's membership test was:

```cpp
if (a[mid] < x && x < a[hi - 1])   // BROKEN: upper end exclusive
```

— a copy of the left half's test, `a[lo] <= x && x < a[mid]`, with
the bounds swapped. It looks symmetric. It is not. The left test's
EXCLUSIVE upper end is licensed: if x == a[mid], the loop has already
returned (the `a[mid] == x` check at the top). The right test's upper
end is a[hi−1] — and NOTHING has compared x to a[hi−1] yet. It is a
real element of the right half, and targets equal to it exist. The
exclusive upper end silently loses exactly those.

The stress suite found it. Seed 353535, the OP stress run, generated
n = 10, array [8, 9, 10, 1, 2, 3, 4, 5, 6, 7], target 7: 7 is the
last element of a half at the decisive step, and the broken build
answered **-1**. The oracle — `rotated_find` in oracles.py, a linear
scan that shares nothing with the two-half machine — said **10**. The
fix is one character: `x <= a[hi - 1]`. Two fixtures now pin it:
`op5_7_rotated_search_edge_stressfail` (the exact stress failure:
→ 10) and `op5_7_rotated_search_edge_minimal` (the minimal case:
[3, 1, 2], x = 2 → 3).

Why did no fixture catch it? Because the bug lives in a boundary case
the generator does not aim at: §5.9 drill 1 breaks the bound and
shows that norot, fullrot, hand_find, and hand_miss all still print
their correct answers — 4, 1, 4, -1. The fixtures pinned what we
imagined; the stress suite wandered where we did not. That is the
division of labor this chapter keeps asking you to respect: fixtures
are hypotheses, stress is exploration, and the bug that survives your
hypotheses is the one that will survive your contest.

**Pitfalls.** Three. (1) The asymmetry above — when you copy a
membership test, audit every bound: which ones has something else
already checked? (2) The distinct-values spec: the a[lo] ≤ a[mid]
test is unsound with duplicates; the committed program states the
spec and keeps the test. (3) The output is 1-based (mid + 1) or -1 —
not 0-based, not a sentinel word.

## 5.6 Searching inside a moving structure 🟡

§5.2's bounds search a static array. Two CSES problems put the
structure under the query's feet: traffic lights INSERT a light
between queries, and room allocation POPs and PUSHes rooms. In both,
the bounds family's job — "find the position or value that brackets
this query" — is done inside a structure that keeps itself sorted.
The set is §5.1's "sort first" made dynamic; the heap is the same
ordered-key lookup with a different extraction order. The measured
cost at maximum constraints: 227 ms and 35 ms against a 1 s limit —
the structures are the solution, not an optimization of it.

### 5.6.1 Problem P5.8 — Traffic Lights 🟡

> Source: [CSES 1163](https://cses.fi/problemset/task/1163) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch05_sorting_searching/p5_8_traffic_lights.cpp`.

**Definition.** A street of length x (positions 0..x) starts with no
traffic lights. n sets of lights are added one after another at
distinct positions; after each addition, print the length of the
longest passage without a traffic light.

**Input.** Line 1: x n — the street length, then the number of sets.
Line 2: n positions p<sub>1</sub>..p<sub>n</sub>.
**Output.** n integers — the longest gap after each addition.
**Constraints.** 1 ≤ x ≤ 10<sup>9</sup>; 1 ≤ n ≤ 2·10<sup>5</sup>;
0 < p<sub>i</sub> < x; all positions distinct.

**Example** (official).
```
Input:            Output:
8 3               5 3 3
3 6 2
```
(After light 3: gaps [0,3] and [3,8], longest 5. After light 6:
gaps 3, 3, 2 → 3. After light 2: gaps 2, 1, 3, 2 → 3.)

**Solution.** Two structures, one lookup per light:

- `set<long long> lights` of light positions, seeded with the
  SENTINELS 0 and x — the street's ends are permanent "lights", so
  the first real light splits the single gap [0, x] just like any
  other.
- `multiset<long long> gaps` of the current gap lengths, seeded with
  {x} — before any light, the whole street is one passage.

For each new light p, BEFORE inserting it: `upper_bound(p)` finds
the first light greater than p (the gap's next end); stepping back
once gives prev. The gap (prev, next) is split into (prev, p) and
(p, next): erase the old length nxt − prv from the multiset, insert
the two halves. The answer is *gaps.rbegin() — the largest gap, one
peek. "Which gap does p fall into?" is §5.2's bounds query run
inside an ordered set that updates between queries.

O(log n) per light, O(n log n) total; measured 227 ms at n =
2·10<sup>5</sup>. The oracle (`traffic_lights_recompute` in
oracles.py) recomputes the longest gap from scratch after every
addition — O(n) per step, O(n²) overall, a TLE at this n; the stress
suite runs it at small n, where the two agree.

**Pitfalls.** (1) Search BEFORE inserting: after p is in the set,
upper_bound(p) lands ON p itself, and the prev/next pair of the
containing gap comes out wrong — the committed code comments this at
the query. (2) The sentinels: without 0 and x, the first light has
no bracketing pair at all — prev/next are undefined. (3) multiset,
not set: gap lengths REPEAT (two gaps of length 3 in the example
above), and set would erase every copy on erase(value); the
committed code erases by iterator — `gaps.erase(gaps.find(nxt -
prv))` — one instance. (4) The input order is x then n — the street
length FIRST; reading it backwards is a silent whole-problem bug.

### 5.6.2 Problem P5.9 — Room Allocation 🟡 (checker)

> Source: [CSES 1164](https://cses.fi/problemset/task/1164) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch05_sorting_searching/p5_9_room_allocation.cpp`. The judge
> accepts ANY valid allocation; the local harness checks with
> `tests/p5_9_room_allocation.check.py`, which calls
> `oracles.valid_room_allocation` — it recomputes the minimum k as
> the maximum CLOSED-interval overlap and validates every room's
> chain, never trusting the solution's own answer.

**Definition.** n customers with arrival and departure days [a, b].
Two customers can share a room iff the first customer's departure is
EARLIER than the second's arrival. Find the minimum number of rooms
and any valid allocation (rooms 1..k, in input order).

**Input.** Line 1: n. Then n lines "a b".
**Output.** Line 1: k. Line 2: the room of each customer, input
order.
**Constraints.** 1 ≤ n ≤ 2·10<sup>5</sup>; 1 ≤ a ≤ b ≤ 10<sup>9</sup>.

**Example** (official).
```
Input:            Output:
3                 2
1 2               1 2 1
2 4
4 4
```
(Customer 1 [1,2] departs day 2; customer 2 arrives day 2 — NOT
strictly earlier, so no sharing. Customer 2 departs day 4; customer 3
arrives day 4 — again no sharing. Customer 3 shares room 1 with
customer 1: departure 2 < arrival 4 ✓. The committed program happens
to print exactly this on the official input; the judge — and the
checker — accept any valid allocation.)

**Solution.** Sort by arrival (ties by departure — any total order
works; equal arrivals can reuse nothing from each other anyway).
Then a min-heap keyed by each room's LAST DEPARTURE holds the
candidate rooms; the top is the room that freed up earliest. For
customer (a, b):

- if the top room's last departure < a (STRICT), REUSE it: pop,
  assign, push (b, same room);
- otherwise open a NEW room.

The heap's comparison key IS the search structure: "is some room
free before day a?" is answered by ONE peek — §5.2's ordered-key
lookup with the structure keyed by departure instead of value.

Why the greedy is optimal: the rooms occupied at any arrival moment
form a clique in the interval graph, whose size is the maximum
overlap — and the maximum overlap is a lower bound on the rooms
needed. The checker recomputes exactly that bound independently: a
sweep that processes +1 at each arrival BEFORE −1 at each departure
on the same day, so two customers touching at a day (b₁ == a₂) count
as overlapping — which is exactly when they CANNOT share (reuse
needs b₁ < a₂, strict). If the greedy ever opened fewer rooms than
the maximum overlap it would be wrong by construction; it never
does.

O(n log n); measured 35 ms at n = 2·10<sup>5</sup>.

**Pitfalls.** (1) The strictness: the test is
`free_rooms.top().first < cu.a`, not `<=`. With `<=`, customer 2 of
the official example reuses customer 1's room (departure 2, arrival
2), the program reports k = 1 — and the checker rejects it: the
sweep's max overlap is 2. The one character between the spec's
"earlier than" and "at or earlier than" is the whole problem. (2)
Output in INPUT order: the committed program stores ans[cu.id] and
prints the array in input order — printing in sorted order is a
different, invalid assignment string. (3) k is not a free choice: it
must equal the maximum overlap; an allocation claiming fewer rooms
than the bound is wrong, whatever it prints.

## 5.7 Order statistics: counting and lifting 🔴

The chapter's two climax problems share one demand: the query is
"how many" or "which is the t-th", over a set that UPDATES between
queries. P5.5 asked yes/no containment — a prefix/suffix sweep
answered it. Counting the same containment needs the ENDS of the
ranges already seen, ordered: an order statistic. P5.10 asks "which
child is the t-th ALIVE one?" n times, with the alive set changing
every answer. Both are answered by the same machine: a Fenwick tree
— Chapter 6 §6.5 builds it; this chapter rides it; Chapter 13 §13.6
runs the same tree over RANKS instead of positions, making the axis
explicit. The bounds walk of §5.3, taken inside a structure.

### 5.7.1 Problem P5.6 — Nested Ranges Count 🔴

> Source: [CSES 2169](https://cses.fi/problemset/task/2169) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch05_sorting_searching/p5_6_nested_ranges_count.cpp`.

**Definition.** Same input as P5.5 (n ranges [x, y], no two
identical). For each range, print how many OTHER ranges it contains,
and how many other ranges contain it — counts, not 0/1.

**Input/Output.** Identical shape to P5.5: line 1, the counts of
ranges contained BY each range (input order); line 2, the counts of
ranges CONTAINING each range.
**Constraints.** 1 ≤ n ≤ 2·10<sup>5</sup>; 1 ≤ x < y ≤
10<sup>9</sup>; no range appears twice.

**Example** (official — the same input as P5.5's).
```
Input:            Output:
4                 2 0 0 0
1 6               0 1 0 1
2 4
4 8
3 6
```
(Range [1,6] contains TWO others: [2,4] and [3,6]. [2,4] is contained
by one. [4,8]: neither. [3,6]: contained by [1,6].)

**Solution.** Keep P5.5's comparator — sort by (start ascending, end
DESCENDING) — then count with two Fenwick passes over compressed
end-values:

- Compress: sort the n end-values, unique them; a rank is
  lower_bound + 1 (the Fenwick tree is 1-indexed). The tree's axis
  is the END value; the STARTS are handled by the sweep order.
- Right-to-left pass: walking i from n−1 down, the inserted set is
  {j : j > i}. In start-ascending order, j > i guarantees
  start<sub>j</sub> ≥ start<sub>i</sub>, so "i contains j" reduces
  to end<sub>j</sub> ≤ end<sub>i</sub> — one prefix count:
  contains[i] = fw.prefix(rank(end<sub>i</sub>)). Query, THEN
  insert: self-exclusion is structural.
- Left-to-right pass: walking up, the inserted set is {j : j < i},
  and contained[i] = i − fw.prefix(rank(end<sub>i</sub>) − 1): of
  the i inserted, those with end ≥ end<sub>i</sub> — the COMPLEMENT
  prefix count. Query, then insert.

Two passes, O(n log n) total; measured 101 ms at n = 2·10<sup>5</sup>
against the 1 s limit — and against the O(n²) pairwise oracle
(`nested_count` in oracles.py) that the stress suite runs at small n.

**Pitfalls.** (1) The complement's rank: prefix(rank − 1) counts
ends STRICTLY below end<sub>i</sub>; prefix(rank) would also
subtract the equal-end inserted ranges — and when end<sub>j</sub> ==
end<sub>i</sub> with start<sub>j</sub> ≤ start<sub>i</sub>, range j
DOES contain range i, so the equal-end pairs must stay in the
complement. Off by one rank, undercount, silently. (2) Query BEFORE
insert: inserting first would count range i's own end in its own
query — every contains[i] over by one. (3) The compression is over
ENDS only: compressing the starts instead answers a different
question. (4) The tree is 1-indexed — rank_of returns lower_bound +
1; a 0-based rank silently reads t[0], which the tree never writes.

### 5.7.2 Problem P5.10 — Josephus Problem II 🔴

> Source: [CSES 2163](https://cses.fi/problemset/task/2163) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch05_sorting_searching/p5_10_josephus_two.cpp`.

**Definition.** n children (numbered 1..n) stand in a circle. The
game removes children one at a time: starting from the first child,
skip k children around the circle and remove the next one; continue
from where the removal left off, with the remaining children. Print
the removal order.

**Input.** Line 1: n k.
**Output.** n integers — the removal order.
**Constraints.** 1 ≤ n ≤ 2·10<sup>5</sup>; 0 ≤ k ≤ 10<sup>9</sup>.

**Example** (official).
```
Input:            Output:
7 2               3 6 2 7 5 1 4
```

**The recurrence, derived (not memorized).** Let i be the 0-based
index of the child just removed, among the m alive children. The
child after it now sits at index i (the removed one is gone).
Skipping k alive children from there and removing the next one lands
at 0-based index **(i + k) mod (m − 1)** in the (m−1)-sized list.
The first removal is at index **k mod n**. Walk it against the
official example, n = 7, k = 2: i₀ = 2 → child 3; (2+2) mod 6 = 4 →
child 6; (4+2) mod 5 = 1 → child 2; (1+2) mod 4 = 3 → child 7;
(3+2) mod 3 = 2 → child 5; (2+2) mod 2 = 0 → child 1; then 4 — the
official output, derived. k = 0 degenerates to removing the first
alive child each step (order 1, 2, …, n), and the recurrence handles
it with no special case.

**The structure.** The state is a dynamic set of ALIVE children, and
every step asks one order-statistic question — "which child is the
(idx+1)-th alive one?" — answered by BINARY LIFTING down a Fenwick
tree of alive flags: start at the largest power of two ≤ n, descend
the tree's spans, taking a span whenever its alive-count is still
below the remaining target; at the end, pos + 1 is the t-th alive
child. It is §5.3's "ask a question whose answer is decided by one
comparison" walk, lifted onto a tree: O(log n) per removal, O(n log
n) total. Measured 27 ms at n = 2·10<sup>5</sup>, k = 10<sup>9</sup>,
against the 1 s limit.

**The guard.** The recurrence divides by (m − 1) — which is 0 on the
last step, m = 1, when there is no "next" removal to compute. The
committed code guards it: `if (m > 1) idx = (idx + k) % (m - 1);`.
Without the guard the program dies with SIGFPE on EVERY input
(§5.9 drill 2 removes it and watches exit 136) — the guard is not
decoration, it is the loop's last step.

**The oracle.** The independence that matters most in this chapter:
`josephus_order` in oracles.py simulates the circle LITERALLY — a
list of children, a pointer that advances k positions and pops — and
shares nothing with the Fenwick machine. The recurrence
(i + k) mod (m − 1) is exactly the kind of formula that looks right
and is wrong off-by-one; a literal simulation is the check that
cannot be fooled by a shared misreading.

**Pitfalls.** (1) The m = 1 divide-by-zero above. (2) The mod on the
FIRST index: k reaches 10<sup>9</sup> while n ≤ 2·10<sup>5</sup> —
the first removal is at k mod n, not k; an unmodded k is a query
past the end of the alive set, and the tree answers with a position
that does not exist. (3) The index is 0-based into the CURRENT alive
list while the tree query is 1-based: kth(idx + 1) — the committed
code's one plus is the whole conversion. (4) The mods are what
guarantee the query is in range: (i + k) mod (m − 1) < m − 1 and
k mod n < n, so idx + 1 is always at most the alive count — drop a
mod and that guarantee goes with it.

## 5.8 Chapter pitfalls checklist

The chapter's bugs and traps, in the order they will bite you — the
first two are this chapter's actual defects: the first caught by the
STRESS SUITE ALONE, the one bug no fixture had thought to write
(§5.5.2); the second a divide-by-zero the committed code guards
against, with drill 2 proving the guard load-bearing. Items 3–18 are
classic traps, flagged as such and anchored to the section where the
chapter defuses them.

1. **The exclusive upper bound that wasn't** (§5.5.2, op5_7's actual
   bug). The right half's membership test copied the left half's
   strict `<` on the top — but a[hi−1] had never been compared to x,
   and targets equal to a half's last element were silently lost:
   [8 9 10 1 2 3 4 5 6 7] with x = 7 answered -1 instead of 10
   (stress seed 353535). The left test's strict top is licensed by
   the early a[mid] == x return; a[hi−1] has no such license. Fix:
   `<=`. Audit every bound you copy.
2. **The last step's divide-by-zero** (§5.7.2, p5_10's committed
   guard). The recurrence (i + k) mod (m − 1) divides by zero at
   m = 1. The guard `if (m > 1)` is load-bearing: drill 2 removes
   it and the program dies with SIGFPE (exit 136) on every input.
3. **The comparator that compares an element to itself** (§5.1.1,
   classic). `<=` where `<` is meant makes comp(a, a) true; the sort
   has undefined behavior — not a wrong answer, UNDEFINED: loops,
   crashes, or silent messes, depending on the input, the library
   version, and the compiler.
4. **The ranking the sort implementation chooses** (§5.1.1–§5.1.2,
   classic). std::sort is unstable; with a comparator that leaves
   records equal, the output order of the ties is implementation-
   defined. Make the order total (a name or id key) — then the
   ranking is a function of the data alone — or use stable_sort.
5. **The tie-break direction as an afterthought** (§5.1.2, §5.1.4,
   classic). Flip the leaderboard's name key and bob/dave swap
   (drill 3); flip P5.5's end tie-break to ascending and [2,4]/[2,9]
   both answer 0 for a relationship that exists. When the sort key
   is not a total order, the tie-break direction IS the
   specification.
6. **lower_bound(x) as "the position of x"** (§5.2.1–§5.2.2,
   classic). It is the START of x's run — and may be n, one past the
   end. Presence is (lo != hi), or the short-circuited
   `fb == n || a[fb] != x` guard; reading a[fb] without the guard is
   a one-past-the-end read on every absent-too-large query.
7. **The bounds crossed** (§5.2.3, classic). upper_bound(L) −
   lower_bound(R) counts the COMPLEMENT of the window inside [L, R]
   — a plausible positive number, not the count. The window is
   [first ≥ L, first > R): left edge with lower_bound, right edge
   with upper_bound.
8. **The partner that is the element itself** (§5.2.4–§5.2.6,
   classic). "Distinct positions" means POSITION, not value: the
   all-equal fixture {3,3,3,3,3} with x = 6 has valid pairs; P5.4's
   bucket scan must check disjointness against BOTH candidate
   indices on BOTH sides (four comparisons). Drill 5 collapses the
   bounds here and every input answers IMPOSSIBLE.
9. **lo = mid with a round-down mid** (§5.3.2, classic). The
   infinite-loop bug class, verified: ref_binary_search with
   `lo = mid` prints "0 0" and then hangs forever on N = 1 (exit
   124) — and piped, not even the first line appears, because stdout
   is block-buffered. Round-down mid pairs ONLY with lo = mid + 1.
10. **Mixed search recipes** (§5.3.2, classic). Round-down mid ↔
    `hi = mid` / `lo = mid + 1`; round-up mid ↔ `lo = mid` /
    `hi = mid − 1`. Crossing the recipes hangs the loop or skips the
    answer; the pairing is the theorem.
11. **The predicate that was not monotone** (§5.3.3, classic).
    Binary search needs ONE flip — false-then-true or true-then-
    false. false-true-false invalidates it, and ternary search does
    not rescue it either (that needs unimodality, one peak). Name
    which way the predicate flips and why, before writing the loop;
    if you cannot, you have a scan in a costume.
12. **int32 where the constraints say int64** (§5.4.3–§5.4.4,
    classic). Array Division's sums reach 2·10<sup>14</sup>, OP 5.6's
    pair counts reach 5·10<sup>9</sup> — both past int32's
    2.1·10<sup>9</sup> ceiling; the pair sums (2·10<sup>9</sup>) fit
    it by only 7%, which is no margin at all. The wrap is SILENT: a
    wrapped count is still a number, and the binary search converges
    to a wrong answer instead of crashing.
13. **The search range without boundary facts** (§5.4.1–§5.4.3,
    classic). Every range endpoint must be a PROVABLE fact: below
    max(x<sub>i</sub>) even one element overflows the capacity; at
    sum(x<sub>i</sub>) one part holds everything; Min Ship's
    [max(w), sum(w)] is valid only because of the D ≥ n branch;
    cows' [0, span] because d = 0 is always feasible. Guessing the
    range is how "the answer is off by the whole range" bugs are
    born.
14. **The feasibility comparison, one character** (§5.4.3, classic —
    drill 4). `cur + v > C` vs `>=`: the >= version splits parts
    early, over-counts, and the official example answers 9 instead
    of 8 — while the k = 1 and k = n fixtures coincidentally still
    print their correct answers (9 and 4). The official fixture and
    the O(n²k) DP oracle carry the weight the edges cannot.
15. **Searching after inserting** (§5.6.1, classic). upper_bound(p)
    AFTER p is in the set lands ON p; the prev/next pair of the
    containing gap comes out wrong. The committed p5_8 queries
    before inserting, and says so in a comment.
16. **The non-strict room test** (§5.6.2, classic). The spec's
    "departure EARLIER than arrival" is b₁ < a₂ strict; `<=` lets
    [1,2] share with [2,4], the program reports k = 1, and the
    checker's max-overlap sweep (which counts b₁ == a₂ as
    overlapping) rejects it. One character between the spec and a
    wrong answer.
17. **The complement prefix counted the wrong side** (§5.7.1,
    classic). contained[i] = i − prefix(rank − 1): prefix(rank)
    would subtract the equal-end inserted ranges too — and equal-end
    pairs with start<sub>j</sub> ≤ start<sub>i</sub> ARE
    containments. Off by one rank, undercount, silently. And
    query-before-insert, or the range counts itself.
18. **The unmodded first index** (§5.7.2, classic). k reaches
    10<sup>9</sup>, n ≤ 2·10<sup>5</sup>: the first removal is at
    k mod n. An unmodded k is an order-statistic query past the end
    of the alive set — the tree answers with a position that does
    not exist.

## 5.9 Practice: drills and extensions

Every drill below is checkable against the harness in
`code/ch05_sorting_searching/` — run `./run_tests.sh` first to see
the 350-check baseline you are modifying (175 fixtures, plain `-O2` +
ASan/UBSan; two stress scripts — cited seed 151515 and OP seed 353535,
100 instances each — covering all 17 answer-producing programs; the
two reference components are fixture-tested against expected outputs
computed independently: `ref_binary_search` against `math.isqrt`
(`ref_ceil_sqrt` in oracles.py), and `ref_bounds` against local
hand-rolled bisects in the generator itself — deliberately NOT
Python's `bisect` module, so the pinned demo matches the hand-rolled
C++ loops it pins).

### Real problems (cited)

All ten have complete solutions and official-example fixtures in
`code/ch05_sorting_searching/` — the sequence below is the chapter.

| # | Problem | Source | Tag | Chapter section |
|---|---|---|---|---|
| P5.1 | [Distinct Numbers](https://cses.fi/problemset/task/1621) | CSES 1621 | 🟢 | §5.1.3 |
| P5.2 | [Sum of Two Values](https://cses.fi/problemset/task/1640) | CSES 1640 | 🟢 | §5.2.4 |
| P5.3 | [Sum of Three Values](https://cses.fi/problemset/task/1641) | CSES 1641 | 🟢 | §5.2.5 |
| P5.4 | [Sum of Four Values](https://cses.fi/problemset/task/1642) | CSES 1642 | 🟡 | §5.2.6 |
| P5.5 | [Nested Ranges Check](https://cses.fi/problemset/task/2168) | CSES 2168 | 🟡 | §5.1.4 |
| P5.6 | [Nested Ranges Count](https://cses.fi/problemset/task/2169) | CSES 2169 | 🔴 | §5.7.1 |
| P5.7 | [Array Division](https://cses.fi/problemset/task/1085) | CSES 1085 | 🟡 | §5.4.3 |
| P5.8 | [Traffic Lights](https://cses.fi/problemset/task/1163) | CSES 1163 | 🟡 | §5.6.1 |
| P5.9 | [Room Allocation](https://cses.fi/problemset/task/1164) | CSES 1164 | 🟡 | §5.6.2 |
| P5.10 | [Josephus Problem II](https://cses.fi/problemset/task/2163) | CSES 2163 | 🔴 | §5.7.2 |

### Original problems (written for this book)

The seven OPs are fully implemented, fixture-tested, and stress-tested
in the harness — each one below already has its answer committed next
to it:

| # | Problem | Tag | Chapter section |
|---|---|---|---|
| OP 5.1 | First and last occurrence, by hand | 🟢 | §5.2.2 |
| OP 5.2 | Counting a value range | 🟢 | §5.2.3 |
| OP 5.3 | Aggressive cows | 🟡 | §5.4.1 |
| OP 5.4 | Min ship capacity | 🟡 | §5.4.2 |
| OP 5.5 | The leaderboard: a total-order comparator | 🟢 | §5.1.2 |
| OP 5.6 | The k-th smallest pair sum | 🟡 | §5.4.4 |
| OP 5.7 | Search a rotated sorted array | 🟡 | §5.5.1 |

### Drills

1. **The boundary the stress suite caught.** In
   `op5_7_rotated_search.cpp`, change `x <= a[hi - 1]` to
   `x < a[hi - 1]`. Predict before running: the two fixtures that
   pin the original bug fail — they should. Run: stressfail prints
   **-1** instead of 10, minimal prints **-1** instead of 3
   (verified) — but norot, fullrot, hand_find, and hand_miss all
   still print their CORRECT answers (4, 1, 4, -1, verified): the
   bug lives in a boundary case only the stress generator aims at.
   Restore; observe 10 and 3. Lesson: the two membership tests look
   like symmetric copies and are not — each bound's inclusivity is
   licensed by whether something else already tested that value, and
   only a[hi−1] lacked one.
2. **The guard that "never fires".** In `p5_10_josephus_two.cpp`,
   remove the `if (m > 1)` guard around
   `idx = (idx + k) % (m - 1);`. Predict before running: the last
   step's update never executes, so nothing breaks. Run: **SIGFPE,
   exit 136** on every input including the official one (verified) —
   the loop REACHES m = 1, and (idx + k) % 0 is an integer division
   by zero, not a skip. Restore; observe 3 6 2 7 5 1 4. Lesson: a
   guard whose condition you believe can never hold is exactly the
   guard that is load-bearing — run the removal and watch it fire.
3. **The tie-break direction.** In `op5_5_leaderboard.cpp`, flip
   `return a.name < b.name;` to `>`. Predict before running: bob and
   dave — identical on every numeric key — swap. Run: the ranking
   becomes carol, **dave, bob**, alice, eve (verified). Restore;
   carol, bob, dave, alice, eve. Lesson: when the sort key is not a
   total order, the tie-break direction is part of the
   specification — and §5.1.1's instability argument means no
   implementation is allowed to choose.
4. **The feasibility comparison, one character.** In
   `p5_7_array_division.cpp`, change `if (cur + v > C)` to `>=`.
   Predict before running: the official example's answer shifts.
   Run: the official fixture prints **9** instead of 8 (verified) —
   but the k = 1 and k = n edge fixtures coincidentally still print
   their correct answers (9 and 4, verified): splitting parts early
   over-counts only when a part would exactly fill, which the
   extreme k's never do. Restore; observe 8. Lesson: know which
   fixture carries the weight — the official example and the stress
   suite's O(n²k) DP oracle pin the interior behavior the edges
   cannot see.
5. **The bounds that made every range empty.** In
   `p5_2_sum_two_values.cpp`, replace the upper_bound line with
   `auto hi = lower_bound(v.begin(), v.end(), make_pair(need, INT_MIN));`.
   Predict before running: with INT_MIN on both ends, both bounds
   land on the run's first element — every [lo, hi) window is empty.
   Run: **IMPOSSIBLE on every input** (verified) — the official
   example, the all-equal duplicate fixture, everything. Restore;
   observe 4 2 on the official input (a valid pair — positions 4 and
   2, values 1 + 7 = 8; CSES's example prints 2 4, the judge accepts
   both) and 1 2 on the all-equal fixture. Lesson: the two bounds
   are a PAIR with distinct jobs (first ≥ vs first >); collapsing
   them to one call does not degrade the answer, it deletes it.

**What to solve next.** The most valuable drill in this chapter is
still in-house: re-solve the two 🔴 problems (P5.6 Nested Ranges
Count, P5.10 Josephus Problem II) and OP 5.7 from scratch, against
the committed fixtures, without reading the solutions — then run the
five drills above and watch the harness tell you the truth. The CSES
problem set has three more problems in this chapter's toolkit, each
verified live against the problem set:

| Problem | Source | What it asks for |
|---|---|---|
| [Josephus Problem I](https://cses.fi/problemset/task/2162) | CSES 2162 | n ≤ 2·10⁵; every OTHER child removed (k = 1 fixed). Example: 7 → 2 4 6 1 5 3 7. P5.10's mechanism with k = 1 — a queue simulation answers it directly, and the same Fenwick lifting answers it too; the warmup that proves the recurrence before the general k |
| [Movie Festival II](https://cses.fi/problemset/task/1632) | CSES 1632 | n ≤ 2·10⁵, k club members; the maximum number of movies the club can watch ENTIRELY. Example: 5 2 with (1,5)(8,10)(3,6)(2,5)(6,9) → 4. P5.9's heap flipped: a multiset of members' end times instead of rooms' departures, and "end ≤ next start" instead of "departure < arrival" — the same structure-search move with k parallel schedules, and the strictness difference (point-touching is FINE here) is exactly the precision §5.6.2 drills |
| [Maximum Subarray Sum II](https://cses.fi/problemset/task/1644) | CSES 1644 | n ≤ 2·10⁵; the maximum-sum subarray whose length is between a and b. Example: 8 1 2 with -1 3 -2 5 3 -5 2 2 → 8. Prefix sums turn the subarray into a PAIR of indices — the same reordering move as P5.3's "fix one, search the rest" — and the length window [a, b] is maintained by a sliding minimum over prefix sums: P5.3's two-ended cursors grown into §6.3.2's sliding-window-minimum machinery |

---

## 5.10 Where this chapter leads

- **Chapter 6 builds the structures this chapter rode.** §6.5's
  Fenwick tree is the machine §5.7 used before it existed here —
  build it, and P5.6's two passes and P5.10's binary lifting are the
  same code with a name. §6.2's prefix sums are the static twin of
  §5.6's gap bookkeeping: with every light pre-placed, Traffic
  Lights is one sort and one pass over the gaps — the incremental
  multiset is what the updates cost. And §6.3's monotonic stacks and
  deques are where the solve-next problems' "sliding minimum" lives
  (Maximum Subarray Sum II's window minimum is §6.3.2's exact
  machinery): this chapter's "ask a question decided by one
  comparison" becomes Chapter 6's "maintain order so every query is
  one lookup".
- **Chapter 13's compass, applied.** §13.6 makes the axis the
  organizing principle — "compress the values to ranks, then run a
  Fenwick tree over ranks" — the move P5.6 uses locally (compress
  the end-values) and P5.10 lifts (the tree answers "which is the
  t-th alive one?"). P13.5's Salary Queries — count salaries in
  [a, b] under point updates — are the counting twin: same tree,
  value axis, and there the compression is not a preprocessing step
  but the problem's shape. The axis is the lesson: position, value,
  or rank — decide which, then the tree is the same.
- **Chapter 15 §15.7 owns the reals.** The integer discipline of
  §5.3–§5.4 — fixed loop shapes, provable range endpoints,
  overflow-safe midpoints — is its prerequisite. Ternary search, the
  fixed-iteration precision loop, and the unimodality proof
  obligations live there (the `ref_numerical` component and the
  fence-painting OP 15.7), and §5.4.5 is the bridge: when a problem
  asks for a real answer with 10<sup>−6</sup> precision, §15.7 is
  home; when it asks for the smallest feasible integer capacity, you
  are here.
- **Chapter 11 owns the proofs.** Every greedy this chapter stated
  — leftmost cow placement, longest-prefix part filling, the
  earliest-free room, and the max-overlap lower bound that makes
  room allocation optimal — is an exchange argument or a perfect-
  graph fact waiting to be written. This chapter's rule was "state
  it, check it against an oracle"; Chapter 11's rule is "prove it".
- **Backwards: Chapter 4's blocks, named.** §4.3.1's divisor-block
  sums are binary search on a monotone quotient in disguise — the
  first time the book met the pattern. Chapter 5 made it explicit:
  the predicate, the shape, the loop, the range. And the constraint
  compass (Chapter 3's thesis, executed on number theory in Chapter
  4 §4.1) is executed here on arrays: every section opens with the
  constraint that kills the naive route — n² TLEs at 2·10<sup>5</sup>
  — buying the bounds family, the ordered structures, and the tree.

Name the structure first — sorted, monotone, rotated, or dynamic —
and the search is short once the structure is named. When the
structure updates between queries, the question is no longer "where
is the value?" but "what ORDER do I maintain, and which single
lookup answers the query?" — and when a boundary looks symmetric to
another boundary you already handled, audit it: this chapter's one
stress-caught bug was a copied test whose upper end had no license.

*End of chapter. Code: `code/ch05_sorting_searching/` — 19 programs
(2 reference components + 10 cited-problem solutions + 7 original
problems), 350/350 tests passing under `./run_tests.sh` (175 fixtures
× plain `-O2` + ASan/UBSan), and 2 stress scripts × 100 instances
(cited seed 151515, OP seed 353535) cross-checking every
answer-producing program against oracles that share no code with it —
Python bisect for the bounds family's occurrences and counts, O(nᵏ)
enumeration for the sum-of-k validators, pairwise containment for
the nested-ranges counts, an O(n²k) DP for Array Division,
from-scratch gap recomputation for Traffic Lights, a max-overlap
sweep for Room Allocation, a literal circle-pointer simulation for
Josephus II, exhaustive candidate-distance scans for Aggressive
Cows, and `math.isqrt` for the ceiling square root. Every official
example of every cited problem is a committed test fixture.*
