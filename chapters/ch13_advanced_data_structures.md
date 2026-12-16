# Chapter 13 · Advanced Data Structures

> **Goal.** Handle dynamic range queries and updates at scale. By the
> end of this chapter you will be able to answer, under updates: *what
> is the max/min/sum/GCD/best-run over this range, what is the value on
> this tree path, what is the subtree sum, what did the array look like
> at version k, how many distinct substrings does this string have* —
> each with a structure whose cost you can compute before you write a
> line of code. The thesis of the chapter: **the question is never
> "which data structure?" but "what must a structure store to answer
> this query?"** The merge table decides: an operation with an inverse
> needs only a prefix array; one without needs a tree; an update that
> composes needs lazy tags; a query over values needs coordinates; a
> query over a tree needs an Euler tour; a query over history needs
> persistence. Chapter 12 named this question — *what can a range
> structure answer, and what must it store to answer it?* — and
> promised to formalize the structures behind it. This chapter delivers.

Chapter 12 §12.10 made this chapter five promises, and every one is
kept here: the segment tree becomes official (§13.2 — p12_5's first
segment tree gets its formalization, and its (hash, length) pair is
named the non-commutative monoid merge it always was, §13.3); lazy
propagation arrives with its invariant and its composition laws
(§13.4); the non-commutative merge gets two more specimens — best
subarray and GCD (§13.3); the Euler-tour + Fenwick techniques are built
out from Chapter 12 §12.6.2's reverse-BFS aggregation (§13.7); and
§12.4.4's dead idea — longest common substring, killed by a two-line
counterexample — gets its deterministic answer in suffix arrays and LCP
arrays (§13.10). The square-root decomposition and the two "optional"
structures of the outline (persistent segment trees, merge-sort trees)
are not optional here: they are §13.5, §13.6, and §13.9, because the
cited problems demand exactly them.

Two earlier chapters hand over the groundwork. Chapter 6 §6.2.1
generalized prefix sums to *any merge operation with an inverse you can
undo* — §13.1 starts by using exactly that freedom (XOR is its own
inverse) and then shows what happens when the inverse is missing.
Chapter 10's tree traversals and Chapter 9's "constraints are clues"
return in §13.7–§13.8, where the same query costs O(log n), O(log² n),
or O(n) depending only on *where the query lives*.

**Code for this chapter** lives in `code/ch13_advanced_data_structures/`.
Every program is a complete, tested solution you can compile and run:

```bash
cd code/ch13_advanced_data_structures
./run_tests.sh        # compiles all 21 programs, runs 244 checks
```

The harness is the same runner Chapters 7–12 have used — the
`run_tests.sh` is byte-identical to Chapter 12's — now covering
21 programs: three reference components (`ref_segtree`, `ref_lazy`,
`ref_euler_fenwick`), the eleven cited solutions, and the seven OPs —
with 122 fixtures run twice (plain `-O2` and ASan+UBSan):
**every official example of every cited problem is committed**, plus
hand-built edge cases and seeded random instances whose expected outputs
come from oracle implementations that share no code with the C++
solutions (brute-force simulation, ancestor walks, deep-copied version
lists, substring sets). Two stress scripts cross-check all 21 solution
programs against those oracles — 100 random instances per program in
the committed runs, sized well below the constraints so the oracles'
own O(n·q) simulations stay fast.

The harness earned its keep during development, and the stories belong
in §13.11 as pitfall material: a max-subarray merge that forgot to
clear its `empty` flag, so every internal node collapsed to its right
child and `[-1, -2, -3]` answered −3 instead of −1 (caught by a
hand-computed smoke example — the logic was wrong, the memory was
fine, and no sanitizer could see it); a square-root decomposition that
rebuilt block maxima from stale element values while a lazy tag was
still pending — the fixtures passed, the *stress test* caught it on its
first run; and a persistent segment tree whose "copy" operation wrote
`roots.push_back(roots[k - 1])` — a self-referential argument whose
correctness depended on the standard library copying the argument
before freeing the old storage. It worked. It was still wrong. **The
discipline — an oracle, a stress run, or a hand-computed example —
catches wrong implementations, fragile implementations, and wrong
ideas alike.**

---

## 13.1 The question this chapter answers 🟢

### 13.1.1 What a range problem actually asks

A range problem gives you an array (or a tree, or a list of arrays) and
interleaves two kinds of operations:

- **updates** — change some part of the data: point set, range add,
  range assign, append, new version;
- **queries** — ask about some part: sum, max, min, GCD, count, best
  run, distinct count.

The naive answer to both is to recompute from scratch: O(n) per
operation, O(n·q) total. At the constraints every serious problem in
this chapter uses (n, q up to 2·10⁵), that is 4·10¹⁰ operations — ten
seconds of pure waste. The whole chapter is about making one side of
that pair cheap: **precompute enough that each query costs O(log n) or
less, and pay O(1)-or-better amortized per update.**

Which precompute is possible depends on one algebraic property of the
query operation, and it is the first decision you should make on any
range problem:

### 13.1.2 The merge table

Suppose a query operation can be split across adjacent pieces and the
pieces recombined — an *associative merge*. Then a segment tree (§13.2)
can answer it in O(log n). The finer question is whether the merge has
an **inverse**:

| Operation | Inverse? | Cheapest structure | Cost per op |
|---|---|---|---|
| sum, xor, product | yes (subtract, xor back, divide) | prefix array | O(1) query, O(1) point update |
| range add + point query | yes (difference array) | prefix array over differences | O(1) |
| range add + range sum | yes (difference array + prefix sums) | Fenwick tree | O(log n) |
| min, max, GCD, best run | **no** | segment tree | O(log n) |
| range update + range query with composable tag | — | lazy segment tree | O(log n) |
| query over *values*, not positions | — | Fenwick over compressed values | O(log n) |
| static two-dimensional (position × value) query | — | merge-sort tree | O(log² n) |
| subtree / root-path query on a tree | — | Euler tour + Fenwick | O(log n) |
| arbitrary tree path query with updates | — | heavy-light + segment tree | O(log² n) |
| query at old *versions* | — | persistent segment tree | O(log n) |
| distinct/repeated substrings | — | suffix array + LCP | O(n log² n) build (O(n log n) with counting sort) |

The table is the chapter's map: each row is a section, and each section
opens with the problem that forces it. The first row is worth a
problem of its own, because its lesson is a structure you *don't*
build.

### 13.1.3 Problem P13.1 — Range Xor Queries 🟢

> Source: [CSES 1650](https://cses.fi/problemset/task/1650) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch13_advanced_data_structures/p13_1_range_xor.cpp`.

**Definition.** Given n numbers and q queries, each query asks for the
XOR of a contiguous range.

**Input.** Line 1: n and q. Line 2: x₁ … xₙ. Then q lines `a b`.
**Output.** The xor of xₐ … x_b per query, one per line.
**Constraints.** 1 ≤ n, q ≤ 2·10⁵; 1 ≤ xᵢ ≤ 10⁹; 1 ≤ a ≤ b ≤ n.

**Example** (official).
```
Input:            Output:
8 4               3
3 2 4 5 1 1 5 3   0
2 4               6
5 6               4
1 8
3 3
```
(xor of positions 2–4 = 2^4^5 = 3; positions 5–6 = 1^1 = 0; the whole
range = 6; position 3 alone = 4.)

**Solution.** XOR is its own inverse: x ^ x = 0, so the prefix array
pre[i] = x₁ ^ … ^ xᵢ answers every query with one xor,
xor(a..b) = pre[b] ^ pre[a-1]. O(n) build, O(1) per query — no segment
tree, no Fenwick, no tags. This is Chapter 6 §6.2.1's prefix-sum trick
exactly: the freedom to undo an operation is the freedom to keep a
prefix aggregate.

The problem's real job is to be the chapter's warm-up *and* its first
decision lesson: **before reaching for a structure, check whether the
operation's algebra makes one unnecessary.** Min and max have no
inverse (there is no "remove the min" that a suffix structure can
apply), which is exactly why §13.2 onward exists. The harness oracle
for this problem re-xors the slice from scratch — 100-iteration stress
against O(n·q) Python; the solution never touches the slice.

---

## 13.2 Segment trees, officially 🟡

### 13.2.1 From p12_5's first tree to the formal object

Chapter 12 §12.2.5 built the book's first segment tree for Palindrome
Queries (CSES 2420) and flagged it: the structure stores (hash, length)
pairs at every node, merges them left-to-right, and answers a range
query by merging O(log n) node values. That flag was a promise; here is
the formal object.

A **segment tree** over an array of n elements is a binary tree whose
leaves are the elements and whose internal node stores the *merge* of
its children's ranges. Built over [1, n], it has O(n) nodes (4n is the
safe allocation for the recursive 1-based form); the range [1, n] is
the root; a node covering [l, r] splits at m = (l+r)/2 into [l, m] and
[m+1, r]. Three operations, each O(log n):

- **build** — post-order: leaves from the array, internal nodes from
  their children (O(n));
- **point update** — descend to the leaf, then recompute the O(log n)
  nodes on the way back up;
- **range query** — decompose [ql, qr] into O(log n) *canonical* nodes
  (nodes fully inside the query range) and merge their values in order.

The recursive form (`ref_segtree.cpp`, the canonical template):

```cpp
struct SegTree {
    int n;
    vector<long long> t;  // t[v] = merge of node v's range
    // build:  t[v] = merge(t[2v], t[2v+1])
    // update: descend, then t[v] = merge(t[2v], t[2v+1]) on the way up
    // query:  full cover -> t[v]; else recurse into overlapping children
};
```

Three invariants make it work, and every bug in §13.11 violates one of
them:

1. **A node's stored value is the merge of its whole range** — nothing
   else. (Lazy tags of §13.4 generalize this: the stored value includes
   pending tags; the tags are owed to the children.)
2. **The merge order is the query order.** For commutative merges
   (sum, max, xor, gcd) order is irrelevant; for non-commutative ones
   (Chapter 12's hash merge, best subarray of §13.3) left-to-right is
   part of the data.
3. **Node 1 is the root, children are 2v and 2v+1.** Node 0 is never
   used as a node — Chapter 12 §12.8's first pitfall was exactly this:
   p12_5's tree was rooted at 0, and its left child 2·0 = 0 silently
   overwrote the root on every update.

### 13.2.2 The iterative form

For point updates and simple queries, a bottom-up iterative form is
shorter and faster in practice: pad the array to a power of two n, put
element i at leaf n+i, and build parents downward. Point update walks
from leaf n+i to the root recomputing. Range query uses the
half-open-interval loop — the form P13.3's descent (§13.2.4) and
P13.9's base array (§13.8) use; the recursive form of §13.2.1 is what
most of this chapter's trees use. Both are correct — pick one per tree
and never mix them:

```cpp
long long query(int l, int r) const {  // 0-based, half-open [l, r)
    for (int lo = l + n, hi = r + n; lo < hi; lo >>= 1, hi >>= 1) {
        if (lo & 1) res = merge(res, t[lo++]);
        if (hi & 1) res = merge(t[--hi], res);
    }
    return res;
}
```

Note the asymmetry: the left edge contributes `merge(res, t[lo])` and
the right edge `merge(t[hi], res)` — for a non-commutative merge that
asymmetry *is* the order (§13.3's best-subarray tree keeps it; losing
it is the classic silent wrong answer). Padding leaves must hold the
merge's **identity** (0 for sums, −∞ for maxes, an *empty* node for
best-subarray — §13.3), never a real element: a padded leaf sits
inside its parent's merge even though no query ever reaches it.

### 13.2.3 Problem P13.2 — Pizzeria Queries 🟡 (two aggregates)

> Source: [CSES 2206](https://cses.fi/problemset/task/2206) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch13_advanced_data_structures/p13_2_pizzeria.cpp`.

**Definition.** n pizzas sit at positions 1 … n; pizza j costs p_j. A
customer standing at building k wants the cheapest total available to
them: the minimum of p_j + |j − k| over all j — a pizza's price plus
the walking distance to it. Updates change a single price.

**Input.** Line 1: n and q. Line 2: p₁ … pₙ. Then q lines, each
`1 k x` (set p_k := x) or `2 k` (query).
**Output.** The minimum cost per query, one per line.
**Constraints.** 1 ≤ n, q ≤ 2·10⁵; 1 ≤ p_i, x ≤ 10⁹; 1 ≤ k ≤ n.

**Example** (official).
```
Input:            Output:
6 3               5
8 6 4 5 7 5       4
2 2
1 5 1
2 2
```
(At k = 2 the cheapest deal is pizza 3: price 4 plus one step of
walking = 5. After pizza 5 drops to 1: pizza 5 costs 1 plus three
steps = 4.)

**Solution.** The absolute value couples the price to the position,
which is exactly why a tree of "min price" cannot answer — the minimum
price alone says nothing about distance. Split by side: for j ≤ k,
p_j + |j − k| = (p_j − j) + k; for j ≥ k it is (p_j + j) − k. Each
half is now a plain range minimum over a *shifted* value, so each node
stores TWO aggregates:

```
mnL = min (p_j − j) over the node's range   // left side
mnR = min (p_j + j) over the node's range   // right side
```

and the answer is `min(mnL(1..k) + k, mnR(k..n) − k)`. Both halves
include j = k, which is harmless — both sides compute p_k there. A
price update changes both fields at the leaf; the root path recomputes
both. O(log n) per operation, O(n) memory. (Equivalently: two
independent range-min trees; the code keeps one tree of pairs.)

This is the chapter's thesis in one problem: **a range structure must
store what the query needs, not the obvious aggregate.** The tree never
stores min(p_j) — a value that answers nothing here — but the two
shifted forms answer every query in O(log n). The harness oracle checks
each answer by taking the minimum over all j directly.

**Pitfall.** The partial-range accumulator starts at the merge's
identity — `{INF, INF}` here — because queries descend through nodes
that only partially overlap; initializing it to 0 would leak a false 0
into every min. And the leaf update must recompute BOTH fields:
p_j − j and p_j + j both depend on the new price.

### 13.2.4 Problem P13.3 — Hotel Queries 🟡 (descent)

> Source: [CSES 1143](https://cses.fi/problemset/task/1143) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch13_advanced_data_structures/p13_3_hotel.cpp`.

**Definition.** n hotels have hᵢ free rooms. m groups arrive in order;
each group of size r is assigned to the *first* hotel with at least r
free rooms (that hotel's count drops by r), or to hotel 0 if none
exists.

**Input.** Line 1: n and m. Line 2: h₁ … hₙ. Line 3: r₁ … rₘ.
**Output.** The assigned hotel per group (0 if none), one per line.
**Constraints.** 1 ≤ n, m ≤ 2·10⁵; 1 ≤ hᵢ ≤ 10⁹; 1 ≤ rᵢ ≤ 10⁹.

**Example** (official).
```
Input:            Output:
8 5               3
3 2 4 1 5 5 2 6   5
4 4 7 1 1         0
                  1
                  1
```
(Group sizes 4, 4, 7, 1, 1: the first hotel with ≥ 4 rooms is 3; then
5; then no hotel has ≥ 7 left after the updates — max is 6; then 1 and
1.)

**Solution.** The tree stores the max free-rooms count per range
(commutative merge — order-free). "First position satisfying a
predicate" is a **descent**: at the root, if the left child's max ≥ r
the first fit is in the left half; otherwise in the right half. O(log n)
per group instead of O(n) linear scan, and the point update (subtract r
from the chosen hotel) recomputes the root path on the way back.

The descent is the segment tree's version of binary searching a
monotone predicate — Chapter 12 §12.2.4's binary search over hashes,
but with the predicate living inside the tree. One trap the code must
handle: if the *root's* max is below r, no hotel fits — check before
descending, or the descent walks into a leaf whose value is too small
and reports a wrong position. The iterative form above (power-of-two
padded, `first_ge` walking left-then-right) is what the harness tests;
the stress oracle re-scans the hotel list linearly for all 200 groups.

### 13.2.5 Reference component: ref_segtree

`ref_segtree.cpp` is the canonical recursive template of §13.2.1 —
point set, range max — in its bare form: build / update / query, each
O(log n), 4n allocation, 1-based. Every tree in this chapter is this
template plus one twist (two fields, a lazy tag, a descent, a version
root). It carries its own fixtures and stress runs; when you sit down
to write a tree under contest pressure, this is the skeleton you
reproduce from memory, and the twists are the only part you think
about.

---

## 13.3 Merges that are not sums 🟡

The trees of §13.2 merged commutative aggregates: min, max, sum — the
order of the pieces never mattered. Two merges break that comfort in
different ways, and between them they cover the two edges of the
§13.1.2 table: **a merge whose order is part of the data**, and **a
merge with no inverse at all**.

### 13.3.1 OP 13.1 — Warehouse profits 🟡 (best subarray, four-field merge)

> Original problem for this book. Tested program:
> `code/ch13_advanced_data_structures/op13_1_max_subarray_updates.cpp`.

**Definition.** n items each carry a profit p_i (possibly negative).
Queries: `1 k x` sets item k's profit to x; `2 a b` asks for the
maximum profit of a **non-empty contiguous run** of items inside
[a, b].

**Input.** Line 1: n and q. Line 2: p₁ … pₙ. Then q lines `1 k x` or
`2 a b`.
**Output.** The best profit per `2` query, one per line.

**Example.** (committed fixture, oracle-verified)
```
Input:            Output:
7 6               9
3 -2 5 -1 4 -3 2  17
2 1 7             8
1 2 6             23
2 1 7
2 3 5
1 5 10
2 1 7
```
(The best run of the original array is 3 − 2 + 5 − 1 + 4 = 9. After
item 2 rises to 6: 3 + 6 + 5 − 1 + 4 = 17, and the run inside [3, 5]
is 5 − 1 + 4 = 8. After item 5 rises to 10: 3 + 6 + 5 − 1 + 10 = 23.)

**Solution.** Brute force per query is O((b−a)²) — at n, q = 2·10⁵
that is 4·10¹⁰. The segment-tree answer: each node stores the FOUR
numbers a range needs to answer "best subarray inside me":

```
sum  — total profit of the range
pref — best prefix  (must start at the left edge)
suf  — best suffix  (must end at the right edge)
best — best subarray anywhere inside
```

Merging left node L with right node R — **in order, this merge is
non-commutative**:

```
sum  = L.sum + R.sum
pref = max(L.pref, L.sum + R.pref)
suf  = max(R.suf, R.sum + L.suf)
best = max(L.best, R.best, L.suf + R.pref)   ← the crossing run
```

The crossing term is the whole point: a best subarray of the union is
either wholly inside L, wholly inside R, or **crosses the boundary** —
it ends in L's suffix and starts in R's prefix. That term is only
computable if both halves store their one-sided bests, and the merge
order is part of the data: swap L and R and `suf`/`pref` change. A
point update recomputes the root path; a query merges the O(log n)
canonical nodes left-to-right. O(log n) per operation.

The identity element is an *empty* node — `empty = true`, and
`mergeNode` returns whichever side is not empty. This is §13.2.2's
padding rule with a twist: the padding leaf must be the empty node,
never a real element and never a zero-filled one.

**Pitfall — the chapter's first real bug (verified).** The original
`mergeNode` forgot one line: `m.empty = false` on the merged result.
Every internal node then claimed to be empty, and every merge quietly
degenerated to "return the right child" — the tree collapsed into a
chain of right children. On `[-1, -2, -3]` the buggy build answers
**−3** instead of the correct **−1**. The logic was wrong and the
memory was fine: no sanitizer could see it. The oracle stress is built
to catch exactly this class of merge error; here it was the
hand-computed example that did the catching, which is why the chapter
keeps both layers — a hand example is the fastest detector there is,
and the stress net is what catches what your hand missed.

### 13.3.2 OP 13.4 — GCD queries 🟢 (the merge with no inverse)

> Original problem for this book. Tested program:
> `code/ch13_advanced_data_structures/op13_4_gcd.cpp`.

**Definition.** n integers. Queries: `1 k x` sets a[k] := x; `2 a b`
asks gcd(a[a] … a[b]).

**Input.** Line 1: n and q. Line 2: a₁ … aₙ. Then q lines `1 k x` or
`2 a b`.
**Output.** The gcd per `2` query, one per line.

**Example.** (committed fixture, oracle-verified)
```
Input:            Output:
6 6               6
12 18 24 36 48 60 6
2 1 3             6
1 2 30            1
2 1 3
2 2 6
1 3 5
2 1 6
```
(gcd(12, 18, 24) = 6. After a[2] := 30: gcd(12, 30, 24) = 6 and
gcd(30, 24, 36, 48, 60) = 6. After a[3] := 5: the whole range's gcd
drops to 1 — 5 shares no factor with the rest.)

**Solution.** GCD is associative and commutative, so the recursive
template of §13.2.1 merges it with `std::gcd`; the identity is 0
(gcd(0, x) = x), which makes padding trivial. The interesting content
is why this problem exists at all: **GCD has no inverse.** There is no
operation "remove an element from a gcd" — gcd(12, 18, 24) = 6 cannot
be repaired by division when 24 becomes 5. That is exactly the §13.1.2
table's rule made concrete: sums have an inverse, so Chapter 6's
prefix tricks serve them; min, max, GCD, best-run have none, so a tree
is the only structure on the table. GCD is the cleanest specimen of a
merge that is easy to compute and impossible to invert — and it is the
boundary case that proves the table's first row is not just an
observation about sums.

---

## 13.4 Lazy propagation: tags as pending functions 🔴

§13.2's updates were point updates: descend to one leaf, recompute the
root path. Range updates need one more object: a **tag** — a pending
operation stored at a node, valid for the node's whole range, owed to
its children. The invariant that makes lazy propagation correct, and
the only sentence to memorize about it:

> **A node's stored value already INCLUDES every tag pending at that
> node; the tags at a node are still owed to its children.**

Two operations maintain it. `apply(v, tag)` updates v's stored value
*as if the tag had hit the whole range* and records the tag. `push(v)`
applies v's tag to both children and clears it — called before any
descent through a partially-covered node. An update that lands fully
inside a node applies and stops (O(1) for the whole range — that is
where the speed comes from); a partial overlap pushes, recurses, and
recomputes on the way up.

### 13.4.1 Problem P13.4 — Polynomial Queries 🔴 (the absolute linear tag)

> Source: [CSES 1736](https://cses.fi/problemset/task/1736) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch13_advanced_data_structures/p13_4_polynomial.cpp`.

**Definition.** An array of numbers. `1 a b` adds the arithmetic
progression 1, 2, 3, … to positions a, a+1, …, b — position a gains
1, position a+1 gains 2, and so on. `2 a b` asks for the sum of the
range.

**Input.** Line 1: n and q. Line 2: t₁ … tₙ. Then q lines `1 a b` or
`2 a b`.
**Output.** The range sum per `2` query, one per line.
**Constraints.** 1 ≤ n, q ≤ 2·10⁵; |t_i| ≤ 10⁶.

**Example** (official).
```
Input:            Output:
5 3               17
4 2 3 1 7         32
2 1 5
1 1 5
2 1 5
```
(4 + 2 + 3 + 1 + 7 = 17. The update adds 1, 2, 3, 4, 5 to positions
1–5, i.e. +15 to the total: 32.)

**Solution.** Brute force is O(n·q) = 4·10¹⁰. The fix is a lazy tree
whose tag is an **absolute linear function**:

```
tag (alpha, beta): position i receives alpha*i + beta
```

Why *absolute* (in terms of the global position i, not the node's
offset): two pending tags compose by **componentwise addition** —
(α₁, β₁) then (α₂, β₂) is (α₁+α₂, β₁+β₂) — and pushing a tag to a
child needs **no coordinate correction**, because the child lives in
the same absolute frame. Applying a tag to node [l, r] updates its
stored sum with the arithmetic-series formula:

```
sum[v] += alpha * (l + r) * len / 2  +  beta * len
```

The problem's update "add 1, 2, 3, … starting at a" is then a *single*
tag: **(α = 1, β = 1 − a)** applied over [a, b] — position i receives
i − a + 1, which is exactly 1, 2, 3, … as i runs a, a+1, …, b. Every
operation is O(log n).

**Overflow budget** (compute it before choosing types, §13.11 pitfall
10): each position gains at most n ≤ 2·10⁵ per update, so after q
updates a position holds ≤ 10⁶ + q·n ≈ 4·10¹⁰, and a full-range sum
reaches ≤ n · 4·10¹⁰ ≈ 8·10¹⁵ — inside int64's 9.2·10¹⁸, with a
thousand-fold margin. An int32 sum would overflow at 2·10⁹.

**Pitfall.** `apply` needs the node's [l, r], not just its index — the
tag is absolute, so the series formula must use the true range bounds.
A variant that stores the tag relative to the node's start forgets to
correct coordinates on push, and the error is silent: full-cover nodes
stay right, every partial descent is wrong.

### 13.4.2 Reference component: ref_lazy

`ref_lazy.cpp` is the canonical one-tag lazy tree — **range add +
range sum**, the simplest specimen:

```cpp
void apply(int v, int len, long long d) { t[v] += d * len; tag[v] += d; }
void push(int v, int l, int r) {
    if (tag[v] == 0) return;
    apply(2 * v, m - l + 1, tag[v]);
    apply(2 * v + 1, r - m, tag[v]);
    tag[v] = 0;
}
```

The invariant is stated in its header and exercised by its own
fixtures and stress runs (input `1 a b d` / `2 a b`). P13.4's tag is
this template with two components; OP 13.2's tag is two *kinds* that
interact. Three programs, one invariant.

### 13.4.3 OP 13.2 — Smart garden 🟡 (two tags that must compose)

> Original problem for this book. Tested program:
> `code/ch13_advanced_data_structures/op13_2_assign_sum.cpp`.

**Definition.** n flower beds with bloom counts. `1 a b v` sets EVERY
bed in [a, b] to v (range assign); `2 a b` asks for the total blooms
in [a, b] (range sum).

**Input.** Line 1: n and q. Line 2: w₁ … wₙ. Then q lines `1 a b v`
or `2 a b`.
**Output.** The sum per `2` query, one per line.

**Example.** (committed fixture, oracle-verified)
```
Input:            Output:
6 5               42
1 2 3 4 5 6      21
1 2 4 10         15
2 1 6
1 1 3 0
2 1 6
2 2 5
```
(Set beds 2–4 to 10: total 1 + 10·3 + 5 + 6 = 42. Then set beds 1–3
to 0: 0 + 0 + 0 + 10 + 5 + 6 = 21; beds 2–5: 0 + 0 + 10 + 5 = 15.)

**Solution.** The hard part is not the tree — it is the **tag
composition law**. A node may carry two pending kinds at once, and
the pending state must mean one thing: *(assign v, add d)* = "set to
v, THEN add d". When a new operation lands on top, the pending pair
must absorb it:

```
apply assign v2 on top:  (v, d) → (v2, 0)      ← assign ABSORBS the add
apply add d2 on top:     (v, d) → (v, d + d2)  ← add QUEUES BEHIND assign
```

The stored sum under pending (v, d) is v·len + d·len; push passes the
pair to the children, who apply it to *their* sums. Read the law as
function composition: an assign erases everything before it, an add
joins whatever is after it. **Write the composition law down before
writing the code** — getting the absorption order wrong (adding
before assigning, or keeping a stale add under a new assign) is the
classic lazy bug: no crash, no wrong shape, just wrong numbers. The
stress oracle re-simulates every operation on a plain array, so any
order mistake fails a stress instance, not a fixture.

---
## 13.5 Square-root decomposition: the simpler alternative 🟡

The lazy segment tree is the right answer to range add + range max —
and it is also the answer that takes the most code to get right. When
a problem's operation is not a clean monoid merge, or when you need
*something correct* faster than you can debug a tree, **sqrt
decomposition** is the fallback that is often easier to reason about:
split the array into ~√n blocks of ~√n elements, keep per-block
aggregates, and pay O(√n) per operation instead of O(log n). For n =
2·10⁵ that is ~450 element-touches per operation — 2·10⁵ operations
still fit inside a second (the committed program measures 0.18 s at
the full constraints, §13.12).

The cost profile is the design decision: O(√n) per operation is 40×
worse than O(log n) at n = 2·10⁵ — and it degrades gracefully when the
update is *not* a merge, because a partial block can be updated
element by element with arbitrary logic. The tree demands a merge;
the blocks demand nothing.

### 13.5.1 OP 13.3 — Server loads 🟡 (range add + range max, in blocks)

> Original problem for this book. Tested program:
> `code/ch13_advanced_data_structures/op13_3_sqrt_loads.cpp`.

**Definition.** n servers with load values. `1 a b d` adds d to every
server in [a, b]; `2 a b` asks for the maximum load in [a, b].

**Input.** Line 1: n and q. Line 2: s₁ … sₙ. Then q lines `1 a b d`
or `2 a b`.
**Output.** The maximum per `2` query, one per line.

**Example.** (committed fixture, oracle-verified)
```
Input:            Output:
8 5               9
3 1 4 1 5 9 2 6  8
1 2 5 3          8
2 1 8
2 3 5
1 6 6 -10
2 1 8
```
(Add 3 to servers 2–5: [3, 4, 7, 4, 8, 9, 2, 6] — max 9; the
max of [3, 5] is 8. Then server 6 drops by 10 to −1: max is back to
8.)

**Solution.** Three moving parts, each O(√n) or better:

- **a full block covered by the update**: `lazy[b] += d` and
  `bmax[b] += d` — the block's tag and max both shift by d. O(1), no
  element touched.
- **a partial block**: `push(b)` — materialize the block's pending tag
  into its elements — then update the elements one by one and recompute
  the block max from scratch. O(√n).
- **a query**: partial blocks scan their elements *plus* the pending
  tag; full blocks compare `bmax`. O(√n).

An update spanning ba…bb pushes the two partial end blocks, tags the
full blocks between them in O(1) each, and rebuilds the two end
maxima. The committed program runs at 0.18 s on the max-constraint
instance — the √n constant is small and the branchy code is cache-
friendly.

**Pitfall — the chapter's second real bug (verified).** The first
version rebuilt a partial block's max **from stale element values
while the block's lazy tag was still pending**: the elements had not
been materialized yet, so the rebuilt max silently missed the pending
additions. Every fixture passed — none of them interleaved a
full-block tag with a following partial update of the same block — and
the *stress test caught it on its first run*, against the plain-array
oracle. The rule it taught: **push before any "recompute from
elements"**; a rebuild is only valid in a state where the elements are
current. Fixtures test the cases you thought of; stress tests the
interleavings you didn't.

---

## 13.6 Queries over values: the axis is not position 🟡

Every structure so far indexes by *position*: range [a, b] of the
array. Some problems ask about *values* — "count the employees whose
salary lies in [a, b]" — and the position axis is irrelevant. The fix
is to make the value axis the indexed axis: **compress the values to
ranks, then run a Fenwick tree over ranks.** The technique is the same
one Chapter 10's pattern list calls coordinate compression; what changes
here is *what* is compressed.

### 13.6.1 Problem P13.5 — Salary Queries 🟡 (Fenwick over ranks)

> Source: [CSES 1144](https://cses.fi/problemset/task/1144) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch13_advanced_data_structures/p13_5_salary.cpp`.

**Definition.** n employees have salaries. `! k x` sets employee k's
salary to x; `? a b` counts the employees whose salary lies in
[a, b].

**Input.** Line 1: n and q. Line 2: the salaries. Then q lines `! k x`
or `? a b`.
**Output.** The count per `?` query, one per line.
**Constraints.** 1 ≤ n, q ≤ 2·10⁵; salaries ≤ 10⁹.

**Example** (official).
```
Input:            Output:
5 3               3
3 7 2 2 5         2
? 2 3
! 3 6
? 2 3
```
(Salaries in [2, 3] at first: 3, 2, 2 → three employees. After
employee 3's salary becomes 6: only 3, 2 remain in the range → two.)

**Solution.** The salaries live on a 10⁹-wide axis, but only O(n + q)
distinct values ever appear: collect every initial salary, every
update value, and every query endpoint; sort and unique them; every
quantity becomes a **rank**. The BIT stores *how many employees sit at
each rank*:

- `! k x`: move one count from the employee's old rank to the new one
  (`add(old, −1)`, `add(new, +1)`) — O(log n).
- `? a b`: the ranks in [a, b] form a contiguous rank interval —
  `prefix(upper bound of b) − prefix(before a)` — O(log n).

Compression is O((n+q) log(n+q)) once; every operation is O(log n)
afterwards (the committed program: 0.17 s at the full constraints).
The BIT stores **counts, not presence** — two employees at the same
salary are two counts at one rank, which is exactly what the query
asks for.

**Pitfall.** The compression must cover the *query* endpoints too (or
equivalently binary-search the sorted value list per query) —
compressing only the salaries turns `? 2 3` into a rank lookup for a
value that never existed. The header's alternative — sqrt
decomposition over the value axis (§13.5) — also works and needs no
compression; the Fenwick route wins on constants and is the shape to
have in your pocket.

### 13.6.2 OP 13.6 — Value counts: the merge-sort tree 🟡

> Original problem for this book. Tested program:
> `code/ch13_advanced_data_structures/op13_6_mergesort_tree.cpp`.

**Definition.** A **static** array a₁ … aₙ. `2 a b v` asks: how many
indices i in [a, b] have a_i ≤ v?

**Input.** Line 1: n and q. Line 2: a₁ … aₙ. Then q lines `2 a b v`.
**Output.** The count per query, one per line.

**Example.** (committed fixture, oracle-verified)
```
Input:            Output:
8 4               5
4 1 7 2 8 3 5 6  2
2 1 8 5          6
2 3 6 3          0
2 2 7 100
2 1 4 0
```
(In [1, 8], five values are ≤ 5: 4, 1, 2, 3, 5. In [3, 6] — values
7, 2, 8, 3 — two are ≤ 3. Nothing in [1, 4] is ≤ 0.)

**Solution.** This is the query that P13.5's trick cannot serve: the
array never changes, but the query is **two-dimensional** — a position
range *and* a value threshold. The **merge-sort tree** stores a sorted
copy of every segment-tree node's range:

```
node [l, r] holds sort(a[l..r]);
its children hold sort(a[l..m]) and sort(a[m+1..r]).
```

A query descends only into the O(log n) nodes that overlap [a, b] and
binary-searches v in each sorted copy: **O(log² n) per query, O(n log n)
build, O(n log n) memory.** The structure is the chapter's thesis in
reverse: a position range needs the tree, a value threshold needs
sortedness, so each node stores BOTH — exactly the information the
two-dimensional merge needs, nothing else.

**The static/dynamic pair.** P13.5 (values change) → Fenwick over
compressed ranks, O(log n). OP 13.6 (array static, threshold arbitrary)
→ merge-sort tree, O(log² n). The merge-sort tree is one of the
outline's two "*optional*" structures — optional, until a two-
dimensional static query makes it the only structure on the table.

---
## 13.7 Euler tour: trees become arrays 🟡

Chapter 12 §12.6.2 aggregated along a suffix-link tree with a reverse
BFS; the same idea generalizes to *every* tree problem with one piece
of DFS bookkeeping. Run a DFS from the root and record two timestamps
per node: **tin[v]** on entry, **tout[v]** on exit — the last tin
inside v's subtree. Then:

> **The subtree of v is EXACTLY the contiguous range [tin[v], tout[v]]
> of the tour array**, and its size is tout[v] − tin[v] + 1.

A tree query about a subtree becomes a range query on an array — and
ranges are what Fenwick trees (§6.2, and §13.6's ranks) answer in
O(log n). Every tree program in this chapter runs its DFS **with an
explicit stack, never recursion**: n = 2·10⁵ admits a path-shaped
tree, and 2·10⁵ recursive frames is a stack overflow on the judge
(§13.11 pitfall 8).

### 13.7.1 Problem P13.6 — Subtree Queries 🟡

> Source: [CSES 1137](https://cses.fi/problemset/task/1137) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch13_advanced_data_structures/p13_6_subtree.cpp`.

**Definition.** A rooted tree (root 1) with a value on every node.
`1 s x` sets node s's value to x; `2 s` asks for the sum of the values
in s's subtree.

**Input.** Line 1: n and q. Line 2: the values v₁ … vₙ. Then n − 1
edges. Then q lines `1 s x` or `2 s`.
**Output.** The subtree sum per `2` query, one per line.
**Constraints.** 1 ≤ n, q ≤ 2·10⁵; values ≤ 10⁹.

**Example** (official).
```
Input:            Output:
5 3               8
4 2 5 2 1         10
1 2
1 3
3 4
3 5
2 3
1 5 3
2 3
```
(Tree: 1 — 2, 1 — 3, 3 — 4, 3 — 5. Subtree of 3 = {3, 4, 5}: 5 + 2 +
1 = 8. After node 5's value becomes 3: 5 + 2 + 3 = 10.)

**Solution.** Tour + Fenwick, the reduction in its purest form:

- `1 s x`: a point delta at tin[s] — the BIT adds x − v_s (the program
  keeps v_s to know the delta);
- `2 s`: a range sum over [tin[s], tout[s]].

O(log n) per operation, O(n) build. The harness oracle re-sums the
subtree by ancestor walk per query — no shared code, and the stress
run crosses the two 100 times.

### 13.7.2 Problem P13.7 — Path Queries 🟡 (the dual)

> Source: [CSES 1138](https://cses.fi/problemset/task/1138) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch13_advanced_data_structures/p13_7_path.cpp`.

**Definition.** Despite the name, this is **not** an arbitrary-path
problem: `2 s` asks for the sum of values on the path from the ROOT to
s. `1 s x` sets node s's value to x.

**Input.** Same shape as P13.6: n and q; values; n − 1 edges; q lines
`1 s x` or `2 s`.
**Output.** The root-path sum per `2` query, one per line.

**Example** (official).
```
Input:            Output:
5 3               11
4 2 5 2 1         8
1 2
1 3
3 4
3 5
2 4
1 3 2
2 4
```
(The root-path of node 4 is 4 — 3 — 1: 2 + 5 + 4 = 11. After node 3's
value becomes 2: 2 + 2 + 4 = 8.)

**Solution.** The dual of P13.6, and the lesson is *which side of the
query the update lives on*. The key fact: **s is an ancestor of t iff
t is in subtree(s).** So setting v_s := x changes rootpath(t) by
(x − v_s) for EXACTLY the nodes t in subtree(s) — a point update at a
node spreads over a subtree range:

- `1 s x`: RANGE ADD of (x − v_s) over [tin[s], tout[s]];
- `2 s`: POINT QUERY at tin[t] — the root-path sum is the prefix sum
  of the difference array at tin[t].

A Fenwick tree over the difference array does both in O(log n) —
Chapter 6's difference array wearing a Fenwick hat. Initial values:
range-add v_v over [tin[v], tout[v]] for every v (O(n log n)); after
that every query is one prefix sum. P13.6 stores values and sums
subtrees; P13.7 stores root-path sums and updates spread over
subtrees — **same tour, opposite sides of the Fenwick tree.** When you
meet a tree problem, ask which side your update lives on; that
question chooses the structure.

### 13.7.3 Reference component: ref_euler_fenwick

`ref_euler_fenwick.cpp` is the canonical reduction — DFS → tin/tout →
Fenwick over the tour array, in CSES 1137's input format — carrying
its own fixtures and stress runs. It is the skeleton every tree
reduction in this chapter is built from: §13.8's HLD base array and
P13.8's difference BIT are both this shape with a different range.

---

## 13.8 Heavy–light decomposition: arbitrary paths 🔴

§13.7 handles subtrees and root paths. **Arbitrary path queries with
point updates** — "max value on the path between a and b, under
updates" — need the chapter's heaviest structure. Heavy–light
decomposition (HLD) splits the tree into O(log n) vertical **chains**:
a chain is a downward path where every node's child on the chain is
its *heavy* child (the child with the largest subtree). Each chain is
laid out as a contiguous segment of a **base array**, so:

- a path a–b crosses O(log n) chains, and each crossed piece is a
  contiguous segment of the base array;
- a segment tree over the base array answers each piece in O(log n);
- total: **O(log² n) per query**, O(n) memory.

### 13.8.1 Problem P13.9 — Path Queries II 🔴 (the HLD reference)

> Source: [CSES 2134](https://cses.fi/problemset/task/2134) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch13_advanced_data_structures/p13_9_path_queries_ii.cpp`.

**Definition.** A tree with a value on every node. `1 s x` sets node
s's value to x; `2 a b` asks for the **maximum value on the path
between a and b**.

**Input.** Line 1: n and q. Line 2: the values. Then n − 1 edges.
Then q lines `1 s x` or `2 a b`.
**Output.** The path max per `2` query, one per line.
**Constraints.** 1 ≤ n, q ≤ 2·10⁵; values ≤ 10⁹.

**Example** (official).
```
Input:            Output:
5 3               4
2 4 1 3 3         3
1 2
1 3
2 4
2 5
2 3 5
1 2 2
2 3 5
```
(Tree: 1 — 2, 1 — 3, 2 — 4, 2 — 5. The path 3 → 1 → 2 → 5 carries
values 1, 2, 4, 3: max 4. After node 2's value becomes 2: 1, 2, 2, 3
— max 3.)

**Solution.** The committed program is the chapter's HLD reference;
its five stages, all iterative:

1. **DFS from root 1** with an explicit stack → parent, depth, and a
   discovery order (processed in reverse for subtree sizes).
2. **Sizes and heavy children**: sz[parent] += sz[child] in reverse
   discovery order; heavy[v] = the child with the largest subtree.
3. **Chain layout**: an explicit stack assigns head[v] (the chain's
   top) and pos[v] (its base-array position); light children are
   pushed first and the heavy child last, so the stack pops the heavy
   child first and each chain lands on contiguous positions.
4. **Base array + tree**: base[pos[v]] = val[v]; the §13.2.2
   iterative segment tree (power-of-two padded) is built over it —
   the same form P13.3's descent uses.
5. **The climb**: while head[a] ≠ head[b], swap so a's chain is the
   deeper one, query the contiguous range pos[head[a]] … pos[a] (the
   whole chain segment), and jump a = parent[head[a]]. When the heads
   meet, one final range between pos[a] and pos[b] closes the path.
   Point updates write the base array at pos[s].

O(log² n) per query — measured 0.09 s at the full constraints
(n = q = 2·10⁵). The harness oracle walks the path edge by edge per
query; the stress run crosses the two 100 times.

**Pitfall.** The swap condition compares `depth[head[a]]` against
`depth[head[b]]` — the depths of the CHAIN HEADS, not of a and b.
Comparing depth[a] vs depth[b] instead jumps the wrong chain and the
climb can loop or answer on the wrong path. And the jump is always to
`parent[head[a]]` — the chain head's parent, never a's parent.

### 13.8.2 Problem P13.8 — Counting Paths 🟡 (tree differences)

> Source: [CSES 1136](https://cses.fi/problemset/task/1136) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch13_advanced_data_structures/p13_8_counting_paths.cpp`.

**Definition.** A static tree; m paths (a, b) are given up front. For
every node, count how many of the m paths pass through it.

**Input.** Line 1: n and m. Then n − 1 edges. Then m lines `a b`.
**Output.** n integers — the count per node, space-separated.
**Constraints.** 1 ≤ n, m ≤ 2·10⁵.

**Example** (official).
```
Input:            Output:
5 3               3 1 3 1 1
1 2
1 3
3 4
3 5
1 3
2 5
1 4
```
(Paths 1–3, 2–5, 1–4 on the tree 1 — 2, 1 — 3, 3 — 4, 3 — 5. Node 1
is on all three (2–5 runs 2 — 1 — 3 — 5); node 3 is on all three;
node 2 only on 2–5; nodes 4 and 5 on one each.)

**Solution.** Two tricks, one per half of the problem.

**Tree differences** turn "add 1 to every node on path(a, b)" into
four point updates:

```
diff[a]++,  diff[b]++,  diff[lca]−−,  diff[parent(lca)]−−
```

and then the count at node x is **the sum of diff over x's subtree** —
each path's +1s and −1s cancel exactly off its path. (Check it on the
example: the three paths leave diff = [−1, 1, 1, 1, 1] at nodes
1…5, and the subtree sums are 3, 1, 3, 1, 1 — the official output.)
Subtree sums are §13.7's tour + Fenwick range query, so the whole
static half is O((n + m) log n).

**LCA by chain climb.** The four updates need lca(a, b), and §13.8.1
just built the machinery: climb chains until both nodes share one —
O(log n) chains, no up-table, no preprocessing beyond the HLD itself.
(Binary lifting is the other standard tool — O(log n) with an n log n
table; Chapter 14 formalizes it. For this problem the chain climb is
the whole tool needed, and its O(log n) chain count is what the stress
run verifies at scale.)

**Pitfall.** `diff[parent(lca)]−−` must be skipped when lca is the
root (parent 0 does not exist) — and the four updates are BIT adds at
tin[] positions, so the lca computation happens *before* any
difference is applied. Getting the −1 at parent(lca) wrong leaves
+1 ghosts on everything above the path: the signature is counts that
are too large for nodes near the root.

---
## 13.9 Persistence: querying history 🔴

Some problems ask about **old versions** of the array: "what was the
sum here *before* that update?" The naive answer keeps a deep copy per
version — O(n) per copy, O(n·q) = 4·10¹⁰ at the constraints. The
**persistent segment tree** makes copying free: versions share every
node they agree on, an update clones only the O(log n) nodes on its
path (**path copying**), and a "copy" is just another root pointer.
Each operation touches O(log n) nodes: O(log n) time, O(q log n)
memory for q operations.

### 13.9.1 Problem P13.10 — Range Queries and Copies 🔴

> Source: [CSES 1737](https://cses.fi/problemset/task/1737) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch13_advanced_data_structures/p13_10_range_copies.cpp`.

**Definition.** A list of arrays, starting with one. Operations:
`1 k a x` sets position a of array k to x (array k is now the updated
one); `2 k a b` asks for the sum of array k over [a, b]; `3 k`
appends a **copy** of array k to the end of the list.

**Input.** Line 1: n and q. Line 2: the initial array. Then q lines,
one operation each.
**Output.** The sum per `2` query, one per line.
**Constraints.** 1 ≤ n, q ≤ 2·10⁵; values ≤ 10⁹.

**Example** (official).
```
Input:            Output:
5 6               13
2 3 1 2 5         13
3 1               13
2 1 1 5           15
2 2 1 5
1 2 2 5
2 1 1 5
2 2 1 5
```
(`3 1` copies array 1 → array 2. Both sum to 13. Then array 2's
position 2 becomes 5: array 1 still sums 13, array 2 now sums
2 + 5 + 1 + 2 + 5 = 15.)

**Solution.** A persistent segment tree over nodes `{left, right,
sum}`, with three invariants that make it work:

1. **A version's root never changes in place — an update RETURNS a new
   root.** `upd(v, l, r, pos, x)` clones the O(log n) nodes on the
   descent path; the untouched subtree hanging off the path is copied
   *by pointer*, not by value. The caller replaces `roots[k−1]` with
   the returned root: version k is updated in place *as a version*,
   and every node the old version shared with other versions survives
   untouched.
2. **A copy is free.** `3 k` is `roots.push_back(roots[k−1])` — the
   new version points at the same tree; no node is created. This is
   the whole point: O(n) deep copies became O(1) pointer copies.
3. **Node 0 is the null node, with sum 0.** A missing child therefore
   contributes 0 to its parent's sum without a bounds check — the
   queries need no "does this child exist?" branch anywhere.

Total cost: O(q log n) time and memory (each of the q operations
creates ≤ O(log n) nodes; copies create none). The committed program
measures 0.10 s at n = q = 2·10⁵.

**Pitfall — the chapter's third real story (verified).** The copy line
was originally written as it reads in the invariant list:
`pst.roots.push_back(pst.roots[k - 1])`. The argument is a *reference
into the vector being grown*: `push_back` may reallocate, free the old
storage, and leave the argument naming freed memory. It worked —
whether such a call is well-defined depends on the implementation
copying the argument before it reallocates, and this standard library
does. **It worked. It was still wrong.** The fix is the two lines the
committed program carries: copy to a local first —
`int src = pst.roots[k - 1]; pst.roots.push_back(src);` — which is
correct under every implementation. Undefined behavior is not a test
failure waiting to happen; it is a test failure that *happens* to pass
until a compiler, a vector growth pattern, or a judge says otherwise.

### 13.9.2 OP 13.5 — Versioned warehouse: persistent append 🔴

> Original problem for this book. Tested program:
> `code/ch13_advanced_data_structures/op13_5_persistent_append.cpp`.

**Definition.** A warehouse keeps a growing stock array; every
operation creates a NEW version you can query by number:
`1 k a x` — version k with position a set to x; `2 k a b` — sum of
positions a..b in version k; `3 k v` — version k with v **appended**
at the end.

**Input.** Line 1: n and q. Line 2: the initial stock. Then q lines
as above.
**Output.** The sum per `2` query, one per line.

**Example.** (committed fixture, oracle-verified)
```
Input:            Output:
4 7               17
5 3 8 1           19
2 1 1 4           108
3 1 7             118
2 2 2 5
1 2 3 100
2 3 3 5
3 3 2
2 4 1 6
```
(Version 1 = [5, 3, 8, 1] sums 17. Appending 7 gives version 2 =
[5, 3, 8, 1, 7], whose positions 2–5 sum 19. Setting position 3 of
version 2 to 100 gives version 3 = [5, 3, 100, 1, 7], positions 3–5
sum 108. Appending 2 gives version 4 = [5, 3, 100, 1, 7, 2], total
118.)

**Solution.** P13.10's machinery with one twist: **the array grows.**
The tree is built over the maximum possible length (the initial n
plus every append), each version additionally stores its current
length, and an append is a path-copying point-set at position len+1
followed by len+1. Everything else — shared subtrees, O(log n) clones
per update, query-by-root — is §13.9.1 verbatim. The committed
program runs 0.12 s at n = 10⁵, q = 2·10⁵ with appends bounded by q.

**Pitfall.** The append's position depends on the version's length,
which is per-version state — store it beside the root, not in a
global. And the node budget must cover initial build + every append's
path clones: the committed program reserves for n + q appends' worth
of nodes up front, because a persistent structure that runs out of
nodes mid-run fails on the largest instance, never the small ones.

---

## 13.10 Suffix arrays + LCP: the deterministic string structure 🟡

Chapter 12 §12.4.4 killed a plan with a two-line counterexample:
"longest common substring via Z-hashes" — hashing is probabilistic,
and a collision is a matter of odds. Chapter 12 §12.10 promised the
deterministic answer lives here. It does: **suffix arrays and LCP
arrays sort and compare all substrings explicitly, with no probability
anywhere.**

Two objects, both over a string s of length n:

- the **suffix array** SA: the starting indices of all n suffixes,
  sorted lexicographically;
- the **LCP array**: LCP[i] = the length of the longest common prefix
  of consecutive suffixes in SA order (LCP[0] = 0).

SA is built by **prefix doubling** — sort by the first 2ᵏ characters,
doubling k each round with the previous round's ranks as comparison
keys: O(n log² n) with `std::sort` per round (O(n log n) with counting
sort), and ~17 rounds at n = 10⁵. The LCP array comes from **Kasai's
algorithm**: one sweep using the rank array, maintaining a running
match length h whose decrement gives amortized O(n) total character
comparisons.

### 13.10.1 Problem P13.11 — Distinct Substrings 🟡

> Source: [CSES 2105](https://cses.fi/problemset/task/2105) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch13_advanced_data_structures/p13_11_distinct_substrings.cpp`.

**Definition.** Count the distinct substrings of s.

**Input.** One line — the string (a–z).
**Output.** The number of distinct substrings.
**Constraints.** n ≤ 10⁵ (the chapter's only sub-2·10⁵ cited
constraint — it is what pays for the O(n log² n) build).

**Example** (official).
```
Input:            Output:
abaa              8
```
(The eight: a, b, ab, ba, aa, aba, baa, abaa.)

**Solution.** The identity that makes the problem one Kasai pass:

```
distinct substrings  =  n(n+1)/2  −  sum of the LCP array
```

Total substrings with multiplicity is n(n+1)/2; sorting the suffixes
groups every repeated substring exactly once per duplicate — each
adjacency whose LCP is h re-counts h substrings that an earlier
adjacency already counted. Subtract the sum and every duplicate is
removed exactly once. On the example: the suffixes of "abaa" sort as
a, aa, abaa, baa; the adjacencies share prefixes of length 1, 1, 0 —
sum 2; 10 − 2 = 8. ✓

The committed program adds one practical twist to prefix doubling: an
**early exit when all ranks are distinct** — once no two suffixes
share even their doubled prefix, further rounds cannot change the
order. Measured: 0.02 s at n = 10⁵ on both a binary-alphabet and a
26-letter random string, the early exit skipping most of the ~17
rounds the worst case allows. Correctness is verified two ways: on a
300-character prefix the answer matches Python's set-of-all-substrings
brute force exactly (43,024), and the full-size answers are committed
as fixtures.

**Pitfall.** The LCP convention: the code's Kasai sweep writes
`lcp[rnk[i]]` — the LCP of suffix i with its *previous* neighbor in
suffix-array order — and the identity sums i = 1 … n−1 (LCP[0] is 0 by
definition). Shift that convention by one adjacency and the total
counts one shared prefix twice or misses it entirely; the answer is
silently wrong, and the identity is exactly as good as the adjacency
pairs. The stress oracle builds the substring set directly — any
ordering error fails an instance, not a vibe.

### 13.10.2 OP 13.7 — Longest repeated substring 🟡 (max, not sum)

> Original problem for this book. Tested program:
> `code/ch13_advanced_data_structures/op13_7_longest_repeat.cpp`.

**Definition.** Given a string, find the length of the longest
substring that occurs at least twice (occurrences may overlap); 0 if
every substring is unique.

**Input.** One line — the string (a–z).
**Output.** The length of the longest repeated substring.

**Example.** (committed fixture, oracle-verified)
```
Input:            Output:
banana            3
```
("ana" occurs twice — at positions 2–4 and 4–6; no length-4
substring repeats.)

**Solution.** The direct companion of P13.11: the same SA + Kasai
build, and the answer is the **maximum** of the LCP array instead of
its sum — P13.11 sums it, this takes its max. One Kasai pass produces
both answers. This is the deterministic alternative Chapter 12 §12.4.4
was missing: no hashing, no collision odds, an exact answer — the
counterexample there killed a *plan*, and the suffix array is the plan
that survives.

**Verification at scale** (measured, not asserted): on random
n = 10⁵ strings the committed program answers 33 for a binary
alphabet and 7 for 26 letters — matching the classical estimate
2·log_σ n for the longest repeat of a random string (≈ 33.4 and
≈ 7.1). A wrong LCP array does not reproduce that estimate on two
alphabets at once.

---
## 13.11 Chapter pitfalls checklist

The chapter's bugs and traps, in the order they will bite you — the
first three are this chapter's actual development bugs, each caught by
a different layer of the harness:

1. **A merge that forgot its identity flag** (§13.3.1, op13_1's actual
   bug). The best-subarray merge must set `m.empty = false` on the
   merged node; without it every internal node claims to be empty and
   every merge degenerates to "return the right child" — on
   `[-1, -2, -3]` the tree answers −3 instead of −1. Logic wrong,
   memory fine: no sanitizer sees it, a hand-computed example does.
2. **Rebuilding from stale elements** (§13.5.1, op13_3's actual bug).
   A partial-block update recomputed the block max while the block's
   lazy tag was still pending — the elements were not current, so the
   rebuilt max missed the pending additions. Fixtures passed; the
   stress test caught it on its first run. Rule: **push before any
   "recompute from elements."**
3. **A reference into a vector you are about to grow** (§13.9.1,
   p13_10's actual trap). `roots.push_back(roots[k - 1])` passes a
   reference into the vector being grown; the reallocation may free
   the storage the argument names. It worked — on this standard
   library. It was still wrong. Copy to a local first; UB is not a
   test failure waiting to happen, it is a test failure that happens
   to pass.
4. **Node 0 means two different things** (§13.2.1 vs §13.9.1). The
   recursive tree never uses node 0 — Chapter 12 §12.8's pitfall 3 was
   p12_5 rooting its tree at 0, where the left child 2·0 = 0 silently
   overwrote the root on every update. The persistent tree uses node 0
   *deliberately*, as the null node with sum 0, so missing children
   need no bounds check. Two conventions, two mental models — never
   carry one into the other.
5. **Padding leaves enter the merge** (§13.2.2). An iterative tree's
   padded leaves sit inside every parent's merge even though no query
   reaches them: they must hold the merge's **identity** (0 for sums,
   −∞ for maxes, the *empty* node for best-subarray), never a real
   element and never a convenient zero.
6. **The descent checks the root first** (§13.2.4). Hotel's
   first-fit descent is only valid when the root's max ≥ r; descending
   on a failure case walks into leaves too small to fit and reports a
   wrong position. Check the aggregate before you descend into it.
7. **Accumulators start at the identity, and order is the merge**
   (§13.2.2, §13.2.3, §13.3.1). Partial-overlap queries merge O(log n)
   canonical nodes: the accumulator starts at the merge's identity —
   {INF, INF} for pizzeria's pair-min, where a 0 start leaks a false 0
   into every min — and for a non-commutative merge the left edge
   contributes `merge(res, t[lo])` while the right edge contributes
   `merge(t[hi], res)`. Losing that asymmetry is the classic silent
   wrong answer.
8. **Iterative DFS wherever trees get deep** (§13.7–§13.8). n = 2·10⁵
   admits a path-shaped tree; recursive DFS over it is 2·10⁵ frames
   deep — a stack overflow on the judge, not on your machine with
   small fixtures. Every tree program in this chapter traverses with
   an explicit stack. Note the trap in the trap: the harness's random
   trees are shallow (height ~e·ln n), so a recursive variant would
   pass every fixture and stress instance — the constraint is the
   warning, not the test.
9. **Tags compose as functions; write the law down** (§13.4.3). A
   pending *(assign v, add d)* pair means "set to v, THEN add d":
   a new assign absorbs the add — (v₂, 0) — and a new add queues
   behind it — (v, d + d₂). Getting the absorption order wrong is the
   classic lazy bug: no crash, no wrong shape, just wrong numbers.
10. **Budget the int64 before the tags** (§13.4.1). P13.4's positions
    reach ≈ 4·10¹⁰ and its sums ≈ 8·10¹⁵ — inside int64 with a
    thousand-fold margin, outside int32 by a factor of two thousand.
    Compute the worst-case value of every stored quantity before
    choosing its type; the overflow is silent either way.

---

## 13.12 Practice: drills and extensions

Every drill below is checkable against the harness in
`code/ch13_advanced_data_structures/` — run `./run_tests.sh` first to
see the 244-check baseline you are modifying (122 fixtures, plain +
ASan/UBSan; two stress scripts, 21 programs × 100 instances).

### Real problems (cited)

All eleven have complete solutions and official-example fixtures in
`code/ch13_advanced_data_structures/` — the sequence below is the
chapter.

| # | Problem | Source | Tag | Chapter section |
|---|---|---|---|---|
| P13.1 | [Range Xor Queries](https://cses.fi/problemset/task/1650) | CSES 1650 | 🟢 | §13.1.3 |
| P13.2 | [Pizzeria Queries](https://cses.fi/problemset/task/2206) | CSES 2206 | 🟡 | §13.2.3 |
| P13.3 | [Hotel Queries](https://cses.fi/problemset/task/1143) | CSES 1143 | 🟡 | §13.2.4 |
| P13.4 | [Polynomial Queries](https://cses.fi/problemset/task/1736) | CSES 1736 | 🔴 | §13.4.1 |
| P13.5 | [Salary Queries](https://cses.fi/problemset/task/1144) | CSES 1144 | 🟡 | §13.6.1 |
| P13.6 | [Subtree Queries](https://cses.fi/problemset/task/1137) | CSES 1137 | 🟡 | §13.7.1 |
| P13.7 | [Path Queries](https://cses.fi/problemset/task/1138) | CSES 1138 | 🟡 | §13.7.2 |
| P13.8 | [Counting Paths](https://cses.fi/problemset/task/1136) | CSES 1136 | 🟡 | §13.8.2 |
| P13.9 | [Path Queries II](https://cses.fi/problemset/task/2134) | CSES 2134 | 🔴 | §13.8.1 |
| P13.10 | [Range Queries and Copies](https://cses.fi/problemset/task/1737) | CSES 1737 | 🔴 | §13.9.1 |
| P13.11 | [Distinct Substrings](https://cses.fi/problemset/task/2105) | CSES 2105 | 🟡 | §13.10.1 |

### Original problems (written for this book)

The seven OPs are fully implemented, fixture-tested, and stress-tested
in the harness — each one below already has its answer committed next
to it:

| # | Problem | Tag | Chapter section |
|---|---|---|---|
| OP 13.1 | Max subarray with point updates (four-field merge) | 🟡 | §13.3.1 |
| OP 13.2 | Range assign + range sum (two-tag composition) | 🟡 | §13.4.3 |
| OP 13.3 | Range add + range max via sqrt decomposition | 🟡 | §13.5.1 |
| OP 13.4 | Point update + range GCD (the merge with no inverse) | 🟢 | §13.3.2 |
| OP 13.5 | Versioned warehouse (persistent append) | 🔴 | §13.9.2 |
| OP 13.6 | Static two-dimensional count (merge-sort tree) | 🟡 | §13.6.2 |
| OP 13.7 | Longest repeated substring (SA + Kasai, max) | 🟡 | §13.10.2 |

### Drills

1. **Reproduce the empty-flag collapse.** Delete `m.empty = false`
   from `op13_1_max_subarray_updates.cpp`'s `mergeNode`, rebuild, and
   feed it `3 1` / `-1 -2 -3` / `2 1 3`. Predict −1 before running;
   observe −3; restore the line; observe −1. Then notice *why* no
   sanitizer reported anything: the merge was computing fine, it was
   lying about being empty.
2. **Reproduce the stale rebuild.** In `op13_3_sqrt_loads.cpp`, remove
   the `push(ba)` / `push(bb)` calls before the partial-block updates
   so the block max is rebuilt from unmaterialized elements. Run the
   official fixture — it passes. Then run
   `python3 stress_tests/stress_ops.py` for a handful of iterations —
   watch the interleaving kill it. Lesson: fixtures test the cases you
   thought of; stress tests the interleavings you didn't.
3. **Hand-compute the pizzeria.** For the official example (prices
   8 6 4 5 7 5), compute min(p_j + |j − 2|) over every j by hand —
   then verify the shift form gives the same answer both ways:
   mnL(1..2) + 2 = 4 + 2 = 6 and mnR(2..6) − 2 = 7 − 2 = 5, min = 5.
   After p₅ := 1, recompute mnR(2..6) = 6 → 4. Do it before running
   `p13_2_pizzeria.cpp`; the tree should now be boring.
4. **Hand-compute the distinct-substring identity.** For "abaa", list
   the suffixes in sorted order (a, aa, abaa, baa), write the adjacent
   LCPs (1, 1, 0), and check 10 − 2 = 8. Then run
   `p13_11_distinct_substrings` on "banana" — predict the answer from
   the identity first (sorted suffixes: a, ana, anana, banana, na, na;
   adjacent LCPs 1, 3, 0, 0, 2; n(n+1)/2 = 21, so 21 − 6 = 15), then
   run it. If your hand value and the program disagree, one of them is
   wrong — find out which before trusting either.
5. **Build the sqrt version of P13.4.** Implement range-add-
   arithmetic-progression + range-sum with sqrt decomposition instead
   of the lazy tree — partial blocks updated element by element with
   the (α, β) tag applied per index. Compare code length and timing at
   n = q = 2·10⁵ against the committed 0.15 s. The point is not that
   sqrt loses — it is to feel exactly where the √n constant lands.
6. **Preview the binary lifting.** `p13_8_counting_paths.cpp` gets its
   LCA by climbing HLD chains — O(log n) chains, no up-table. Chapter
   14 formalizes binary lifting (an n log n jump table, O(log n)
   per query, no HLD needed); implement it as a drill and compare the
   two climb loops side by side. Notice what each pays for: the chain
   climb reuses the HLD you already built; the jump table is built
   from scratch but needs no decomposition at all.

**What to solve next.** The most valuable drill in this chapter is
in-house: re-solve the four 🔴 problems (P13.4, P13.9, P13.10 and the
HLD machinery behind them) from scratch, against the committed
fixtures, without reading the solutions — then modify one program per
drill above and watch the harness tell you the truth. The CSES
problem set's Range Queries and Tree Algorithms sections name the
sequels; the chapter's toolkit — merge table, tour, HLD, persistence,
suffix array — is the complete vocabulary any of them asks for.

---

## 13.13 Where this chapter leads

Chapter 12 §12.10 made this chapter five promises, and the loop is
closed: p12_5's first segment tree is official (§13.2) and its
(hash, length) pair is named the non-commutative merge it always was
(§13.3); lazy propagation arrived with its invariant and its
composition laws (§13.4); the suffix-link tree's reverse-BFS
aggregation grew into the Euler-tour + Fenwick toolkit (§13.7); and
§12.4.4's dead idea — longest common substring, killed by a two-line
counterexample — has its deterministic answer in suffix arrays and LCP
arrays (§13.10). The counterexample killed the *plan*, not the
*problem*; that distinction is the chapter's skill, and the chapter's
thesis: **the question is never "which data structure?" but "what must
a structure store to answer this query?"** Every section opened with
the problem that forced it, every structure is verified against an
oracle that shares no code with it, and every bug the harness caught
is committed here as pitfall material — the verification stories are
the curriculum.

**Chapter 14 (Advanced Graph Algorithms) turns the graph itself into
the solvable object.** This chapter made arrays the universal
substrate — the Euler tour turned trees into arrays, HLD turned paths
into ranges, persistence turned history into nodes. Chapter 14 works
the graph side of the same trade: strongly connected components
(Tarjan and Kosaraju), bridges and articulation points, max-flow via
Dinic's algorithm, min-cut and bipartite matching — and the binary
lifting that §13.8's chain climb only previews, the O(log n) LCA that
replaces the HLD wherever the decomposition itself is unwanted. The
merge table of §13.1 was a map of what an array can answer; Chapter
14 is the map of what a graph can.
