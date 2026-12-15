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
   elementary operations per second of time limit — so O(n log n) fits, O(n²)
   does not (4·10¹⁰ is hopeless). This is Chapter 3's constraint-reading skill
   applied to structure choice.

**Code for this chapter** lives in `code/ch06_data_structures/`. Every program is
a complete, tested solution you can compile and run:

```bash
cd code/ch06_data_structures
./run_tests.sh        # compiles all 9 programs and diffs against tests/
```

Difficulty tags: 🟢 easy · 🟡 medium · 🔴 hard.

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
| Range min/max *with* updates | dynamic | **segment tree** | O(n) | O(log n) | Ch. 13 |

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

**Generalization worth knowing.** Prefix sums work for *any* operation with an
inverse you can subtract/undo: sums (subtract), XOR (XOR again), product of
nonzero numbers (divide). Range **min** has no inverse — that is why min needs
the sparse table (§6.6) instead.

**Pitfalls.**

- **Overflow.** n = 2·10⁵ elements of size 10⁹ sum to 2·10¹⁴ — far beyond
  `int` (max ≈ 2.1·10⁹). Prefix sums live in `long long`. Nearly every
  wrong answer on the first attempt at this topic is an overflow.
- Reading input into a copy: `for (int x : a) cin >> x;` compiles, runs, and
  silently leaves `a` all zeros. You need `for (int &x : a)`. (We hit this
  exact bug writing this chapter's code — the test suite caught it.)

**Try it.**

- [CSES — Static Range Sum Queries](https://cses.fi/problemset/task/1646) 🟢 —
  literally this structure, n, q ≤ 2·10⁵.
- [Codeforces 313B — Ilya and Queries](https://codeforces.com/problemset/problem/313/B) 🟢 —
  same idea on a string: each query asks how many positions `i` in `[l, r]`
  have `s[i] = s[i+1]`. Precompute the 0/1 indicator, prefix-sum it.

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

**Reference implementation** — `code/ch06_data_structures/prefix_sum_2d.cpp`.

**Worked example.** For the matrix
`[[1,2,3],[4,5,6],[7,8,9]]`, query rows 1–2, cols 1–2:
`pre[2][2] − pre[0][2] − pre[2][0] + pre[0][0] = 12 = 1+2+4+5`. ✓

**Pitfall.** Forgetting the `+ pre[r1-1][c1-1]` term. Draw the four regions
before coding; the corner is double-subtracted and must come back.

**Try it.** [CSES — Forest Queries](https://cses.fi/problemset/task/1652) 🟡 —
an n×n forest grid of trees; each query asks how many trees lie inside a
rectangle. Identical machinery, different story.

### 6.2.3 Difference arrays: O(1) range updates 🟢

**Core idea.** A prefix-sum pass turns an array into its differences
(`diff[i] = a[i] − a[i−1]`). Run the movie backwards: maintain `diff`, and one
final prefix-sum pass recovers the array. Then *adding v to a[l..r]* is just
two point updates:

```
diff[l] += v;   diff[r+1] -= v;
```

All m updates cost O(m); reconstructing costs O(n). Nothing else.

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

**Pitfalls.**

- Size `diff` as **n+2**: the update `diff[r+1]` can touch index n+1.
- **This is an offline tool.** It works only when every update happens before
  you read the array. The instant queries interleave with updates ("add 5 to
  [l,r], *now* what is the sum of [x,y]?"), you need the Fenwick tree (§6.5)
  or a lazy segment tree (Ch. 13). Recognizing which side of that line a
  problem is on *is* the skill — see CSES
  [Range Updates and Sums](https://cses.fi/problemset/task/1735) 🔴, where
  they interleave on purpose.

---
## 6.3 Monotonic stacks and deques

These two structures answer "nearest bigger element" style questions in
**linear time** — something no comparison-based method can do — by throwing
away elements that can *never matter again*. The trick is always the same:
find the element that makes another one permanently useless, and delete it.

### 6.3.1 Next greater element: monotonic stack 🟡

**Problem shape.** For each position `i`, find the nearest `j > i` with
`a[j] > a[i]` (or report that none exists).

**Core idea.** Scan **right to left**, keeping a stack of candidate answers —
indices whose values are strictly *increasing* from top to bottom. For the
current `a[i]`:

1. Pop everything with value ≤ `a[i]` — those positions can never be the
   "next greater" for anything to the left of `i`, because `a[i]` is both
   closer *and* bigger.
2. If the stack is nonempty, its top *is* the answer for `i`.
3. Push `i`.

Each index is pushed once and popped at most once → **O(n)** total, even
though the worst single step looks like O(n). (Amortized analysis, Chapter 3.)

**Reference implementation** — `code/ch06_data_structures/next_greater_element.cpp`:

```cpp
vector<int> ans(n, -1);
stack<int> st;                       // indices; values strictly increasing bottom->top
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

**Variations on the same skeleton:** previous smaller element (scan left to
right, flip comparisons), largest rectangle in a histogram (two passes: next
greater on each side), "sum of subarray minimums" (hard, Ch. 15 territory).

### 6.3.2 Sliding-window maximum: monotonic deque 🟡

**Problem shape.** Window of fixed size k slides across the array; report the
maximum of every window. The naive scan is O(n·k) — too slow at n = 2·10⁵.

**Core idea.** Keep a **deque of indices whose values are strictly decreasing
from front to back**. Then the front of the deque is always the window maximum.
Two cleanup rules per step `i`:

1. **Expire:** pop from the front any index older than `i − k + 1`.
2. **Dominate:** pop from the back any value ≤ `a[i]` — `a[i]` is newer (survives
   longer) and at least as big, so those indices are dead.

Then push `i`. Same amortized argument as the stack: O(n) total.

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

**Pitfall.** Store **indices**, not values. Values alone can't tell you whether
the front element has expired from the window.

**Try it.** The canonical drill is
[LeetCode 239 — Sliding Window Maximum](https://leetcode.com/problems/sliding-window-maximum/)
🟢 (a warm-up site, not a contest judge — but the exact problem shape).
Contest-version practice: original problem OP 6.5 in §6.9. Deeper theory:
Errichto's [Monotonic Stack vs. Segment Tree](https://codeforces.com/blog/entry/123527).

---

## 6.4 Union–Find (DSU) 🟡

**Problem shape.** n elements split into groups; operations "merge the groups of
a and b", queries "are a and b in the same group?", sometimes "how big is a's
group?". This is *the* structure for connectivity — and the engine inside
Kruskal's MST algorithm (Chapter 7).

**Core idea.** Represent each group as a tree; every element points to its
parent; the **root** is the group's name. Two operations:

- `find(x)`: walk up to the root, and **path-halve** — point each node you pass
  at its grandparent. Trees flatten aggressively, almost for free.
- `unite(a, b)`: find both roots; if different, attach the **smaller tree under
  the larger** (union by size) and update the size counter.

With both optimizations, each operation costs O(α(n)) — the inverse Ackermann
function, which is ≤ 4 for every conceivable input. In contests: treat it as
O(1), but say α(n) if you're writing a proof.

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
  reverse-order processing or the advanced structures in Ch. 13/14.

**Worked example.** n = 5, unions (1,2), (2,3), (4,5) → components
`{1,2,3}, {4,5}` → output `2 3` (two components, largest size 3).
✓ (`tests/dsu.out`)

**Try it.**

- [Codeforces 277A — Learning Languages](https://codeforces.com/problemset/problem/277/A) 🟢 —
  employees share languages; union anyone who shares one, count the groups.
- [Codeforces 46F — Hercule Poirot Problem](https://codeforces.com/problemset/problem/46/F) 🟡 —
  rooms and keys; components of reachable rooms, with queries on top.

---

## 6.5 Fenwick tree (Binary Indexed Tree) 🟡

**Problem shape.** Point updates *and* range-sum queries, interleaved, at
scale. (Prefix sums give O(1) queries but no updates; a plain array gives O(1)
updates but O(n) queries. The Fenwick tree splits the difference: **O(log n)
for both**.)

**Core idea.** Keep an array `bit[1..n]` where each `bit[i]` stores the sum of
one carefully chosen block of `a`, namely the `i & −i` elements ending at `i`
(`i & −i` isolates the lowest set bit of `i`). The block sizes are powers of
two, so:

- **Update** `a[i] += v`: walk `i → i + (i & −i) → …`, touching O(log n) blocks.
- **Prefix sum** `[1..i]`: walk `i → i − (i & −i) → …`, adding O(log n) blocks.
- **Range sum** `[l..r]`: `prefix(r) − prefix(l−1)`.

```
block sizes:  bit[1]=a1 | bit[2]=a1a2 | bit[3]=a3 | bit[4]=a1..a4 | …
prefix(5) = bit[5] + bit[4]        (5 = 101b → blocks of size 1 and 4)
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
  know the O(n) build: `bit[i] += a[i]; j = i + (i & -i); if (j <= n) bit[j] += bit[i];`

**What it's for beyond sums.** Any associative, invertible merge with point
updates: counts by value (after coordinate compression), "number of elements ≤
x" order statistics, inversion counting. When the merge is **min/max instead of
sum**, subtraction no longer recovers the range — use a segment tree (§6.7).

**Try it.** [CSES — Dynamic Range Sum Queries](https://cses.fi/problemset/task/1648) 🟡 —
point updates and range sums, interleaved, n, q ≤ 2·10⁵. The Fenwick tree is
the minimal solution; a segment tree also passes.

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

The two halves **overlap** — and that is fine, *because min is idempotent*
(`min(x, x) = x`). Idempotency is the entire license for this trick; it is why
the sparse table works for min/max/gcd and **cannot** work for sums (a sum of
two overlapping halves double-counts — sums use prefix sums instead).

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

where `lg[len]` is precomputed once (`lg[i] = lg[i/2] + 1`).

**Worked example.** `a = [5, 2, 4, 7, 1]`: query (1,3) → min(5,2,4) = 2;
query (2,5) → 1; query (1,1) → 5. ✓ (`tests/sparse_table.out`)

**Pitfalls.**

- **Memory.** The table is n·log n ints — at n = 2·10⁵ that's about 3.6·10⁶
  ints ≈ 15 MB. Fine. At n = 10⁶ with q interleaved, reconsider.
- **No updates, ever.** One `a[i] = x` invalidates the whole table. If updates
  appear in the statement, this structure is off the table — segment tree, Ch. 13.
- The query needs `lg` by length; computing it with `log2()` per query risks
  floating-point surprises at exact powers of two. Precompute it.

**Try it.** [CSES — Static Range Minimum Queries](https://cses.fi/problemset/task/1647) 🟢 —
the sparse table's home problem. Then
[Range Minimum Queries, dynamic version](https://cses.fi/problemset/task/1649)
(🟡 CSES 1649, *Dynamic Range Minimum Queries*) to feel the moment the sparse
table dies and the segment tree takes over.

---

## 6.7 Preview: the segment tree (Chapter 13)

You have now met every structure that answers range questions — except the one
that answers *all* of them. The segment tree stores merges over O(log n)
canonical intervals and supports **any associative merge** (sum, min, max, gcd,
custom) with point updates in O(log n); add *lazy propagation* and it also
handles range updates. That combination is why it appears in so many editorials.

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

The full recursive `build`/`add`/`sum` implementations are in that file;
Chapter 13 gives the iterative form, lazy propagation, and the
"what merge should my tree store?" toolkit. For now, remember the division of
labor:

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

---

## 6.8 Chapter pitfalls checklist

Before submitting any data-structure solution, run this list:

1. **Overflow.** Sums/counts over 10⁵–10⁶ elements → `long long`. (OP 6.3's
   constraints are tuned so `int` *almost* works — that's the point.)
2. **Index base.** Pick 1-based (prefix sums, Fenwick, DSU) or 0-based (sparse
   table, segment tree) and never mix. Every off-by-one in this chapter comes
   from mixing.
3. **Read into references.** `for (int &x : a)`, not `for (int x : a)`.
4. **Difference array size.** `n + 2`, because `diff[r+1]` touches index n+1.
5. **2D inclusion–exclusion.** Don't forget `+ pre[r1-1][c1-1]`.
6. **Monotonic containers store indices**, so expiry checks work.
7. **DSU**: `unite` returns false on same-set — use it; never forget union by
   size (without it, worst-case chains make `find` O(n) again).
8. **Sparse table**: only for idempotent merges; dies on the first update.
9. **Fenwick**: 1-indexed; `i & -i` in both directions (plus and minus).
10. **Offline vs online.** Difference arrays = offline. Interleaved updates and
    queries = Fenwick or segment tree. Read the statement's query format first.

---

## 6.9 Practice problems

### Real problems (cited)

Solve in this order. All are live on their judges; links verified at time of
writing.

| # | Problem | Source | Trains | Level |
|---|---------|--------|--------|-------|
| 1 | [Static Range Sum Queries](https://cses.fi/problemset/task/1646) | CSES 1646 | §6.2.1 prefix sums | 🟢 |
| 2 | [Ilya and Queries](https://codeforces.com/problemset/problem/313/B) | CF 313B | §6.2.1 prefix sums on strings | 🟢 |
| 3 | [Forest Queries](https://cses.fi/problemset/task/1652) | CSES 1652 | §6.2.2 2D prefix sums | 🟡 |
| 4 | [Learning Languages](https://codeforces.com/problemset/problem/277/A) | CF 277A | §6.4 DSU components | 🟢 |
| 5 | [Static Range Minimum Queries](https://cses.fi/problemset/task/1647) | CSES 1647 | §6.6 sparse table | 🟢 |
| 6 | [Sliding Window Maximum](https://leetcode.com/problems/sliding-window-maximum/) | LeetCode 239 | §6.3.2 monotonic deque (warm-up drill) | 🟢 |
| 7 | [Dynamic Range Sum Queries](https://cses.fi/problemset/task/1648) | CSES 1648 | §6.5 Fenwick tree | 🟡 |
| 8 | [Hercule Poirot Problem](https://codeforces.com/problemset/problem/46/F) | CF 46F | §6.4 DSU + queries | 🟡 |
| 9 | [Dynamic Range Minimum Queries](https://cses.fi/problemset/task/1649) | CSES 1649 | §6.7 where sparse table dies | 🟡 |
| 10 | [Range Updates and Sums](https://cses.fi/problemset/task/1735) | CSES 1735 | stretch: interleaved updates+queries → lazy segment tree (Ch. 13) | 🔴 |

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
values, not indices. Watch the strictness: equal heights do **not** count.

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
solution to this problem — write it from memory, then diff.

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
dead on arrival. `fenwick.cpp` is the reference shape.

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
must change (see CSES 1649).

---

### Solution sketches

- **OP 6.1.** Build `po[i]` = sum of `r[j]` for odd `j ≤ i` (and `pe` for even,
  if you prefer symmetry). Answer for `(l,r)`: `po[r] − po[l−1]` if you only
  accumulate odd days — the parity filter is baked into the build, so the query
  is still O(1). O(n + q).
- **OP 6.2.** Verbatim §6.2.2 with `long long` accumulators. O(rc + q).
- **OP 6.3.** Verbatim §6.2.3. O(n + m).
- **OP 6.4.** Right-to-left monotonic stack over heights; print `a[st.top()]`
  when the stack survives the pops, else 0. O(n).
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
  inversion and threshold problems (Ch. 10, patterns).
- **Sparse table and segment tree (§6.6–6.7)** are the two halves of range
  querying; Chapter 13 finishes the segment tree with lazy propagation, which
  is where most regional-contest "hard" data-structure problems actually live.
- **The decision table (§6.1)** is the real takeaway. Structures are memorized
  in an afternoon; knowing *which* one a statement is asking for is the
  contest skill — and it is exactly the modeling skill Chapter 9 develops.

*End of chapter. Code: `code/ch06_data_structures/` (9 programs, 9/9 tests
passing under `./run_tests.sh`).*
