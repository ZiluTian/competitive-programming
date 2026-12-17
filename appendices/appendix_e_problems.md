# Appendix E · Selected Problems with Full Solutions

> The one sentence to use it by: **a curated problem is worth ten
> random ones — each entry below is mapped to the chapter that teaches
> its technique and to the tested program that proves its solution.**

This appendix is the book's curated study set: eight problems chosen to
span the technical core and the book's own strategy chapters, each
mapped to the chapter that teaches it and to the committed, tested
program that proves its solution. Six are cited real problems (CSES,
links verified — re-checked to resolve when this appendix was written);
two are the book's own original problems (the strategy chapters'
arithmetic anchors). Each entry gives the statement, the key idea (the
click), the full solution approach, the complexity, and the mapping to
the chapter section and tested program where the complete solution and
its fixtures live. The book's discipline holds throughout: every cited
statement is the chapter's verified paraphrase, and every solution here
is the one the mapped program implements and its harness proves.

The set is a study path, not a syllabus: work the entries in order, and
for each, read the mapped chapter section before solving, then submit at
the cited link (or run the mapped program against the chapter's
fixtures). The point is not to collect solves but to see, across the
whole book, how one move — a monotone predicate, an exchange argument,
a failure function — recurs in different clothes.

## E.1 P4.5 · Exponentiation (Ch. 4, cited)

> Source: [CSES 1095](https://cses.fi/problemset/task/1095) —
> paraphrased. Tested program: `code/ch04_mathematics/p4_5_exponentiation.cpp`.

**Statement.** For each of up to 2·10⁵ queries, compute aᵇ mod 10⁹+7,
with 0 ≤ a, b ≤ 10⁹ and the convention 0⁰ = 1.

**Key idea.** Binary exponentiation: write b in binary and multiply
together a^(2ⁱ) over the set bits — O(log b) modular multiplications
per query instead of O(b).

**Solution.** Reduce a mod MOD once, then walk b's bits from the least
significant: square a each step, and multiply it into the accumulator
when the bit is set. The 0⁰ = 1 convention needs no special case — the
accumulator starts at 1 and the loop never runs when b = 0, so 0⁰ = 1
falls out by construction (the fixture `p4_5_exponentiation_edge_zero_zero`
pins it). With MOD ≈ 10⁹, plain `long long` multiplication is safe (a
9× margin under 2⁶³); a 10¹⁸-scale modulus would require the `__int128`
`mulmod` (Ch. 4 §4.5.1).

**Complexity.** O(log b) per query, O(1) memory.

**Maps to.** Ch. 4 §4.5.2; the `pw` toolbox component (§4.5.1) and the
Appendix A `modpow`.

## E.2 P5.7 · Array Division (Ch. 5, cited — the chapter's flagship)

> Source: [CSES 1085](https://cses.fi/problemset/task/1085) —
> paraphrased. Tested program:
> `code/ch05_sorting_searching/p5_7_array_division.cpp`.

**Statement.** Divide an array of n positive integers into k contiguous
subarrays so the maximum subarray sum is as small as possible; print
that maximum. n ≤ 2·10⁵, xᵢ ≤ 10⁹ (sum ≤ 2·10¹⁴ → int64).

**Key idea.** Binary search on the answer. "Can the array be split into
at most k parts with every part's sum ≤ C?" is a monotone predicate in
C — if C works, every larger C works — so the feasible C's are a suffix
and the answer is the first feasible C (Shape 1, Ch. 5).

**Solution.** Search C over [max(xᵢ), Σxᵢ]. The feasibility check is
greedy: for a fixed C, fill each part with as many elements as fit and
count the parts; if the count exceeds k, C is infeasible. The greedy is
optimal because every xᵢ ≥ 1 (adding an element never lowers a part's
sum, so the longest prefix can only help). The comparison `cur + v > C`
is the entire predicate — flipping it to `>=` splits an element early
and prints 9 instead of 8 on the official example. int64 throughout:
the sum reaches 2·10¹⁴, ninety thousand times int32's ceiling.

**Complexity.** O(n log Σx) time, O(1) extra memory.

**Maps to.** Ch. 5 §5.4.3 (Shape 1, binary search on a monotone
predicate); the stress oracle is an exactly-k DP.

## E.3 P8.7 · Edit Distance (Ch. 8, cited)

> Source: [CSES 1639](https://cses.fi/problemset/task/1639) —
> paraphrased. Tested program:
> `code/ch08_dynamic_programming/p8_7_edit_distance.cpp`.

**Statement.** The edit distance between two strings is the minimum
number of add / remove / replace operations to transform one into the
other (no transposition). n, m ≤ 5000.

**Key idea.** Classify by the last character of each string: the three
operations become the three predecessors of `dp[i][j]`, the distance
between s[0..i) and t[0..j).

**Solution.** `dp[i][j] = min(dp[i-1][j] + 1, dp[i][j-1] + 1,
dp[i-1][j-1] + (s[i-1] != t[j-1]))`. The match case needs no branch —
when the characters are equal the replace term is +0 and is always at
least as good (an exchange argument). The base cases are the whole
boundary: `dp[i][0] = i` and `dp[0][j] = j`; forgetting either is the
classic edit-distance WA. Memory is the lesson: a full 5000² table is
100 MB, so the reference rolls two rows (row i reads row i−1 and its
own left neighbor) — O(n·m) = 2.5·10⁷ with 40 KB.

**Complexity.** O(n·m) time, O(min(n, m)) memory with the two-row roll.

**Maps to.** Ch. 8 §8.4.3 (Edit distance); the two-row rolling pattern is
the chapter's memory discipline.

## E.4 P11.1 · Stick Lengths (Ch. 11, cited)

> Source: [CSES 1074](https://cses.fi/problemset/task/1074) —
> paraphrased. Tested program:
> `code/ch11_greedy_proofs/p11_1_stick_lengths.cpp`.

**Statement.** n sticks of integer lengths; one move increases or
decreases a single stick by 1 at cost 1. Make all sticks equal length,
minimizing total cost. n ≤ 2·10⁵, pᵢ ≤ 10⁹.

**Key idea.** The target that minimizes Σ|pᵢ − x| is the median — and
the median is proved by the chapter's first full exchange argument.

**Solution.** Sort the lengths and take the median; the cost is the sum
of |pᵢ − median|. The proof (pairing + exchange): sort and pair from
the outside in, (p₁, pₙ), (p₂, pₙ₋₁), …; for any pair (a, b) with a ≤
b, the contribution |a − x| + |b − x| is at least b − a, with equality
exactly when x ∈ [a, b]. Summing, the total is at least Σ(b − a),
achieved by any x in the intersection of all pair intervals — which for
odd n is exactly {median}, and for even n is the interval between the
two middle values. The stress oracle minimizes over every integer
target in [min, max] — a different algorithm from "take the median," so
agreement is real evidence. The cost accumulates to n·10⁹ = 2·10¹⁴:
`long long`.

**Complexity.** O(n log n) for the sort, O(n) for the cost.

**Maps to.** Ch. 11 §11.2.2 (the exchange proof); the median-as-optimum
argument is the chapter's anchor.

## E.5 P12.1 · String Matching (Ch. 12, cited)

> Source: [CSES 1753](https://cses.fi/problemset/task/1753) —
> paraphrased. Tested program:
> `code/ch12_string_algorithms/p12_1_string_matching.cpp`.

**Statement.** Given a text T (n ≤ 10⁶ lowercase letters) and a pattern
P, count the occurrences of P in T; occurrences may overlap.

**Key idea.** The n ≤ 10⁶ budget kills the O(n²) brute force (10¹²
steps); KMP gives O(n + m) deterministically — no hashing, no collision
probability, no seed.

**Solution.** This is the KMP loop with a counter: build the pattern's
failure function (the longest proper border of each prefix), then scan
the text while maintaining the current match length, counting a match
every time it reaches |P| and falling back via the failure function on
a mismatch. The committed program is the solution; `ref_kmp.cpp` is the
same loop packaged as a reusable component with a count +
first-position driver. (The double-hashing alternative — Ch. 12 §12.2 —
is faster to write but carries a collision probability; KMP is the
deterministic choice this problem's budget asks for.)

**Complexity.** O(n + m) time, O(m) memory.

**Maps to.** Ch. 12 §12.3.3; the failure function is §12.3's anchor.

## E.6 P16.6 · Convex Hull (Ch. 16, cited)

> Source: [CSES 2195](https://cses.fi/problemset/task/2195) —
> paraphrased. Tested program:
> `code/ch16_computational_geometry/p16_6_convex_hull.cpp`.

**Statement.** Given n distinct points (n ≤ 2·10⁵, |coords| ≤ 10⁹, the
hull has positive area), print all points on the convex hull — including
points collinear with a hull edge — in any order.

**Key idea.** Andrew's monotone chain with the pop condition relaxed to
`cross < 0` (so collinear points are kept, not skipped), then sort +
dedupe.

**Solution.** Sort the points; build the lower and upper chains, popping
on a right turn (`cross < 0`) but keeping collinear points (`cross = 0`
is not popped — this is the relaxed rule that earns the boundary points
the problem asks for). The two chains share their endpoints, so
`resize(k−1)` trims the duplicate, and `sort + unique` collapses the
collinear points the boundary-preserving variant pushes twice. The judge
accepts any order but only the right set, so this is a special-judge
problem: the fixture is graded by `tests/p16_6_convex_hull.check.py`,
which recomputes the expected set with an independent Python monotone
chain plus every input point on a hull edge, and verifies count, no
duplicates, and set equality — the official judge's contract. The stress
oracle uses no hull algorithm at all: a point is on the boundary iff
some pair of input points has it on their segment with all points on one
side.

**Complexity.** O(n log n) time, O(n) memory.

**Maps to.** Ch. 16 §16.5.1 (monotone chain) and §16.5's boundary-
preserving variant.

## E.7 OP 21.1 · The standings table (Ch. 21, original)

> Original problem written for this book. Tested program:
> `code/ch21_mock_contests/op21_1_standings.cpp`.

**Statement.** A mock contest's league table. Each team has a
chronological submission log (problem, verdict, minute). Compose every
team's score line and rank the field: solved count descending, penalty
ascending, total submissions ascending, team letter ascending — with
dense ranking (ties on the first three keys share a rank; no skips).

**Key idea.** One team's score line is Ch. 17 §17.5's rule applied to
its log; the league is that rule per team plus the tie-break chain.

**Solution.** Per team, one chronological pass: the first acceptance
sets the solve and its minute is the penalty base; each WA strictly
before the first AC costs 20 minutes; WAs after the first AC are free;
a never-solved problem is invisible to the score but its submissions
still count toward the total-submissions key (a second AC after a
problem's first acceptance costs the score nothing yet counts as a
submission — the `example` fixture pins exactly that). Collect
(solved, penalty, subs, letter) per team, sort by the chain's first
three keys plus letter, then walk the sorted order assigning dense
ranks (the rank increments exactly when the 3-key tuple changes). The
oracle ranks the other way — O(t²) "count the strictly better teams"
per team — a different mechanism over the same dense-ranking rule.

**Complexity.** O(t·k + t log t) for t teams with up to k submissions
each.

**Maps to.** Ch. 21 §21.3 (the standings table); Ch. 17 §17.5's score
line is the per-team engine.

## E.8 OP 22.1 · The sustainable routine (Ch. 22, original)

> Original problem written for this book. Tested program:
> `code/ch22_resources/op22_1_sustainable.cpp`.

**Statement.** A practice season is n days with d[i] sessions on day i
(0 ≤ d[i] ≤ 10). A week is a consecutive block of at most 7 days (the
trailing partial week counts). A week is sustainable when its total is
≤ L. A rest day zeroes one day's count. Find the minimum total rest
days that makes every week sustainable. 1 ≤ n ≤ 365, 0 ≤ L ≤ 70.

**Key idea.** Weeks are independent (a rest touches only its own
week), so the answer is the sum of per-week minima; within a week, rest
the largest days first.

**Solution.** Sweep the weeks (blocks of ≤ 7 days, the trailing partial
week included). Within a week, if the sum exceeds L, sort the week's
counts descending and rest (subtract) the largest until the sum is ≤ L;
the number of rests is that week's minimum. The greedy is optimal by an
exchange argument: any plan resting a smaller day while a larger stays
can be swapped (rest the larger instead) without increasing the count
or raising the remaining sum above L, so the largest-first greedy is
optimal. The bound check is the chapter's: at most ceil(365/7) = 53
weeks and 365 rests, every quantity in `int` with a ~5.9-million-fold
margin — the boundary that matters is the ≤ L comparison and the partial
trailing week, not the range. The oracle forms weeks by index ÷ 7 and
uses a max-heap incremental largest-extraction — a different mechanism
over the same rule.

**Complexity.** O(n log 7) = O(n) time, O(1) extra memory per week.

**Maps to.** Ch. 22 §22.4 (the sustainable routine); the exchange
argument is Ch. 11 / Ch. 18 §18.4's style.

## E.9 How to work this set

The set is a path through the book's recurring moves, and the order is
the lesson:

1. **E.1 (Exponentiation)** — the log-step move: a brute force that is
   linear in the exponent becomes logarithmic in it. The foundation
   every later modular argument stands on.
2. **E.2 (Array Division)** — the monotone predicate: binary search on
   the answer, not on the index. The single most reusable contest move.
3. **E.3 (Edit Distance)** — the 2D state and the boundary: classify by
   the last character, pin the base cases, roll the memory.
4. **E.4 (Stick Lengths)** — the exchange argument: a greedy (the
   median) proved optimal by swapping toward it. The proof is the
   point, not the answer.
5. **E.5 (String Matching)** — the failure function: O(n + m) without
   hashing's collision risk, the deterministic choice a tight budget
   demands.
6. **E.6 (Convex Hull)** — the relaxed predicate: one comparison
   (`cross < 0` vs `<= 0`) is the difference between a hull and the
   boundary set the problem asks for.
7. **E.7–E.8 (the book's own)** — the composition moves: a known rule
   (Ch. 17's score line, the per-week greedy) applied at league /
   season scale, with the tie-break and the exchange argument doing the
   work.

For each entry: read the mapped chapter section, predict the solution
before reading it (the book's drill discipline), then submit at the
cited link or run the mapped program against the chapter's fixtures.
The goal is not the solve count — it is recognizing E.2's monotone
predicate in E.6's relaxed hull, and E.4's exchange in E.8's greedy.

## E.10 Pitfalls checklist

1. **Solving without reading the mapped chapter.** Each entry assumes
   the chapter's technique; the appendix is the map, the chapter is the
   territory.
2. **The 0⁰ convention read as math, not as a judge decision.** E.1's
   0⁰ = 1 is this problem's statement; others say 0⁰ = 0 or exclude it
   (Ch. 4 §4.5.2).
3. **The feasibility comparison off by one.** E.2's `cur + v > C` vs
   `>=` is the entire predicate — a one-character flip prints 9 instead
   of 8.
4. **A missing base case.** E.3's `dp[i][0] = i` and `dp[0][j] = j` —
   forgetting either is the classic edit-distance WA.
5. **int32 where the sum overflows.** E.2 (2·10¹⁴) and E.4 (2·10¹⁴)
   both need int64; the bound check (Ch. 1 §1.6.3) is what catches it.
6. **The strict hull where the boundary set is asked.** E.6's `cross <
   0` keeps collinear points; `cross <= 0` would skip them and fail the
   set-equality judge.
7. **The tie-break key forgotten.** E.7's total-submissions key is why
   Ch. 17's "ignored" events (a second AC) still count — the chain is
   only as good as its last key.

## E.11 Colophon

*End of appendix. This is a curated reference, not a code artifact: the
eight entries are the book's own problems, and every statement, key
idea, solution, and complexity above is carried from the cited chapter
section (E.1 Ch. 4 §4.5.2; E.2 Ch. 5 §5.4.3; E.3 Ch. 8 §8.4.3; E.4 Ch. 11
§11.2.2; E.5 Ch. 12 §12.3.3; E.6 Ch. 16 §16.5.1; E.7 Ch. 21 §21.3; E.8
Ch. 22 §22.4) and matches the mapped tested program's implementation
and harness. The six cited links are CSES problem-set tasks verified at
chapter delivery and re-checked to resolve (HTTP 200) when this
appendix was written; the two original problems (E.7, E.8) are the
strategy chapters' arithmetic anchors, each with a committed oracle
cross-check. Verification notes, honestly recorded: no statement or
solution here is original to this appendix — it curates, maps, and
cross-references what the chapters already state, prove, and test. The
full solutions, fixtures, and stress suites live in the mapped chapters'
`code/` harnesses, which is where each entry's solution is proved.*