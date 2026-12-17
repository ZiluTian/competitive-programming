# Chapter 3 · Complexity & Constraints

> **Goal.** By the end of this chapter you will be able to read a problem's
> constraints the way a structural engineer reads a load spec: the numbers
> are not decoration, they are *statements about which algorithms the problem
> permits*. You will carry one budget model — roughly 10⁸ simple operations
> per second, with the measured spectrum behind it — and use it to turn any
> (n, q, time limit, memory limit) quadruple into a verdict in seconds, not
> minutes. You will know the complexity ladder cold, with the exact maximum
> n each tier supports under the budget (n log n dies at 4,347,826; n² at
> 10,000; n³ at 464; 2ⁿ at 26), and you will use that ladder as a
> commit-or-abandon decision tool *during* a contest, because in ICPC a
> hopeless solution scores exactly zero and the clock is the scarcest
> resource. You will name the aggregate method of amortized analysis, watch
> a doubling buffer bill every push and still owe less than 2n, and
> understand why "amortized O(1)" is a theorem, not a slogan. And you will
> have measured four loop shapes on real hardware and seen "operations per
> second" turn out to be a spectrum spanning nearly 50× — which is why the
> book plans with bands (FITS / TIGHT / OVER) instead of a single number.
> The thesis of the chapter, the one sentence to memorize: **constraints are
> statements about algorithms.** Every constraint pair, every time limit,
> every memory ceiling in every problem you will ever solve is the problem
> setter telling you which tier of the ladder the intended solution lives
> on. Your job is to listen.

This is the book's second meta-chapter, and like Chapter 2 it is shaped
differently from the algorithm chapters that follow: **it cites no external
problems.** That is not an omission — it is the design. The skill this
chapter teaches is *reading constraints before solving*, and a cited problem
with its intended complexity derived a page later teaches the answer before
the question. So every drill and every original problem below (§3.10) was
written for this book, on constraint structures this chapter controls, and
every one has a committed, oracle-verified solution. The harness is the same
one Chapter 2 built: eight programs (three reference components + five
original problems), 18 fixtures, a two-pass test runner, and two stress
suites whose oracles share no code with the solutions — Python bigints where
the C++ uses `__int128` with cutoffs, a literal simulation loop where the
C++ uses a closed form.

**Code for this chapter** lives in `code/ch03_complexity_constraints/`.
Every program is a complete, tested solution you can compile and run:

```bash
cd code/ch03_complexity_constraints
./run_tests.sh              # compiles all 8 programs, runs 18 fixtures
                            # twice: plain -O2, then ASan+UBSan (36 checks)
./build/ref_benchmark       # fresh measured rates on YOUR machine (§3.8)
```

Difficulty tags: 🟢 easy · 🟡 medium · 🔴 hard.

**Every practice problem is inlined in this chapter.** Each "Try it"
section carries the full statement, a worked example that is a committed
test fixture, and the solution sketch; nothing is left for the reader to
go find.

## 3.1 The budget model — what "fits" means

Chapter 2 gave you the book's workhorse number: **roughly 10⁸ simple
operations per second**. This chapter turns that rule of thumb into the
whole budget model, because a rule of thumb without its supporting
measurements is folklore — and folklore is what gets a team a TLE on
test 17 with no idea why.

Start from what a *simple operation* is. In algorithm analysis it is one
step of the idealized loop: one comparison, one addition, one array
access, one pointer move. It is not a CPU cycle — a modern core executes
billions of cycles per second and can issue several instructions per
cycle — and it is not a machine instruction either. It is the unit the
complexity notation counts, and the budget model converts it to wall-clock
time with one planning assumption:

> **The planning rule.** On typical judge hardware, an algorithm-level
> loop of simple operations with good memory locality runs at roughly
> **10⁸ operations per second**. Plan with `budget = TL × 10⁸`.

For the standard 1-second limit that is 10⁸ operations; for 2 seconds,
2·10⁸. Everything else in this chapter is machinery for applying that
one line honestly.

### 3.1.1 The measured spectrum behind the rule

The rule deserves its measurements, because the honest truth is that
"operations per second" is not one number — it is a spectrum, and the
10⁸ planning rule sits inside it rather than at either end. The committed
component `ref_benchmark` measures four loop shapes on the machine this
book was written on (AMD Ryzen Threadripper PRO 9975WX, 32 cores, up to
5.5 GHz, 128 MiB total L3; g++ 13.3.0, Ubuntu 24.04, `-O2`). One run,
captured output:

```text
benchmark: 4 loop shapes, THIS machine, -O2
seq-add (cache-resident)       4.50e+09 ops/s   (0.044 s for 2e+08 ops)
branchy (unpredictable)        3.04e+09 ops/s   (0.066 s for 2e+08 ops)
strided (8 KB stride, 64 MB)   2.30e+08 ops/s   (0.087 s for 2e+07 ops)
random (64 MB)                 9.40e+07 ops/s   (0.213 s for 2e+07 ops)
note: rates are THIS machine, THIS compiler (-O2), THIS run;
judges run older, loaded hardware — see Chapter 3 section 3.8.
```

Read the four lines as a spread, not as four facts. Sequential access
into a cache-resident array: 4.5·10⁹ ops/s — but that loop is vectorized
by the compiler, branch-free, and never misses cache, so it is measuring
the CPU's peak, not an algorithm's rate. Unpredictable branches: 3.0·10⁹
— branch mispredicts cost real cycles but the data still lives in L2.
Strided access into 64 MB (every access a cache miss and a new TLB
page): 2.3·10⁸. Random access into the same 64 MB — the hash-table and
pointer-chase pattern — 9.4·10⁷: **below** the 10⁸ planning rule.
Repeated runs move each number by within roughly 10%; the spread
between fastest and slowest shape is nearly 50×.

Three lessons, in the order they matter:

1. **"Ops/s" is a property of the loop and the memory system, not of
   the CPU alone.** The same machine delivered 4.5·10⁹ and 9.4·10⁷
   depending on access pattern. A complexity estimate counts algorithm
   steps; it says nothing about where those steps' memory lives.
2. **The planning rule is a midpoint, and midpoints get violated.**
   Cache-resident loops run 45× faster than the rule; DRAM-bound random
   access runs *slower* than the rule. That is why this chapter's verdict
   arithmetic (§3.6) uses bands with a margin instead of a single
   threshold, and why §3.7's abandon rule fires at "over by more than
   2×" rather than at "over at all."
3. **Judges are not this machine.** Older CPUs, shared and loaded cores,
   per-test-case overhead. The 10⁸ rule is calibrated to sit *below* the
   measured spectrum of realistic judge loops with margin — which is
   exactly why random-access-heavy solutions need the §3.6 TIGHT band
   treated as a warning, not a pass.

### 3.1.2 Reconciling the book's two rates

Two chapters of this book quote two different rates, and a reader who
notices (you will — that is the point of a book) is owed the
reconciliation now:

- **Chapter 2 §2.1 and this chapter:** 10⁸ simple ops/s — the planning
  rule above.
- **Chapter 6's structure-choice heuristic:** "your budget is roughly
  2·10⁷ elementary operations per second" — a *conservative planning
  rate* used when choosing between data structures whose per-operation
  constants are not yet known.

They are not in conflict; they are the same model at two levels of
uncertainty. **10⁸ is the rate for a clean, tight, good-locality loop** —
the unit you plan with once you know what your inner loop does.
**2·10⁷ is the rate for an inner loop whose constant factor is still
unknown** — pointer-chasing structures, virtual dispatch, heavy
constants — and it carries roughly a 5× margin below the planning rule.
Chapter 6 uses the conservative rate because a structure choice must
survive the pessimistic end of the spectrum: with n, q ≤ 2·10⁵, an
O(n log n) structure choice is about 3.6·10⁶ operations, which fits at
*either* rate, while O(n²) (4·10¹⁰) is hopeless at *either* rate — the
structure verdict never depends on which rate you pick, and that robustness
is why Chapter 6 could afford to be vague. This chapter removes the
vagueness: plan at 10⁸ once the loop is known, drop to 2·10⁷ while it is
not, and treat §3.8's measurement as the only ground truth.

### 3.1.3 The budget arithmetic

Everything downstream is this one line of arithmetic, done in integers:

```text
est_ops  = ops(n)            // the complexity tier evaluated at the constraint
est_ns   = est_ops * cost    // cost = ns per simple operation (planning: 10 ns)
tl_ns    = tl_ms * 10^6      // the time limit, in nanoseconds
verdict  = compare(2*est_ns, est_ns, tl_ns)   // §3.6's bands
```

At the planning rule, "10 ns per simple operation" is just 10⁸ ops/s
written in nanoseconds — the two phrasings are the same assumption.
Keep the arithmetic in integers (never floating point — §3.6.2), and
keep every product in a type that cannot overflow the constraint range
(Chapter 2 §2.5's accountant's rule, applied to estimates instead of
answers).

## 3.2 The ladder — constraints are statements about algorithms

Here is the chapter's thesis, and the sentence Chapter 4 §4.12 cites
back whenever it needs the principle: **constraints are statements
about algorithms.** A problem that says n ≤ 2·10⁵ is not describing the
size of its input; it is telling you which tier of the complexity ladder
the intended solution lives on, because the setter chose that n
*because* the intended algorithm's operation count at n = 2·10⁵ lands
comfortably inside a typical time limit — and because the next tier up
does not. Read enough constraint pairs and the ladder becomes a
decoding table.

### 3.2.1 The ladder with integer proxies

Big-O is a statement about growth, not about counts — useless for
decisions until you pin it to exact integer functions. The committed
component `ref_budget` uses these nine tiers, and this chapter's OPs and
stress oracles use the same nine:

| Tier | ops(n) — exact integer proxy | Notes |
|------|------------------------------|-------|
| `c` | 1 | constant; the tier every algorithm starts from |
| `logn` | ⌈log₂ n⌉, with ⌈log₂ 1⌉ = 0 | binary-search depth |
| `sqrtn` | ⌊√n⌋, exact integer sqrt | never `sqrt()` in floating point |
| `n` | n | linear scan |
| `nlogn` | n · ⌈log₂ n⌉ | the 2·10⁵ workhorse tier |
| `nsqrtn` | n · ⌊√n⌋ | block decomposition, naive divisor enumeration |
| `n2` | n · n | quadratic |
| `n3` | n · n · n | cubic |
| `exp2` | 2ⁿ | exponential |

A tenth tier, `n!`, belongs on the table for completeness (permutation
generation); it is covered by the max-n row below rather than by the
harness, because no program in this chapter needs it.

Two implementation notes, both load-bearing for the fixtures:

- **Logarithm.** ⌈log₂ n⌉ is computed as `64 - __builtin_clzll(n - 1)`
  for n ≥ 2 (and 0 for n = 1) — no floating point, no loop. The
  `n - 1` is the ceiling: ⌈log₂ 8⌉ = 3, and `clzll(7)` gives the same 3.
- **Square root.** ⌊√n⌋ uses `sqrtl` as a *seed* and then corrects with
  integer comparisons (`r*r > n` decrements, `(r+1)² ≤ n` increments).
  Floating-point sqrt is wrong exactly at perfect squares — the one place
  a fixture lives — and the correction loop makes the result exact for
  every n ≤ 10¹⁸, not "usually exact."

### 3.2.2 The max-n table — the ladder as a decoding table

Under the planning rule (budget = 10⁸ operations, 1-second limit), each
tier supports a maximum n. These are exact integers, verified by search
at the band edges and re-verified by the fixture pipeline:

| Tier | ops(n) ≤ 10⁸ up to n = | Boundary evidence |
|------|------------------------|-------------------|
| `n` | 10⁸ | trivially, 10⁸ = budget |
| `nlogn` | 4,347,826 | 4,347,826 × 23 = 99,999,998 ✓; 4,347,827 × 23 = 100,000,021 ✗ |
| `nsqrtn` | 215,517 | 215,517 × 464 = 99,999,888 ✓; 215,518 × 464 = 100,000,352 ✗ |
| `n2` | 10,000 | 10,000² = 10⁸ **exactly** — equality counts as fits |
| `n3` | 464 | 464³ = 99,897,344 ✓; 465³ = 100,544,625 ✗ |
| `exp2` | 26 | 2²⁶ = 67,108,864 ✓; 2²⁷ = 134,217,728 ✗ |
| `n!` | 11 | 11! = 39,916,800 ✓; 12! = 479,001,600 ✗ |

The `n` row deserves the caveat the table's structure hides: 10⁸ is
the maximum for a loop that does *exactly one* counted operation per
element. Real linear loops do several operations per element, so the
*honest* ceiling for "an O(n) solution is safe" is around 10⁷ — one
order of margin, which is the margin the planning rule exists to
provide. This is the difference between the ladder's arithmetic and its
use: the table tells you what the tier *can* support; the contest
judgment (§3.7) tells you what you can *afford to believe*.

Now read the table backwards, which is the actual contest skill:

- **n ≤ 10⁷** → an O(n) solution is the intended shape. O(n log n) at
  10⁷ is 2.4·10⁸ — over the 10⁸ budget unless the log is small or the
  constant tiny, so a 10⁷ problem usually wants *linear*, not
  n log n. (At n ≤ 4·10⁶ the n log n tier is back in play.)
- **n ≤ 2·10⁵** → the most common ICPC-shaped constraint, and the
  n log n tier's home: 200,000 × 18 = 3.6·10⁶ operations, 3.6% of
  budget. Comfortable. O(n√n) at 2·10⁵ is 8.9·10⁷ — inside budget but
  with only ~11% margin, which is the TIGHT band's territory (§3.6).
- **n ≤ 10⁶** → n log n is 2·10⁷, 20% of budget: still fine. But
  n√n is 10⁶ × 10³ = 10⁹ — ten times over. A 10⁶ constraint with a
  √n-shaped idea in mind is a signal to restructure, not to hope.
- **n ≤ 10⁴** → n² is exactly at budget (10⁸), so a quadratic solution
  is *possible* but has zero margin — any hidden constant factor kills
  it. O(n√n) at 10⁴ is 10⁶, trivial.
- **n ≤ ~460** → n³ territory. Note the discomfort: 500 *looks* like
  room for a cubic solution (500³ = 1.25·10⁸) but is not — the ladder
  says 464. Constraint pairs like n ≤ 500 are the classic n³ signal
  precisely because they sit near the boundary; solve the constant
  factor carefully or drop to n² log n.
- **n ≤ 26** → 2ⁿ subset enumeration. n ≤ 20 gives 2²⁰ ≈ 10⁶ — so a
  2·10⁵-ish constraint with a subset idea in mind means something
  cleverer than brute force over subsets.
- **n ≤ 11** → n! permutation generation. Above that, permutations are
  out and the problem wants DP over subsets (2ⁿ) or structure.
- **n · q ≤ 10⁸** → the two-parameter version: a solution that is O(n)
  per query with n queries fits when the *product* fits. q·n pairs
  (like n, q ≤ 10⁴) license O(nq); the same pair does **not** license
  O(nq log n) — that is 1.4·10⁹.

### 3.2.3 The ladder in action — `ref_budget`

The committed demo `ref_budget` prints the full nine-tier table at five
n values (10, 10³, 2·10⁵, 10⁶, 10⁹ — a tiny problem, three
constraint-scale round numbers, and one past every linear-ish tier's
reach). Excerpt, the n = 200,000 block, verbatim fixture output:

```text
n = 200000, budget = 100000000
c       1  FITS
logn    18  FITS
sqrtn   447  FITS
n       200000  FITS
nlogn   3600000  FITS
nsqrtn  89400000  FITS
n2      40000000000  OVER
n3      8000000000000000  OVER
exp2    OVER
```

Read it as a decision: at n = 2·10⁵, everything through n√n is inside
budget (n√n at 8.9·10⁷ sits in the TIGHT band's margin, §3.6), and
everything from n² up is over by factors of 400 to 10⁸. A problem with
n ≤ 2·10⁵ is telling you: n log n, or n√n if you must, and nothing
quadratic. That sentence — read off the constraint pair before you have
a solution idea — is the single most useful contest habit there is,
and it is just this table applied at reading speed.

One more block, the n = 10⁹ edge, verbatim:

```text
n = 1000000000, budget = 100000000
c       1  FITS
logn    30  FITS
sqrtn   31622  FITS
n       1000000000  OVER
nlogn   30000000000  OVER
nsqrtn  31622000000000  OVER
n2      1000000000000000000  OVER
n3      OVER
exp2    OVER
```

A 10⁹ constraint means the intended solution is O(log n), O(√n), or
O(polylog) — or O(n) with a tiny constant and a generous limit, but at
the planning rule even linear is over. This is why 10⁹-shaped problems
are number theory, binary search on the answer, or two-pointer
structure (§§4.3, 5.3, 9.2) and never "scan everything."

## 3.3 Time limits encode intent

The budget model needs two inputs from the problem statement: the
constraint (which gives n) and the **time limit** (which gives the
budget). Time limits are not random numbers; setters choose them to
make the intended solution fit with margin and the plausible wrong
solutions not fit. Reading them is decoding.

**The units.** Limits are stated in seconds (1 s is the standard unit;
2 s is common where the intended solution has a heavy constant or where
t test cases multiply the work). Some judges state a limit *per test
case* and some *total* — the difference is a factor of t, and it is
exactly the kind of factor that turns FITS into OVER. When the statement
is ambiguous, plan with the stricter reading (§3.7's abandon rule
applies to ambiguity too).

**Reading (n, TL) pairs.** Combine the TL with §3.2.2's table:

- TL = 1 s, n ≤ 2·10⁵ → budget 10⁸; n log n at 3.6·10⁶ fits with 27×
  margin. The intended solution is n log n or better, full stop.
- TL = 1 s, n ≤ 10³ → budget 10⁸; the cubic tier is already dead at
  this n (10³³ = 10⁹, ten times over — its ceiling is n ≈ 460,
  §3.2.2), so a 10³ constraint points at n² (10⁶, trivial) or
  n² log n (10⁷): pairwise enumeration, edit-distance-style DP. The
  neighborhood is cubic-adjacent, not cubic.
- TL = 2 s, n ≤ 10⁶ → budget 2·10⁸; n log n at 2·10⁷ fits with 10×
  margin; n√n at 10⁹ does not. The 2 s limit buys the n log n tier at
  10⁶, nothing else.
- t ≤ 10⁴ test cases with n ≤ 100 each → the budget is *total*:
  t·n = 10⁶ for a linear-per-test solution, fine; but t·n log n and
  t·n² both need the product computed, not just the per-test size.

**The TL is also a hint about the setter's machine.** A generous limit
(4 s, 10 s) on a modest n usually means the intended solution is
exponential-ish or the constants are terrible — or that the judge
hardware is slow and the setter compensated. None of this changes the
arithmetic; all of it changes what you should expect to find.

## 3.4 Memory limits encode array sizes

The memory limit is the same kind of statement as the time limit, in
bytes instead of operations. It tells you the largest *plan* — the set
of arrays your solution is allowed to hold simultaneously — and the
conversion is pure arithmetic:

- **256 MB = 256 × 2²⁰ = 2²⁸ = 268,435,456 bytes.**
- An `int` (4 bytes) array fits up to 2²⁶ = **67,108,864** elements.
- A `long long` (8 bytes) array fits up to 2²⁵ = **33,554,432**.
- An n×n `int` matrix fits up to n = **8,192** — exactly, because
  8192² × 4 = 2²⁸. The boundary is the fixture: n = 8193 needs
  268,500,996 bytes and is over.
- An n×n `long long` matrix fits up to n = **5,792** (5792² × 8 =
  268,378,112 ≤ 2²⁸; 5793² × 8 = 268,470,792 > 2²⁸).

The committed OP 3.3 (`op3_3_memory_budget`) turns this into a
decision procedure: a *plan* is `count` arrays of `n` elements of
`elems` bytes; the plan fits when `count · n · elems ≤ ml_mb · 2²⁰`,
with equality counting as fits — the same equality rule as the n² tier
at n = 10⁴ in §3.2.2, and the fixture pins it: 131,072 × 8 = 1,048,576
= 1 MB exactly → FITS; one more element → OVER.

Two readings follow directly, and both are contest habits:

1. **A memory-shaped constraint is an algorithm-shaped constraint.**
   n ≤ 5·10³ with 256 MB licenses an n² int matrix (10⁸ bytes = 95 MB)
   — which is why interval DP and all-pairs-style O(n²) solutions live
   at n ≈ 5·10³. n ≤ 10⁵ with 256 MB does **not** license an n²
   anything (the matrix alone would be 4·10¹⁰ bytes); the memory limit
   has already killed the quadratic before the time limit gets a vote.
2. **Count the plan, not the variables.** A `vector<vector<int>>` of
   n rows costs n·(row bytes) plus per-row allocation overhead; a flat
   `vector<int>` of n² costs n²·4 with one allocation. The difference
   rarely decides a problem, but when the plan is near the limit —
   like the exact-1 MB fixture — the flat array is the one that fits.

## 3.5 Counting work honestly — amortized analysis, by name

The budget model counts *operations*. The uncomfortable truth is that
some correct algorithms have steps whose worst-case cost is O(n) while
their *total* over a run is O(n) — and an honest budget needs the
total, not the scariest step. This section names the technique that
gives you the total, because Chapter 6 §6.3 promises it: the scary
inner loop of a monotone stack "is paid for by the `push` that came
before it — the classic *aggregate method* of amortized analysis
(Chapter 3)". Here is Chapter 3's side of that promise.

**The aggregate method:** instead of bounding each step's cost, bound
the *sum of all steps' costs over the whole run*, then divide by the
number of steps. If the total is T(n) for n steps, the average step is
T(n)/n — that is what "amortized O(1)" means, and it is a theorem
about the sum, not a promise about any individual step.

### 3.5.1 The doubling bill

The committed component `ref_amortized` simulates the growth rule of a
`vector`-like buffer: capacity starts at 1; each `push_back` increments
the size; when the size hits the capacity, the buffer doubles and
copies its existing elements — and *that copy is the work of the
push*. The bill for n pushes, read off the fixture table:

| n | total work W(n) | largest single push | final capacity |
|---|-----------------|---------------------|----------------|
| 1 | 1 | 1 | 2 |
| 2 | 3 | 2 | 4 |
| 3 | 3 | 2 | 4 |
| 4 | 7 | 4 | 8 |
| 8 | 15 | 8 | 16 |
| 16 | 31 | 16 | 32 |
| 17 | 31 | 16 | 32 |

The pattern is a geometric sum: the doublings copy 1, 2, 4, 8, …
elements, so W(n) = 1 + 2 + 4 + … + 2^(m−1) = **2^m − 1**, where 2^m
is the smallest power of two *strictly greater* than n. The single
scariest push copies 2^(m−1) elements — for n = 17, the 16th push
copies 16 elements, an O(n) step in a run of 17. And yet:

**W(n) = 2^m − 1 < 2n** for every n, because 2^(m−1) ≤ n < 2^m gives
2^m ≤ 2n. The total over n pushes is under 2n — the aggregate method's
promise, exact and integer. One push cost 16; the run of 17 cost 31;
31 < 34 = 2·17. That inequality *is* "push_back is amortized O(1)."

The committed OP 3.4 (`op3_4_doubling_bill`) turns the closed form
W(n) = 2^m − 1, L = 2^(m−1) (m = bit length of n) into a program that
answers for n up to 2⁶⁰ in O(1) — simulating 2⁶⁰ pushes would be the
wrong lesson; the point is that the bill has a closed form. The stress
suite cross-checks the closed form against a *literal simulation loop*
(the oracle's `doubling_sim`) for every n in 1..300, every 2^k ± 1 for
k ≤ 20, and random n up to 10⁶ — three mechanisms, C++ closed form,
Python closed form, Python simulation, that must agree wherever all
three can run (simulation is O(n) Python; the big boundary values
2⁵⁹, 2⁵⁹ + 1, 2⁶⁰ are checked against the two closed forms, whose bit
mechanisms are independent: `__builtin_clzll` vs `bit_length`),
because an off-by-one in "strictly greater" shows up first exactly at
the powers of two.

### 3.5.2 The monotone stack's total

The same method on the structure Chapter 6 builds: a monotone stack
answering next-greater-to-the-right on a = {5, 3, 2, 5, 1, 9, 4},
scanning right to left. The committed demo counts everything:

```text
stack a = 5 3 2 5 1 9 4 (next greater to the right)
ans  = 9 5 5 9 9 -1 -1
pushes=7 pops=5 total=12 max_height=3 worst_step_pops=2
aggregate: total pops <= total pushes (each element pushed once), so total <= 2n even though one step popped 2
```

Read the counters as the aggregate method's bookkeeping: 7 pushes
(each index pushed exactly once), 5 pops (each index popped at most
once), total 12 ≤ 2·7 = 14. The worst *single step* — the i = 0 step,
where a[0] = 5 pops both the 3 and the 5 — did 2 pops in one step, an
O(k) step in a run of 7. But the budget only ever pays the total: 12.
Chapter 6 §6.3's domination argument ("if j qualified at all, i
qualifies too and is closer — delete j forever") is *why* the pops are
bounded by the pushes; this chapter's counters are *how much* that
bound is worth. Between them: the monotone stack is O(n) total, the
budget model pays for it once, and the scary inner `while` loop never
appears in the bill at all.

One more name for the shelf, so the terminology is complete: the
*potential method* is the second classic technique — assign each
configuration a potential, show every step's real cost plus the
potential change is O(1), and the total follows by summing telescoping
changes. This book uses the aggregate method (total = sum of bounded
contributions) everywhere, because it is the one that matches how the
harness counts; the potential method gives the same answers on the
structures here and is worth knowing by name when you meet it in a
paper.

## 3.6 The fits arithmetic — verdicts, bands, integer nanoseconds

With the budget model (§3.1), the ladder (§3.2), and honest counting
(§3.5) in hand, the decision itself is small arithmetic. The committed
OP 3.2 (`op3_2_fit_verdict`) implements it exactly; this section is its
specification.

### 3.6.1 The bands

Given an estimated operation count `est` (tier evaluated at the
constraint, §3.2.1) and a time limit `tl`, compute in integer
nanoseconds:

```text
est_ns = est * cost_ns        // cost_ns = ns per simple operation
tl_ns  = tl_ms * 10^6
```

and classify:

| Verdict | Condition | Meaning |
|---------|-----------|---------|
| **FITS** | 2 · est_ns ≤ tl_ns | inside budget with at least a 2× margin |
| **TIGHT** | est_ns ≤ tl_ns < 2 · est_ns | inside budget, thin margin — proceed, but watch |
| **OVER** | tl_ns < est_ns | over budget — §3.7's abandon trigger |

The 2× band is not decoration; it is §3.1.1's measured spectrum
encoded as a rule. The spectrum spans nearly 50× between loop shapes,
so a plan whose estimate lands within 2× of the limit is a plan whose
*fate depends on the shape of its inner loop* — something the estimate
does not know. FITS means the verdict survives any loop shape the
spectrum contains; TIGHT means it survives only the good ones; OVER
means it does not survive even the best. The band turns "it should
fit" into "it fits *and we know why*."

Worked rows, from the committed fixture `op3_2_fit_verdict_example` —
the fixture pins the five verdicts verbatim; the estimate and limit
columns are that arithmetic on the fixture's input lines:

| n | tier | cost_ns | tl_ms | est_ns | tl_ns | verdict |
|---|------|---------|-------|--------|-------|---------|
| 1000 | 2 (n log n) | 100 | 10 | 10⁶ | 10⁷ | FITS (2·10⁶ ≤ 10⁷) |
| 10⁶ | 1 (n) | 1000 | 1000 | 10⁹ | 10⁹ | TIGHT (est = tl, 2·est > tl) |
| 10⁶ | 1 (n) | 1000 | 2000 | 10⁹ | 2·10⁹ | FITS (the 2× boundary, exactly) |
| 10⁶ | 4 (n²) | 10 | 10 | 10¹³ | 10⁷ | OVER |
| 10⁹ | 5 (n³) | 1 | 1 | — | 10⁶ | OVER (cutoff, §3.6.3) |

The second and third rows are the same estimate against limits that
differ by 2× — and they land on opposite sides of the band boundary.
That is the band doing its job: the first limit is a coin flip on loop
shape, the second is not.

### 3.6.2 Integer nanoseconds, never floating point

Every comparison above is integer. The reason is the boundary: the
interesting cases are exactly the ones where est_ns equals tl_ns or
2·est_ns equals tl_ns, and floating-point representation error lives
precisely at equalities. A `double` is exact for integers up to 2⁵³
≈ 9·10¹⁵ — fine for most estimates — but `float` (the type a careless
`1e8` literal becomes in some contexts) is exact only to 2²⁴ ≈ 1.7·10⁷,
and 10⁸ is *not* exactly representable. The rule: estimate in integers
(nanoseconds), compare in integers, and let the only floating point in
the decision be the one you can see (§3.8's benchmarks, where rounding
is honest because the numbers are measurements).

### 3.6.3 Cutoffs must be sound, not convenient

The estimate itself can overflow — est at n = 10⁹, tier n², cost 10⁴
ns is 10²² ns, past `long long`'s 9.2·10¹⁸. Two honest responses, both
used by the committed OPs:

1. **Widen.** Compute the product in `__int128` (Chapter 2 §2.5.5):
   OP 3.2's worst estimate is 10²² and OP 3.5's is 3·10²⁰ — both
   inside `__int128`'s ~1.7·10³⁸ with orders of magnitude to spare,
   and each source states its overflow reasoning in comments so the
   choice is auditable.
2. **Cut off — soundly.** When even the *cutoff condition* proves the
   verdict without computing, stop. OP 3.2's n³ tier prints `OVER`
   without multiplying when n > 10⁶, because (10⁶+1)³ > 10¹⁸ ≥ any
   tl_ns the constraints allow (tl ≤ 10⁴ ms = 10¹⁰ ns) — the cutoff is
   a *proof*, not a shortcut. The same soundness rule governs OP 3.1's
   exp2 cutoff at n ≥ 27 (2²⁷ = 134,217,728 > 10⁸, monotone tier).
   An unsound cutoff — one that fires before the verdict is proven —
   is a bug that looks like an optimization, and the stress suites
   exist to catch it.

## 3.7 Commit or abandon — the decision under the contest clock

ICPC scoring has no partial credit: a problem is solved or it is not,
and a solution that TLEs scores exactly what a wrong solution scores —
zero. The clock is the scarcest resource in the building, and the
complexity estimate is the cheapest information you will ever buy:
thirty seconds of arithmetic that saves an hour of coding a solution
that cannot finish. This section is the decision procedure.

**Estimate before you code.** The moment you have a solution *shape*
(a tier, a constraint), run §3.6's arithmetic on paper. Thirty seconds.
The verdict is one of three:

- **FITS** → commit. Code it, fixture it, move on. The margin is your
  permission to be imperfect in the constants.
- **TIGHT** → proceed, with a plan B named. TIGHT means the verdict
  depends on loop shape (§3.1.1); while coding, keep the inner loop
  lean (contiguous arrays, no virtual dispatch in the hot path) and
  know in advance what you would downgrade to if the judge disagrees.
- **OVER** → abandon the *approach*, not the problem. The OVER verdict
  is a statement about this tier at this constraint, and §3.2.2's
  table tells you which tier the constraint was really pointing at.
  Re-read the constraints as a statement about algorithms (§3.2's
  thesis) and look for the tier that fits: if the constraint is
  2·10⁵ and your cubic idea is OVER, the ladder says n log n is the
  intended shape — go find the sorting, the prefix sums, the monotone
  predicate that gets you there.

**Abandon means abandon.** The hardest discipline in the sport: when
the estimate says OVER by more than 2×, the approach is dead, and
"maybe it's fast in practice" is the voice of every team that burned
an hour on a quadratic at n = 10⁵. The 2× margin (§3.6.1) is the
generous reading; an approach OVER by 10× has no reading at all.

**The two-algorithm shape of the decision.** OP 3.5
(`op3_5_two_algorithms`) makes the decision executable: two plans for
the same task — plan A precomputes once and answers queries cheaply
(a·n + b·q), plan B pays per query (c·q·log n) — and the program
classifies both against the limit and prints the pick: the fitting
plan with the smaller estimate, **NEITHER** when both are OVER (abandon
and re-read the constraints), and on a complete arithmetic tie, plan A
— precompute is preferred when the numbers cannot tell them apart,
stated in the spec so the rule is not folklore. The worked example
(fixture `op3_5_two_algorithms_example`), verbatim:

```text
A 2500000 FITS
B 180000000 OVER
PICK A
```

n = 2·10⁵, q = 10⁵, a = 10, b = 5, c = 100, cost = 10 ns, TL = 1000
ms: plan A's estimate is 2.5·10⁷ ns against a 10⁹ ns limit (FITS with
40× margin); plan B's is 1.8·10⁹ — OVER. The pick is not a judgment
call; it is the arithmetic, and the arithmetic is the point.

**Who decides.** On a team, the estimate is a two-person job: one
member runs the §3.6 arithmetic while the other starts coding the
*correct* solution at small n (the §3.7 habit that pays even when the
estimate says FITS — correctness first, speed second, and the small-n
solution is your fixture). When the estimate says OVER, the team
decides together: the ladder's next tier down is a hypothesis, and
hypotheses are team business.

## 3.8 Benchmarks and judge reality

The budget model plans; benchmarks measure. The difference matters
because plans are made of assumptions, and the assumption with the
most mass is "10⁸ simple ops/s" — so this section is where the book
hands you the ruler.

**Measure your own machine.** The committed `ref_benchmark` (§3.1.1)
measures four loop shapes; run it on whatever hardware you practice
on:

```bash
cd code/ch03_complexity_constraints
g++ -std=c++20 -O2 -o build/ref_benchmark ref_benchmark.cpp
./build/ref_benchmark
```

The four shapes are the memory hierarchy's four neighborhoods:
cache-resident sequential (the CPU's peak, vectorized and branch-free),
unpredictable branches (mispredict cost), DRAM-bound stride (every
access a miss and a TLB page), and random access (the hash-table and
pointer-chase pattern — the worst locality of the four, and the one
real data structures pay). On the book's machine the spread is nearly
50× (4.5·10⁹ down to 9.4·10⁷), and each number is stable to within
roughly 10% between runs. Your
machine will have its own numbers; the *spread* is the lesson, and the
spread is always there.

**Why the planning rule survives anyway.** Three reasons, in order of
weight:

1. Its downside is covered by the bands, not by the rule. The worst
   shape measured (random access, 9.4·10⁷) runs *below* the rule — a
   plan at the rule with a memory-bound inner loop lands in the TIGHT
   band (§3.6.1), flagged thin-margin rather than passed. The upside
   runs the other way: cache-resident loops are 45× above the rule, so
   most FITS verdicts carry far more margin than the rule claims. The
   rule is a planning midpoint; the bands are what make the midpoint
   honest.
2. Complexity tiers dominate constants. At n = 10⁶ the difference
   between n log n (2·10⁷) and n² (10¹²) is a factor of 50,000 — no
   benchmark spread of 50× changes which tier wins. The ladder (§3.2)
   is robust to everything §3.8 measures; that is why the chapter
   teaches the ladder first and the ruler second.
3. It is falsifiable. When a solution TLEs that the plan called FITS,
   the first move is not "the rule is wrong" — it is "measure the
   inner loop's shape." The rule's job is to be wrong in a direction
   you can diagnose.

**Judge reality.** Judges run older CPUs than your practice machine,
under load (multiple submissions, sometimes multiple contestants),
with per-test overhead (I/O, process startup) the benchmark does not
measure. The honest summary of this section: *the planning rule is a
midpoint of a spectrum you should measure once on your own hardware,
the verdict bands (§3.6) carry the spectrum's uncertainty, and the
ladder (§3.2) is immune to all of it.* Know your rate; plan with the
rule; trust the ladder.

## 3.9 Chapter pitfalls checklist

1. **Treating "ops/s" as a CPU property.** It is a property of the
   loop and the memory system (§3.1.1: 4.5·10⁹ vs 9.4·10⁷ on the same
   machine). An estimate counts steps; it does not count misses.
2. **Planning at the limit.** An estimate that lands *at* tl_ns is the
   TIGHT band — a coin flip on loop shape. FITS requires the 2× margin
   (§3.6.1); treat "exactly fits" as "does not fit" until measured.
3. **Floating-point estimates.** The interesting cases are
   equalities, and equality is where representation error lives
   (§3.6.2). Integer nanoseconds everywhere.
4. **Overflow in the estimate.** est can exceed the answer's range
   (10²² ns at OP 3.2's worst row). Widen to `__int128` or cut off —
   and the cutoff must be a *proof* (§3.6.3), never a convenience.
5. **Reading n as the only size.** The budget pays products: q·n,
   t·n, t·n log n (§3.3). A per-test FITS is not a total FITS.
6. **Forgetting memory is a second limit.** The n² matrix at n = 10⁵
   dies on bytes before the time limit votes (§3.4). Plan bytes and
   plan operations as two budgets.
7. **Worst-step thinking.** A step that costs O(n) does not make the
   run O(n) per step — bound the *total* (the aggregate method,
   §3.5). "Amortized O(1)" is a theorem about sums; believe the sum.
8. **Benchmarking on your machine and assuming the judge matches it.**
   §3.8's order: measure once, plan with the rule, trust the ladder.
   Your rate is not the judge's rate; the spread is.
9. **Committing to an OVER approach because "it might be fast."**
   ICPC has no partial credit (§3.7). OVER by more than 2× is dead;
   the ladder's next tier down is the re-read, not the hope.
10. **Unsound cutoffs.** A cutoff that fires before the verdict is
    proven is a bug wearing an optimization's clothes (§3.6.3). Every
    cutoff in this chapter's code carries its proof in a comment.

## 3.10 Practice: five original problems

As stated at the chapter's head, this meta-chapter cites no external
problems — every statement below was written for this book, on
constraint structures this chapter controls, and every one has a
committed, oracle-verified solution under
`code/ch03_complexity_constraints/`. The worked example of each is a
committed fixture (`tests/<program>_<tag>.in/.out`). Scale lines state
the limits the stress suites enforce.

### 3.10.1 OP 3.1 — Reading the ladder 🟢

> Original problem written for this book. Tested program:
> `code/ch03_complexity_constraints/op3_1_ladder.cpp`.

**Definition.** For each query n, print the estimated operation count
of every tier of the §3.2.1 ladder (c, logn, sqrtn, n, nlogn, nsqrtn,
n2, n3, exp2), with the FITS/OVER verdict against the fixed 10⁸
working budget; then print how many tiers fit.
**Input.** q, then q lines each one integer n. 1 ≤ q ≤ 10⁴;
1 ≤ n ≤ 10¹⁸.
**Output.** Per query: 9 lines `name ops VERDICT` (or `name OVER` when
the count is cut off — sound cutoffs only, §3.6.3), then one line
`fits: k`.

**Worked example** (fixture `op3_1_ladder_example`): q = 1, n = 5 →
`c 1 FITS / logn 3 FITS / sqrtn 2 FITS / n 5 FITS / nlogn 15 FITS /
nsqrtn 10 FITS / n2 25 FITS / n3 125 FITS / exp2 32 FITS / fits: 9`.
The boundary fixture (`op3_1_ladder_boundaries`) pins the three tier
boundaries this chapter cares about, two values on each side: n = 26
(2²⁶ = 67,108,864, all nine fit) and n = 27 (exp2 cut off → 8 fit);
n = 464 (464³ = 99,897,344 fits) and n = 465 (465³ = 100,544,625
over → 7 fit); n = 10⁴ (n2 = 10⁸ exactly, fits — equality counts) and
n = 10⁴ + 1 (n2 = 100,020,001, over).

**The idea.** Evaluate the nine integer proxies of §3.2.1 at n; every
product in `__int128`; the two cutoffs (exp2 at n ≥ 27, n3 at n > 10⁶)
are the sound ones of §3.6.3, each with its proof in a comment. The
stress oracle recomputes every count with Python bigints — a different
arithmetic: no `__int128`, no `__builtin_clzll`, no `sqrtl` — and
re-derives the same two cutoffs from the budget inequality; where
Python *can* count (every n³ below the cutoff, every 2ⁿ at n ≤ 26) it
counts exactly, and at n = 10¹⁸ the exp2 count would have 10¹⁸ bits,
so the cutoff's `OVER` verdict is the only honest answer there. The
cutoff boundaries themselves (26/27, 464/465) are pinned by the
hand-derived boundary fixture, not by the oracle.

### 3.10.2 OP 3.2 — The fit verdict 🟡

> Original problem written for this book. Tested program:
> `code/ch03_complexity_constraints/op3_2_fit_verdict.cpp`.

**Definition.** §3.6's decision arithmetic as a program: given n, a
complexity tier, a per-operation cost in nanoseconds, and a time
limit, print FITS / TIGHT / OVER per the bands (2·est ≤ tl → FITS;
est ≤ tl → TIGHT; else OVER).
**Input.** q, then q lines: `n tier cost_ns tl_ms`. 1 ≤ q ≤ 10⁴;
1 ≤ n ≤ 10⁹; 1 ≤ tier ≤ 5 (1 = n, 2 = n log n, 3 = n√n, 4 = n²,
5 = n³); 1 ≤ cost_ns ≤ 10⁴; 1 ≤ tl_ms ≤ 10⁴.
**Output.** q lines, one verdict each.

**Worked example** (fixture `op3_2_fit_verdict_example`): the five
rows of §3.6.1's table — `FITS / TIGHT / FITS / OVER / OVER`. The edge
fixture (`op3_2_fit_verdict_edge`) pins four arithmetic edges: n = 1 at
tier 2 (⌈log₂ 1⌉ = 0 → est 0 → FITS); n = 10⁹ at tier 3 (n√n at
31,622 → est 3.2·10¹⁷ ns against a 10¹⁰ ns limit — over by a factor
of 3·10⁷ → OVER); n = 464, tier 5, cost 1, TL 100 ms (est = 99,897,344 ≤ 10⁸
but 2·est > 10⁸ → TIGHT — the band's thin margin on a real boundary);
and n = 10⁹ at tier 5 (the n³ cutoff: est is never computed, OVER by
proof, §3.6.3).

**The idea.** Integer nanoseconds (§3.6.2), `__int128` for the
products (worst est 10²² ns, §3.6.3), the n³ cutoff proved in-source.
The oracle computes every verdict with Python bigints — no cutoffs, no
overflow questions — and the stress suite runs the bands at every
scale including the exact 2× boundary.

### 3.10.3 OP 3.3 — The memory budget 🟢

> Original problem written for this book. Tested program:
> `code/ch03_complexity_constraints/op3_3_memory_budget.cpp`.

**Definition.** §3.4's plan arithmetic: a plan is `count` arrays of
`n` elements of `elems` bytes against an `ml_mb` megabyte limit; print
FITS when `count · n · elems ≤ ml_mb · 2²⁰` (equality fits), else
OVER.
**Input.** `ml_mb q`, then q lines: `n elems count`. 1 ≤ ml_mb ≤
4096; 1 ≤ q ≤ 10⁴; 1 ≤ n ≤ 10⁹; 1 ≤ elems ≤ 8; 1 ≤ count ≤ 64.
**Output.** q lines, FITS or OVER.

**Worked example** (fixture `op3_3_memory_budget_example`): 256 MB
limit; plans 10⁷×8×1 (8·10⁷ B, FITS), 10⁷×8×3 (2.4·10⁸ B, FITS),
10⁷×8×4 (3.2·10⁸ B, OVER), 2·10⁶×1×64 (1.28·10⁸ B, FITS). The
boundary fixture (`op3_3_memory_budget_boundary`) pins the exact 1 MB
edge: 131,072 × 8 = 1,048,576 = 2²⁰ → FITS; 131,073 × 8 → OVER. The
max fixture (`op3_3_memory_budget_max`): the largest plan the
constraints allow (64 × 10⁹ × 8 = 5.12·10¹¹ B) against the largest
limit (4096 MB = 4,294,967,296 B) → OVER.

**The idea.** One comparison, computed in `__int128` so the question
is always about the data and never about the arithmetic (Chapter 2
§2.5's accountant's rule). The oracle is Python ints; the stress
suite runs one invocation per case because the limit is a per-file
header — a small input-format lesson the suite learned the hard way
(its first draft batched cases under mismatched headers and the
program correctly answered only the first).

### 3.10.4 OP 3.4 — The doubling bill 🟡

> Original problem written for this book. Tested program:
> `code/ch03_complexity_constraints/op3_4_doubling_bill.cpp`.

**Definition.** §3.5.1's bill as a program: for n pushes into a buffer
whose capacity starts at 1 and doubles when full, print the exact
total work W(n) and the work of the single most expensive push.
**Input.** q, then q lines each one integer n. 1 ≤ q ≤ 10⁴;
1 ≤ n ≤ 2⁶⁰.
**Output.** Per query one line: `W L` (total work, largest single
push).

**Worked example** (fixture `op3_4_doubling_bill_example`): n = 1..8
→ `1 1 / 3 2 / 3 2 / 7 4 / 7 4 / 7 4 / 7 4 / 15 8` — the geometric
sums of §3.5.1's table, read straight off. The edge fixture
(`op3_4_doubling_bill_edge`) pins the range's ceiling: n = 2⁶⁰ →
`2305843009213693951 1152921504606846976` (W = 2⁶¹ − 1 ≈ 2.3·10¹⁸,
inside int64's 9.2·10¹⁸ with a 4× margin — stated in the source so the
choice is auditable). The powers fixture
(`op3_4_doubling_bill_powers`) pins the off-by-one neighborhood: 2⁵⁹
and 2⁵⁹ + 1 share one bill (the extra push lands *below* the doubled
capacity); 2⁶⁰ forces one more doubling.

**The idea.** m = bit length of n; W = 2^m − 1; L = 2^(m−1) — O(1) per
query, no loop over n pushes (simulating 2⁶⁰ pushes would be the wrong
lesson). The stress suite is the point of this OP: the C++ closed form,
the Python closed form, and the Python *literal simulation*
(`doubling_sim`) must agree at every n in 1..300, every 2^k ± 1 for
k ≤ 20, and random n up to 10⁶ — three mechanisms, one answer, because
"strictly greater" is exactly where an off-by-one hides.

### 3.10.5 OP 3.5 — Two algorithms 🟡

> Original problem written for this book. Tested program:
> `code/ch03_complexity_constraints/op3_5_two_algorithms.cpp`.

**Definition.** §3.7's decision, executable: two plans for the same
task — A precomputes once (total_A = a·n + b·q), B pays per query
(total_B = c·q·⌈log₂ n⌉) — classify both against the time limit per
§3.6's bands, and print the pick: the fitting plan with the smaller
estimate; on a complete tie, A (precompute preferred when the
arithmetic cannot tell them apart); NEITHER when both are OVER.
**Input.** One line: `n a b c q cost_ns tl_ms`. 1 ≤ n, q ≤ 10⁹;
1 ≤ a, b, c ≤ 10⁶; 1 ≤ cost_ns ≤ 10⁴; 1 ≤ tl_ms ≤ 10⁴.
**Output.** Three lines: `A <total_A> <verdict>`, `B <total_B>
<verdict>`, `PICK <A|B|NEITHER>`.

**Worked example** (fixture `op3_5_two_algorithms_example`): the
§3.7 row — `A 2500000 FITS / B 180000000 OVER / PICK A`. The tight
fixture (`op3_5_two_algorithms_tight`): both plans TIGHT, A's estimate
smaller → PICK A (the equal-rank, smaller-est rule). The neither
fixture (`op3_5_two_algorithms_neither`): the maximum constants —
est_A = 2·10¹⁹ ns, est_B = 3·10²⁰ ns (past int64: the `__int128` row,
§3.6.3), both OVER against a 1 ms limit → NEITHER. The tie fixture
(`op3_5_two_algorithms_tie`): n = 16, a = b = 2, c = 1, q = 16 →
est_A = est_B = 64 → both FITS, complete tie → PICK A, the stated
tie-break doing its job.

**The idea.** Two big-int products, two band classifications, one
rank comparison (FITS < TIGHT < OVER) with the tie-break in the spec.
The oracle is Python bigints — the same formulas, no overflow questions
at all — and the stress suite alternates random-at-scale instances with
tiny-constant instances where exact ties are common, so the tie-break
is exercised hundreds of times per run.

### 3.10.6 Drills: predict, then run

Each drill is a prediction you should be able to make from the chapter
alone; every answer below was empirically reproduced before publication
— each is the verbatim output of a committed fixture or binary, and
the reproduce line says how.

**D1.** At n = 200,000, what does the `nlogn` tier print, and why is
that number not 2·10⁵ × 20?
**Answer:** `nlogn 3600000 FITS`. ⌈log₂ 200000⌉ = 18, not 20: 2¹⁷ =
131,072 < 200,000 ≤ 2¹⁸ = 262,144, so the ceiling is 18, and
200,000 × 18 = 3,600,000. (Rounding the log *up* is the ladder's
convention — ⌈log₂ n⌉ everywhere, §3.2.1 — and it is why the estimate
never under-counts.) Reproduce: `./build/ref_budget`, read the
n = 200000 block.

**D2.** n = 10⁶, tier 1 (linear), cost 1000 ns, TL 1000 ms. FITS,
TIGHT, or OVER?
**Answer:** TIGHT. est = 10⁶ × 10³ = 10⁹ ns; tl = 10⁹ ns; est ≤ tl
but 2·est > tl → the thin-margin band (§3.6.1). Double the TL to 2000
ms and the same estimate is FITS — the 2× boundary is exactly where
the verdict flips. Reproduce: fixture
`op3_2_fit_verdict_example`, rows 2 and 3.

**D3.** What is W(17) — the total doubling work for 17 pushes — and
what is the largest single push?
**Answer:** W(17) = 31, largest push = 16. The 16th push fills the
buffer at size 16 and copies 16 elements (§3.5.1); the 17th push is
free. 31 = 2⁵ − 1 with 2⁵ = 32 the smallest power of two strictly
greater than 17 — and 31 < 34 = 2·17, the aggregate method's promise,
exact. Reproduce: fixture `op3_4_doubling_bill_example` (n = 1..8
table) and `ref_amortized` (the full n = 1..17 table).

**D4.** A 1 MB limit. Does a plan of 131,072 × 8-byte elements fit?
**Answer:** FITS — exactly. 131,072 × 8 = 1,048,576 = 2²⁰ bytes =
1 MB, and equality counts as fits (§3.4, the boundary fixture). One
more element (131,073 × 8 = 1,048,584) is OVER. Reproduce: fixture
`op3_3_memory_budget_boundary`.

**D5.** n = 16, a = 2, b = 2, c = 1, q = 16, cost = 1 ns, TL = 1000
ms. What does OP 3.5 print?
**Answer:** `A 64 FITS / B 64 FITS / PICK A`. total_A = 2·16 + 2·16 =
64; total_B = 1·16·⌈log₂ 16⌉ = 16 × 4 = 64 — a complete tie, and the
stated tie-break prefers the precompute (§3.10.5). Reproduce:
`echo '16 2 2 1 16 1 1000' | ./build/op3_5_two_algorithms`.

## 3.11 Where this chapter leads

This chapter is the book's compass, and every chapter that follows is a
destination it points at. Chapter 4's §4.12 cites the thesis directly —
*constraints are statements about algorithms* — and executes it on
number theory: 10¹² kills enumeration (divisor blocks), 10¹⁸ kills the
recurrence loop (matrix powers), k ≤ 20 buys the subset lattice.
Chapter 5's binary search on the answer is the O(log n) tier made into
a technique, and its bounds family is the n log n tier's workhorse.
Chapter 6 collects the promise made in §3.5: the monotone stack's
"total ≤ 2n" is the aggregate method's bookkeeping, and the chapter's
structure-choice heuristic (the 2·10⁷ conservative rate, §3.1.2) is
this chapter's budget model at its most uncertain. Chapter 8's DP is
the ladder applied to state spaces — the same ops(n) estimation, now
over (state, transition) pairs. And the harness pattern you have now
run twice (Chapters 2 and 3) is the pattern every remaining chapter
uses: oracles that share no code with solutions, fixtures derived by
hand before the program is trusted, stress suites that cross-check
closed forms against simulations.

The practice roster for this chapter is the five OPs above plus the
five drills — and one habit worth more than the roster: **before
coding any solution for the rest of the book (and after this chapter,
for the rest of your life), spend thirty seconds on the §3.6
arithmetic.** It is the cheapest hour-saving device in the sport, and
it works even when you are wrong, because a wrong estimate made in
thirty seconds costs thirty seconds to discover.

*End of chapter. Code: `code/ch03_complexity_constraints/` — 8 programs
(3 reference components + 5 original problems), 36/36 checks passing
under `./run_tests.sh` (18 fixtures × plain `-O2` + ASan/UBSan; the
timing fixture `ref_benchmark` is validity-checked by
`tests/ref_benchmark.check.py` — structure, shape order, and a plausible
rate band — instead of exact-diffed, because timing output is not
reproducible by nature), 2 stress scripts (seed 303030 × 100 iterations
per OP; seed 313131 × 3 rounds at stated maximum scale and every
boundary the chapter names) cross-checking every answer-producing
program against oracles that share no code with it — Python bigints
where the C++ uses `__int128` with sound cutoffs, Python's
`bit_length` where the C++ uses `__builtin_clzll`, and a literal
doubling simulation where the C++ uses the closed form W(n) = 2^m − 1.*
