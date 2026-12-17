# Chapter 6 · Data Structures

> **Goal.** By the end of this chapter you will look at a problem that says
> *"given an array, answer many questions about its ranges"* and immediately know
> which of six workhorses fits — prefix sums, difference arrays, monotonic
> stack/deque, union–find, Fenwick tree, sparse table — and implement each one
> from memory.

Every structure here answers the same three questions. Ask them in order:

1. **What is being asked?** sum? min? max? "nearest bigger element"? same group?
2. **Does the data change** between queries (dynamic), or is it fixed (static)?
3. **How many operations?** With n, q ≤ 2·10⁵, your budget is roughly 2·10⁷
   elementary operations per second of time limit — a conservative planning
   rate for structure choices whose inner-loop constants are not yet known
   (Chapter 3 §3.1.2 reconciles it with the 10⁸ planning rule: same model,
   two levels of uncertainty, and the structure verdict below is the same at
   either rate) — so O(n log n) fits, O(n²)
   does not (4·10¹⁰ is hopeless). This is Chapter 3's constraint-reading skill
   applied to structure choice.

**Code for this chapter** lives in `code/ch06_data_structures/`. Every program is
a complete, tested solution you can compile and run:

```bash
cd code/ch06_data_structures
./run_tests.sh        # compiles all 19 programs, runs 24 tests against official examples
```

Difficulty tags: 🟢 easy · 🟡 medium · 🔴 hard.

**Every practice problem is inlined in this chapter.** Each "Try it" box below
contains the full problem definition (paraphrased, with source attribution and
the original link so you can submit) and its complete solution, with the tested
reference program in `code/ch06_data_structures/` named beside it. You never
need to leave the chapter to read a problem or check an idea — and the solution
code is verified against the judges' official examples, not just eyeballed.

---

## 6.1 The decision table

| The question | Data | Structure | Build | Per op | Section |
|---|---|---|---|---|---|
| Range sum | static | **prefix sums** | O(n) | O(1) | §6.2.1 |
| Sub-rectangle sum | static | **2D prefix sums** | O(rc) | O(1) | §6.2.2 |
| Range *add*, read once at the end | offline | **difference array** | O(n) | O(1) | §6.2.3 |
| Nearest bigger/smaller element | static | **monotonic stack** | O(n) | — | §6.3.1 |
| Max/min of every sliding window | static | **monotonic deque** | O(n) | — | §6.3.2 |
| Merge groups; "same group?" | unions only | **union–find (DSU)** | O(n) | O(α(n)) | §6.4 |
| Range sum + point updates | dynamic | **Fenwick tree** | O(n log n) | O(log n) | §6.5 |
| Range min/max, no updates | static | **sparse table** | O(n log n) | O(1) | §6.6 |
| Range min/max *with* updates | dynamic | **segment tree** | O(n) | O(log n) | §6.7, Ch. 13 |
| Range *updates* + sums, interleaved | dynamic | **lazy segment tree** | O(n) | O(log n) | §6.7, Ch. 13 |

Memorize the shape of this table, not the code — the code follows from the idea
in each section below.

---

## 6.2 Prefix sums

### 6.2.1 One dimension: O(1) range sums 🟢

**Core idea.** Store running totals:

```
pre[i] = a[1] + a[2] + … + a[i]        (pre[0] = 0, a sentinel)
sum(l..r) = pre[r] − pre[l−1]
```

One O(n) pass builds the table; every query is a single subtraction. The
sentinel `pre[0] = 0` and 1-based indexing are deliberate: they make the
`l = 1` case work with no special-casing. Mixing 0-based and 1-based indexing
is the single most common source of off-by-one wrong answers in this chapter.

**Why the subtraction is exact.** Both prefixes share the same head — everything
up to `l−1` — so subtracting cancels it and leaves precisely the query range:

```
pre[r]     = [a[1] … a[l−1]] [a[l] … a[r]]
pre[l−1]   = [a[1] … a[l−1]]
             ----------------------------
difference =                [a[l] … a[r]]   ✓
```

Nothing is approximated, nothing is double-counted: prefix sums are an exact
change of basis on the array. That is also why they are *only* good for one
kind of question — see the generalization below.

**Reference implementation** — `code/ch06_data_structures/prefix_sum_1d.cpp`:

```cpp
// pre[i] = sum of a[1..i]; pre[0] = 0 sentinel.
vector<ll> pre(n + 1, 0);
for (int i = 1; i <= n; i++) {
    ll x;
    cin >> x;
    pre[i] = pre[i - 1] + x;
}

// query (l, r):
cout << pre[r] - pre[l - 1] << '\n';
```

**Worked example.** `a = [1, 2, 3, 4, 5]` gives `pre = [0, 1, 3, 6, 10, 15]`.
Query `(2, 5)`: `pre[5] − pre[1] = 15 − 1 = 14 = 2+3+4+5`. ✓ (This is exactly
`tests/prefix_sum_1d.in`.)

**Generalization: what prefix sums *can* answer.** The trick works for any
merge operation that has an **inverse you can subtract/undo** — in algebra
language, any *group*:

| Operation | Undo | Works? |
|---|---|---|
| sum | subtract | ✓ |
| XOR | XOR again | ✓ |
| product of nonzero numbers | divide | ✓ |
| min / max | *(none)* | ✗ |
| count of "≥ x" marks | subtract counts | ✓ (marks are just 0/1 sums) |

Range **min** has no inverse: `min(1..5) = 1` tells you nothing about what to
remove to get `min(2..5)` — one small element early in the array poisons every
prefix minimum forever (concrete counterexample in §6.5, Problem P6.9). That
is why min needs the sparse table (§6.6) instead. Keep "group vs. monoid" in
your vocabulary — Chapter 13 and Chapter 15 reuse it constantly.

**Pitfalls.**

- **Overflow.** n = 2·10⁵ elements of size 10⁹ sum to 2·10¹⁴ — far beyond
  `int` (max ≈ 2.1·10⁹). Prefix sums live in `long long`. Nearly every
  wrong answer on the first attempt at this topic is an overflow.
- Reading input into a copy: `for (int x : a) cin >> x;` compiles, runs, and
  silently leaves `a` all zeros. You need `for (int &x : a)`. (We hit this
  exact bug writing this chapter's code — the test suite caught it.)
- The *elements* may fit in `int` while the *prefixes* do not. Type the prefix
  array by the sum bound, not the element bound.

**Cost.** O(n) build, O(1) query, O(n) memory (you can even overwrite `a`
itself with the prefixes when the original values are no longer needed).

**A real case, phrased as a contest problem.** A city bike-share logs total
rentals per day, and analysts re-ask *"total rentals between day l and day r"*
hundreds of times — weekly reports, surge pricing, station rebalancing. In
contest clothing:

> Given r[1..n] (rentals on day i), answer q queries (l, r): the sum of r[i]
> over i ∈ [l, r]. 1 ≤ n, q ≤ 2·10⁵.

Real-feeling data: `r = [120, 95, 140, 88, 200, 150, 110]` for one week
(weekend spikes on days 5–6). Build `pre = [0, 120, 215, 355, 443, 643, 793,
903]`; the query (3, 6) is then a single subtraction: `pre[6] − pre[2] = 793 −
215 = 578` = 140+88+200+150 ✓. One O(n) build, and every "how busy was this
stretch?" question — however many arrive — costs one subtraction forever. This
exact shape is CSES 1646 (P6.1, below).

#### Problem P6.1 — Static Range Sum Queries 🟢

> Source: [CSES 1646](https://cses.fi/problemset/task/1646) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch06_data_structures/p6_1_static_range_sum.cpp`.

**Definition.** You are given an array of n integers. Process q queries of the
form: *what is the sum of the values in range [a, b]?*

**Input.** First line: n and q. Second line: the n values. Then q lines, each
with two integers a and b (1 ≤ a ≤ b ≤ n).
**Output.** One line per query: the sum.
**Constraints.** 1 ≤ n, q ≤ 2·10⁵; 1 ≤ xᵢ ≤ 10⁹.

**Example** (official).
```
Input:            Output:
8 4               11      // 2+4+5
3 2 4 5 1 1 5 3   2       // 1+1
2 4               24      // whole array
5 6               4       // single element
1 8
3 3
```

**Solution.** This is §6.2.1 wearing contest clothing: nothing changes between
queries, so build `pre` once and answer with one subtraction. The only decision
is the type: 2·10⁵ · 10⁹ = 2·10¹⁴ needs `long long`.

```cpp
vector<ll> pre(n + 1, 0);
for (int i = 1; i <= n; i++) { ll x; cin >> x; pre[i] = pre[i - 1] + x; }
// per query:
cout << pre[r] - pre[l - 1] << '\n';
```

O(n + q). That is the entire problem — its purpose is to make the build–query
reflex automatic.

#### Problem P6.2 — Ilya and Queries 🟢

> Source: [Codeforces 313B](https://codeforces.com/problemset/problem/313/B)
> (★1100) — paraphrased. Tested program:
> `code/ch06_data_structures/p6_2_ilya_queries.cpp` (both official examples in
> `tests/`).

**Definition.** You are given a string s = s₁s₂…sₙ consisting only of the
characters `.` and `#`, and m queries. Each query is a pair (l, r) with
1 ≤ l < r ≤ n, and its answer is: *how many integers i with l ≤ i < r satisfy
sᵢ = sᵢ₊₁?*

**Input.** First line: the string (2 ≤ n ≤ 10⁵). Next line: m (1 ≤ m ≤ 10⁵).
Then m lines with l and r.
**Output.** m answers, in order.
**Constraints.** As above; 1 ≤ l < r ≤ n.

**Example** (official).
```
Input:            Output:
......            1       // i=3: s3=s4
4                 1       // i=2: s2=s3
3 4               5       // i=1..5: all equal
2 6               4       // i=2..5
1 6
2 6
```

**Solution.** The query counts occurrences of a 0/1 property inside a range —
exactly the "count marks" row of the generalization table. Define the indicator

```
g[i] = 1 if s[i] = s[i+1], else 0        (pairs i = 1..n−1)
```

and prefix-sum it: `pre[t] = g[1] + … + g[t−1]` (so `pre[1] = 0`, since there
are no pairs before position 1). Then the answer to (l, r) is `pre[r] − pre[l]`
… careful — let's do the index algebra once, explicitly, because this is where
everyone's first attempt goes wrong:

- The query wants pairs with index i ∈ [l, r−1] (1-based pairs).
- Define `pre[t]` = number of equal pairs among pair-indices 1..t−1, i.e.
  `pre[t] = Σ_{j=1..t−1} g[j]`. In 0-based C++ terms with `pre` of size n:
  `pre[0] = 0; pre[i+1] = pre[i] + (s[i] == s[i+1])`.
- Pairs in [l, r−1] (1-based) = 0-based pair indices [l−1, r−2] →
  answer = `pre[r−1] − pre[l−1]`.

```cpp
string s; cin >> s;
int n = (int)s.size();
vector<int> pre(n, 0);
for (int i = 0; i + 1 < n; i++)
    pre[i + 1] = pre[i] + (s[i] == s[i + 1]);
// per query (l, r), 1-based:
cout << pre[r - 1] - pre[l - 1] << '\n';
```

Check on the official example: `pre = [0,1,2,3,4,5]`; query (3,4) →
`pre[3] − pre[2] = 1` ✓; query (1,6) → `pre[5] − pre[0] = 5` ✓.

O(n + m). **Lesson:** when a problem counts something over ranges, the first
question is "what is the 0/1 (or numeric) contribution of each *element* or
*pair*?" — build that array, prefix-sum it, and let the index algebra (done
once, on paper, with a tiny example) carry the rest. The second official
example (`#..###`, in `tests/p6_2_ilya_queries_b.in`) is the tiebreaker test
for exactly this algebra — run it.

### 6.2.2 Two dimensions: sub-rectangle sums 🟢

**Core idea.** Let `pre[i][j]` = sum of the rectangle from `(1,1)` to `(i,j)`.
Build it with the 2D recurrence, and answer a query `(r1,c1)–(r2,c2)` by
inclusion–exclusion — take the big rectangle, subtract the two side strips,
add back the corner you subtracted twice:

```cpp
pre[i][j] = x + pre[i-1][j] + pre[i][j-1] - pre[i-1][j-1];   // build

// query:
ll ans = pre[r2][c2] - pre[r1-1][c2] - pre[r2][c1-1] + pre[r1-1][c1-1];
```

**Why inclusion–exclusion, visually.** The four prefix rectangles tile the
plane around the query rectangle:

```
                c1-1        c1              c2
           +-------------+-----------------+
           |             |                 |
   r1-1    |  pre[r1-1]  |   pre[r1-1][c2] |   subtract the top strip
           |  [c1-1]     |    (and left     |   and the left strip …
           |   (corner,  |     strip below) |   … but the corner overlaps
           |   counted   +-----------------+     both → add it back
   r2      |   twice)    |    TARGET       |
           +-------------+-----------------+
```

`pre[r2][c2]` covers everything up to the target's bottom-right corner;
subtracting `pre[r1-1][c2]` (top) and `pre[r2][c1-1]` (left) removes the corner
`pre[r1-1][c1-1]` twice, so it comes back once. **Draw this diagram before
coding any 2D prefix problem** — the missing `+` corner is the single most
common 2D wrong answer in the chapter.

**Reference implementation** — `code/ch06_data_structures/prefix_sum_2d.cpp`.

**Worked example.** For the matrix
`[[1,2,3],[4,5,6],[7,8,9]]`, query rows 1–2, cols 1–2:
`pre[2][2] − pre[0][2] − pre[2][0] + pre[0][0] = 12 = 1+2+4+5`. ✓

**Memory and type sizing.** A 1000×1000 grid of 0/1 marks fits in `int`
(10⁶ cells); a 10⁶-cell grid of values up to 10⁶ does **not** (total 10¹²) —
size the accumulator by `cells × max value`, the same overflow math as 1D.
For very large grids prefer one flat `vector<ll> pre((r+1)*(c+1))` over
`vector<vector<ll>>`: one allocation, better cache locality, no per-row
overhead.

**Pitfall.** Forgetting the `+ pre[r1-1][c1-1]` term. Draw the four regions
before coding; the corner is double-subtracted and must come back.

**A real case, phrased as a contest problem.** An irrigation cooperative
measures soil-moisture indexes on an r×c grid of field plots, and each farmer
asks *"what is the total moisture index inside my rectangular plot?"* —
thousands of plot queries per season against a survey that changes only when
the next survey ships. In contest clothing:

> Given an r×c grid of values, answer q queries (r1, c1, r2, c2): the sum of
> the values inside the axis-aligned rectangle.

Real-feeling data: a 3×4 survey `[[4,0,2,1],[3,5,0,2],[1,1,4,3]]`; the plot
query rows 2–3 × cols 2–3 covers the values 5, 0, 1, 4. Inclusion–exclusion on
the built table: `pre[3][3] − pre[1][3] − pre[3][1] + pre[1][1] = 20 − 6 − 8 +
4 = 10` = 5+0+1+4 ✓. The same table answers *every* plot at the same cost —
which is exactly why survey agencies build it once per season. The
mark-counting version (trees in a forest) is CSES 1652, P6.3 below.

#### Problem P6.3 — Forest Queries 🟡

> Source: [CSES 1652](https://cses.fi/problemset/task/1652) — paraphrased.
> Tested program: `code/ch06_data_structures/p6_3_forest_queries.cpp`.

**Definition.** You are given an n×n grid representing a forest map. Each
square is either empty (`.`) or contains a tree (`*`). The upper-left square is
(1,1), the lower-right is (n,n). Process q queries: *how many trees are inside
the given rectangle?*

**Input.** First line: n and q. Then n lines of n characters describing the
forest. Then q lines, each with four integers **y₁, x₁, y₂, x₂** — the corners
of a rectangle (rows first!).
**Output.** One line per query: the tree count.
**Constraints.** 1 ≤ n ≤ 1000; 1 ≤ q ≤ 2·10⁵; 1 ≤ y₁ ≤ y₂ ≤ n;
1 ≤ x₁ ≤ x₂ ≤ n.

**Example** (official).
```
Input:            Output:
4 3               3       // rows 2-3, cols 2-4: (.**)+(*..)
.*..              1       // row 3, col 1: *
*.**              2       // rows 1-2, cols 1-2: (.*)+(*.)
**..
****
2 2 3 4
3 1 3 1
1 1 2 2
```

**Solution.** Marks are 0/1, so "sum of a sub-rectangle" = §6.2.2 verbatim
with `tree = (ch == '*')` in the build. Two contest-specific notes:

1. **Type:** at most n² = 10⁶ trees — `int` suffices for both grid and prefix.
   (If the grid were 10⁵×10⁵ implicitly, you'd need `long long`; here you don't.)
2. **Input order is y (row) first.** The query line is `y1 x1 y2 x2`, so the
   formula is `pre[y2][x2] − pre[y1−1][x2] − pre[y2][x1−1] + pre[y1−1][x1−1]`.
   Swapping x and y compiles fine and answers every query wrong — a classic
   silent failure.

```cpp
vector<vector<int>> pre(n + 1, vector<int>(n + 1, 0));
for (int i = 1; i <= n; i++) {
    string row; cin >> row;
    for (int j = 1; j <= n; j++) {
        int tree = (row[j - 1] == '*');
        pre[i][j] = tree + pre[i - 1][j] + pre[i][j - 1] - pre[i - 1][j - 1];
    }
}
// per query (y1, x1, y2, x2):
cout << pre[y2][x2] - pre[y1-1][x2] - pre[y2][x1-1] + pre[y1-1][x1-1] << '\n';
```

O(n² + q). **Generalization worth filing away:** the same table answers "count
marks in a rectangle" for *any* mark type — mines, buildings, flooded cells —
and "sum values in a rectangle" when the cells carry weights. If the forest
gains *updates* (a tree is cut down between queries), this structure dies and
you need a 2D Fenwick tree (§6.5 box) or, brutally, offline processing.

### 6.2.3 Difference arrays: O(1) range updates 🟢

**Core idea.** A prefix-sum pass turns an array into its differences
(`diff[i] = a[i] − a[i−1]`). Run the movie backwards: maintain `diff`, and one
final prefix-sum pass recovers the array. Then *adding v to a[l..r]* is just
two point updates:

```
diff[l] += v;   diff[r+1] -= v;
```

All m updates cost O(m); reconstructing costs O(n). Nothing else.

**Why two point updates suffice.** Adding v to every position in [l, r] raises
the *difference at l* by v (the step up into the range) and *lowers the
difference at r+1* by v (the step back down out of the range). Every internal
difference inside [l, r] is unchanged — and the final prefix-sum pass "integrates"
the two spikes back into a plateau. The difference array is the exact inverse
transform of the prefix-sum array: one is the derivative, the other the
integral. Everything in this section is that one sentence wearing code.

**Reference implementation** — `code/ch06_data_structures/difference_array.cpp`:

```cpp
vector<ll> diff(n + 2, 0);
while (q--) {
    int l, r; ll v;
    cin >> l >> r >> v;
    diff[l] += v;
    diff[r + 1] -= v;
}
ll cur = 0;
for (int i = 1; i <= n; i++) {
    cur += diff[i];                       // cur is now a[i]
    cout << cur << (i == n ? '\n' : ' ');
}
```

**Worked example.** n = 5, updates `(1,3,+2), (2,4,+3), (4,5,+1)`:

| step | diff[1..6] |
|---|---|
| start | 0 0 0 0 0 0 |
| (1,3,+2) | **2** 0 0 **−2** 0 0 |
| (2,4,+3) | 2 **3** 0 **−1** **−3** 0 |
| (4,5,+1) | 2 3 0 **0** −3 **−1** |

Prefix sums of the final row: `2 5 5 4 1`. ✓ (matches `tests/difference_array.out`)

**Bonus: 2D difference arrays (offline rectangle increments).** The same duality
extends to grids: to add v to every cell of rectangle (r1,c1)–(r2,c2), touch
four corners of the difference grid,

```cpp
diff[r1][c1]     += v;  diff[r1][c2 + 1] -= v;
diff[r2 + 1][c1] -= v;  diff[r2 + 1][c2 + 1] += v;
```

and run the 2D prefix-sum pass (§6.2.2's recurrence, now *on the difference
grid*) once at the end. O(1) per rectangle update, O(rc) total — but still
offline-only.

**Pitfalls.**

- Size `diff` as **n+2**: the update `diff[r+1]` can touch index n+1.
- **This is an offline tool.** It works only when every update happens before
  you read the array. The instant queries interleave with updates ("add 5 to
  [l,r], *now* what is the sum of [x,y]?"), you need the Fenwick tree (§6.5)
  or a lazy segment tree (§6.7, Ch. 13). Recognizing which side of that line
  a problem is on *is* the skill — see Problem P6.10 in §6.7, where CSES makes
  them interleave on purpose.

**A real case, phrased as a contest problem.** A mountain forecast office
issues seasonal announcements — *"snowpack in valley segment [l, r] will gain
X cm"* — and at season's end needs the final depth profile of every valley.
Nobody asks mid-season; all announcements arrive before any question. In
contest clothing:

> n valleys, m announcements (l, r, v). Print the final total change of each
> valley after all announcements. 1 ≤ n, m ≤ 2·10⁵.

Real-feeling data: n = 6, announcements (2,4,+3), (1,1,+5), (3,6,−2). Each
announcement touches two slots of the difference grid; with `diff` sized n+2:

| idx | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| diff | **+5** | +3−5 = **−2** | **−2** | 0 | **−3** | 0 | **−2** |

One prefix-sum pass over it: `5 3 1 1 −2 −2` — valley 3 gained +3 then −2 →
+1 ✓. Note slot 7 = n+1 holding the −2 from the last announcement: that spike
is never read, and it is exactly why `diff` needs **n+2** slots. The stadium
version of this story is OP 6.3; the skill being tested is recognizing "all
updates, then all reads" — the moment a question interrupts, you are in §6.5
or §6.7 territory.

---

## 6.3 Monotonic stacks and deques

These two structures answer "nearest bigger element" style questions in
**linear time** — something no comparison-based method can do — by throwing
away elements that can *never matter again*. The trick is always the same:
find the element that makes another one permanently useless, and delete it.

**The domination principle.** Suppose i < j and `a[j] ≤ a[i]`. Then for *every*
position p < i, the "nearest greater element to the right of p" can never be j:
if j qualified at all (a[j] > a[p]), then i qualifies too — i sits between p
and j, so it is closer to p, and a[i] ≥ a[j] > a[p]. So j's answer, whenever
it exists, is preempted by a nearer, no-smaller element. **Delete j forever.**
Every monotonic-container algorithm in this section is an implementation of
this one sentence. The direction matters: the preemptor must lie *between* p
and j — in `1, 5, 6`, the 6 to the right of 5 does not stop 5 from being the
nearest greater for the 1.

**Why it is O(n) although one step looks O(n).** Each index is pushed exactly
once and popped at most once, so the total number of pops across the whole run
is at most n. The scary inner `while` loop is paid for by the `push` that came
before it — the classic *aggregate method* of amortized analysis (Chapter 3):
total work = pushes + pops ≤ 2n, even though a single step can pop k elements.

### 6.3.1 Next greater element: monotonic stack 🟡

**Problem shape.** For each position `i`, find the nearest `j > i` with
`a[j] > a[i]` (or report that none exists).

**Core idea.** Scan **right to left**, keeping a stack of candidate answers —
indices whose values are strictly *increasing* from top to bottom. For the
current `a[i]`:

1. Pop everything with value ≤ `a[i]` — by the domination principle those
   positions can never be the "next greater" for anything to the left of `i`,
   because `a[i]` is both closer *and* at least as big.
2. If the stack is nonempty, its top *is* the answer for `i`.
3. Push `i`.

Each index is pushed once and popped at most once → **O(n)** total.

**Reference implementation** — `code/ch06_data_structures/next_greater_element.cpp`:

```cpp
vector<int> ans(n, -1);
stack<int> st;                       // indices; values strictly increasing top->bottom
for (int i = n - 1; i >= 0; i--) {
    while (!st.empty() && a[st.top()] <= a[i]) st.pop();
    if (!st.empty()) ans[i] = a[st.top()];
    st.push(i);
}
```

**Worked example.** `a = [1, 3, 2, 4]`:

| i | a[i] | stack pops | ans[i] |
|---|---|---|---|
| 3 | 4 | — (empty) | −1 |
| 2 | 2 | none | 4 |
| 1 | 3 | pop 2 (a=2 ≤ 3) | 4 |
| 0 | 1 | none | 3 |

Output `3 4 4 -1`. ✓

**Trace, step by step.** The table above is the summary; here is the same run in
slow motion so the stack and the invariant are impossible to miss. The stack is
written **top → bottom** as `[index]=value`. The invariant we re-check after every
step: **values strictly increase from top to bottom**, so the top always holds the
smallest value on the stack. Because we scan right to left, every index on the
stack lies to the right of the current position. We process `i` from `n−1` down
to `0`.

- **i = 3, a[3] = 4.** The stack is empty: nothing to pop, and there is no element
  to the right of index 3, so `ans[3] = −1`. Push `3`.

  ```
  [3]=4        ← top (and bottom)
  ```

  Invariant: a single element is trivially sorted. ✓

- **i = 2, a[2] = 2.** The top is `[3]=4`. Is `a[top] = 4 ≤ a[2] = 2`? **No** →
  stop popping. The top is the nearest element to the right of index 2 that is
  strictly larger, so `ans[2] = 4`. Push `2`.

  ```
  [2]=2        ← top
  [3]=4        ← bottom
  ```

  Invariant: top→bottom values `2, 4` — strictly increasing. ✓

- **i = 1, a[1] = 3.** The top is `[2]=2`. Is `2 ≤ 3`? **Yes** → pop it. Why is
  dropping index 2 safe? Any position left of index 1 will meet index 1 (value 3)
  before it meets index 2 (value 2), and `3 ≥ 2` — index 2 is preempted by a
  nearer, no-smaller element, so it can never be anyone's "next greater." The new
  top is `[3]=4`. Is `4 ≤ 3`? **No** → stop. So `ans[1] = 4`. Push `1`.

  ```
  [1]=3        ← top
  [3]=4        ← bottom
  ```

  Invariant: `3, 4` increasing. ✓

- **i = 0, a[0] = 1.** The top is `[1]=3`. Is `3 ≤ 1`? **No** → stop. `ans[0] = 3`.
  Push `0`.

  ```
  [0]=1        ← top
  [1]=3
  [3]=4        ← bottom
  ```

  Invariant: `1, 3, 4` increasing. ✓

Reading `ans` in index order gives `[3, 4, 4, −1]`, matching the table. Watch
index 2 (value 2): it was deleted at step i = 1 and never came back. That single
permanent deletion — and the fact that every index is pushed once and deleted at
most once — is exactly where the O(n) comes from.

**The four variants of one skeleton.** Direction of scan and comparison decide
which question you answer. Learn the grid, not four programs:

| Want | Scan | Pop while | After the pops |
|---|---|---|---|
| next **greater** to the right | right → left | `a[top] ≤ a[i]` | top = answer, else none |
| next **smaller** to the right | right → left | `a[top] ≥ a[i]` | top = answer, else none |
| previous **greater** to the left | left → right | `a[top] ≤ a[i]` | top = answer, else none |
| previous **smaller** to the left | left → right | `a[top] ≥ a[i]` | top = answer, else none |

(Intuition for the direction: to find something *to the right*, you must reach
it first — so scan right-to-left and keep right-side candidates on the stack.)

**Strictness is a semantic choice — read the statement.** Pop with `≤` when
you want *strictly* greater answers; pop with `<` when "greater **or equal**"
counts. On `a = [2, 2, 2]` the two choices give `[-1, -1, -1]` versus
`[-1, 2, -1]`-style answers depending on the variant — equal elements are where
tie-handling bugs live. OP 6.4 below says "strictly taller"; CSES/CF statements
say "greater" or "not less" — translate each into `≤` or `<` *before* coding.

**The flagship application: largest rectangle in a histogram.** For each bar,
find the next smaller bar on each side (two of the four variants above); bar i
can extend from `left[i]` to `right[i]`, giving area `h[i] · (right[i] −
left[i] − 1)`. On heights `[2, 1, 5, 6, 2, 3]` bars 5 and 6 extend across two
positions each → area 5·2 = **10**, the maximum. Two linear passes, one stack
each — the single most-reused monotonic-stack template in contests after
"next greater" itself. (Sum-of-subarray-minimums is the hard cousin — Chapter
15 territory.)

**A real case, phrased as a contest problem.** A climate dashboard promises
every day's citizens *"the first day after this one that will be strictly
warmer"* — the heat-wave-end forecast. Every day of the entire historical
record asks the same question, so a naive O(n²) rescan dies at n = 10⁵. In
contest clothing:

> Given temperatures t[1..n], for each i print the nearest j > i with
> t[j] > t[i], or 0 if none exists. 1 ≤ n ≤ 2·10⁵.

Real-feeling data: `t = [18, 21, 19, 25, 20, 26]` °C over six days. Scanning
right to left with the stack: day 6 (26°) → none; day 5 (20°) → 26; day 4
(25°) pops 20 (dominated by it) then sees 26 → 26; day 3 (19°) → 25; day 2
(21°) pops 19, sees 25 → 25; day 1 (18°) → 21. Output `21 25 25 26 26 0`.
Watch the dominated days (19°, 20°) leave the stack permanently — they never
cost anything again, which is where the linear time comes from. The
skyscraper version (first taller tower to the east) is OP 6.4; the billboard
version (largest rectangle in a histogram) is the same two passes with the
comparisons flipped to *smaller*.

### 6.3.2 Sliding-window maximum: monotonic deque 🟡

**Problem shape.** Window of fixed size k slides across the array; report the
maximum of every window. The naive scan is O(n·k) — too slow at n = 2·10⁵
(worst case k = n/2 gives 10¹⁰).

**Core idea.** Keep a **deque of indices whose values are strictly decreasing
from front to back**. Then the front of the deque is always the window maximum.
Two cleanup rules per step `i`:

1. **Expire:** pop from the front any index older than `i − k + 1`.
2. **Dominate:** pop from the back any value ≤ `a[i]` — `a[i]` is newer (survives
   longer) and at least as big, so those indices are dead by the domination
   principle.

Then push `i`. Same amortized argument as the stack: O(n) total.

**Why a deque and not a stack.** The two ends have *different jobs*: the front
must expire (the oldest element leaves the window) while the back must be
dominated (the newest element kills weaker ones). A stack can only touch one
end; a deque gives O(1) at both. The invariant "values strictly decreasing
front→back" is maintained by both rules, and the front is simultaneously the
*newest surviving* and the *largest* — exactly the window maximum.

**Reference implementation** — `code/ch06_data_structures/monotonic_stack.cpp`:

```cpp
deque<int> dq;                       // indices; values strictly decreasing front->back
for (int i = 0; i < n; i++) {
    while (!dq.empty() && dq.front() < i - k + 1) dq.pop_front();  // expire
    while (!dq.empty() && a[dq.back()] <= a[i]) dq.pop_back();     // dominate
    dq.push_back(i);
    if (i >= k - 1) ans.push_back(a[dq.front()]);                  // front = max
}
```

**Worked example.** `a = [1, 3, −1, −3, 5, 3, 6, 7]`, k = 3 →
`3 3 5 5 6 7`. Note how −1 and −3 get dominated by 5 and never reappear. ✓

**How it compares to the alternatives.**

| Method | Time | Space | Why not |
|---|---|---|---|
| Rescan each window | O(n·k) | O(1) | 10¹⁰ at worst-case k |
| Heap / multiset of window values | O(n log n) | O(k) | log factor + lazy deletion of expired values |
| Sparse table | O(n log n) build, O(1) query | O(n log n) | works (static!), but heavier to build and memory-hungry |
| **Monotonic deque** | **O(n)** | **O(k)** | — |

The sparse table row matters: for *static* arrays, range-max is solvable three
ways; the deque wins on constants and memory, and it is the only one that
extends to "max of every window" without a per-query step. (With *updates*,
none of these survive except a segment tree — Ch. 13.)

**Pitfall.** Store **indices**, not values. Values alone can't tell you whether
the front element has expired from the window.

**A real case, phrased as a contest problem.** A power utility publishes
*rolling peak demand*: for each hour, the maximum load over the trailing
k-hour window (k = 24 in production; k = 3 here). The load curve is historical
data — static — and the report streams over every hour of the year. In contest
clothing:

> Given load L[1..n] and window k, print max(L[i..i+k−1]) for every i.
> 1 ≤ k ≤ n ≤ 2·10⁵.

Real-feeling data: megawatts `[310, 350, 340, 300, 380, 360]`, k = 3. At
hour 3 (index 2) the deque holds indices [1, 2] with values [350, 340] — 310
was dominated by 350 the moment it arrived and never came back; the front's
350 is the window max → print 350. At hour 5 (index 4) the value 380 dominates
everything in the deque and index 1 has expired out of the window: the deque
collapses to [4] → print 380. Output `350 350 380 380`. Every dominated hour
is deleted once and never revisited — that is the O(n). The judge version of
this exact question is P6.6 (LeetCode 239) below; the buoy version is OP 6.5.

#### Problem P6.6 — Sliding Window Maximum 🟢

> Source: [LeetCode 239](https://leetcode.com/problems/sliding-window-maximum/)
> — paraphrased into console format (LeetCode's list-in/list-out API does not
> exist on a judge). Tested program:
> `code/ch06_data_structures/p6_6_sliding_window_max.cpp`.
> LeetCode rates this **Hard**; after the section above it is a transcription.

**Definition.** You are given an array of integers `nums` and a window size k.
The window slides from the very left of the array to the very right, one
position at a time. Return the maximum of each window position.

**Console restatement.** Input: `n k`, then n integers. Output: the n−k+1
window maxima, space-separated on one line.
**Constraints.** 1 ≤ n ≤ 10⁵; −10⁴ ≤ nums[i] ≤ 10⁴; 1 ≤ k ≤ n.

**Example** (LeetCode's current official example, restated).
```
Input:              Output:
8 3                 3 3 5 5 6 7
1 3 -1 -3 5 3 6 7
```
```
Windows [1 3 -1] [3 -1 -3] [-1 -3 5] [-3 5 3] [5 3 6] [3 6 7]
  max      3         3         5       5       6       7
```

**Solution.** The reference implementation of §6.3.2 *is* the solution — there
is no modeling step left, only transcription. The second official example
(`nums = [1], k = 1` → `[1]`) is the degenerate-window test; it lives in
`tests/p6_6_sliding_window_max_b.in`. Note this is also exactly original
problem OP 6.5 (Tide Windows) in §6.9 — the same array shape, contest dressing.

O(n). **Contest note:** problems that *look* like "for each window, its max"
also hide inside larger problems — "count subarrays whose max is ≥ x", "split
array so each part's max ≤ m" (binary search + greedy check, Chapter 9/12).
The deque computes the per-window max in O(1) amortized; what you do with it
is the real problem.

---

## 6.4 Union–Find (DSU) 🟡

**Problem shape.** n elements split into groups; operations "merge the groups of
a and b", queries "are a and b in the same group?", sometimes "how big is a's
group?". This is *the* structure for connectivity — and the engine inside
Kruskal's MST algorithm (Chapter 7).

**What DSU actually stores.** A forest of trees. Each element has a `parent`
pointer; the **root** of its tree is the group's name (the *representative*).
Which element ends up as representative is arbitrary — DSU never cares *who*
leads, only *whether* two elements share a leader. That indifference is the
whole design: groups are identified by a canonical member, nothing else.

**Core idea.** Two operations:

- `find(x)`: walk up to the root, and **path-halve** — point each node you pass
  at its grandparent. Trees flatten aggressively, almost for free.
- `unite(a, b)`: find both roots; if different, attach the **smaller tree under
  the larger** (union by size) and update the size counter.

**Why both optimizations.** Neither alone is enough for the best bound:

| Variant | `find` cost | Why |
|---|---|---|
| neither | O(n) worst | unions can build a chain of length n |
| union by size only | O(log n) | a node's tree at least doubles each time it changes root — depth ≤ log₂ n |
| path compression only | O(log n) amortized | flattening helps, but bad union order still grows trees |
| **both** | **O(α(n))** | the classical Tarjan bound — effectively constant |

α(n), the inverse Ackermann function, grows slower than any log you will ever
type: α(n) ≤ 5 for every n up to 2^65536. In contests: treat DSU as O(1); in
proofs: say α(n).

**Reference implementation** — `code/ch06_data_structures/dsu.cpp` (the whole
struct, because you will type this from memory many times):

```cpp
struct DSU {
    vector<int> parent, sz;

    DSU(int n) : parent(n + 1), sz(n + 1, 1) {
        iota(parent.begin(), parent.end(), 0);   // parent[i] = i
    }

    int find(int x) {
        while (parent[x] != x) {
            parent[x] = parent[parent[x]];       // path halving
            x = parent[x];
        }
        return x;
    }

    // Returns false if a and b were already in the same set.
    bool unite(int a, int b) {
        a = find(a);
        b = find(b);
        if (a == b) return false;
        if (sz[a] < sz[b]) swap(a, b);           // attach smaller under larger
        parent[b] = a;
        sz[a] += sz[b];
        return true;
    }

    int size(int x) { return sz[find(x)]; }
};
```

Three details worth internalizing:

- `unite` **returns whether it merged anything**. That boolean is a free cycle
  detector and a free "components decreased by one" counter (see OP 6.6).
- The program in `dsu.cpp` counts components by counting roots — O(n) finds at
  the end, no bookkeeping during the unions.
- **DSU has no splits and no deletes.** If a problem removes edges or asks
  "before this edge existed…", DSU is the wrong tool — think offline
  reverse-order processing (box below) or the advanced structures in Ch. 13/14.

**Worked example, traced.** n = 5; unions (1,2), (2,3), (4,5), (3,4). Size-
aware attach, roots in bold-face:

| after | parent[1..5] | components |
|---|---|---|
| start | 1 2 3 4 5 | {1}{2}{3}{4}{5} — 5 |
| unite(1,2) | 1 **1** 3 4 5 | {1,2}{3}{4}{5} — 4 |
| unite(2,3) | 1 1 **1** 4 5 | {1,2,3}{4}{5} — 3 |
| unite(4,5) | 1 1 1 **4 4** | {1,2,3}{4,5} — 2 |
| unite(3,4) | **1** 1 1 **1** 1 | {1..5} — 1 |

Note how path halving during `unite(3,4)` flattens 2 and 3 onto root 1 in one
walk. Final: 1 component of size 5. ✓ (`tests/dsu.out` exercises a similar
shape.)

**Offline recipe for "edge deletions".** DSU can't delete, but it can run
*backwards*: collect all events, process them in **reverse** (deletions become
insertions, "is x connected to y at time t?" queries become questions about a
growing graph), and union as you go. If the problem also adds edges over time,
sort by time and you have the standard offline dynamic-connectivity template.
(Chapter 13 formalizes this; know the trick exists.)

**DSU with rollback (teaser).** For problems that need *undo* (persistent DSU,
offline divide-and-conquer on time), drop path compression — use union by rank
with an operation stack so every `unite` can be reversed. Mentioned here so the
name is familiar when Ch. 14 needs it.

**A real case, phrased as a contest problem.** A platform merges user accounts
that share a verified phone number, and support agents then answer *"are these
two accounts the same account after all merges?"* Merges stream in over time
and are never undone. In contest clothing:

> n accounts, m merge events (a, b), then q queries (x, y): same account?
> 1 ≤ n, m, q ≤ 2·10⁵.

Real-feeling data: accounts 1..5. Merge (1,2) — both verified phone A; merge
(2,3) — phone A again, so 1–2–3 collapse into one account {1,2,3}; merge (4,5)
— phone B → {4,5}. Query same(1,3) → **yes** (both find-walks end at root 1).
Query same(1,4) → **no** (roots 1 vs 4). A later platform-wide merge joins the
two clusters with a single `unite`: one component of size 5, and same(1,4)
flips to **yes**. Note what DSU does *not* care about: which account "is" the
merged one — the root is just a name tag. The corporate version (employees ↔
languages) is P6.4 below; the infrastructure version (islands ↔ bridges) is
OP 6.6; and the same machinery run edge-by-edge in weight order is Kruskal's
MST — Chapter 7.

#### Problem P6.4 — Learning Languages 🟢

> Source: [Codeforces 277A](https://codeforces.com/problemset/problem/277/A)
> (★1400, tags: dsu / dfs) — paraphrased. Tested program:
> `code/ch06_data_structures/p6_4_learning_languages.cpp` (all three official
> examples in `tests/`).

**Definition.** A company has n employees and m official languages (numbered
1..m). Each employee knows a (possibly empty) list of languages. The company
may pay for lessons — one course puts one employee in one language — and wants
**every employee to be able to correspond with every other**, directly or
through translating colleagues. What is the minimum total number of courses?

**Input.** First line: n and m (2 ≤ n, m ≤ 100). Then n lines: each starts with
kᵢ (0 ≤ kᵢ ≤ m), followed by kᵢ distinct language ids.
**Output.** One integer: the minimum number of courses.

**Examples** (official).
```
Input:            Output:      Input:            Output:
5 5               0            8 7               2
1 2               // chain     0                 // one knows nothing
2 2 3               through    3 1 2 3
2 3 4               all 5      1 1
2 4 5             languages    2 5 4
1 5                           2 6 7
                              1 3
                              2 7 4
                              1 1
```
```
Input:            Output:
2 2               1
1 2               // employee 2 must learn one language
0
```

**Solution.** Model employees as DSU nodes. Two employees who share a language
can translate to each other → same group. Language-knowledge is transitive
through groups, so:

1. **Union rule (the star trick).** For each language, remember the *first*
   employee known to know it; union every later knower of that language with
   that first employee. Two employees sharing any language both get unioned to
   that language's first knower, hence to each other. O(total listed languages)
   unions — here at most n·m = 10⁴.
2. **Count the groups** among employees who know ≥ 1 language (count roots).
3. **Answer = (# employees knowing nothing) + max(0, #groups − 1).**

Why that formula, and why it is optimal:

- An employee who knows nothing can neither translate nor be translated *for* —
  they need ≥ 1 course, and exactly 1 suffices: after learning, join *any*
  existing group (every group's languages are learnable — the company already
  pays for knowledge of them, and one course copies it).
- C groups can be merged into 1 by merging them one course at a time (one
  employee from group A learns a language of group B), so ≥ C−1 courses are
  needed and C−1 suffice.
- Groups with C ≤ 1 need no merging; the two terms are independent.

Check example 2 by hand: employees 2–8 form groups {2,3,6,8} (via languages 1
and 3) and {4,5,7} (via 4, 5, 7) → 2 groups → 1 merge course; employee 1 knows
nothing → 1 course; total **2** ✓ (the official note says exactly this:
employee 1 learns language 2, employee 8 learns language 4).

```cpp
DSU dsu(n);                                   // one node per employee
vector<int> first_with(m + 1, 0);             // language -> first employee
vector<char> knows(n + 1, 0);
int empty = 0;
for (int e = 1; e <= n; e++) {
    int k; cin >> k;
    if (k == 0) { empty++; continue; }
    knows[e] = 1;
    for (int i = 0; i < k; i++) {
        int lang; cin >> lang;
        if (first_with[lang] == 0) first_with[lang] = e;
        else dsu.unite(first_with[lang], e);
    }
}
int comps = 0;
for (int e = 1; e <= n; e++)
    if (knows[e] && dsu.find(e) == e) comps++;
cout << empty + (comps > 1 ? comps - 1 : 0) << '\n';
```

O((n + total languages)·α(n)). **Lessons:** (a) "shared attribute ⇒ same
group" problems are DSU with a per-attribute anchor (the star trick) — you
never need pairwise unions among all knowers of a language; (b) the final
formula came from a *lower-bound argument* (each course fixes at most one
isolation or merges at most one pair of groups) — contest greedy answers are
usually "construction + matching lower bound", and stating the bound is how you
know you're done.

#### Problem P6.8 — Hercule Poirot Problem 🔴

> Source: [Codeforces 46F](https://codeforces.com/problemset/problem/46/F)
> (★2300, tags: dsu / graphs — the chapter's hardest citation) — paraphrased.
> Tested program: `code/ch06_data_structures/p6_8_hercule_poirot.cpp` (both
> official examples in `tests/`, plus 500 random tiny instances cross-checked
> against exhaustive BFS — see the repo's stress notes).

**Definition.** A house has n rooms and m doors, each door joining two rooms
and lockable with its own key. On **Thursday** night all doors are locked; we
know which room every one of k residents is in and which keys each holds. On
**Friday** night all doors are locked again; the same facts are known. During
the day the residents may: open and close any door using a key they hold (each
door works from both sides); move freely between rooms joined by an *open*
door; hand keys to each other when in the same room. Nobody enters or leaves
the house. **Could Thursday's arrangement have produced Friday's?**

**Input.** First line: n, m, k (1 ≤ n, m, k ≤ 1000). Then m lines: the doors'
room pairs (doors numbered 1..m in input order; no self-loops, no duplicate
pairs). Then k lines for Thursday: `name room cnt key₁ … key_cnt`. Then k lines
for Friday, same format, same names. Every key is held by exactly one person
each night.
**Output.** `YES` or `NO`.

**Examples** (official).
```
Input:                       Output:
2 1 2                        YES
1 2                          // Dmitry (room 1) opens door 1 with his key,
Dmitry 1 1 1                 // Natalia crosses to room 1 and takes the key,
Natalia 2 0                  // Dmitry crosses back; door ends locked.
Natalia 1 1 1
Dmitry 2 0
```
```
Input:                       Output:
4 4 3                        NO
1 3
1 2
2 3
3 4
Artem 1 1 4
Dmitry 1 1 2
Edvard 4 2 1 3
Artem 2 0
Dmitry 1 0
Edvard 4 4 1 2 3 4
```

**Solution — the reasoning, step by step.** This is a ★2300 problem not because
the code is long but because the *modeling* is inverted: you must not simulate
the day, you must characterize the **equivalence classes of arrangements**.

**Step 1 — reversibility.** Every action (open, close, walk, hand over) can be
undone. So "Thursday ⇒ Friday is possible" iff "Thursday and Friday are in the
same equivalence class" — and an equivalence class has a canonical
representative you can compute from either end.

**Step 2 — normalize: open everything that can ever be opened.** Claim: within
one night, the set of doors that *can* be opened is well-defined and can be
computed by a fixpoint. Door i = (u,v) with key holder h can be opened iff h
(or someone h can reach / hand the key to) can stand at u or v — i.e., iff the
**DSU component of the key holder's room** contains u or v. (Inside one
component, people can gather anywhere and keys ride with people, so "who
exactly holds the key" only matters through *that component*.) Iterate: each
pass, open every door whose holder's component touches an endpoint; union the
endpoints. Repeat until a pass opens nothing.

The rule is **monotone** (opening doors only grows components, which only makes
more doors openable), so the fixpoint is **order-independent** — it is the
least fixpoint of a monotone operator on a finite lattice (Kleene iteration
from "no doors open"). You may scan doors in any order, any number of times;
you always land on the same maximal set.

**Step 3 — the canonical signature.** After normalization, record for the
night: for every connected **cluster** of rooms, the triple *(rooms in the
cluster, people inside it, keys inside it)*. Doors inside a cluster are
interchangeable (the cluster is connected either way); people and keys can be
rearranged freely *within* a cluster. Two nights are compatible **iff their
signatures are equal** — that is the equivalence-class invariant from Step 1.

**Step 4 — why the holder's component, not "anyone's".** Official example 2 is
built exactly to punish the wrong rule. Thursday: Edvard holds keys 1 and 3 in
room 4; doors 1 (1–3) and 3 (2–3) are his side's only exits, and Artem (key 4)
and Dmitry (key 2) are in rooms 1–2. A naive "does *some* component touch the
door" rule would open door 2 (Dmitry's component touches room 1), then claim
door 3 opens "because room 2 is connected to the network" — wrong: opening
door 3 needs a key-3 holder *at* rooms 2 or 3, and Edvard cannot get there
(door 4, his only way out, needs key 4 held by Artem, who cannot reach room 3
or 4). The correct fixpoint leaves Thursday as clusters **{1,2}, {3}, {4}**
with contents ({Artem, Dmitry}, keys {2,4}) / (—, —) / ({Edvard}, keys {1,3}).
Friday, by contrast, normalizes to a **single cluster {1,2,3,4}** containing
everyone and every key. Signatures differ → **NO**. ✓ (Run
`tests/p6_8_hercule_poirot_b.in`.)

Example 1 is the YES shape: Dmitry's component {1} touches door 1's endpoint,
the door opens, and both nights normalize to one cluster {1,2} holding
{Dmitry, Natalia} and key {1} — same signature either way. ✓

**Core code** (full program: `p6_8_hercule_poirot.cpp`):

```cpp
// Fixpoint: open every door whose key holder's component touches an endpoint.
DSU dsu(n);
vector<char> opened(m + 1, 0);
bool changed = true;
while (changed) {
    changed = false;
    for (int i = 1; i <= m; i++) if (!opened[i]) {
        int c = dsu.find(pos[hold[i]]);          // holder's component
        if (c == dsu.find(door[i].first) || c == dsu.find(door[i].second)) {
            opened[i] = 1;
            dsu.unite(door[i].first, door[i].second);
            changed = true;
        }
    }
}
// Signature: cluster room-set -> (people inside, keys inside).
map<set<int>, pair<set<string>, set<int>>> sig;   // built from dsu.find(...)
// compatible  iff  sig(Thursday) == sig(Friday)
```

**Complexity.** n, m, k ≤ 1000. Each pass opens ≥ 1 door or stops, and ≤ n−1
doors ever open → O(n) passes × O(m) scan = O(n·m) ≈ 10⁶, plus map/set
overhead. Comfortably inside 2 s.

**Lessons.** (a) When a problem asks "could state A produce state B" under
reversible operations, stop simulating and look for a **canonical form** — the
invariant that makes A and B equivalent. (b) Fixpoint computations with
monotone rules are order-free; say *why* (least fixpoint), or you won't trust
your own loop. (c) The bug this problem is designed to catch — checking
"any component touches the door" instead of "the *holder's* component touches
it" — is exactly the kind of mistake a stress test against brute force (BFS
over the full state space, tiny n) catches in minutes. We do that in the repo.

---

## 6.5 Fenwick tree (Binary Indexed Tree) 🟡

**Problem shape.** Point updates *and* range-sum queries, interleaved, at
scale. (Prefix sums give O(1) queries but no updates; a plain array gives O(1)
updates but O(n) queries. The Fenwick tree splits the difference: **O(log n)
for both**.)

**Core idea — and why the blocks are shaped this way.** Keep an array
`bit[1..n]` where each `bit[i]` stores the sum of one carefully chosen block of
`a`: the `i & −i` elements ending at `i`. (`i & −i` isolates the lowest set bit
of `i` — for i = 12 = 1100₂ it is 4 = 100₂.) The magic is that **every prefix
[1..i] decomposes into exactly the dyadic blocks named by the binary digits of
i**, so both operations walk the binary representation of the index:

```
n = 8, a = [1, 2, 3, 4, 5, 6, 7, 8]:

bit[1] = a1              = 1        bit[5] = a5             = 5
bit[2] = a1+a2           = 3        bit[6] = a5+a6          = 11
bit[3] = a3              = 3        bit[7] = a7             = 7
bit[4] = a1..a4          = 10       bit[8] = a1..a8         = 36

prefix(6): 6 = 110b = 4 + 2  ->  bit[6] + bit[4] = 11 + 10 = 21
                                     (= 1+2+3+4+5+6 ✓)
```

- **Update** `a[i] += v`: walk `i → i + (i & −i) → …`, touching O(log n) blocks
  (each step flips the lowest set bit upward).
- **Prefix sum** `[1..i]`: walk `i → i − (i & −i) → …`, adding O(log n) blocks
  (each step deletes the lowest set bit).
- **Range sum** `[l..r]`: `prefix(r) − prefix(l−1)` — valid because sum is an
  invertible merge (§6.2.1's group table).

Both walks run at most ⌊log₂ n⌋ + 1 ≈ 18 steps for n = 2·10⁵. That is the
whole complexity argument: **the bit tricks are the loop counters.**

**Trace, end to end.** `a = [1,2,3,4,5,6,7,8]` as above; now `add(3, +10)`:

```
i=3: bit[3] += 10  -> 13        (3  = 011b, block [3..3])
i=3+(3&-3)=4: bit[4] += 10 -> 20   (block [1..4])
i=4+4=8:      bit[8] += 10 -> 46   (block [1..8])
i=8+8=16 > n: stop.

prefix(5): i=5 -> s += bit[5]=5;  i=5-1=4 -> s += bit[4]=20;  i=0 stop.
           s = 25 = 1+2+13+4+5 ✓  (a[3] is now 13)
```

**Reference implementation** — `code/ch06_data_structures/fenwick.cpp`:

```cpp
struct Fenwick {
    int n;
    vector<ll> bit;                 // 1-indexed; bit[0] unused

    Fenwick(int n) : n(n), bit(n + 1, 0) {}

    void add(int i, ll v) {                    // a[i] += v
        for (; i <= n; i += i & -i) bit[i] += v;
    }
    ll prefix(int i) {                         // sum a[1..i]
        ll s = 0;
        for (; i > 0; i -= i & -i) s += bit[i];
        return s;
    }
    ll range(int l, int r) { return prefix(r) - prefix(l - 1); }
};
```

**Worked example.** `a = [1,2,3,4,5]`, then `add(3, 10)` → `[1,2,13,4,5]`.
`range(1,5) = 25`, `range(1,3) = 16`, then `add(1,−2)` → `range(1,4) = 18`.
✓ (`tests/fenwick.out`)

**Pitfalls.**

- **1-indexed, always.** The bit trick assumes positions 1..n; position 0 has
  no lowest-set-bit and will loop forever or silently do nothing.
- `i & -i` (isolate lowest bit), not `i & ~i` or `i | i` — a one-character typo
  that turns O(log n) into an infinite loop or garbage.
- Sums in `long long` (same overflow math as prefix sums).
- Initializing by calling `add` n times is O(n log n). Fine at n = 2·10⁵, but
  know the O(n) build: for each i, push `bit[i]` into its parent block
  `j = i + (i & −i)`:

```cpp
for (int i = 1; i <= n; i++) {
    bit[i] += a[i];
    int j = i + (i & -i);
    if (j <= n) bit[j] += bit[i];
}
```

  Each `bit[i]` is finalized before its parent consumes it, so one left-to-right
  pass suffices.

**What it's for beyond sums.** Any associative, invertible merge with point
updates: counts by value (after coordinate compression), "number of elements ≤
x" order statistics, inversion counting. When the merge is **min/max instead of
sum**, subtraction no longer recovers the range — use a segment tree (§6.7).
The clean way to see why: prefix-minima *destroy* information. For
`a = [1, 9, 2]`, the prefix minima are `[1, 1, 1]` — the leading 1 dominates
forever, and `min(2..3) = 2` is unrecoverable from any combination of them.
A structure whose query step is `X(r) − X(l−1)` (or any undo) needs an
invertible merge; min is not.

**Bonus: 2D Fenwick tree.** The same idea extends to grids: `tree[i][j]`
covers the rectangle of size (i&−i) × (j&−j) ending at (i,j); point update and
sub-rectangle sum both cost O(log n · log m) via the same two walks, nested.
That is the structure that keeps Problem P6.3's forest queryable *after* trees
start being cut down — the 2D prefix table (§6.2.2) cannot.

**A real case, phrased as a contest problem.** A web-ops dashboard tracks hits
per second; counters move live (retry storms add, bot-filtering subtracts),
and the on-call engineer asks *"total hits in window [t1, t2]"* at any moment —
updates and reads interleave, so every answer must reflect every past update.
In contest clothing:

> n seconds of hit counts; q events, online: `1 t v` (hits at second t change
> by v) or `2 l r` (sum of hits over seconds l..r). 1 ≤ n, q ≤ 2·10⁵.

Real-feeling data: `hits = [5, 0, 12, 3, 0, 7, 2, 9]`; a retry storm adds +8
at second 3 → `[5, 0, 20, 3, 0, 7, 2, 9]`; bot-filtering removes 2 hits from
second 6 → `[5, 0, 20, 3, 0, 5, 2, 9]`. Query window seconds 2..5:
`prefix(5) − prefix(1)`. In the bit array, `prefix(5) = bit[5] + bit[4] = 0 +
28 = 28` (bit[4] covers seconds 1–4 = 5+0+20+3; bit[5] covers second 5 = 0),
and `prefix(1) = bit[1] = 5` → answer **23** = 0+20+3+0 ✓. Two ~3-step walks
per query, no matter how many events arrived in between — that is the *online*
property the difference array (§6.2.3) cannot offer. The judge version is P6.7
below; the substation version is OP 6.7.

#### Problem P6.7 — Dynamic Range Sum Queries 🟡

> Source: [CSES 1648](https://cses.fi/problemset/task/1648) — paraphrased.
> Tested program: `code/ch06_data_structures/p6_7_dynamic_range_sum.cpp`.

**Definition.** You are given an array of n integers. Process q queries of two
types:

1. `1 k u` — **update the value at position k to u** (an assignment!);
2. `2 a b` — what is the sum of values in range [a, b]?

**Input.** First line: n and q. Second line: the n values. Then q lines, each
with three integers: either `1 k u` or `2 a b`.
**Output.** One line per type-2 query.
**Constraints.** 1 ≤ n, q ≤ 2·10⁵; 1 ≤ xᵢ, u ≤ 10⁹; 1 ≤ k ≤ n; 1 ≤ a ≤ b ≤ n.

**Example** (official).
```
Input:            Output:
8 4               14      // 3+2+4+5
3 2 4 5 1 1 5 3   2       // 1+1
2 1 4             11      // a[3] set to 1: 3+2+1+5
2 5 6
1 3 1
2 1 4
```

**Solution — and the trap the problem is built around.** Point updates + range
sums, interleaved → Fenwick tree (§6.5). But read type 1 again: *"update the
value at position k **to** u"* — an **assignment**, while the Fenwick tree's
native operation is **addition**. Calling `add(k, u)` directly would add u
*on top of* the old value a[k] — silently wrong on every assignment after the
first touch of a position. The bridge is the **delta trick**: keep the current
value of each position in an ordinary array, and feed the tree the difference:

```
assignment a[k] := u   ==   add(k, u − a[k])
```

```cpp
vector<ll> a(n + 1);            // current values — the bridge between
Fenwick fw(n);                  //   "set to u" and "add (u - old)"
for (int i = 1; i <= n; i++) { cin >> a[i]; fw.add(i, a[i]); }

while (q--) {
    int type; cin >> type;
    if (type == 1) {
        int k; ll u; cin >> k >> u;
        fw.add(k, u - a[k]);    // assignment as a delta
        a[k] = u;
    } else {
        int l, r; cin >> l >> r;
        cout << fw.range(l, r) << '\n';
    }
}
```

Verify on the official example: `1 3 1` → delta = 1 − 4 = −3 → array becomes
[3,2,**1**,5,1,1,5,3]; then `2 1 4` → 3+2+1+5 = **11** ✓.

O((n + q) log n). **Lesson:** when your structure's native operation and the
problem's operation disagree, don't reach for a heavier structure first —
often a small bookkeeping array bridges them (here: assignment = add the
delta). Segment trees with lazy tags (§6.7, P6.10) also handle assignment, but
they are the *wrong* first reflex for point assignment + range sum.

---

## 6.6 Sparse table: O(1) static range min/max 🟡

**Problem shape.** Range min/max queries on an array that **never changes**.
Prefix sums already handle static *sums* in O(1); the sparse table is their
twin for min/max/gcd — anything where overlapping answers can be safely
combined.

**Core idea.** Precompute

```
tbl[k][i] = min( a[i], a[i+1], …, a[i + 2^k − 1] )     // every power-of-two window
```

by doubling: a window of length 2^k is two overlapping windows of length
2^(k−1):

```cpp
tbl[k][i] = min(tbl[k-1][i], tbl[k-1][i + (1 << (k-1))]);
```

To query `[l, r]`, let `k = floor(log2(r − l + 1))` and take

```
min( tbl[k][l],  tbl[k][r − 2^k + 1] )
```

The two halves **overlap** — and that is fine, *because min is idempotent*:
`min(x, x) = x`, so repeating elements changes nothing. Idempotency is the
entire license for this trick. Formally: a merge ⊕ supports the sparse table
iff it is **idempotent** (x ⊕ x = x for all x) — which holds for min, max, gcd
(and bitwise OR/AND/XOR with care), and fails for sum: `sum([x, x]) = 2x ≠ x`,
so overlapping halves double-count and sums must use prefix sums instead.
(Note the pairing: *group* operations → prefix sums; *idempotent monoid*
operations → sparse table. Two different licenses for two different tricks.)

**Build trace.** `a = [5, 2, 4, 7, 1]`:

```
k=0:  [5, 2, 4, 7, 1]                 // windows of length 1
k=1:  [2, 2, 4, 1]                    // min of each length-2 window: (5,2)(2,4)(4,7)(7,1)
k=2:  [2, 1]                          // min of each length-4 window: (5,2,4,7)(2,4,7,1)

query (0,3) 0-based: len 4 -> k=2: min(tbl[2][0], tbl[2][3-4+1=0]) = min(2,2) = 2 ✓
query (1,4):        len 4 -> k=2: min(tbl[2][1], tbl[2][1])       = min(1,1) = 1 ✓
```

The two lookup indices differ (0 vs 0, 1 vs 1 here by coincidence of the
lengths) — in general they are `l` and `r − 2^k + 1`, the *left-anchored* and
*right-anchored* length-2^k windows, and they overlap by `2^k − (r−l+1)` ≥ 0
elements.

**Reference implementation** — `code/ch06_data_structures/sparse_table.cpp`:

```cpp
// build: O(n log n) time and memory
for (int i = 0; i < n; i++) tbl[0][i] = a[i];
for (int k = 1; k < K; k++)
    for (int i = 0; i + (1 << k) <= n; i++)
        tbl[k][i] = min(tbl[k-1][i], tbl[k-1][i + (1 << (k-1))]);

// query [l, r]: O(1)
int k = lg[r - l + 1];
return min(tbl[k][l], tbl[k][r - (1 << k) + 1]);
```

where `lg[len]` is precomputed once (`lg[i] = lg[i/2] + 1`). **Never compute
`k` with floating `log2()`** at query time: it is slower, and boundary cases at
exact powers of two are where floating rounding bites. The integer recurrence
(in `sparse_table.cpp`) is exact by construction; `31 - __builtin_clz(x)` is
the fast alternative when you need it inline.

**Worked example.** `a = [5, 2, 4, 7, 1]`: query (1,3) → min(5,2,4) = 2;
query (2,5) → 1; query (1,1) → 5. ✓ (`tests/sparse_table.out`)

**Pitfalls.**

- **Memory.** The table is n·log n ints — at n = 2·10⁵ that's about 3.6·10⁶
  ints ≈ 15 MB. Fine. At n = 10⁶ with q interleaved, reconsider.
- **No updates, ever.** One `a[i] = x` invalidates the whole table (every
  window containing i, at every level k). If updates appear in the statement,
  this structure is off the table — segment tree, §6.7.
- The query needs `lg` by length; computing it with `log2()` per query risks
  floating-point surprises at exact powers of two. Precompute it.

**When the sparse table beats the segment tree.** Both answer static range
min/max, but the sparse table's query is *two array reads and a min* — no
recursion, no tree walk. With q ≈ 10⁵–10⁶ queries after one build, that
constant factor is the difference between comfortable and tight. The segment
tree pays its log per query but survives updates. Rule: **static + heavy query
load → sparse table; any updates → segment tree.**

**Bonus: block decomposition — the middle ground.** Split the array into √n
blocks; keep each block's min. Query: scan the (at most 2) partial blocks
element-wise plus the (at most √n) fully-covered blocks → O(√n); point update:
fix the element and its block's min → O(1). Worse than both structures on
their home turf, but it *bridges* them (updates at √n cost) and is the engine
under Mo's algorithm (Ch. 14). Worth one paragraph of recognition, not
memorization.

**A real case, phrased as a contest problem.** A navigation authority keeps a
river's depth profile from the monthly survey, and barge captains ask
*"shallowest point in corridor [l, r]"* all day to check under-keel clearance.
The profile is static between surveys; the queries never stop. In contest
clothing:

> Given depths d[1..n] (re-surveyed rarely), answer q queries: min of d[l..r].
> 1 ≤ n, q ≤ 2·10⁵.

Real-feeling data: `d = [7, 3, 9, 2, 5, 8, 4]` metres. The table builds in two
doubling passes: `tbl[0] = [7,3,9,2,5,8,4]`, `tbl[1] = [3,3,2,2,5,4]` (min of
each adjacent pair), `tbl[2] = [2,2,2,2]` (min of each length-4 window). Query
corridor (2..5), 1-based → 0-based (1..4): length 4 → k = 2 →
`min(tbl[2][1], tbl[2][4−4+1]) = min(2, 2) = 2 m` ✓ — and note the two
looked-up cells *overlap* by design; idempotency makes the overlap free.
Query (5..7) → `min(5, 8, 4) = 4 m`. When the survey ships a new profile the
whole table is rebuilt in O(n log n) — cheap because rebuilds are rare and
queries are constant-time. The mountain version (lowest pass between two
peaks) is OP 6.8; the judge version is P6.5 below.

#### Problem P6.5 — Static Range Minimum Queries 🟢

> Source: [CSES 1647](https://cses.fi/problemset/task/1647) — paraphrased.
> Tested program: `code/ch06_data_structures/p6_5_static_range_min.cpp`.

**Definition.** You are given an array of n integers. Process q queries of the
form: *what is the minimum value in range [a, b]?*

**Input.** First line: n and q. Second line: the n values. Then q lines with
two integers a and b (1 ≤ a ≤ b ≤ n).
**Output.** One line per query.
**Constraints.** 1 ≤ n, q ≤ 2·10⁵; 1 ≤ xᵢ ≤ 10⁹.

**Example** (official).
```
Input:            Output:
8 4               2       // min(2,4,5)
3 2 4 5 1 1 5 3   1       // min(1,1)
2 4               1       // min(1,1,5,3)
5 6               4       // single element
1 8
3 3
```

**Solution.** No updates anywhere in the statement → sparse table, §6.6. The
program is the reference `SparseTable` struct with the standard 1-based →
0-based conversion in the driver; min is idempotent so the overlapping-halves
query is legal, and values ≤ 10⁹ fit in `int` (no `long long` needed — unlike
the *sum* twin P6.1, a nice reminder to size types per operation).

O(n log n + q). **Why CSES ships 1646 and 1647 as a pair:** same input shape,
same query loop, and the *only* difference is the merge — which is exactly the
decision from §6.1's table (sum → prefix sums; min → sparse table). If you can
write one, you can write the other in two minutes.

---

## 6.7 Preview: the segment tree (full treatment in Chapter 13)

You have now met every structure that answers range questions — except the one
that answers *all* of them. The segment tree stores merges over O(log n)
canonical intervals and supports **any associative merge** (sum, min, max, gcd,
custom) with point updates in O(log n); add *lazy propagation* and it also
handles range updates. That combination is why it appears in so many editorials.

**Node numbering (know this and the rest is recursion).** Root = node 1 for
the whole array [0, n−1]; a node covering [l, r] splits at m = ⌊(l+r)/2⌋ into
children `2·node` covering [l, m] and `2·node+1` covering [m+1, r]. Allocate
**4n** slots: the tree's depth is ⌈log₂ n⌉, and at each depth at most 2^d
nodes exist, but the *indices* used can reach up to just under 4n in the
worst (non-power-of-two) shape — 4n is the standard safe bound, 2n is not.

**Why a query touches O(log n) nodes.** Walk down from the root. At each level,
the query interval [ql, qr] can intersect at most **two** nodes partially
(one straddling each boundary); everything else it meets is either fully
covered (stop, take `t[node]`) or disjoint (stop, return identity). Two
partial nodes per level × O(log n) levels = O(log n) visited nodes. The same
argument bounds updates.

A minimal preview — same interface as the Fenwick tree, to make the comparison
concrete (`code/ch06_data_structures/segment_tree_preview.cpp`, which passes
the identical test as `fenwick.cpp`):

```cpp
struct SegTree {
    int n;
    vector<ll> t;                   // t[node] = merge over that node's interval

    void update(int pos, ll v);     // descend to the leaf, add v, re-merge up
    ll query(int l, int r);         // recurse; three cases per node:
                                   //   disjoint   -> identity element
                                   //   covered    -> t[node]
                                   //   partial    -> query(left) + query(right)
};
```

Chapter 13 gives the full recursive `build`/`add`/`sum`, the iterative
bottom-up form, lazy propagation, and the "what merge should my tree store?"
toolkit. For now, remember the division of labor:

| | Fenwick | Segment tree |
|---|---|---|
| Code length | ~10 lines | ~30 lines |
| Constant factor | tiny | larger |
| Merges it supports | invertible (sum, xor) | any associative |
| Range updates | no (unless clever) | yes, with lazy |
| min/max with updates | no | yes |

**Rule of thumb:** if a Fenwick tree fits, use it — simpler and faster. The
moment the answer needs min/max *with* updates, or range *updates* with
queries, go segment tree.

**A real case, phrased as a contest problem.** A dam control room monitors
water levels at gate positions; a safety system must know the *minimum* level
across any gate range at any moment (low water triggers alarms), while valve
adjustments change levels continuously — updates and queries interleave, and
the merge is a min, not a sum. In contest clothing:

> n gates with levels; q events, online: `1 p v` (gate p's level changes by v)
> or `2 l r` (minimum level over gates l..r). 1 ≤ n, q ≤ 2·10⁵.

Real-feeling data: `levels = [5, 2, 8, 3, 9]` m, alarm threshold 4 m. Query
min(gates 1..3) = 2 → **alarm**. A valve adjustment sets gate 2 to 6 →
`[5, 6, 8, 3, 9]`; query min(gates 2..4) = 3 → still alarm. Each event costs
a root-to-leaf descent (update) or a visit to ≤ 2·log n nodes (query) — the
tree never rescans the array. The preview program stores *sums*; swap the
merge to `min` and the identity to `INT_MAX` and it is P6.9's tree verbatim —
which is the point of the preview: **the skeleton is the structure; the merge
is a parameter.** The range-*update* variant (valve adjustments applied to
whole spillway sections at once) is P6.10 and Chapter 13.

#### Problem P6.9 — Dynamic Range Minimum Queries 🟡

> Source: [CSES 1649](https://cses.fi/problemset/task/1649) — paraphrased.
> Tested program: `code/ch06_data_structures/p6_9_dynamic_range_min.cpp`.

**Definition.** You are given an array of n integers. Process q queries:

1. `1 k u` — update the value at position k to u;
2. `2 a b` — what is the **minimum** value in range [a, b]?

**Input/output/constraints.** Identical shape to P6.7 (CSES 1648): n, q ≤
2·10⁵; values and updates in [1, 10⁹].

**Example** (official).
```
Input:            Output:
8 4               2       // min(3,2,4,5)
3 2 4 5 1 1 5 3   1       // min(1,1)
2 1 4             3       // a[2] set to 3: min(3,3,4,5)
2 5 6
1 2 3
2 1 4
```

**Solution.** This is P6.7 with the merge changed from `+` to `min` — and that
one word eliminates both lighter structures:

- **Sparse table (§6.6)?** Dead: the statement contains updates.
- **Fenwick (§6.5)?** Dead: range-min is not recoverable by subtraction. The
  counterexample from §6.5: `a = [1, 9, 2]` has prefix minima `[1, 1, 1]` —
  the leading 1 poisons every prefix, and `min(2..3) = 2` is unrecoverable.
- **Segment tree:** point assignment = descend to the leaf, set it, re-merge
  up the path; range min = the three-case recursion with identity `INT_MAX`
  for disjoint nodes.

The implementation is the preview skeleton of this section with two changes —
merge `+` → `min`, identity `0` → `INT_MAX` — which is the point of the
exercise:

```cpp
void update(int pos, int v)        { set_at(1, 0, n - 1, pos, v); }
int  range_min(int l, int r)       { return query(1, 0, n - 1, l, r); }

int query(int node, int l, int r, int ql, int qr) {
    if (qr < l || r < ql) return INT_MAX;      // disjoint -> identity
    if (ql <= l && r <= qr) return t[node];    // covered
    int m = (l + r) / 2;
    return min(query(2 * node, l, m, ql, qr),
               query(2 * node + 1, m + 1, r, ql, qr));
}
```

O((n + q) log n). Note the assignment semantics again (same trap as P6.7) —
here it costs nothing: a segment tree leaf *is* an assignment, no delta bridge
needed. **This problem is the chapter's pivot point:** everything before it
answered "which static-ish structure fits?"; from here on, the question is
always "which tree, and what does it store?"

#### Problem P6.10 — Range Updates and Sums 🔴

> Source: [CSES 1735](https://cses.fi/problemset/task/1735) — paraphrased.
> The chapter's stretch citation: it *forces* the segment tree + lazy
> propagation that Chapter 13 teaches in full. Tested program:
> `code/ch06_data_structures/p6_10_range_updates_sums.cpp` (plus 400 random
> trials cross-checked against a naive simulator).

**Definition.** Maintain an array of n values under three interleaved query
types:

1. `1 a b x` — **increase** each value in range [a, b] by x;
2. `2 a b x` — **set** each value in range [a, b] to x;
3. `3 a b` — calculate the **sum** of values in range [a, b].

**Input.** First line: n and q. Next line: the n initial values. Then q query
lines in the formats above.
**Output.** One line per type-3 query.
**Constraints.** 1 ≤ n, q ≤ 2·10⁵; 1 ≤ tᵢ, x ≤ 10⁶; 1 ≤ a ≤ b ≤ n.

**Example** (official).
```
Input:            Output:
6 5               7       // sum a[3..5] = 1+1+5
2 3 1 1 5 3       11      // after "add 2 to [2,4]": [2,5,3,3,5,3] -> 3+3+5
3 3 5             15      // after "set [2,4] to 5": [2,5,5,5,5,3] -> 5+5+5
1 2 4 2
3 3 5
2 2 4 5
3 3 5
```

**Solution — why every lighter structure dies.**

- **Difference array (§6.2.3)?** Offline-only: type-3 queries interleave with
  type-1/2 updates, so there is no "read everything at the end" moment.
- **Fenwick (§6.5)?** Two killers: range *updates* (Fenwick natively does point
  updates — the two-BIT trick for range-add/range-sum exists, but…) and range
  *assignment*, which is not expressible as point adds at all.
- **Plain segment tree without lazy?** A range update would touch O(range)
  leaves → O(n) per update, O(n·q) = 4·10¹⁰ total. Dead.

What survives is the **lazy segment tree**: a range update stops at the
canonical nodes covering [a, b] and leaves a *pending tag* there instead of
descending; the tag is pushed down only when a later query actually needs the
children's true values. O(log n) per query, all three types.

**The tag mechanics — one invariant to remember.** A node carries at most one
of two pending tags: `set v` ("everything under me becomes v") or `add v`
("everything under me gains v"). **A set wipes pending adds below it; an add
lands on top of a pending set** (set-then-add = set to v+add):

```cpp
void applySet(int node, int l, int r, ll v) {
    sum[node] = v * (ll)(r - l + 1);
    hasSet[node] = 1; setTag[node] = v;
    hasAdd[node] = 0; addTag[node] = 0;     // set wipes pending adds
}
void applyAdd(int node, int l, int r, ll v) {
    sum[node] += v * (ll)(r - l + 1);
    if (hasSet[node]) setTag[node] += v;    // set happened first; add on top
    else { hasAdd[node] = 1; addTag[node] += v; }
}
```

`push(node)` applies whichever tag the node holds to both children (recomputing
their sums via the same two functions) and clears it; every recursive update
and query pushes before descending and pulls (`sum = left + right`) after. The
full working program — build, both range updates, range sum, and the driver —
is `p6_10_range_updates_sums.cpp`, verified against the official example above
and against 400 random small instances simulated naively in Python.

**Overflow math (do it before you type `int` anywhere):** the worst value is
10⁶ (initial) plus q × 10⁶ (repeated adds) ≈ 2·10¹¹; the worst sum is n × that
≈ 4·10¹⁶ — beyond `int` (2.1·10⁹), inside `long long` (9.2·10¹⁸). ✓

O((n + q) log n) time, O(n) memory. Chapter 13 builds this structure from
scratch — iterative form, other merges, "range update / global query" variants —
but you have already seen its most important interaction: **two tags that
compose, and the one rule (set wipes add) that makes the composition
consistent.** That rule is 90% of lazy-propagation bugs; the other 10% is
forgetting to pull up after descending.

---

## 6.8 Chapter pitfalls checklist

Before submitting any data-structure solution, run this list:

1. **Overflow.** Sums/counts over 10⁵–10⁶ elements → `long long`. (OP 6.3's
   constraints are tuned so `int` *almost* works — that's the point.) Size by
   `count × max value`, not by the element type alone.
2. **Index base.** Pick 1-based (prefix sums, Fenwick, DSU) or 0-based (sparse
   table, segment tree) and never mix. Every off-by-one in this chapter comes
   from mixing.
3. **Read into references.** `for (int &x : a)`, not `for (int x : a)`.
4. **Difference array size.** `n + 2`, because `diff[r+1]` touches index n+1.
5. **2D inclusion–exclusion.** Don't forget `+ pre[r1-1][c1-1]`. Draw the
   four regions.
6. **Grid input order.** CSES 1652 queries are `y x` (row first) — a swapped
   x/y compiles and answers everything wrong.
7. **Monotonic containers store indices**, so expiry checks work. And decide
   `≤` vs `<` from the statement's strictness *before* coding.
8. **DSU**: `unite` returns false on same-set — use it; never forget union by
   size (without it, worst-case chains make `find` O(n) again).
9. **Sparse table**: only for idempotent merges; dies on the first update.
   Precompute `lg`; never call floating `log2()` per query.
10. **Fenwick**: 1-indexed; `i & -i` in both directions (plus and minus);
    subtraction only for invertible merges.
11. **Offline vs online.** Difference arrays = offline. Interleaved updates and
    queries = Fenwick or segment tree. Read the statement's query format first.
12. **Read update semantics.** "Update position k **to** u" is an assignment,
    not an add (CSES 1648/1649). Mismatching your structure's native operation
    with the problem's is a silent wrong answer — bridge with a delta
    (P6.7) or use lazy tags (P6.10).
13. **Canonicalize before comparing.** When operations are reversible, states
    are equal-up-to-actions — compare normalized forms, not raw configurations
    (P6.8). And when your argument involves a fixpoint or an equivalence
    class, stress it against brute force on tiny inputs before trusting it.

---

## 6.9 Practice problems

### Real problems (cited)

Solve in this order. Every problem is **fully inlined earlier in this chapter**
— statement, constraints, official example, and a tested solution appear in the
section that teaches its structure (block P6.x). Each block carries the source
link for submitting; all links were verified at time of writing.

| # | Problem | Source | Trains | Solution in this chapter | Level |
|---|---------|--------|--------|--------------------------|-------|
| 1 | Static Range Sum Queries | CSES 1646 | §6.2.1 prefix sums | P6.1 — §6.2.1 | 🟢 |
| 2 | Ilya and Queries | CF 313B | §6.2.1 prefix sums on strings | P6.2 — §6.2.1 | 🟢 |
| 3 | Forest Queries | CSES 1652 | §6.2.2 2D prefix sums | P6.3 — §6.2.2 | 🟡 |
| 4 | Learning Languages | CF 277A | §6.4 DSU components | P6.4 — §6.4 | 🟢 |
| 5 | Static Range Minimum Queries | CSES 1647 | §6.6 sparse table | P6.5 — §6.6 | 🟢 |
| 6 | Sliding Window Maximum | LeetCode 239 | §6.3.2 monotonic deque (warm-up drill) | P6.6 — §6.3.2 | 🟢 |
| 7 | Dynamic Range Sum Queries | CSES 1648 | §6.5 Fenwick tree | P6.7 — §6.5 | 🟡 |
| 8 | Hercule Poirot Problem | CF 46F | §6.4 DSU fixpoint + canonical form | P6.8 — §6.4 | 🔴 |
| 9 | Dynamic Range Minimum Queries | CSES 1649 | §6.7 where sparse table dies | P6.9 — §6.7 | 🟡 |
| 10 | Range Updates and Sums | CSES 1735 | stretch: interleaved updates+queries → lazy segment tree (Ch. 13) | P6.10 — §6.7 | 🔴 |

The tested solutions live in `code/ch06_data_structures/p6_*.cpp` (10 programs,
15 test fixtures — every official example of every cited problem is a passing
test).

### Original problems (written for this book)

Eight problems, one per structure, with the statement format you'll meet in
real contests. Hints are one line each; solution sketches follow the set.

---

#### OP 6.1 — Odd Days · prefix sums 🟢

A shop records its daily revenue `r[i]` for days `1..n`. For each of q
queries `l r`, print the total revenue earned on **odd-numbered days** within
`[l, r]` (days 1, 3, 5, …).

**Input.** `n q`, then `n` integers `r[1..n]`, then q lines `l r`.
**Output.** q lines, one answer each.
**Constraints.** 1 ≤ n, q ≤ 2·10⁵; |r[i]| ≤ 10⁹.

**Example.**
```
Input:            Output:
5 2               11
5 7 2 9 4          2
1 5
2 4
```
*Days 1,3,5 in [1,5] earn 5+2+4 = 11; only day 3 lies in [2,4], earning 2.*

**Hint.** You need two prefix tables, not one — one accumulating odd days, one
even days (or a single table you index by parity).

---

#### OP 6.2 — Mine Survey · 2D prefix sums 🟡

A survey grid has `r` rows and `c` columns; cell `(i,j)` holds ore deposits
`v[i][j]`. For each query, print the total deposits inside the axis-aligned
rectangle from `(r1,c1)` to `(r2,c2)`.

**Input.** `r c q`, then the grid, then q lines `r1 c1 r2 c2`.
**Output.** q lines.
**Constraints.** 1 ≤ r, c ≤ 1000; 1 ≤ q ≤ 2·10⁵; 0 ≤ v ≤ 10⁶.

**Example.**
```
Input:            Output:
3 4 2             18
1 2 3 4           30
5 6 7 8
9 10 11 12
1 2 2 3
2 1 3 2
```
*Rows 1–2 × cols 2–3 = 2+3+6+7 = 18; rows 2–3 × cols 1–2 = 5+6+9+10 = 30.*

**Hint.** Same inclusion–exclusion as §6.2.2 — but check the overflow math:
the total can reach 10⁶ · 10⁶ = 10¹².

---

#### OP 6.3 — Crowd Surge · difference array 🟢

A stadium has `n` seats numbered `1..n`, all starting at excitement 0. m
announcements are made; announcement `i` raises the excitement of every seat
in `[l, r]` by `v` (v may be negative — a lull). Print the final excitement
of every seat.

**Input.** `n m`, then m lines `l r v`.
**Output.** n integers on one line.
**Constraints.** 1 ≤ n, m ≤ 2·10⁵; 1 ≤ l ≤ r ≤ n; |v| ≤ 10⁵.

**Example.**
```
Input:            Output:
5 2               5 5 3 -2 -2
1 3 5
3 5 -2
```
*Seat 3 gets +5 then −2 → 3. Seats 4–5 only get −2.*

**Hint.** Two point updates per announcement. Note the constraint math: a seat
can receive up to 2·10⁵ × 10⁵ = 2·10¹⁰ — `int` overflows, `long long` does not.
(We chose those bounds deliberately.)

---

#### OP 6.4 — Radio Towers · monotonic stack 🟡

`n` radio towers stand in a row with heights `h[1..n]`. For each tower, print
the height of the **first tower to its right that is strictly taller**, or 0
if no such tower exists.

**Input.** `n`, then `n` integers.
**Output.** n integers on one line.
**Constraints.** 1 ≤ n ≤ 2·10⁵; 1 ≤ h[i] ≤ 10⁹.

**Example.**
```
Input:            Output:
5                 7 9 9 0 0
4 7 2 9 3
```
*Tower 1 (height 4) sees tower 2 (7) first; tower 4 (9) sees nothing taller.*

**Hint.** This is next-greater-element (§6.3.1) wearing a costume — print
values, not indices. Watch the strictness: equal heights do **not** count (the
statement says *strictly* taller → pop with `≤`).

---

#### OP 6.5 — Tide Windows · monotonic deque 🟡

A buoy samples water levels `w[1..n]`. It reports the **maximum level in each
contiguous window of k consecutive samples**, in order.

**Input.** `n k`, then `n` integers.
**Output.** n − k + 1 integers on one line.
**Constraints.** 1 ≤ k ≤ n ≤ 2·10⁵; |w[i]| ≤ 10⁹.

**Example.**
```
Input:            Output:
6 2               3 4 4 5 9
3 1 4 1 5 9
```
*Windows [3,1] [1,4] [4,1] [1,5] [5,9] → maxima 3 4 4 5 9.*

**Hint.** The reference implementation in `monotonic_stack.cpp` *is* the
solution to this problem — write it from memory, then diff. (It is also
literally P6.6 / LeetCode 239 in console format.)

---

#### OP 6.6 — Island Bridges · union–find 🟡

`n` islands start as n separate landmasses. m bridges are built **in the given
order**; bridge `i` joins islands `u` and `v` (which may already be connected —
that bridge is redundant). After each bridge, print the total number of
landmasses.

**Input.** `n m`, then m lines `u v`.
**Output.** m lines.
**Constraints.** 1 ≤ n, m ≤ 2·10⁵.

**Example.**
```
Input:            Output:
5 4               4
1 2               3
2 3               3
1 3               2
4 5
```
*Start: 5 separate landmasses. (1,2) merges → 4. (2,3) merges → 3.
(1,3) is redundant — islands 1 and 3 are already connected — so the count
stays 3. (4,5) merges → 2.*

**Hint.** `unite()` returns whether it merged anything. Start the counter at n
and decrement on each `true`.

---

#### OP 6.7 — Power Grid · Fenwick tree 🟡

`n` substations in a row; substation `i` carries load `s[i]` (possibly
negative — it can also *generate* power). Two kinds of events arrive
interleaved:

- `1 p v` — substation p's load changes by v (v may be negative);
- `2 l r` — print the total load of substations `l..r`.

**Input.** `n q`, then `n` integers, then q lines of the two event types.
**Output.** one line per type-2 event.
**Constraints.** 1 ≤ n, q ≤ 2·10⁵; |s[i]|, |v| ≤ 10⁹.

**Example.**
```
Input:            Output:
5 4               25
1 2 3 4 5         19
1 3 10
2 1 5
1 1 -1
2 2 4
```
*After `+10` at substation 3: [1,2,13,4,5], total = 25. After `−1` at
substation 1: [0,2,13,4,5], sum of 2..4 = 19.*

**Hint.** Updates and queries interleave — the difference array (§6.2.3) is
dead on arrival. `fenwick.cpp` is the reference shape. (Contrast with CSES
1648/P6.7, where the update is an *assignment* and needs the delta bridge.)

---

#### OP 6.8 — Lowest Passes · sparse table 🟢

A mountain range has elevations `e[1..n]` (static). For each query `l r`,
print the **lowest elevation** in `[l, r]` — the altitude of the lowest pass
between the two ends.

**Input.** `n q`, then `n` integers, then q lines `l r`.
**Output.** q lines.
**Constraints.** 1 ≤ n, q ≤ 2·10⁵; |e[i]| ≤ 10⁹.

**Example.**
```
Input:            Output:
7 3               2
8 2 4 9 7 3 6      2
2 5               3
1 7
4 6
```
*min(2,4,9,7) = 2; the whole range's minimum is also 2; min(9,7,3) = 3.*

**Hint.** No updates in the statement — reach for §6.6 before anything heavier.
If a later version of this problem adds `e[p] = x` updates, your structure
must change (see CSES 1649 / P6.9).

---

### Solution sketches

- **OP 6.1.** Build `po[i]` = sum of `r[j]` for odd `j ≤ i` (and `pe` for even,
  if you prefer symmetry). Answer for `(l,r)`: `po[r] − po[l−1]` if you only
  accumulate odd days — the parity filter is baked into the build, so the query
  is still O(1). O(n + q).
- **OP 6.2.** Verbatim §6.2.2 with `long long` accumulators. O(rc + q).
- **OP 6.3.** Verbatim §6.2.3. O(n + m).
- **OP 6.4.** Right-to-left monotonic stack over heights; print `a[st.top()]`
  when the stack survives the pops, else 0; pop with `≤` (strictly taller). O(n).
- **OP 6.5.** Verbatim §6.3.2 (`monotonic_stack.cpp`). O(n).
- **OP 6.6.** Counter starts at n; for each bridge, `if (dsu.unite(u,v))
  --components;` then print components. The redundant bridge (1,3) in the
  example prints the unchanged count — that is exactly what `unite`'s boolean
  is for. O((n + m)·α(n)).
- **OP 6.7.** Fenwick initialized with the n loads; type-1 → `add(p, v)`;
  type-2 → `range(l, r)`. O((n + q) log n).
- **OP 6.8.** Sparse table over min, queries converted to 0-based. O(n log n + q).

---

## 6.10 Where this chapter leads

- **DSU (§6.4)** is the engine of Kruskal's minimum spanning tree — Chapter 7.
- **Fenwick (§6.5)** generalized to "count elements ≤ x" becomes order
  statistics; combined with coordinate compression it solves a whole family of
  inversion and threshold problems (Ch. 10, patterns). The 2D Fenwick box in
  §6.5 is its grid twin.
- **Sparse table and segment tree (§6.6–6.7)** are the two halves of range
  querying; Chapter 13 finishes the segment tree with lazy propagation — you
  have already met its hardest interaction (set-vs-add tags) in P6.10, which
  is where most regional-contest "hard" data-structure problems actually live.
- **The decision table (§6.1)** is the real takeaway. Structures are memorized
  in an afternoon; knowing *which* one a statement is asking for is the
  contest skill — and it is exactly the modeling skill Chapter 9 develops.

*End of chapter. Code: `code/ch06_data_structures/` — 19 programs (9 reference
implementations + 10 cited-problem solutions), 24/24 tests passing under
`./run_tests.sh`; every official example of every cited problem is a committed
test fixture.*
