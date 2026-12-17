# Chapter 19 · Implementation Under Pressure

> The thesis of the chapter, the one sentence to memorize: **the
> keyboarder's job is not to write code fast — it is to write code
> once; robustness is not caution, it is throughput.**

Chapter 17 gave the team its procedure and Chapter 18 its clock. This
chapter takes the keyboard half of Part V: the §17.2 keyboarder converts
the algorithm lead's proven model into code, and the conversion has one
job — arrive at the judge correct, in one or two submissions, without
touching anything that already works. Under pressure that is harder than
it sounds, because pressure attacks the implementation at exactly three
points: the arithmetic (does the type survive the constraint set?), the
testing (does the code survive the edge cases the samples don't show?),
and the endgame (does the final submission survive the temptation to
"improve" it?). This chapter is the discipline for all three.

Like Chapters 1, 2, 3, 17, and 18, this chapter cites no external
problems — same design, same reason: the skill is shipping, not solving,
and a cited problem would be a solo artifact. So the chapter carries one
original problem, written for this book, that is the arithmetic anchor
of its first common killer: **the overflow audit** (§19.4) — sum n
products under a constraint set engineered so the wrong accumulator type
dies quietly. The harness is the book's usual one: one program, six
hand-derived fixtures cross-checked against a big-integer oracle that
cannot overflow by construction (the one bug class a foreign-precision
oracle catches for free), **12/12 checks passing** under `./run_tests.sh`
(each fixture twice — plain `-O2` and ASan/UBSan), two stress suites
(seed 191919 × 100 random instances plus eight committed boundary cases;
seed 192020 × 3 rounds at the stated maximum of 1,000,000 pairs,
slowest max-scale run 0.052 s), and zero compiler warnings under
`-Wall -Wextra`. Every quoted output below is a verbatim capture of
committed fixture output or a verified reproduce command.

## 19.1 The keyboard is a factory — robustness is throughput

§17.1's arithmetic: one keyboard, serial by the rules of the format. The
keyboarder's output rate is therefore the team's solve rate, and the
currency of that rate is *submissions that land*. Every wrong submission
costs twenty penalty minutes (§17.5) plus the keyboard time it took plus
the debugging time it triggers (§18.6) — so a fast keyboarder who is
wrong often is slower than a careful one who is right once. The factory
analogy is exact: a factory that ships one in five units defective does
not have higher throughput, it has rework, and rework is the most
expensive thing a factory does.

Three habits follow, and they are the chapter's spine:

1. **Write the type decision down** — the accumulator and every
   intermediate get a named type *because of* the constraint set, with
   the bound arithmetic that licenses it (§19.2, §19.4).
2. **Test what the samples don't show** — the edge list is derived on
   paper before the first submission, not discovered through verdicts
   (§19.5).
3. **Protect what works** — once a problem is AC, it is frozen; changes
   need a reproduction and a reason (§19.7).

None of these slow the keyboarder down. They are what make the
keyboarder's speed *count*: a submission that lands on the first try is
worth five that land on the fifth.

## 19.2 Defensive habits — the shape of a solution that survives

Robust code is not code written nervously; it is code whose every magic
number has a name and every name has a source. The habits, in the order
they appear in a solution:

**Named constants from the statement.** Every bound in the problem
statement becomes a named constant at the top of the file — `constexpr
int N_MAX = ...`, `constexpr ll MOD = ...` — and every array size, loop
bound, and comparison uses the name, never the literal. Two reasons,
both contest-sized: the constants are the constraint set made
programmable (the type decision in §19.4 is *impossible* without them),
and a misread constraint is fixed in one place instead of twelve. The
OP 19.1 program's header is the pattern: N_MAX and MAX_AB are quoted
straight from the statement, and the asserts in §19.3 consume them.

**The solution's shape.** Robust solutions have four zones in a fixed
order: *read* (fast I/O on, §19.6), *validate* (the asserts of §19.3 —
constraint checks, the shapes the statement promises), *compute* (the
model, typed by the bound arithmetic), *print* (one stream, buffered,
newline-terminated). The zones never interleave: a solution that reads
and computes in the same loop is harder to debug (§18.6) because a
failure anywhere can come from anywhere. Zone order is also the
pre-submission checklist (§19.5) run against the code instead of the
test cases.

**The defensive default.** When the statement is ambiguous — "output
any valid order", "it is guaranteed that..." left implicit — the
defensive default is the interpretation that cannot crash: handle the
empty case, handle the maximum case, and never assume an input arrives
well-formed unless the statement *says* so. The cost of the default is
one assert line; its payoff is the RE that never happens.

**No cleverness under pressure.** The keyboarder's rule from §17.2 —
execute the model, don't re-litigate it — extends to style: the
one-liner that takes three lines to parse is a bug with good posture.
Readable code is debuggable code, and §18.6's binary-search debugging
needs the program to be segmentable. If the model is proven on paper,
type it the way the paper reads.

## 19.3 Assertions and self-checks during the contest

An assert is a claim the program makes about itself, checked at run
time: if the claim is false, the program dies *here*, on *our* input,
with a line number — instead of dying later, on the judge's input, with
a verdict. During a contest that trade is overwhelmingly good: a wrong
assert costs one debugging session; a silent wrong answer costs a
twenty-minute resubmit (§17.5.4) plus the verdict cycle. The assert
taxonomy this book uses, in increasing order of value:

**The bound assert — the type decision, asserted.** Before any data is
read, the program checks that its accumulator covers the worst case:

```cpp
    assert((__int128)N_MAX * MAX_AB * MAX_AB <= (ll)LLONG_MAX);
```

Note the type of the check itself: `__int128`, wider than the thing
being checked — because the bound computation `n · max · max` is itself
an arithmetic expression that could overflow the type it is auditing.
A self-check that can fail through the very bug it detects is not a
self-check. This one line is §19.4's whole bound argument, made
executable: the program does not *believe* long long suffices, it
*knows*, at run time, on every run.

**The constraint assert — the statement, enforced.** Per input value,
the program checks the constraint set it was given: `assert(0 <= a && a
<= MAX_AB && ...)`. A misread constraint — the statement says 3·10⁶ and
the code assumed 10⁹ — dies at the first violating line of *our* test
data, where §18.6's minimal-reproducer discipline can reach it, instead
of as a WA on the judge's data, where nothing can.

**The invariant assert — the model's heart, guarded.** For solutions
with structure — a sorted array stays sorted, a stack is never empty, a
counter never goes negative — the invariant gets an assert at the point
of maintenance. These are the asserts that catch the *implementation*
bugs §18.6 hunts with bisection, at the moment and place of the bug
instead of three loops later. They cost a branch each; they are worth
it precisely in the debugging sessions they replace.

The house rules: asserts run in contest builds (never compile with
`-DNDEBUG` — the harness builds assert-free binaries and then wonders
why verdicts are opaque); asserts check *claims*, never replace logic
(an assert that "fixes" a negative value is a bug with a flag); and
every assert that fires during practice becomes a note-sheet item
(§17.3) — it found a real misreading, and the misreading is now named.

## 19.4 The overflow audit — the chapter's arithmetic

§19.3's bound assert needs a bound argument to assert, and the bound
argument is this chapter's one original problem. Every number below is
captured from committed fixture output, the bound audit in
`tests/oracles.py`, or a verified reproduce command.

### 19.4.1 The killer — three misreadings of one constraint set

WA from overflow is the most common silent killer in the sport, and it
has three distinct misreadings, each with its own fixture:

1. **The intermediate doesn't fit.** One product exceeds the accumulator
   type. The `single_max` fixture pins it: 3·10⁶ × 3·10⁶ = 9·10¹²,
   which is **4,190.95 times** int32's max (2,147,483,647) — an int32
   accumulator dies on the first line of data.
2. **The sum doesn't fit, the intermediates do.** Each product is safe;
   the accumulation overflows. The `sum_overflow` fixture pins it:
   2000 × 500000 = 10⁹ per product — 46.6% of int32's max, perfectly
   safe — but three of them sum to 3·10⁹, about 40% over. The
   accumulator type was chosen from the *products'* bound and the
   *sum's* bound was never computed.
3. **The accumulator is right, the read is wrong.** The value is read
   into a narrower type than the statement's constraint (an `int` where
   the bound says long long territory, a truncated parse). Same
   arithmetic, different site — and the reason the constraint assert of
   §19.3 exists: it catches the read at the first violating value.

One constraint set, three ways to die quietly. The chapter's program is
the defensive answer to all three, and its constraint set is engineered
so the difference between the misreadings is visible: 0 ≤ n ≤ 10⁶ and
0 ≤ aᵢ, bᵢ ≤ 3·10⁶, which makes the worst-case sum **9·10¹⁸** — inside
int64 with **2.48% headroom** (LLONG_MAX = 9,223,372,036,854,775,807).
That margin is the point: Chapter 3 §3.6's TIGHT band — "inside budget,
thin margin, proceed but watch" — applied not to algorithms but to
*types*. The bound arithmetic licenses int64 here, and the license has
almost no slack; a constraint set 3% larger would need `__int128`, and
the assert of §19.3 is what tells the keyboarder that, at run time,
before the first WA.

### 19.4.2 The statement

> **OP 19.1 — The overflow audit** 🟢 (original problem written for
> this book). Tested program:
> `code/ch19_implementation_under_pressure/op19_1_overflow.cpp`.

**Definition.** Given n pairs (aᵢ, bᵢ), print the exact sum of aᵢ·bᵢ.

**Input.** First line: n (0 ≤ n ≤ 10⁶). Then n lines `a b` (0 ≤ a, b ≤
3·10⁶).

**Output.** One line: the exact sum — up to 9·10¹⁸, which is why the
type decision is the problem.

**Worked example** (fixture `op19_1_overflow_example`) — four pairs, one
per interesting regime:

```text
4
1000000 2000000
3 4
0 3000000
250000 250000
```

→ captured output:

```text
2062500000012
```

Read the arithmetic: 10⁶ · 2·10⁶ = 2·10¹² (overflows int32 by a factor
of ~931); 3 · 4 = 12; 0 · 3·10⁶ = 0; 250000² = 6.25·10¹⁰ (~29× int32's
max). Sum: 2,000,000,000,000 + 12 + 0 + 62,500,000,000 =
**2,062,500,000,012**. Two of the four products are already dead in
int32 — and the sum is dead in int32 by a factor of ~960 even if every
product had been safe.

### 19.4.3 The implementation — named constants, asserts, streaming

The whole program is four zones (§19.2) and three habits:

```cpp
// Named constants — every one straight from the statement (Ch. 19
// §19.2: no magic numbers; the constraint set IS the program's type
// system, so it gets names too).
constexpr int  N_MAX  = 1000000;
constexpr ll   MAX_AB = 3000000;
```

```cpp
    // Self-check #1 (runs before any data): the worst-case sum must fit
    // the accumulator.  Computed in __int128 — a wider type than the
    // thing being checked — so the check itself cannot overflow.  This
    // is the bound arithmetic of the header comment, asserted instead
    // of merely believed (Ch. 19 §19.3).
    assert((__int128)N_MAX * MAX_AB * MAX_AB <= (ll)LLONG_MAX);
```

```cpp
    ll sum = 0;                     // streaming: O(1) memory, no vector
    for (int i = 0; i < n; i++) {
        ll a, b;
        cin >> a >> b;
        assert(0 <= a && a <= MAX_AB && 0 <= b && b <= MAX_AB);
        sum += a * b;               // a*b <= 9*10^12: fits ll with room;
                                    // the SUM is the tight one (9*10^18)
    }
```

The bound assert runs once, before any data — the program knows its own
limits before it meets its input. The constraint assert runs per value
— the statement, enforced on every line. The sum streams: O(1) memory,
no vector of a million pairs to allocate, because the problem never
needed the data retained (the defensive default of §19.2 applied to
memory: store what the compute needs, nothing else). And the I/O is the
fast kind — `sync_with_stdio(false)`, `cin.tie(nullptr)`, newline
terminators — because at n = 10⁶ the input is ~16 MB and §19.6's TLE
killer is a real one, not a theoretical one.

### 19.4.4 The bound arithmetic — the license, with its fine print

The type decision, written out the way §19.4.3's assert asserts it:

| Quantity                | Value                  | int32?          | int64?                    |
| ----------------------- | ---------------------- | --------------- | ------------------------- |
| Worst product           | 9·10¹²                 | dead (×4,190.95)| fits (×1,024,819 margin)  |
| Worst sum (n = 10⁶)     | 9·10¹⁸                 | dead            | fits — 2.48% headroom     |
| Expected sum (uniform)  | 2.25·10¹⁸              | dead            | fits (×4 margin)          |

Three lessons in one table. **The product's margin is a million-fold;
the sum's is 2.48%** — the same type, two completely different
confidence levels, and only the arithmetic knows which is which.
**The expected case is not the bound**: uniform random values average
2.25·10¹⁸, a quarter of the worst case — a program that "works on the
tests" at n = 10⁶ random pairs can still die on the all-max input, and
the stress suite's `worst` case is exactly that input, checked against
the bignum oracle every round. And **the license has fine print**: the
headroom is 2.48%, so a constraint set 3% larger flips the answer to
`__int128` — which is why the program asserts the bound at run time
instead of carrying the decision as folklore. The bound audit in
`tests/oracles.py` recomputes all of it from the constraint set in
Python (big ints, no overflow possible), and `make_fixtures.py` checks
its numbers before a single fixture is written — the chapter's claims
are harness claims, not remembered ones.

## 19.5 Systematic testing — samples first, then the edge list

The harness discipline of Chapters 1–3, run as a contest skill: the
test plan is written on paper *before* the first submission, derived
from the statement, and executed in a fixed order.

**Samples first, always.** The official examples are the statement's
own contract — if the program fails a sample, everything else is
noise. Samples also calibrate the I/O format (the whitespace, the
terminators, the output layout) before any edge case can be confused
with a format bug.

**Then the edge list, derived, not discovered.** The list this book
uses has five slots, and §19.4's fixtures fill four of them:

| Slot        | What it kills                          | OP 19.1 fixture  |
| ----------- | -------------------------------------- | ---------------- |
| empty       | the n = 0 / blank-input crash          | `empty`          |
| one         | the single-element off-by-one          | `single_max`     |
| max         | the bound arithmetic — worst case, not just big | `mixed` (at scale, the stress `worst` case) |
| overflow    | the type decision — the §19.4.1 misreadings | `single_max`, `sum_overflow` |
| degenerate  | zeros, ties, duplicates, the shape the statement permits but the samples skip | `zeros` |

The list is derived from the *statement*, so every slot has a
justification ("the statement allows n = 0, so empty exists"), and the
derivation is the §17.2 verifier's job done on paper: the keyboarder
types, the verifier derives, and neither submits before both lists
agree. A test that is *discovered* through a WA is a test that cost
twenty penalty minutes to write (§17.5.4); a test that is *derived*
costs a line on the note sheet.

**The brute force alongside.** Every edge case the team can afford a
brute force for gets one — the small-case oracle of §18.6, run against
the fast solution on random inputs (the stress suites are this habit,
industrialized: the bignum oracle *is* the brute force for overflow,
correct by construction because Python's ints cannot overflow). The
chapter's harness is the contest ritual at book scale: hand-derived
expectation, independent oracle, compiled program, all three must agree
before a fixture is committed — and in the contest, before a submission
is made.

## 19.6 The common killers — a catalog with antidotes

The three verdicts that end contests, each with its mechanism and its
antidote. (TLE and RE have whole chapters' worth of lore; this catalog
is the contest-minute version.)

**WA from overflow — the silent killer.** Mechanism: an intermediate or
accumulator exceeds its type; the result wraps or truncates; the answer
is wrong by a amount that looks random. Antidote: the §19.4 bound
arithmetic — named constants, the type decision written down, the bound
assert of §19.3 — plus the foreign-precision cross-check (the bignum
oracle, or a Python one-liner on the failing case). Detection signature:
answers correct on small inputs, wrong on large ones, wrong by
multiples or sign flips.

**TLE from I/O — the loud killer.** Mechanism: the program is fast
enough and the input stream is not — `endl` per line at n = 10⁶,
unbuffered cin with sync on, a 16 MB input read character by character.
Antidote: fast I/O as the first two lines of main (`sync_with_stdio(false)`,
`cin.tie(nullptr)`), newline characters never `endl`, and one read per
token. Detection signature: the local run is fast, the judge's is not —
the difference is the stream, so the fix is in the reading, not the
solving. The measurement that proves it: OP 19.1's worst-case input —
10⁶ pairs, 16.0 MB — reads in 0.048 s with the fast I/O on and 0.220 s
with the two fast-I/O lines removed, same program, same algorithm,
same answer, 4.6× the time from the stream alone.

**RE from bounds — the crash killer.** Mechanism: an array indexed out
of range, a vector sized by an assumption the statement never made, a
recursion that bottoms out one case late. Antidote: the constraint
asserts of §19.3 (the input's shape, enforced), size vectors from the
actual n instead of a guessed maximum, and the defensive default of
§19.2 for the empty case. Detection signature: the program dies on
*some* inputs and not others — the inputs that kill it are the edge
list's job to find (§19.5), and §18.6's minimal reproducer is how the
crash becomes a line number.

The catalog's unity: all three are *claim mismatches* — the program
claims a type, a speed, or a shape that the input doesn't honor. The
asserts, the bound arithmetic, and the edge list are all the same
device: making the claims explicit, then checking them where the
checking is cheap.

## 19.7 Final-submission discipline — don't break a working AC

The endgame rules of §17.6 (hour 5: resolve) and §18.7 (minute 270:
nothing started that cannot be finished) need a keyboard-side form,
because the endgame's danger is specific: **the temptation to improve
something that already works.** An AC is a solved problem frozen; every
change to it is a gamble priced at twenty penalty minutes (§17.5.4)
plus the risk that the frozen problem — the team's most reliable solve —
becomes a WA in the final minutes. The discipline, in three rules:

**The freeze.** An AC'd problem's source is frozen the moment the
verdict lands. Not "until we have time" — frozen. The only authorized
edits are (a) a fix for a *demonstrated* failure (a reproduction exists,
§18.6) and (b) the cleanup that removes debug output before the final
submission. Both carry the same checklist below.

**The pre-final checklist.** Before any submission that is meant to be
the final one for a problem: the samples pass; the derived edge list
passes (§19.5); no debug output remains (the `cerr` lines, the test
harness hooks); the I/O matches the statement's format exactly
(terminators, whitespace, case); and the type decision is re-read
against the constraint set one last time (§19.4 — the checklist item
that catches the "I changed the loop bound and forgot the accumulator"
class). Five items, one minute, and it is the difference between a
submission that lands and one that costs twenty minutes.

**The two-submission rule.** A problem may receive at most two
submissions after its first WA without a *diagnosis* between them —
the §17.5.4 resubmit economics, enforced as a team rule rather than a
hope. A diagnosis means §18.6's sequence: reproduce locally, find the
first differing position, state the hypothesis in one sentence. A
second blind submission is the twenty-minute donation the budget prices;
the rule makes the donation visible before it is made.

And the endgame's positive form: with minutes left and an AC banked,
the team's submissions go to the *highest-confidence candidate* — the
parked problem whose re-estimate (§18.5) says the model is proven — not
to the problem that is "almost there", because almost-there is the
place where the freeze rule exists to protect what is.

## 19.8 Chapter pitfalls checklist

The mistakes this chapter exists to prevent, each tied to something
above:

1. **Magic numbers.** The constraint set lives in literals scattered
   through the code; the type decision is impossible to audit and the
   misread fix takes twelve edits (§19.2).
2. **The unasserted bound.** The accumulator type is folklore — "it's
   probably fine" — instead of arithmetic, asserted at run time (§19.3,
   §19.4).
3. **The self-check that overflows.** The bound check computed in the
   type it audits; the check dies through the bug it detects (§19.3's
   `__int128` rule).
4. **Discovered tests.** Edge cases found through verdicts instead of
   derived from the statement — each discovery costs twenty penalty
   minutes (§19.5).
5. **The improved AC.** "It would be cleaner if..." on a frozen
   solve; the gamble is priced at twenty minutes plus the team's most
   reliable problem (§19.7).
6. **The blind second submission.** Two WAs, no diagnosis between them —
   the donation the budget prices, made twice (§19.7, §17.5.4).
7. **Debug output in the final.** The `cerr` line that ships because
   the checklist was skipped (§19.7).
8. **endl at scale.** The TLE that is really an I/O pattern — the fix
   is in the stream, not the solve (§19.6).

## 19.9 Drills: predict, then run

Each drill is a prediction you should be able to make from the chapter
alone; every answer below was empirically reproduced before publication
— each is the verbatim output of a committed fixture, the bound audit,
or a verified reproduce command, and the reproduce line says how.

**D1.** Four pairs: (10⁶, 2·10⁶), (3, 4), (0, 3·10⁶), (250000, 250000).
What does the program print?
**Answer:** `2062500000012` — 2·10¹² + 12 + 0 + 6.25·10¹⁰. Two of the
four products are already dead in int32 (2·10¹² is ~931× its max;
6.25·10¹⁰ is ~29×), and the sum is dead in int32 by ~960× even if every
product had been safe. Reproduce: fixture `op19_1_overflow_example`.

**D2.** Does the single product 3·10⁶ × 3·10⁶ = 9·10¹² fit in int32? In
int64?
**Answer:** dead in int32 — it is **4,190.95 times** int32's max
(2,147,483,647); alive in int64 with a margin of ×1,024,819 (over a
million-fold). The contrast with D4 is the chapter's point: the same
type, one quantity with a million-fold margin, one with 2.48%.
Reproduce: fixture `op19_1_overflow_single_max` (the sum) and the bound
audit in `tests/oracles.py` (the margins).

**D3.** Three pairs of (2000, 500000). Which overflow misreading of
§19.4.1 is this, and what does the program print?
**Answer:** misreading 2 — every product fits int32 (10⁹ = 46.6% of its
max) but the sum, 3·10⁹, is ~40% over it; the program prints
`3000000000`. The accumulator must be chosen from the *sum's* bound,
not the products'. Reproduce: fixture `op19_1_overflow_sum_overflow`.

**D4.** The constraint maximum: n = 10⁶, every pair (3·10⁶, 3·10⁶).
What is the exact sum, and does the accumulator survive?
**Answer:** `9000000000000000000` — 9·10¹⁸, which fits int64 with
**2.48% headroom** (LLONG_MAX = 9,223,372,036,854,775,807). The
TIGHT band of Chapter 3 §3.6, applied to types: inside budget, thin
margin, and the §19.3 bound assert is what knows it at run time.
Reproduce:
`python3 -c "print(1000000); print('3000000 3000000\n'*1000000, end='')" | ./build/op19_1_overflow`
→ `9000000000000000000` (the same input is the stress suite's `worst`
case, checked against the bignum oracle every round).

**D5.** Does 46340 × 46341 fit in int32? And 46341²?
**Answer:** yes for the first — 2,147,441,940, which is 41,707 under
int32's max; no for the second — 46341² = 2,147,488,281, over by
4,634. The boundary sits *between consecutive squares*, which is why
"it fit on the last test" proves nothing about the next one: the bound
arithmetic, not the test history, is the only evidence. Reproduce:
`stress_tests/stress_ops.py` boundary case `near_int32_edge` (the first
product, checked against the bignum oracle).

## 19.10 Where this chapter leads

This chapter gave the keyboard its discipline: named constants and the
four-zone shape (§19.2), the assert taxonomy — bound, constraint,
invariant — with the `__int128` self-check rule (§19.3), the overflow
audit with its three misreadings and its 2.48%-headroom bound argument
(§19.4), the derived edge list and the brute-force-alongside rule
(§19.5), the killer catalog with antidotes (§19.6), and the endgame
discipline that protects an AC (§19.7). Part V is now complete: the
team (§17), the clock (§18), and the keyboard (§19). Part VI turns the
book outward — from what a team does in a contest to what a team does
between them:

- **Chapter 20** — Building a Practice Habit: choosing problems by
  rating band, the attempt → struggle → editorial → reimplement-from-
  scratch loop, spaced repetition of techniques, and why upsolving beats
  random grinding. The harness habits of this book — predict, run,
  verify — are the practice loop's skeleton; Chapter 20 makes them a
  routine.
- **Chapter 21** — Mock Contests & Training Plans: running effective
  mocks (format, rules, judging, post-mortems), the weekly/monthly team
  plan, and the progression path from beginner to regional to world
  finals — Chapters 17–19's procedures, exercised on a schedule.
- **Chapter 22** — Resources & Going Beyond: the archives, the
  canonical references, the communities, and the sustainable routine
  that outlasts the book.

The habit this chapter asks of you is small and structural: **on your
next solution, write the bound arithmetic in a comment before you write
the loop** — worst case, type decision, margin — and add one assert
that checks it. The comment is cheap on a Tuesday; at minute 240 of a
five-hour contest it is the difference between a submission that lands
and a verdict that costs twenty minutes.

*End of chapter. Code: `code/ch19_implementation_under_pressure/` — 1
program (the original problem), 6 hand-derived fixtures, 12/12 checks
passing under `./run_tests.sh` (each fixture run twice: plain `-O2` +
ASan/UBSan), zero warnings under `-Wall -Wextra`, 2 stress scripts
(seed 191919 × 100 random instances in two value regimes — the wide
int64-only regime and the narrow int32-safe regime — plus eight
committed boundary cases: empty, zeros, single max product, the
sum-overflow shape, one-sided maxes, alternating zero/max, an
int32-safe regime, and the near-int32 edge; seed 192020 × 3 rounds × 3
cases at the stated maximum of n = 1,000,000 pairs — random-max, the
9·10¹⁸ worst case, and sparse-max — slowest max-scale run 0.052 s)
cross-checking every answer against an oracle that shares no code with
the solution: a Python big-integer sum that cannot overflow, correct by
construction, so any C++ type mistake — int32 accumulator, int32
intermediate, truncated read — shows up as a mismatch; overflow is the
one bug class a foreign-precision oracle catches for free. The bound
audit (`tests/oracles.py:bound_audit`) recomputes the chapter's type
decision from the constraint set — worst sum 9·10¹⁸ vs LLONG_MAX,
worst product vs INT32_MAX — and `make_fixtures.py` checks it before a
single fixture is written. Verification notes, honestly recorded: every
fixture expectation is hand-derived in `tests/make_fixtures.py` (the
derivations are written out next to each value) and cross-checked
against the oracle before the program is trusted; the worked example of
§19.4.2, drills D1–D3, and the D4 reproduce command are verbatim
captures of committed fixture output or verified commands; the
margin figures (4,190.95×, ×1,024,819, 2.48%, 46.6%, ~40%, 41,707,
4,634) are computed by the bound audit, not remembered.*
