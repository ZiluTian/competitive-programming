# Chapter 11 · Greedy Algorithms & Proofs

> **Goal.** By the end of this chapter you will not just *use* greedy
> algorithms — you will be able to **prove them correct**, and just as
> importantly, to **tell, before you write a line of code, whether a
> problem admits a greedy solution at all.** Chapter 10 taught you to
> recognize the greedy *shape*; this chapter hands you the tools to
> decide whether the shape is *licensed* here. The thesis of the whole
> chapter: **a greedy algorithm is a claim, and a proof is what converts
> the claim into an algorithm you can trust under a hidden test.** Three
> proof techniques cover nearly every contest greedy — the *exchange
> argument*, the *loop invariant with contradiction*, and *induction /
> "greedy stays ahead"* — and a fourth discipline, *counterexample
> hunting*, is how you break your own greedy before the judge does.

Chapter 10 ended with a promise: it used greedy arguments as one-line
exchanges ("its first choice can be swapped for the greedy's because
___") and left the blank mostly unfilled, because filling it *is* this
chapter. §10.4.3 gave a three-point validity checklist — state the
exchange, check the choice doesn't constrain the future badly, hunt a
counterexample by hand. That checklist is the right reflex, but it is a
checklist, not a method. This chapter turns it into a method: you will
learn the three proof templates that nearly every correct greedy in the
CSES corpus follows, the structural reason some problems *resist* every
greedy you try, and a drill — automated as well as by hand — for
breaking a greedy that has no proof.

The reason proofs matter more here than in any other chapter is that
greedy is the one paradigm with **no safe fallback**. When a DP recurrence
is wrong you can usually see the wrong subproblem; when a two-pointer
walk is wrong the window usually drifts visibly. A greedy that is wrong
is *silent*: it produces a plausible number, fast, on the official
example, and is wrong on the eleventh hidden test. The only defense is a
proof — or, when you cannot find one in the contest, the knowledge that
"no exchange jumps out" is itself evidence to reach for DP (§11.1.3)
rather than ship the guess.

**Code for this chapter** lives in `code/ch11_greedy_proofs/`. Every
program is a complete, tested solution you can compile and run:

```bash
cd code/ch11_greedy_proofs
./run_tests.sh        # compiles all 16 programs, runs 460 tests
```

The harness is the Chapter 7–10 runner. It has 460 exact-diff fixtures —
every official example of every cited problem is committed, plus
hand-built edge cases and seeded random instances — two stress scripts
cross-checking all 14 solutions against oracles that share no code with
them (300 random instances each), and the whole suite passes under
AddressSanitizer + UndefinedBehaviorSanitizer. Two problems here accept
*any* valid answer rather than a unique one — the gas-station start
index (OP 11.4) and the fractional-knapsack value's printed form
(OP 11.6) — so those two carry a validity-checker mirror instead of an
exact diff, exactly as CSES 2195 did in Chapter 16. The harness earned
its keep three times during development, and all three belong in §11.8
as pitfall material: an EDF stress oracle whose comparison was backwards
(the *oracle* was wrong, not the solution — caught because solution and
oracle disagreed and a hand check adjudicated), a gas-station
self-test that called a feasible instance infeasible (its total was 0,
not negative), and a fractional-knapsack hand value of 14 that recomputation
showed was 52/3. **Expected values and oracles are as bug-prone as code;
they get verified too — by a second derivation, not by confidence.**

---

## 11.1 The anatomy of a greedy correctness proof 🟢

### 11.1.1 A greedy is a sequence of irrevocable choices

A greedy algorithm makes a sequence of choices $c_1, c_2, \dots, c_k$,
each *locally* best according to some rule, and never revisits an
earlier choice. The DP contrast is exactly this: a DP keeps many
candidate partial solutions alive and reconciles them at the end, while
a greedy commits to one and moves on. That commitment is what makes
greedy fast — O(n log n) where DP might be O(n²) or O(n·W) — and it is
what makes greedy *dangerous*: a committed choice can never be undone,
so if the rule ever picks the wrong option, the optimum is gone.

So the entire question of greedy correctness reduces to one sentence:

> **Is every locally-best choice swappable into some optimal solution
> without losing optimality?**

If yes — and you can exhibit the swap as an argument — the greedy is
provably correct. If no, no amount of testing will save it, and only a
counterexample will tell you so. The rest of this chapter is the
vocabulary for answering that question rigorously.

A correct greedy proof has three parts, whatever its technique:

1. **A candidate-solution space and an objective.** State precisely what
   a solution *is* (a set of intervals? an ordering? a target value?) and
   what "best" means (maximum count? minimum cost? a feasible schedule?).
   Half of all "the greedy is wrong" confusion is really a misread
   objective — see §11.5.1, where the word *deadline* means two opposite
   things in two problems that look alike.
2. **A greedy choice rule.** The local rule that picks $c_1$, then $c_2$,
   and so on: "earliest finish," "median," "largest digit," "latest free
   slot." This is the part you can usually see immediately.
3. **The proof that the rule is safe.** The part that is never obvious,
   and the only part that earns the AC.

### 11.1.2 The three pillars

Nearly every correct greedy in this book rests on one of three argument
shapes. Learn to recognize which one a problem wants.

- **Exchange argument (§11.2).** Take *any* optimal solution. Show its
  first choice (or some choice) can be *exchanged* for the greedy's
  without decreasing quality. Iterate: the optimal solution transforms,
  step by step, into one that agrees with the greedy on a growing prefix.
  When it agrees everywhere, the greedy *is* an optimal solution. This is
  the workhorse for ordering and selection problems: "sort by X and take
  in that order" proofs are almost always exchanges.

- **Loop invariant + contradiction (§11.3, §11.4).** Maintain a
  statement $I$ that is true before and after every greedy step, and
  true at the end implies the answer is correct. Often the invariant is
  "the greedy has not made a fatal mistake," and the proof is by
  contradiction: suppose the first fatal mistake happens at step $j$;
  derive that an earlier step was already unjustified. This is the
  workhorse for "reachability" and "elimination" proofs — problems where
  the greedy *proves a bound* rather than builds a solution
  (Missing Coin Sum, gas station).

- **Induction / "greedy stays ahead" (§11.3.3).** Prove by induction on
  the step count that the greedy's partial state *dominates* every other
  strategy's at the same point — "after $j$ steps the greedy has collected
  at least as much / finished at least as early as any alternative." The
  dominating state extends to the optimum. This is the workhorse for
  counting and accumulation problems where a clean invariant is
  "greedy is never behind."

These overlap — an exchange proof is often an induction on the prefix
length, and an elimination proof is a contradiction — but knowing which
one to *reach for first* saves contest minutes. §11.1.4 gives the
decision table.

### 11.1.3 The greedy–DP boundary: why some problems resist

A greedy fails when the locally-best choice **constrains the future in a
non-uniform way** — when taking option A now doesn't just "use up"
resources but changes *which* future options are good in a way no
local rule can see. The canonical example is 0/1 knapsack (Chapter 8's
Book Shop): taking the highest-value-density item now can lock out a
combination of two smaller items that together beat it, and no
"take the best single item" rule can detect that. The moment a problem
has *interacting* choices — where the value of an item depends on which
other items you took — greedy is off the table and DP (or a smarter
structure) is required.

The clean boundary: **fractional** knapsack (you may take any fraction of
an item) *does* admit greedy, because fractions don't interact — taking
half of item A never changes the value density of item B (§11.2.4). The
instant items become integral and mutually exclusive, the exchange
argument dies and DP takes over. This fractional-vs-integral boundary is
the single most useful "is greedy licensed here?" signal, and OP 11.6
lives on it.

A second, quieter signal: **when you have tried two or three natural
greedy rules and each has a one-line counterexample, stop.** The
counterexamples are not bad luck; they are the problem telling you it
resists greedy. Chapter 10 §10.4.3 said "hunt your own counterexample
first"; this chapter makes the hunt systematic (§11.6) and treats a
surviving counterexample as a *decision*, not a setback: it means DP,
not a cleverer greedy.

### 11.1.4 Which proof for which greedy

| The greedy rule looks like… | Reach for… | Example in this chapter |
|---|---|---|
| "sort by X, take in order" | **exchange** (adjacent transposition) | median (§11.2.3), SPT (§11.5.2), EDF (§11.5.3) |
| "keep the largest / smallest available" | **exchange** with a heap | Moore–Hodgson (§11.5.4), job sequencing (§11.5.5) |
| "maintain a reachable / feasible range" | **loop invariant** (+ contradiction at the break) | Missing Coin Sum (§11.3.2) |
| "reset / skip when a bound goes negative" | **contradiction / elimination** | gas station (§11.4.2) |
| "prove the answer can't beat B, and construction hits B" | **two-sided bound** | task scheduler (§11.4.3) |
| "subtract the biggest digit, repeat" | **induction** (with an honest clause) | Removing Digits (§11.3.3) |
| "the rules force this exact sequence" | **forcing** (lower bound = construction) | Collecting Numbers (§11.3.4) |

The table is a starting reflex, not a verdict. The verdict is always the
proof. But if you can name the row, you know which template to draft
first — and if no row fits, that is itself a signal (§11.1.3) that the
problem may resist greedy.

---

## 11.2 The exchange argument 🟡

### 11.2.1 Canonical form

The exchange argument is the most common greedy proof, so state it once,
precisely:

> **Theorem shape.** Let $G$ be the greedy's solution and $O$ any
> optimal solution. Suppose we can show: for any $O$, there is an
> optimal solution $O'$ that agrees with $G$ on the first choice, and
> $O'$ differs from $G$ only in the remaining suffix. Then by induction
> on the prefix length, there is an optimal solution agreeing with $G$
> everywhere — so $G$ is optimal.

The engine is the middle clause: *the first choice of $O$ can be
exchanged for $G$'s first choice without losing optimality.* Prove that
clause and the rest is induction. The exchange clause is usually proved
by considering what $O$ does with the resource $G$'s choice frees up, and
showing the swap is never worse.

Two flavors cover most contests:

- **First-choice exchange.** "In any optimal solution, the first thing
  chosen can be swapped for the greedy's first choice." This is the
  activity-selection proof of §10.4.1 (swap in the earliest-finishing
  interval) and the SPT proof of §11.5.2.
- **Adjacent transposition.** "In any optimal *ordering*, two adjacent
  elements can be swapped into the greedy's order without hurting." This
  is how you prove a *sort key* is correct: show any inversion is
  removable, so the sorted order is optimal. The median proof (§11.2.3)
  and the ratio-exchange knapsack (§11.2.4) are transposition arguments.

The discipline is the same as Chapter 10 §10.4.3's first check: fill in
the blank of *"its first choice can be swapped for the greedy's because
___."* If the blank fills with a one-line monotonicity ("it ends no
later," "it is no larger," "its density is no smaller"), you have a
proof. If the blank will not fill, you have a counterexample in
waiting.

### 11.2.2 Adjacent transposition and local swaps

When the solution is an *ordering* (a permutation of items), the cleanest
exchange is a swap of two **adjacent** elements. The template:

1. Fix any optimal ordering.
2. Find two adjacent elements that are "out of order" relative to the
   greedy's rule.
3. Swap them; show the total cost/value does not increase.
4. Conclude: any ordering with an inversion is no better than the
   inversion-free (greedy) ordering, so the greedy ordering is optimal.

Adjacent transpositions generate all orderings (any permutation is a
sequence of adjacent swaps), so "no inversion is beneficial" lifts to
"the sorted order is optimal." This is exactly how you prove that a
particular `sort` comparator is the right one — and it is why the sort
key matters so much: an inversion you *cannot* remove is a counterexample
to that key.

#### Problem P11.1 — Stick Lengths 🟡

> Source: [CSES 1074](https://cses.fi/problemset/task/1074) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch11_greedy_proofs/p11_1_stick_lengths.cpp`.

**Definition.** You have n sticks of integer lengths p₁…pₙ. In one move
you may increase or decrease any single stick by 1 (cost 1 per unit).
Make all sticks the same length; minimize the total cost.

**Input.** First line: n. Second line: n integers p₁…pₙ.
**Output.** One integer: the minimum total cost.
**Constraints.** 1 ≤ n ≤ 2·10⁵; 1 ≤ pᵢ ≤ 10⁹.

**Example** (official).
```
Input:            Output:
5                 5
2 3 1 5 2
```
(Sorted: 1 2 2 3 5. The median is 2. Costs: |1−2| + |2−2| + |2−2| +
|3−2| + |5−2| = 1 + 0 + 0 + 1 + 3 = 5.)

**Solution.** The target length that minimizes Σ|pᵢ − x| is the **median**
of the pᵢ. This is the chapter's first full exchange proof, and it is
worth doing slowly.

*Proof (pairing + exchange).* Sort the lengths. Pair them from the
outside in: (p₁, pₙ), (p₂, pₙ₋₁), …, and consider any pair (a, b) with
a ≤ b. For a target x, the pair contributes |a − x| + |b − x|. If x lies
**outside** [a, b] — say x < a — then the contribution is (a − x) +
(b − x) = (b − a) + 2(a − x), which *strictly decreases* as x moves up
toward a. If x lies **inside** [a, b], the contribution is exactly
b − a, a constant. So every pair pays at least b − a, with equality
precisely when x ∈ [a, b]. Summing over all pairs, the total cost is at
least Σ(b − a) over the pairs, and this bound is achieved by any x in the
**intersection** of all the pairs' intervals. For odd n the innermost
pair is (p_{(n−1)/2}, p_{(n+1)/2}) — a single middle element — and the
intersection of all intervals is exactly {median}, so the median is the
unique optimum. For even n the intersection is the closed interval
between the two middle values, and *any* point in it (the median is one)
is optimal. ∎

The exchange is visible: moving the target toward the median shortens
every pair that straddles it and never lengthens a pair already
containing it. The median is the unique choice that is simultaneously
optimal for *every* pair at once.

```cpp
sort(p.begin(), p.end());
long long median = p[n / 2];
long long cost = 0;
for (long long x : p) cost += llabs(x - median);
```

O(n log n) for the sort, O(n) for the cost. Note the cost accumulates to
n · 10⁹ = 2·10¹⁴ — `long long`, not `int` (§11.8). The stress script
checks 300 random instances against an oracle that minimizes the cost
over *every* integer target in [min, max] — a completely different
algorithm from "take the median," so agreement is real evidence. Fixtures:
the official example, a single stick, two equal sticks, the extreme
{1, 10⁹}, and all-equal sticks (cost 0).

### 11.2.3 When the exchange is a ratio

Some orderings are proved not by a single attribute but by a **ratio** —
the greedy sorts by value-per-unit and the exchange compares two items'
ratios. The clearest case is fractional knapsack, and it is also the
clearest demonstration of *where the exchange stops working* (§11.2.4),
so it earns its own subsection.

#### OP 11.6 — Fractional Knapsack · ratio exchange 🟡

**Definition.** n items, item i weighing wᵢ and worth vᵢ, and a capacity
W. You may take any *fraction* of an item (a fraction f of item i costs
f·wᵢ of capacity and earns f·vᵢ). Maximize the total value. Print the
exact optimum: an integer if it is integral, else `p/q` in lowest terms.

**Input.** First line: n and W. Then n lines `w v`.
**Output.** One value: the maximum total value, as an integer or reduced
`p/q`.

**Example.**
```
Input:            Output:
3 50              240
10 60
20 100
30 120
```
(Densities: 60/10 = 6, 100/20 = 5, 120/30 = 4. Fill in density order:
take all of item 1 (value 60, capacity 40 left), all of item 2 (value
100, capacity 20 left), then 20/30 = 2/3 of item 3 (value 80). Total
60 + 100 + 80 = 240.)

*Sketch.* Sort by density vᵢ/wᵢ descending; fill the knapsack in that
order, taking the last item fractionally. The exchange: in any optimal
solution, if a higher-density item j is not full while a lower-density
item i has a positive fraction, move an infinitesimal ε of weight from i
to j — capacity is unchanged, value changes by ε·(vⱼ/wⱼ − vᵢ/wᵢ) > 0, a
strict improvement, contradiction. So an optimal solution fills items in
density order and has **at most one** fractional item. O(n log n). The
value is computed as one rational (S·w + rem·v)/w and reduced by gcd,
with all comparisons by cross multiplication (no floats); the stress
script checks 300 instances against an exact-`Fraction` oracle plus a
capacity-feasibility assertion. Full proof and code: `op11_6_fractional_knapsack.cpp`.

### 11.2.4 Why 0/1 knapsack resists the exchange

The fractional exchange of §11.2.3 hinges on one word: *fraction*. Move
an ε of weight from item i to item j and the value changes smoothly —
there is always "room" to move a little. In **0/1** knapsack (Chapter 8's
Book Shop, CSES 1158) items are atomic: you take item j whole or not at
all. Now the swap that "fixes" a suboptimal solution may be impossible —
filling the last ε of capacity with item j means *dropping* item i
entirely, and if vᵢ > vⱼ that drop loses value. The exchange argument
has no smooth ε to move; it collapses.

Concretely: capacity 6, items (w, v) = (2, 3), (3, 4), (4, 5). Density
greedy takes (2, 3) then (4, 5) — wait, (4,5) has density 1.25 > (3,4)'s
1.33? No: 3/2 = 1.5, 4/3 ≈ 1.33, 5/4 = 1.25, so density order is
(2, 3), (3, 4), (4, 5); greedy takes (2,3) + (3,4) = value 7 at weight 5,
one slot short. But (2,3) + (4,5) = weight 6, value 8 — better. The
density greedy *misses* the optimum because it committed to (3, 4) early.
No local rule fixes this; the choice interacts, and only DP (or
enumeration) sees the combination. **This is the boundary of §11.1.3,
made concrete:** fractional → exchange works → greedy; 0/1 → exchange
dies → DP.

### 11.2.5 When exchange breaks: a matroid intuition

You do not need matroid theory to write contests, but one sentence of
vocabulary explains *why* some greedy problems have proofs and others
never do. A **matroid** is a set system with a "greedy works" property:
if the feasible sets satisfy a diminishing-returns exchange axiom, then
*any* greedy that repeatedly takes a feasible element of maximum weight
is optimal. Independent sets of edges that keep a graph acyclic (a
graphic matroid — Kruskal's MST) are the classic example; so are linearly
independent vectors. Problems whose feasible sets form a matroid admit
greedy; knapsack's feasible sets (weight ≤ W) do **not** — you can add a
heavy item and then be unable to add a light one in a way that violates
the matroid exchange axiom. You will never need to *check* the axiom in
a contest, but when a greedy resists proof, "the feasible sets probably
isn't a matroid" is the mature diagnosis before you switch to DP.

---

## 11.3 Loop invariants, induction, and "greedy stays ahead" 🟡

### 11.3.1 Invariant-style proofs

The second pillar is the **loop invariant**: a statement $I$ that is true
before the greedy's first step, is preserved by every step, and — at the
end — implies the answer is correct. Invariant proofs are the natural
form when the greedy *maintains a frontier* rather than building a
solution: "everything up to S is reachable," "the tank never went
negative," "no chosen interval overlaps the last." The proof has two
moves, exactly like a while loop's correctness proof from Chapter 6:

1. **Initialization.** $I$ holds before the first step (usually trivially:
   the empty prefix, a zero tank).
2. **Maintenance.** If $I$ holds before a step, it holds after.
3. **Termination.** When the loop stops, $I$ plus the stopping condition
   gives the answer.

The distinctive greedy move is a **stopping condition that is itself a
proof**: the greedy halts because a bound is *provably* unreachable, and
the invariant says why. Missing Coin Sum (§11.3.2) is the purest example
— it halts at the first coin that *cannot* extend the reachable range,
and the invariant is the reason that coin certifies the answer.

### 11.3.2 The reachability invariant

#### Problem P11.2 — Missing Coin Sum 🟡

> Source: [CSES 2183](https://cses.fi/problemset/task/2183) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch11_greedy_proofs/p11_2_missing_coin_sum.cpp`.

**Definition.** n coins with positive integer values. Find the smallest
positive sum you **cannot** make with any subset of the coins.

**Input.** First line: n. Second line: n integers x₁…xₙ.
**Output.** One integer: the smallest unformable sum.
**Constraints.** 1 ≤ n ≤ 2·10⁵; 1 ≤ xᵢ ≤ 10⁹.

**Example** (official).
```
Input:            Output:
5                 6
2 9 1 2 7
```
(Sorted: 1 2 2 7 9. Reachable with {1}: {1}. Add 2: {1,2,3}. Add 2:
{1..5}. Next coin 7 > 5 + 1 = 6, so 6 is unformable — and every subset
using 7 or 9 is ≥ 7, so 6 is the answer.)

**Solution.** Sort ascending and maintain the invariant

> **INV:** after processing some coins with total S, every value in
> [1..S] is formable by a subset of the coins processed so far.

*Initialization.* S = 0; the empty range [1..0] is vacuously fully
formable. *Maintenance.* Add coin c to a state with reach S:

- If **c ≤ S + 1**: the new reachable set covers [1..S + c]. Every value
  v in [S+1..S+c] equals (v − c) + c where v − c ∈ [0..S] is formable
  (or 0, the empty subset), so v is formable; [1..S] was already
  formable. The invariant extends to S + c.
- If **c > S + 1**: INV *breaks open* at S + 1. Any subset containing c
  is ≥ c > S + 1; any subset not containing c is ≤ S. So S + 1 is
  formable by neither — it is unformable. And since [1..S] is fully
  formable (INV), S + 1 is the *smallest* unformable sum. Stop.

The greedy — "take every coin that extends the range, stop at the first
that doesn't" — is therefore exact: **the stop point is a proof, not a
heuristic.** The invariant is what makes the stop certifying.

```cpp
sort(x.begin(), x.end());
long long S = 0;                       // [1..S] all formable (INV)
for (long long c : x) {
    if (c > S + 1) break;              // S+1 is the answer (proof above)
    S += c;
}
cout << S + 1 << "\n";
```

O(n log n). S reaches Σxᵢ ≤ 2·10⁵ · 10⁹ = 2·10¹⁴ — `long long`. The
stress script checks 300 instances against a subset-sum reachability DP
(an entirely different method: it marks every reachable sum up to
Σxᵢ + 1 and scans for the first gap). Fixtures: the official example,
the perfect binary run {1, 2, 4, 8, 16, 32} (answer = sum + 1), a single
coin > 1 (answer 1), and coins that force an early break.

### 11.3.3 Induction and the honest clause

The third pillar is induction, in its greedy form: **"greedy stays
ahead."** Prove by induction on the step count that the greedy's partial
state dominates every alternative's — collected at least as much,
finished at least as early, reached at least as high a value. The
dominating state extends step by step to the optimum.

This is a clean template, and it is worth being honest about when it is
*not* clean. Some famous "obvious" greys have a induction step that is
subtler than it looks, and the honesty is part of the proof. Removing
Digits is exactly such a problem.

#### Problem P11.3 — Removing Digits 🟢

> Source: [CSES 1637](https://cses.fi/problemset/task/1637) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch11_greedy_proofs/p11_3_removing_digits.cpp`.

**Definition.** You are given an integer n. On each step you may
subtract one of the *digits* of n from n. How many steps to reach 0?

**Input.** One integer n.
**Output.** One integer: the minimum number of steps.
**Constraints.** 1 ≤ n ≤ 10⁶.

**Example** (official).
```
Input:            Output:
27                5
```
(27 → 20 → 18 → 10 → 9 → 0: subtract 7, then 2, then 8, then 1, then 9.)

**Solution.** The greedy subtracts the **largest digit** of n each step.
The proof has two parts, and the second is the lesson of this subsection.

*Part one — the induction, granted a lemma.* Let f(v) be the minimum
number of steps from v to 0. Suppose f is monotone non-decreasing:
f(v) ≤ f(v+1) for every v. Then strong induction makes the greedy
optimal: the greedy's first move goes to v − D (D = the largest digit
of v), the *smallest* value reachable in one step, and by the induction
hypothesis finishing from there costs exactly f(v − D) more steps. Any
other first move goes to v − d for some digit d ≤ D — a value at least
v − D, whose f-value is at least f(v − D) by monotonicity. So every
alternative costs 1 + f(v − d) ≥ 1 + f(v − D): the greedy's move is
never worse. ∎ — *conditional on the lemma.*

*Part two — the honest clause.* The lemma is not obvious, and a contest
proof that waves at it is incomplete: a larger number can carry larger
digits, and nothing in the definition of f forces f(v+1) ≥ f(v). So
this chapter does what a careful engineer does: it **verifies, across
the entire constraint range**. The monotonicity lemma holds for every
1 ≤ v < 10⁶ (zero violations), and the greedy equals the exact DP
f[v] = 1 + min over digits d of f[v − d] for every n ≤ 10⁶ — including
f(10⁶) = 128207. The stress script repeats the DP cross-check on random
instances (n ≤ 2000, where the oracle DP stays fast). Proving the
monotonicity lemma from scratch is Drill 5 in §11.9; until then the
exhaustive check is the safety net, and the chapter says plainly which
of the two it is relying on. A proof with a hidden gap is a greedy
without a trigger.

```cpp
int steps = 0;
while (n > 0) {
    long long d = 0, t = n;
    while (t > 0) { d = max(d, t % 10); t /= 10; }   // largest digit
    n -= d;
    ++steps;
}
```

O(steps · digits) ≈ O(n) with a small constant; n ≤ 10⁶ so this is
instant. Fixtures: the official example, the boundaries 1, 9, 10, and
the top of the range 999999 / 10⁶. The stress oracle is the DP f[v] =
1 + min over digits d of f[v − d], computed for every v ≤ n — a different
paradigm from the greedy, so agreement across 300 instances (and the
full-range one-off) is meaningful. **The moral:** when your induction
step has a lemma you cannot state in one sentence, either prove the lemma
or verify the claim exhaustively — and say which you did. A proof with a
hidden gap is a greedy without a trigger.

### 11.3.4 Forcing: boundaries the solution cannot avoid

A fourth, simpler proof shape deserves a name because it powers several
contest greeds: **forcing**. The argument is "the rules of the problem
*force* certain boundaries or cuts; any solution must have them; and a
construction that puts exactly those boundaries there achieves the
bound." You prove a **lower bound** (every solution has ≥ B of something)
and an **upper bound** (a construction achieves B), and B is the answer.
No exchange, no invariant — just two bounds meeting.

#### Problem P11.4 — Collecting Numbers 🟡

> Source: [CSES 2216](https://cses.fi/problemset/task/2216) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch11_greedy_proofs/p11_4_collecting_numbers.cpp`.

**Definition.** You are given a permutation of 1…n. The rounds proceed
as follows: each round scans the array left to right, hunting for the
smallest value not yet collected — whenever the scan meets a value equal
to the current target, the value is collected and the target advances to
the next integer. When a scan reaches the end of the array with values
still uncollected, the round ends and a new one begins. Equivalently:
each round collects a maximal run of consecutive values whose positions
strictly increase. How many rounds total?

**Input.** First line: n. Second line: the n numbers in array order.
**Output.** One integer: the number of rounds.
**Constraints.** 1 ≤ n ≤ 2·10⁵.

**Example** (official).
```
Input:            Output:
5                 3
4 2 1 5 3
```
(Positions, 1-based: pos[1]=3, pos[2]=2, pos[3]=5, pos[4]=1, pos[5]=4.
Round 1 scans for 1, catches it at position 3; the target becomes 2,
but 2 sits at position 2 — behind the scan — so round 1 ends having
collected {1} alone. Round 2 rescans from the start: 4 passes, 2 is
caught (position 2), then 3 (position 5) → {2, 3}. Round 3 catches 4
(position 1), then 5 (position 4) → {4, 5}. Three rounds. Notice why
the breaks fall where they do: 2 sits *before* 1, and 4 sits *before*
3 — each such inversion forces a new round.)

**Solution.** Let pos[v] be the array index of value v. Within one round
the walk moves left to right, so it can collect v then v+1 only if
pos[v] < pos[v+1]. A **descent** — pos[v+1] < pos[v] — therefore
*forces* a round boundary: v and v+1 cannot be in the same round. So

> rounds ≥ 1 + (number of descents in the pos array).

And cutting exactly at the descents achieves the bound: each segment
between consecutive descents is a run of values whose positions increase,
so one pass collects it. Hence **rounds = 1 + #descents exactly.** Two
bounds meeting — the forcing lower bound and the construction upper bound
— is the whole proof. This is the "greedy stays ahead" idea in its purest
form: the round boundaries are not a choice, they are forced by the
descents, and the greedy that respects them is optimal by necessity.

```cpp
int rounds = 1;
for (int v = 1; v < n; ++v)
    if (pos[v + 1] < pos[v]) ++rounds;   // a descent forces a new round
```

O(n). Fixtures: the official example, the sorted permutation (1 round —
no descents), the reversed permutation (n rounds — every consecutive pair
is a descent), and small shuffles. The stress oracle *simulates the actual
round process* (repeat: scan the array collecting the next needed value)
and counts rounds — a different algorithm from the descent formula, so
agreement on 300 random permutations is real evidence.

---

## 11.4 Contradiction and elimination 🟡

### 11.4.1 The shape of a contradiction proof

The invariant proofs of §11.3 often end in a contradiction; sometimes the
contradiction *is* the proof. The template:

> **Theorem shape.** Suppose the greedy's choice at step j is *not* safe
> — suppose it eliminates the optimum. Derive a contradiction: the
> elimination implies an earlier greedy step was already unjustified, or
> that a provably-dead candidate was kept while a live one was dropped.

Contradiction is the natural form for **elimination lemmas**: proofs that
the greedy can safely *discard* a chunk of the search space. The gas
station (§11.4.2) is the archetype — when the tank goes negative, a whole
range of starting positions is provably dead, and the greedy discards it
without ever testing it. The power of a contradiction elimination is that
it converts an O(n²) "try every start" into O(n) "discard the dead
prefixes," with a proof that nothing live was discarded.

### 11.4.2 The prefix-elimination lemma

#### OP 11.4 — Gas Station Circuit · contradiction lemma 🟡

**Definition.** n stations on a circular route. Station i has gas[i]
liters; driving from i to i+1 costs cost[i] liters. Start with an empty
tank at some station, visit every station exactly once in circular order.
Decide whether a valid starting station exists; print its index (0-based)
or −1.

**Input.** First line: n. Second line: n integers gas[i]. Third line: n
integers cost[i].
**Output.** One integer: a valid start, or −1.

**Example.**
```
Input:            Output:
5                 3
1 2 3 4 5
3 4 5 1 2
```
(Starting at station 3: +4−1 = 3, +5−2 = 3 … the tank never goes
negative and closes the circle at exactly 0. Stations 0, 1, 2 each drive
the tank negative before reaching 3, so 3 is the unique valid start.)

*Sketch.* One pass with `tank = 0`, `start = 0`; when `tank < 0` at
index i, reset `start = i+1`, `tank = 0`. A solution exists iff total gas
≥ total cost, and when one exists the pass returns it. The proof is the
**prefix-elimination lemma**: if starting from s the tank first goes
negative at index k, then every start j with s < j ≤ k also fails — the
tank from s never went negative before k, so sum(s..j−1) ≥ 0, and
sum(j..k) = sum(s..k) − sum(s..j−1) ≤ sum(s..k) < 0, a negative segment
sum means the tour from j dies inside [j..k]. So the reset discards only
provably-dead candidates. O(n). The stress script brute-forces every
start and checks the printed one is feasible (or −1 exactly when none is),
since the judge accepts *any* valid start. Full proof and code:
`op11_4_gas_station.cpp`.

### 11.4.3 Two-sided bounds: the frame argument

The forcing proof of §11.3.4 (lower bound + matching construction) has a
richer cousin where the lower bound is a **counting frame** and the upper
bound is a **filling construction**. The task scheduler is the clean
example, and its proof is a masterclass in "bound both sides and meet."

#### OP 11.2 — Task Scheduler with Cooldown · counting / frame argument 🟡

**Definition.** Tasks are labeled by characters. Two tasks with the same
label must be separated by at least k slots of other work (the separating
slots may be other tasks or idle); each slot runs one task or is idle.
Find the minimum total time (makespan).

**Input.** First line: k. Second line: the task labels (whitespace-
separated characters).
**Output.** One integer: the minimum makespan.

**Example.**
```
Input:            Output:
2                 8
A A A B B B
```
(The frame A _ A _ A with k = 2 between the A's needs 3 + 2·2 = 7 slots;
the B's fill the two gap slots and one more, giving 8. The general
schedule: A B A B A B then one idle, or equivalently the formula below.)

*Sketch.* Let F = the highest task frequency, c = the number of labels
achieving it, T = the total task count. The answer is **max(T, (F−1)(k+1)
+ c)**. Two bounds: (lower) the F copies of the most frequent label need
F−1 gaps of ≥ k slots, spanning ≥ (F−1)(k+1) slots, and the c−1 other
max-frequency labels each add one more slot at the end → ≥ (F−1)(k+1) + c;
also ≥ T since every task runs once. (upper) Lay out the frame
A _ᵏ A _ᵏ … A and fill every gap and tail with the remaining T−F tasks —
they fit iff T ≥ frame, and when T < frame the gaps stay idle and the
frame length is achieved. Both bounds meet → the formula is exact. O(n).
The stress script checks 300 instances against a brute force over all
orderings with earliest-placement simulation. Full proof and code:
`op11_2_task_scheduler.cpp`.

The frame argument is worth internalizing as a *proof strategy* beyond
this problem: whenever a greedy's answer is a clean closed form, try to
prove a lower bound by counting a forced structure (the "frame") and an
upper bound by exhibiting a filling. When the two expressions are
equal — or their max/min is the answer — you have a proof without any
exchange at all.

---

## 11.5 Scheduling: one word, three faces 🟡

Scheduling is where greedy lives or dies in contests, and it is also
where the vocabulary deceives best. The four problems in this section
all carry the word **deadline** — and the *role* the deadline plays
differs in each. That difference, not the algorithm, is the lesson:
**read the objective function, not the vocabulary.** One of the four
looks like a deadline problem and is not (the deadline cancels out of
the objective entirely), one is a pure deadline problem, and two keep
the deadline but demote it from sort key to constraint.

| Problem | Objective | Sort key | Extra machinery | What "deadline" does |
|---|---|---|---|---|
| P11.5 Tasks and Deadlines (CSES 1630) | max Σ(dᵢ − fᵢ) | duration (SPT) | — | red herring: cancels out |
| OP 11.5 EDF feasibility | can everyone be on time? | deadline (EDF) | — | dictates the order |
| OP 11.3 Moore–Hodgson | min number of late jobs | deadline (EDF) | max-heap of durations | binds; the longest job gets dropped |
| OP 11.1 Job sequencing | max total profit | profit, descending | DSU of free slots | caps which slot a job may take |

### 11.5.1 Read the objective, not the vocabulary

The move that cracks all four is the same: **rewrite the objective
until the sort key is visible.** P11.5's rewrite kills the deadline
(§11.5.2). OP 11.5's objective *is* the deadline, so the deadline
dictates the order (§11.5.3). OP 11.3 and OP 11.1 keep the deadline but
only as a constraint on placements — their sort keys are durations
(EDF) and profits, respectively (§11.5.4, §11.5.5). P11.5 and OP 11.5
are the polar pair worth memorizing: two problems that both say
"deadline," sorted by *opposite* keys, because the objectives pull in
opposite directions. If you sort by deadline in P11.5 you will fail;
if you sort by duration in OP 11.5 you will fail. The trigger check is
one question: *does my sort key depend on a quantity that cancels in
the objective?*

### 11.5.2 SPT: when deadlines are a red herring

#### Problem P11.5 — Tasks and Deadlines 🟡

> Source: [CSES 1630](https://cses.fi/problemset/task/1630) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch11_greedy_proofs/p11_5_tasks_and_deadlines.cpp`.

**Definition.** n tasks; task i has duration aᵢ and deadline dᵢ. Process
all tasks back to back from time 0, in some order you choose. The reward
for a task is dᵢ − fᵢ, where fᵢ is its finishing time; every task is
processed even if it yields a negative reward. Maximize the total reward.

**Input.** First line: n. Then n lines `a d` (duration, deadline).
**Output.** One integer: the maximum total reward.
**Constraints.** 1 ≤ n ≤ 2·10⁵; 1 ≤ aᵢ, dᵢ ≤ 10⁶.

**Example** (official).
```
Input:            Output:
3                 2
6 10
8 15
5 12
```
(Sort by duration: 5, 6, 8. Finishing times: 5, 11, 19. Reward:
(12−5) + (10−11) + (15−19) = 7 − 1 − 4 = 2. Note the task with deadline
10 finishes at 11 — *late* — and its negative reward is still counted.
The deadline never constrained anything.)

**Solution.** Rewrite the objective:

> total reward = Σ(dᵢ − fᵢ) = Σdᵢ − Σfᵢ.

The first sum is fixed by the input, so **maximizing reward = minimizing
Σfᵢ**, the sum of finishing times — with no constraint linking order to
deadlines at all (every task is processed regardless). Now the
adjacent-transposition exchange applies cleanly: take two adjacent tasks
in any order, starting at time T, with durations a (first) and b
(second). Their contribution to Σfᵢ is (T+a) + (T+a+b) = 2T + 2a + b;
swapped it is (T+b) + (T+b+a) = 2T + a + 2b. The difference is exactly
a − b: the shorter task first is better whenever a < b. Any ordering
with an inversion (a longer task before a shorter one) is improvable by
swapping that pair, so the inversion-free ordering — **sort by duration
ascending** (shortest processing time, SPT) — minimizes Σfᵢ. Deadlines
enter only as the additive constant Σdᵢ: a reward offset, never a
constraint. ∎

```cpp
sort(tasks.begin(), tasks.end());              // by duration; deadlines ignored
long long sum_d = 0, sum_f = 0, finish = 0;
for (auto [a, d] : tasks) {
    sum_d += d;
    finish += a;
    sum_f += finish;
}
cout << sum_d - sum_f << "\n";
```

O(n log n). Overflow discipline: a finishing time reaches Σaᵢ ≤
2·10⁵ · 10⁶ = 2·10¹¹, and Σfᵢ ≤ n · 2·10¹¹ = 4·10¹⁶ — `long long`
comfortably, `int` nowhere (§11.8). The stress script checks 300
instances against brute force over *all orderings* (n ≤ 7) — a different
paradigm from SPT, so agreement is real evidence.

### 11.5.3 EDF: when deadlines dictate everything

#### OP 11.5 — EDF Feasibility 🟡

**Definition.** n unit-time tasks; task i must finish by deadline dᵢ.
One task runs per time slot (slots 1, 2, 3, …), in any order you choose.
Can *all* tasks be scheduled on time? Print YES or NO.

**Input.** First line: n. Second line: n integers d₁…dₙ.
**Output.** `YES` or `NO`.
**Constraints.** 1 ≤ n ≤ 2·10⁵; 1 ≤ dᵢ ≤ 10⁹.

**Example.**
```
Input:            Output:
3                 NO
1 2 2
```
(Sorted deadlines 1, 2, 2 occupy slots 1, 2, 3: the third slot exceeds
the deadline 2 sitting in it. No order helps — whatever occupies slot 3
has deadline < 3 here. Contrast `3 / 2 2 3` → `YES`: slots 1, 2, 3 each
meet their deadline.)

**Solution.** Sort the deadlines ascending (EDF — earliest deadline
first) and assign slot i+1 to the i-th smallest deadline; answer YES iff
every assignment meets its deadline, i.e. `d[i] >= i+1` for all i.

*Proof (adjacent exchange toward EDF).* If *some* order schedules all
tasks on time, then the EDF order does too. Suppose an on-time schedule
has an adjacent inverted pair: x before y with d_y < d_x, occupying
slots s and s+1. On time in the old schedule means d_x ≥ s and d_y ≥
s+1; since d_x > d_y ≥ s+1, we get d_x ≥ s+2. After the swap, y finishes
at slot s (d_y ≥ s+1 > s: on time) and x at slot s+1 (d_x ≥ s+2 > s+1:
on time). The swap preserves on-time-ness and removes one inversion
relative to EDF; repeating until no inversion remains turns any on-time
schedule into the EDF order. So EDF is on time whenever anything is —
contrapositive: if the sorted check fires, no schedule is on time. ∎

The same swap argument generalizes to non-unit durations, and that
generalization is the **EDF feasibility criterion** used inside
Moore–Hodgson (§11.5.4): a set of jobs can all be on time iff, scheduled
EDF, every prefix's total duration is ≤ the corresponding deadline. One
sentence of vocabulary worth owning: *EDF order* is the order sorted by
deadline; *EDF feasibility* is the prefix-sum check on that order.

```cpp
sort(d.begin(), d.end());                 // EDF order
bool ok = true;
for (int i = 0; i < n; ++i)
    if (d[i] < i + 1) ok = false;         // slot i+1 exceeds the deadline
```

O(n log n). The stress script checks 300 instances against brute force
over all orderings (n ≤ 7) — and note the history: the stress oracle
itself shipped with this comparison inverted at first (`d[i] <= i+1`),
and the disagreement it produced was adjudicated by hand before either
side was "fixed." That incident is pitfall 5 in §11.8.

### 11.5.4 Moore–Hodgson: minimum late jobs

#### OP 11.3 — Minimum Late Jobs (Moore–Hodgson) 🔴

**Definition.** n jobs; job i takes pᵢ time and must finish by deadline
dᵢ to be on time. Schedule *all* jobs back to back from time 0, in any
order. A job finishing after its deadline is late. Minimize the number
of late jobs.

**Input.** First line: n. Then n lines `p d` (processing time, deadline).
**Output.** One integer: the minimum number of late jobs.
**Constraints.** 1 ≤ n ≤ 2·10⁵; 1 ≤ pᵢ, dᵢ ≤ 10⁹.

**Example.**
```
Input:            Output:
3                 1
3 7
4 7
2 7
```
(The total duration is 3+4+2 = 9 > 7, and every deadline is 7, so at
least one job must be late — a lower bound of 1. Moore–Hodgson achieves
it: keep jobs of duration 3 and 2 on time (finishing at 3 and 5 ≤ 7),
declare the 4-job late. Verified by the tested program.)

**Solution — Moore–Hodgson (1968).** Sort by deadline ascending. Keep a
max-heap of the processing times of the jobs currently marked on-time,
with running finish time t. For each job: push p, add to t; if t exceeds
the deadline, **drop the longest on-time job so far** (pop the heap max —
which may be the job just added) and mark it late. Answer: n − (size of
the heap).

*Why one drop always suffices.* Before adding job i, the on-time set is
feasible: its total S is ≤ the previous deadline ≤ dᵢ. After adding, the
only possible violation is the full prefix (S + pᵢ > dᵢ). Pop the max M:
if M is the new job, the remainder sums to S ≤ dᵢ; if M is an old job,
p_M ≥ pᵢ so the remainder sums to S + pᵢ − p_M ≤ S ≤ dᵢ. Either way the
set is feasible again, and the on-time count is unchanged — we traded one
job for another.

*Why the longest.* Dropping the longest maximizes the slack every prefix
gains, and since only the *count* matters, dropping any single job
preserves the count while the longest gives the best feasibility
repair. The rule is not arbitrary: on jobs (p, d) = (1, 5), (4, 4),
(8, 4), Moore–Hodgson returns 1 late job while the natural-looking
variant "drop the on-time job with the latest deadline" returns 2. The
variant was checked against a brute force on 30 000 random instances:
it mismatched on 2256 of them; the longest-drop rule survived all
30 000. (A full induction — the greedy's on-time set after each prefix is
a maximum-cardinality feasible subset of that prefix — is Drill 3 in
§11.9; this chapter gives the exchange sketch and the verification.)

```cpp
sort(jobs.begin(), jobs.end());               // earliest deadline first
priority_queue<long long> heap;               // max-heap of selected times
long long t = 0;
for (auto [d, p] : jobs) {
    heap.push(p);
    t += p;
    if (t > d) {                              // overrun: drop the longest
        t -= heap.top();
        heap.pop();
    }
}
cout << n - (long long)heap.size() << "\n";   // late = all - on-time
```

O(n log n). Σpᵢ ≤ 2·10⁵ · 10⁹ = 2·10¹⁴ — `long long`. Contrast with
P11.5: there the deadlines were a red herring; here they bind, and the
EDF feasibility criterion (§11.5.3) is exactly what makes the exchange
valid. The stress script checks 300 instances against brute force over
all orderings (n ≤ 7), counting late jobs directly.

### 11.5.5 Job sequencing: the latest free slot

#### OP 11.1 — Job Sequencing with Deadlines 🟡

**Definition.** n jobs; job i has deadline dᵢ and profit pᵢ. Time is cut
into unit slots 1, 2, 3, …; each slot runs at most one job; a job run in
slot s earns pᵢ only if s ≤ dᵢ (a late job earns nothing — equivalently,
skip it). Maximize the total profit.

**Input.** First line: n. Then n lines `d p` (deadline, profit).
**Output.** One integer: the maximum total profit.
**Constraints.** 1 ≤ n ≤ 2·10⁵; 1 ≤ dᵢ ≤ 10⁹; 1 ≤ pᵢ ≤ 10⁹.

**Example.**
```
Input:            Output:
4                 160
4 60
1 100
1 20
1 50
```
(Profit order: (d=1, p=100), (d=1, p=50), (d=1, p=20), (d=4, p=60).
The first job takes the latest free slot ≤ 1 — slot 1. The two middle
jobs have deadline 1, which is taken: skipped. The last job takes the
latest free slot ≤ 4 — slot 4 (slots 2 and 3 are free, but *latest* is
the rule). Total 100 + 60 = 160.)

**Solution.** Sort by profit descending; assign each job to the **latest
free slot ≤ min(dᵢ, n)**.

*Why latest, not earliest — a concrete counterexample.* Jobs A (d=2,
p=10) and B (d=1, p=9), profit order A then B. Latest-slot: A takes
slot 2, B takes slot 1 — total **19**. Earliest-slot: A takes slot 1; B
(deadline 1) finds slot 1 taken and no earlier slot — skipped, total
**10**. Both figures verified against the tested program (19) and by
hand for the earliest variant. The principle: **latest placement leaves
the early slots free for the tight-deadline jobs that come later in
profit order** — and those are exactly the jobs that can *only* use
early slots. Earliest placement spends the scarce resource first on the
job that had the most alternatives.

*Why this rule (exchange idea).* The exchange that makes latest-slot
correct is about which slots remain available: placing a job at the
*latest* feasible slot leaves every earlier slot free, and earlier slots
are the scarce resource — tight-deadline jobs can use only those, and
they come later in profit order. The A/B counterexample above is exactly
the failure mode of doing the opposite. A complete induction along these
lines works but requires care about which job of the optimal schedule
gets displaced; the clean complete version is the matroid theorem
below, which this greedy instantiates.

*The general theorem behind it.* The feasible job sets — sets of jobs
that can each be placed in a distinct slot ≤ their deadline — form a
**transversal matroid** (jobs on one side, slots on the other, edges =
"slot ≤ deadline"). Weighted greedy on a matroid is optimal: that is the
same theorem that makes Kruskal's MST correct (§11.2.5's matroid
intuition, cashed in). You never need to check the axiom in a contest;
you need to know that when a greedy's feasible sets *do* form a
matroid, the exchange argument you were groping toward exists.

*The DSU component.* "Latest free slot ≤ s" is a disjoint-set query:
`parent[s] = s` while slot s is free; taking slot s sets `parent[s] =
s−1`, so `find()` walks down to the next free slot. With path halving,
`find(min(d, n))` returns the latest free slot in near-O(1) amortized
time. The reusable version lives in
`code/ch11_greedy_proofs/ref_dsu_slots.cpp` (a reference component,
fixture-tested on its own); `op11_1_job_sequencing.cpp` embeds the same
technique inline. The cap `min(d, n)` matters twice: deadlines reach
10⁹ but n jobs never need more than n slots, and the cap keeps the DSU
array at size n+1.

```cpp
sort(jobs.begin(), jobs.end(), [](const auto& u, const auto& v) {
    return u.second > v.second;          // profit descending
});
par.assign(n + 1, 0);
for (int s = 0; s <= n; ++s) par[s] = s;
long long profit = 0;
for (auto [d, p] : jobs) {
    int slot = find(min(d, n));          // latest free slot <= min(d, n)
    if (slot >= 1) {
        par[slot] = slot - 1;            // slot taken
        profit += p;
    }
}
```

O(n log n) for the sort, near-linear for the DSU. Profit ≤ 2·10⁵ ·
10⁹ = 2·10¹⁴ — `long long`. The stress script checks 300 instances
against brute force over *every subset and every ordering* (n ≤ 7).

---

## 11.6 Counterexample-driven thinking: hunt your own greedy 🟡

Chapter 10 §10.4.3 said "hunt your own counterexample first." In a
contest that means: before trusting a sort key, construct the smallest
instance that breaks it. Hand-hunting has a bias worth naming — you
construct instances *near your own misunderstanding*, so a greedy that
survives your hunt may only be surviving your blind spots. The fix is
to make the hunt **exhaustive** over a small enough space. That is what
the chapter's second reference component does.

### 11.6.1 The hunter

`code/ch11_greedy_proofs/ref_counterexample_hunter.cpp` takes a universe
of intervals [l, r] over 1..K (all pairs l < r) and a budget s. It
searches **every subset of 1..s intervals**, computes the true optimum
by brute force over all 2^k subsets, and runs each candidate greedy key
over every instance. Compatibility is strict non-overlap: (a₁,a₂) and
(b₁,b₂) are compatible iff a₂ < b₁ or b₂ < a₁ — *touching endpoints
conflict*. For each key it reports the **first counterexample** —
smallest instance size, then lexicographic index order, because the
smallest witness is the most instructive — or OK if the key survives the
whole space. The three keys are the natural sort candidates for
activity selection: **by-start**, **by-duration**, **by-end**.

### 11.6.2 The results

Committed fixtures (`tests/ref_counterexample_hunter.g{5,6,9}.{in,out}`,
exact-diff tested):

| Run | Intervals | Instances | by-start | by-duration | by-end |
|---|---|---|---|---|---|
| K=5, s=3 | 10 | 175 | CEX | CEX | OK |
| K=6, s=3 | 15 | 575 | CEX | CEX | OK |
| K=9, s=3 | 36 | 7806 | CEX | CEX | OK |

The two counterexamples, read by hand:

- **by-start: [(1,4) (2,3) (4,5)], greedy 1, opt 2.** Sorted by start:
  (1,4), (2,3), (4,5). Take (1,4). (2,3) is *inside* it — conflict.
  (4,5) *touches* (1,4) at 4 — conflict under strict non-overlap.
  Greedy collects one interval. The optimum collects {(2,3), (4,5)}:
  3 < 4, compatible — two intervals.
- **by-duration: [(1,3) (3,4) (4,5)], greedy 1, opt 2.** Durations:
  (1,3) has length 2; (3,4) and (4,5) have length 1. Sorted: (3,4),
  (4,5), (1,3). Take (3,4). (4,5) touches it at 4 — skip. (1,3) touches
  (3,4) at 3 — skip. Greedy collects one. The optimum collects
  {(1,3), (4,5)}: 3 < 4 — two intervals. Note the trap: the *shortest*
  intervals are the ones that chain-conflict here; duration says nothing
  about conflicts.

Both witnesses appear already at K=5 and persist unchanged at K=9 — the
failures are **structural, not artifacts of the search range**. No
larger instance is needed to break by-start or by-duration.

And by-end: OK on all 7806 instances at K=9. That is not a proof — it
is a conjecture with excellent evidence. The proof is the activity-
selection exchange of §10.4.1: in any optimal solution, the first
interval can be swapped for the earliest-finishing compatible one
without losing any interval it was compatible with. The hunter's OK and
the exchange argument agree; between the two, the argument is the
theorem and the search is the drill. **A greedy that survives exhaustive
search still needs its proof; a greedy that fails search needs no proof
of failure — the witness is one.**

### 11.6.3 The drill protocol

To hunter your own greedy (adapt the hunter's object type and comparator
to your problem's instances):

1. **Express the key as a comparator.** The hunter's keys are total
   orders on instances; yours should be too ("sort by X, ties by Y").
2. **Run the small spaces first.** K = 5..9 with s = 3 is the committed
   baseline (the fixtures); widen to s = 4 when the baseline comes back
   OK.
3. **On COUNTEREXAMPLE, read the witness, don't patch.** The smallest
   witness tells you which structural property the key lacks: by-start
   lacks "leaves room for the future"; by-duration lacks
   "conflict-awareness." A patched key (extra tiebreakers) that survives
   is a new conjecture — back to step 2.
4. **On OK, write the exchange.** The search space is finite; the proof
   is general. If no exchange jumps out after an honest attempt, that is
   the §11.1.3 signal: reach for DP.

---

## 11.7 Three closing shapes 🟡

Three more greedy shapes complete the chapter's catalog: the greedy as a
**feasibility oracle** inside a binary search, the **best-fit** greedy
whose proof is a dominance argument, and the **forced** greedy whose
correctness is written into the problem statement.

### 11.7.1 Greedy as feasibility oracle: Factory Machines

#### Problem P11.6 — Factory Machines 🟡

> Source: [CSES 1620](https://cses.fi/problemset/task/1620) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch11_greedy_proofs/p11_6_factory_machines.cpp`.

**Definition.** A factory has n machines; machine i makes one product in
kᵢ seconds. All machines work simultaneously and their schedules are
free. Make t products in total. Minimize the elapsed time.

**Input.** First line: n and t. Second line: n integers k₁…kₙ.
**Output.** One integer: the minimum time.
**Constraints.** 1 ≤ n ≤ 2·10⁵; 1 ≤ t ≤ 10⁹; 1 ≤ kᵢ ≤ 10⁹.

**Example** (official).
```
Input:            Output:
3 7               8
3 2 5
```
(At T = 8: machine 1 makes ⌊8/3⌋ = 2 products, machine 2 makes ⌊8/2⌋ = 4,
machine 3 makes ⌊8/5⌋ = 1 — total 7 ✓, matching CSES's explanation. At
T = 7: 2 + 3 + 1 = 6 < 7. So 8 is minimal.)

**Solution.** Two ideas compose, and neither is the whole answer alone:

1. **Binary search on the answer.** The predicate "t products can be made
   in time T" is monotone in T — more time never makes fewer products —
   which licenses bisecting T over [1, min(kᵢ)·t].
2. **Greedy feasibility check.** In time T, machine i produces exactly
   ⌊T/kᵢ⌋ products: no schedule beats that (each product needs kᵢ
   seconds of *that machine's* time), and back-to-back running achieves
   it. So T is feasible iff Σᵢ ⌊T/kᵢ⌋ ≥ t. The check is O(n), and the
   lemma is what makes it greedy: the machines **do not interact** —
   contrast §11.2.4's knapsack, where taking one item changes the value
   of the others. Here local optimization *is* global optimization.

The pattern deserves a name: **greedy as feasibility oracle inside a
binary search.** The greedy here does not build the answer; it *certifies
a candidate answer*. (The schedule itself is recoverable for free — each
machine runs ⌊T/kᵢ⌋ products — but the problem only asks for the time.)

```cpp
long long lo = 1, hi = *min_element(k.begin(), k.end()) * t;  // fastest alone
while (lo < hi) {
    long long mid = lo + (hi - lo) / 2;
    long long made = 0;
    for (long long ki : k) made += mid / ki;
    if (made >= t) hi = mid;
    else lo = mid + 1;
}
cout << lo << "\n";
```

O(n log(10¹⁸)) ≈ 60n. Range discipline: hi = min(k)·t ≤ 10⁹ · 10⁹ =
10¹⁸ — `long long` everywhere, and the per-machine quotient sums are
accumulated in `long long` regardless of bounds (§11.8). The stress
script checks 300 instances against a **linear scan** of T from 1
upward with the same feasibility lemma — an independent search procedure
over the same predicate.

### 11.7.2 Best fit: Towers

#### Problem P11.7 — Towers 🟡

> Source: [CSES 1073](https://cses.fi/problemset/task/1073) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch11_greedy_proofs/p11_7_towers.cpp`.

**Definition.** You are given n cubes in a certain order. Build towers
with them: process the cubes in the given order; each cube either goes
on top of an existing tower — allowed only if it is *strictly smaller*
than that tower's current top — or begins a new tower. Minimize the
number of towers.

**Input.** First line: n. Second line: n integers k₁…kₙ.
**Output.** One integer: the minimum number of towers.
**Constraints.** 1 ≤ n ≤ 2·10⁵; 1 ≤ kᵢ ≤ 10⁹.

**Example** (official).
```
Input:            Output:
5                 2
3 8 2 1 5
```
(Cube 3 opens tower A. Cube 8 cannot go on 3 (it must be strictly
smaller) — opens tower B. Cube 2 best-fits onto 3. Cube 1 onto 2. Cube 5
onto 8. Towers: 3→2→1 and 8→5, both strictly decreasing. Two towers.)

**Solution.** Each tower is a strictly decreasing subsequence of the
input, so the problem is: partition the sequence into the fewest
strictly decreasing subsequences. By the Dilworth/patience-sorting
duality that number equals the length of the longest **non-decreasing**
subsequence (LNDS) — but you do not need the theorem to code it. The
greedy is **best fit**: place each cube on the tower whose top is the
*smallest* value strictly greater than the cube (a multiset
`upper_bound` query), or open a new tower if no top exceeds it.

*Why best fit (dominance argument).* The greedy keeps the multiset of
tower tops as *usable* as possible: placing on the smallest qualifying
top leaves every other top untouched and as large as possible, and a
later cube c can use top t exactly when t > c — larger tops are never
worse, smaller ones never better. So the greedy's top multiset
dominates, componentwise when sorted, the tops of any strategy using the
same number of towers. A new tower is forced exactly when no top exceeds
the cube.

*The lower bound, concretely.* If the input contains a non-decreasing
subsequence of length L, no two of its cubes can share a tower (a tower
is strictly decreasing, so a later cube in the subsequence would have to
be strictly smaller than an earlier one — contradiction). Every such
subsequence forces ≥ L towers; best fit achieves L. The equality of the
greedy's count with the LNDS length is the patience-sorting duality —
proving it directly is Drill 4 in §11.9.

```cpp
multiset<long long> tops;                 // current top of every tower
for (...) {
    auto it = tops.upper_bound(k);        // first top strictly greater than k
    if (it != tops.end()) {
        tops.erase(it);                   // cube replaces that tower's top
        tops.insert(k);
    } else {
        tops.insert(k);                   // no tower can take it: new tower
    }
}
cout << tops.size() << "\n";
```

O(n log n). The stress script checks 300 instances against a memoized
search over *all placements* (new tower or any legal tower, n ≤ 8) — an
exhaustive strategy space versus the greedy's single path.

### 11.7.3 Forced greedy: Concert Tickets

#### Problem P11.8 — Concert Tickets 🟢

> Source: [CSES 1091](https://cses.fi/problemset/task/1091) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch11_greedy_proofs/p11_8_concert_tickets.cpp`.

**Definition.** n concert tickets, each with a price. m customers arrive
one after another; each announces the maximum price they will pay, and
gets a ticket with the nearest possible price that does not exceed the
maximum. A ticket cannot be purchased again. If a customer cannot get a
ticket, print −1.

**Input.** First line: n and m. Second line: n integers h₁…hₙ (prices).
Third line: m integers t₁…tₘ (customer maximums, in arrival order).
**Output.** m lines: the price each customer pays, or −1.
**Constraints.** 1 ≤ n, m ≤ 2·10⁵; 1 ≤ hᵢ, tᵢ ≤ 10⁹.

**Example** (official).
```
Input:            Output:
5 3               3
5 3 7 8 5         8
4 8 3             -1
```
(Customer 1, max 4, gets 3 — the largest price ≤ 4. Customer 2, max 8,
gets 8. Customer 3, max 3: the remaining tickets are {5, 7, 5}, nothing
≤ 3 → −1.)

**Solution.** Here the greedy is *forced by the rules*: "the nearest
possible price that does not exceed the maximum" **is** "the largest
price ≤ budget." There is no choice to justify — the correctness proof
is one sentence, because the problem statement defines the behavior. The
entire algorithmic content is the data structure: after each sale the
ticket multiset changes, and every customer asks for the **predecessor**
of their budget in it. That is `multiset` + `upper_bound`:

```cpp
auto it = tickets.upper_bound(t);     // first price strictly greater than t
if (it == tickets.begin()) {
    cout << -1 << "\n";               // nothing <= t exists
} else {
    --it;                             // largest price <= t
    cout << *it << "\n";
    tickets.erase(it);
}
```

O((n + m) log n). Two idiom notes, both fixture-covered: the
`it == tickets.begin()` check is what separates "nothing ≤ t exists"
from "the first element is ≤ t" — stepping back from `begin()` is
undefined behavior — and the container must be a `multiset`, not a
`set`: the official example carries two tickets priced 5, and a `set`
would silently swallow the duplicate.

This is the problem Chapter 10 §10.1.5 flagged and deliberately did not
solve — the recognition loop spent two minutes on budget and shape,
shortlisted `multiset` + `upper_bound`, and refused to start coding
("Notice what the loop did *not* do"). Here is the code the shortlist
promised, and the reason the shortlist was allowed to stop there: the
greedy needed no proof because it made no choices.

The contrast with §11.7.2 is the section's lesson: **Towers is a chosen
greedy** (best fit over many legal placements — it carries a dominance
proof), while **Concert Tickets is a forced greedy** (one legal behavior
per customer — the proof is the statement). Spend proof effort only
where there is a choice; spend structure effort where the choice is
forced but the queries are dynamic.

---

## 11.8 Chapter pitfalls checklist

The chapter's bugs and traps, in the order they will bite you:

1. **Same word, different roles.** "Deadline" means a reward offset in
   P11.5, a hard order-dictator in OP 11.5, a placement cap in OP 11.1,
   and a drop-trigger in OP 11.3. Trigger check: *does my sort key
   depend on a quantity that cancels in the objective?* Rewrite the
   objective before choosing the key (§11.5.1).
2. **Earliest vs latest placement.** In profit-ordered job sequencing,
   earliest-free-slot is wrong: A (d=2, p=10), B (d=1, p=9) gives 19
   under latest placement and 10 under earliest (§11.5.5). Latest-free-
   slot is the exchange; it leaves early slots for tight deadlines.
3. **Overflow in scheduling sums.** Σfᵢ ≤ 4·10¹⁶ (P11.5), hi =
   min(k)·t ≤ 10¹⁸ (P11.6), profits ≤ 2·10¹⁴ (OP 11.1), Σpᵢ ≤ 2·10¹⁴
   (OP 11.3) — `long long` everywhere, and check the *product* bounds,
   not just the per-element ones. Related trap from OP 11.6:
   `__int128` has no `operator<<`, and `std::gcd` static-asserts
   integrality — the file carries local `to_string_i128`/`gcd_i128`
   helpers because the standard library refuses to help.
4. **The honest clause.** If your induction step has a lemma you cannot
   state in one sentence (Removing Digits' monotonicity, §11.3.3), either
   prove the lemma or verify the claim exhaustively — and say which you
   did in the writeup. This chapter verified: monotonicity holds for
   every v < 10⁶, greedy = DP for every n ≤ 10⁶, f(10⁶) = 128207. A
   proof with a hidden gap is a greedy without a trigger.
5. **Oracles and expected values are code too.** Three harness catches
   during development, all in the *verification* layer: the EDF stress
   oracle shipped with its comparison inverted (the solution was right —
   the disagreement was hand-adjudicated before either side was
   "fixed"); a gas-station self-test called a feasible instance
   infeasible (its total was 0, not negative); a fractional-knapsack
   hand value of 14 that recomputation showed was 52/3. Chapter 10 had
   the same disease (two wrong fixture drafts). Compute expected values
   twice, by different methods, or not at all.
6. **Predecessor-idiom edges.** `--it` after `upper_bound` without the
   `it != begin()` check is undefined behavior (P11.8); duplicate prices
   need `multiset`, not `set` — the official example carries a duplicate.
7. **Moore–Hodgson drops the longest, not the latest.** On jobs
   (p, d) = (1, 5), (4, 4), (8, 4): longest-drop gives 1 late job, the
   latest-deadline variant gives 2; the variant mismatched a brute force
   on 2256 of 30 000 random instances while longest-drop survived all
   30 000 (§11.5.4). "Feels right" variants get brute-forced before
   belief.
8. **Cap the slots.** `find(min(d, n))` in OP 11.1: deadlines reach
   10⁹ but n jobs never need more than n slots; without the cap the DSU
   array would need size dᵢ.

---

## 11.9 Practice: drills and extensions

Every drill below is checkable against the harness in
`code/ch11_greedy_proofs/` — run `./run_tests.sh` first to see the
460-fixture baseline you are modifying.

1. **The hunter protocol.** Run `ref_counterexample_hunter` with inputs
   `6 3`, `7 3`, `8 3` (K=6 is committed as fixture g6) and `5 4`
   (385 instances). Before each run, predict which keys survive and
   which witness appears. Then *prove* that by-end can never be beaten
   — the activity-selection exchange of §10.4.1. The hunter's OK is
   evidence; the exchange is the theorem.
2. **Break the placement rule.** Modify `op11_1_job_sequencing.cpp` to
   place each job at the *earliest* free slot ≤ d (the DSU direction
   flips: `parent[s] = s+1` when taken). Reproduce the A/B counterexample
   (10 instead of 19), then write the full exchange proof for latest
   placement — the sketch is §11.5.5, the general theorem is the matroid
   note. Verify your modified program against the stress oracle and watch
   it fail; that failure is the counterexample, automated.
3. **Complete the Moore–Hodgson induction.** The load-bearing claim is
   "after each prefix, the greedy's on-time set is a maximum-cardinality
   feasible subset of that prefix." Prove it (the one-drop lemma and the
   EDF feasibility criterion are given), or find precisely where the
   argument breaks. The drop-longest rule's non-arbitrariness is verified
   in §11.5.4's pitfall 7.
4. **Towers ↔ LNDS.** Prove that best fit's tower count equals the
   length of the longest non-decreasing subsequence (Dilworth duality /
   patience-sorting family — §11.7.2). Then read the memoized placement
   oracle `o_towers_brute` in `stress_tests/stress_p11.py` and extend its
   n-bound to 10 as an extra check of your proof.
5. **Removing Digits' missing lemma.** Prove that f(v) ≤ f(v+1) for all
   v ≥ 1 — which closes §11.3.3's induction unconditionally — or find
   the smallest violation, and explain why the algorithm is still exact
   over the constraint range (the exhaustive check covers v ≤ 10⁶;
   f(10⁶) = 128207). This is the chapter's honest-clause drill: the
   difference between "I verified it" and "I know why."

**What to solve next.** The CSES Sorting and Searching section has more
greedy-shaped problems beyond this chapter's eight (Traffic Lights,
Nested Ranges, and friends appear in the same nav list as Factory
Machines). Apply the chapter's order of operations: rewrite the
objective, name the proof technique from §11.1.4's table, hunter any
sort key you cannot prove, and only then code. If no exchange jumps out
after an honest attempt, switch to DP — §11.1.3's boundary is a decision,
not a failure.

---

## 11.10 Where this chapter leads

Chapter 10 §10.10 promised this chapter's shape exactly: "Chapter 11
takes the greedy arguments this chapter used as one-line exchanges and
builds them into full proof technique — the exchange argument
formalized, induction and contradiction added, and the
counterexample-driven habit ('hunt your own greedy first') turned into a
drill." The promise is delivered: exchange formalized in §11.2 (with the
fractional/0-1 boundary that explains *why* some problems resist),
invariants and induction in §11.3 (including the honest clause),
contradiction and elimination in §11.4, the full technique applied to a
problem family in §11.5, and the hunt automated in §11.6.

**Chapter 12** (String Algorithms) inherits the discipline even though
the subject changes: the Z-function's correctness is an invariant
argument, KMP's failure-function is a forcing argument (§11.3.4's
descents, in string form), and polynomial hashing is the chapter's
verification ethos turned probabilistic — a claim ("no collisions on
this input") backed by computation rather than proof.

The meta-lesson is the one Chapter 10 flagged for the training chapter
(Chapter 20), and it is sharper for greedy than for any other paradigm:
**greedy has no safe fallback.** A wrong DP recurrence usually shows
itself as a wrong subproblem; a wrong two-pointer walk drifts visibly.
A wrong greedy is silent — plausible, fast, correct on the official
example, wrong on the eleventh hidden test. The only defenses are the
ones this chapter built: a proof, or a hunter, or an exhaustive check
with the honesty to say so. The book's own harness is the same discipline
turned inward — 460 fixtures, two stress suites whose oracles share no
code with the solutions, and a sanitizer pass — because a chapter that
preaches verified greedy should not ship unverified code. A team that
proves its greedy ships fewer wrong answers; a team that *can't* prove
it ships a DP. Both halves of that sentence are skills, and both are
drilled here.
