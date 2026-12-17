# Appendix B · The Complexity Cheat Sheet

> The one sentence to memorize: **read the constraint, not the problem —
> the maximum `n` already told you which complexities fit, and the
> intended algorithm is the fastest one that fits with margin.**

This appendix is Chapter 3's budget model condensed to one table you can
consult at minute 15 of a contest (Ch. 18 §18.2's scan). Chapter 3 derives
every number here — the ladder's boundary evidence, the tight-band
caveats, the contest judgment — and this sheet is the artifact that
derivation exists to produce: constraint size in, viable algorithm out.
The budget model is one line; everything else is the table.

## B.1 The budget model — one line

A contest machine runs about **10⁸ simple operations per second** under a
1-second limit, so the planning budget is `budget = TL × 10⁸` operations
(Ch. 3 §3.1). Two caveats the chapter earns and this sheet inherits:

- **10⁸ is the optimistic rate.** While an inner loop's constant factor is
  still unknown, plan at the conservative **2·10⁷** rate (Ch. 3 §3.1.2,
  Ch. 6's structure heuristic); drop back to 10⁸ once the loop is known.
- **The `n` tier's ceiling is a lie for real loops.** 10⁸ is the maximum
  for a loop doing *exactly one* counted operation per element; the
  honest ceiling for "an O(n) solution is safe" is about **10⁷** — one
  order of margin, which is the margin the planning rule exists to
  provide (Ch. 3 §3.2.2).

## B.2 The table — constraint size → viable algorithm

Under the planning rule (budget = 10⁸ ops, 1-second limit), each maximum
`n` supports the largest complexity that fits. The boundary integers are
Ch. 3 §3.2.2's exact, fixture-verified ladder:

| Maximum `n` | Fits (≤ 10⁸ ops) | The shape it wants | Margin |
|-------------|------------------|--------------------|--------|
| 10⁸ | O(n), O(log n) | one pass, no nested loop | tight (honest O(n) ceiling ~10⁷) |
| 10⁷ | O(n), O(log n) | linear scan / binary search | O(n log n) at 10⁷ is 2.4·10⁸ — over |
| 4·10⁶ | O(n log n) | sort, sweep, ordered structure | n log n back in play |
| 2·10⁵ | O(n log n), O(n√n) | **the ICPC workhorse** | 3.6·10⁶ ops (3.6%); O(n√n) tight (~11%) |
| 10⁶ | O(n log n) | n log n fine; **O(n√n) is out** (10⁹) | 2·10⁷ ops (20%) |
| 10⁴ | O(n²), O(n√n) | quadratic *possible*, zero margin | 10⁸ exactly — any constant kills it |
| ~460 | O(n³) | Floyd, triple loop | 500 *looks* cubic but is not (464) |
| 26 | O(2ⁿ) | subset enumeration | 2²⁶ = 67,108,864 |
| 20 | O(2ⁿ) ≈ 10⁶ | bitmask DP over subsets | 2²⁰ ≈ 10⁶ |
| 11 | O(n!) | permutation generation | 11! = 39,916,800; 12! is out |

**The two-parameter rule** (Ch. 3 §3.2.2): when the constraint is a
product `n · q ≤ 10⁸`, a solution that is O(1) per query with `n` queries
and `q` of them fits when the *product* fits. `n, q ≤ 10⁴` licenses
O(nq) (10⁸) but **not** O(nq log n) (1.4·10⁹).

## B.3 Reading the constraint backwards — the contest skill

The table is read backwards in a contest (Ch. 3 §3.2.2, §3.7). The scan,
in order:

1. **Find the largest `n`** (and any second parameter `q`, `m`, or the
   value range that forces a different tier — Ch. 1 §1.6.3's bound check).
2. **Locate it on the table.** The row tells you the largest complexity
   that fits; the margin column tells you whether it fits *comfortably*
   or in the tight band (Ch. 3 §3.6) where a hidden constant is fatal.
3. **Name the shape.** A 2·10⁵ constraint wants n log n (sort, sweep,
   ordered structure); a 10⁴ constraint permits n² but with zero margin;
   a 20-ish constraint with a subset idea wants bitmask DP, not brute
   force; an 11-ish constraint wants permutation generation.
4. **Check the value range too.** A constraint like `a[i] ≤ 10⁹` rules
   out value-indexed arrays and frequency counting over the value range;
   `a[i] ≤ 100` licenses them (Ch. 6's counting-sort and bucket shapes).
5. **Decide commit-or-abandon under the clock** (Ch. 18 §18.5): if the
   only shape that fits is one you cannot implement confidently, the
   constraint has told you the problem is not yours this contest.

The discipline the whole table serves: **a constraint pair is a promise
about the intended algorithm** (Ch. 3 §3.1.4). A problem that says
`n ≤ 2·10⁵` is not describing an arbitrary input size — it is describing
the operation count of the algorithm the setter had in mind, because
*that* is where 2·10⁵ lands under the budget. Reading the constraint is
reading the setter's intent.

## B.4 Common technique complexities — the quick reference

The reverse lookup: a technique in hand, its complexity and the chapter
that teaches it. Every row is a complexity the book states and the
chapter's harness exercises:

| Technique | Complexity | Chapter |
|-----------|------------|---------|
| Sorting (`std::sort`) | O(n log n) | Ch. 5 |
| Binary search (`std::binary_search`, manual) | O(log n) | Ch. 5 |
| Hash map / set operations | O(1) amortized | Ch. 6 |
| Ordered set / map (balanced BST) | O(log n) | Ch. 6 |
| Fenwick / segment tree point + range | O(log n) per op | Ch. 6, Ch. 13 |
| Union–find | O(α(n)) ≈ O(1) | Ch. 6 |
| BFS / DFS traversal | O(V + E) | Ch. 7 |
| Dijkstra (priority-queue) | O(E log V) | Ch. 7 |
| Floyd–Warshall | O(V³) | Ch. 7 |
| Sieve of Eratosthenes | O(n log log n) | Ch. 4 |
| Modular exponentiation (`modpow`, App. A) | O(log e) | Ch. 4 |
| Matrix exponentiation (k×k) | O(k³ log n) | Ch. 4 |
| KMP / Z-algorithm string matching | O(n + m) | Ch. 12 |
| Convex hull (monotone chain) | O(n log n) | Ch. 16 |
| Subset DP (bitmask) | O(2ⁿ · n) | Ch. 8 |
| LCS / edit distance DP | O(n · m) | Ch. 8 |

Two cautions that keep this table honest. **Complexity is not cost**: an
O(n) solution with a large constant factor loses to an O(n log n) with a
small one inside the budget (Ch. 3 §3.1.2's constant-factor discipline),
and the table's margin column is where that judgment lives. **The
complexities are the book's stated ones for the book's stated
implementations** — a different implementation (a different Dijkstra
queue, a different hull order) can shift the constant, which is exactly
why Ch. 3 §3.7's contest judgment, not the table alone, closes the
commit-or-abandon decision.

## B.5 Pitfalls checklist

1. **Reading the constraint as an input size, not a promise.** `n ≤
   2·10⁵` describes the intended algorithm's operation count (Ch. 3
   §3.1.4), not an arbitrary bound.
2. **Trusting the `n` tier at 10⁸.** The honest O(n) ceiling is ~10⁷ —
   one order of margin for real loops (Ch. 3 §3.2.2).
3. **Planning at 10⁸ with an unknown constant.** Drop to 2·10⁷ while the
   inner loop's constant factor is still unknown (Ch. 3 §3.1.2).
4. **Ignoring the margin column.** n² at 10⁴ fits *exactly* with zero
   margin — any hidden constant kills it (Ch. 3 §3.6's tight band).
5. **Forgetting the two-parameter rule.** `n, q ≤ 10⁴` licenses O(nq),
   not O(nq log n) (Ch. 3 §3.2.2).
6. **Equating complexity with cost.** A big-O with a large constant loses
   to a smaller big-O with a small one inside the budget (Ch. 3
   §3.1.2); the table is the start of the judgment, not the judgment.

## B.6 Colophon

*End of appendix. This is a reference sheet, not a code artifact: every
number in B.2 is Chapter 3 §3.2.2's exact, fixture-verified ladder
boundary (the `ref_budget` component re-verifies them at build time), and
every complexity in B.4 is a complexity the cited chapter states and its
harness exercises. Verification notes, honestly recorded: the budget
model (10⁸ ops/s, 2·10⁷ conservative rate), the ladder boundaries (n log n
dies at 4,347,827; n² at 10,001; n³ at 465; 2ⁿ at 27; n! at 12), and the
two-parameter rule are all carried from Chapter 3 unchanged — this
appendix condenses, it does not recompute. The technique complexities in
B.4 are the standard ones for the book's stated implementations; the
chapter cross-references point to where each is derived and tested.*