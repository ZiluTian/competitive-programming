# Chapter 1 · The Landscape of Competitive Programming

> The thesis of the chapter, the one sentence to memorize: **competitive
> programming is translation — story to model, model to algorithm, algorithm
> to bytes a judge accepts — and the teams that win do each translation on
> paper before they pay for it in keystrokes.**

This is the book's first chapter, and it is shaped to be read first: it
assumes nothing you have not read yet. It answers the question every new
team asks on day one — *what is this actually?* — and then does something
more ambitious than answering it: it walks one complete problem from
statement to accepted submission, so you can see the whole loop before the
book spends twenty-one chapters deepening one stage of it at a time. The
loop has six stages, and you will meet them all in this chapter:

**read → model → budget → implement → test → submit.**

Read the statement for what it actually says. Model it — find the small
mathematical object hiding inside the story. Budget it — decide, before
coding, which algorithm the constraints can afford. Implement it. Test it
against cases you derived by hand, not just the samples. Submit it, and
read the verdict as information.

Four conventions govern the whole book, stated once here:

- **OP blocks** are original problems written for this book. Each carries a
  committed, tested solution under `code/`, and every worked example is a
  committed fixture — the exact input, the exact expected output, verified
  before publication.
- **Drills** are predictions. You are asked to predict an answer from the
  prose alone, then reproduce it with a committed binary or fixture. Every
  drill answer in this book was empirically reproduced before it was
  printed; none is a guess.
- **Difficulty tags**: 🟢 routine, 🟡 needs a real idea, 🔴 contest-hard.
- **Quoted output is captured output.** Every line of program output this
  book quotes came from running committed code in this book's harness. When
  a number is derived by hand instead, the prose says so.

This chapter, like the two that follow it (Chapters 2 and 3), cites no
external problems — that is a design decision, not an omission. The skill
this chapter teaches is *recognizing the shape of the whole contest*, and a
cited problem would hand you a finished artifact before you have seen the
workshop. So the tour problem (§1.5), the second problem (§1.6), and all
five drills (§1.9) were written for this book, and every one has a
committed solution cross-checked against oracles that share no code with
it: two programs, thirteen fixtures, **26/26 checks passing** under
`./run_tests.sh` (each fixture run twice — plain `-O2` and ASan/UBSan),
two stress suites (seed 101010 × 100 random iterations per problem plus
eight committed boundary cases per problem; seed 101111 × 3 rounds at the
stated maximum scale, slowest max-scale run 0.016 s), and zero compiler
warnings under `-Wall -Wextra`.

## 1.1 What competitive programming is — and what it is not

Competitive programming (CP) is the sport of solving precisely defined
problems, under a clock, against a machine judge. A problem arrives as a
short statement: a story, a definition, constraints, and examples. You write
one program — usually a single file, a few dozen lines — that reads the
input and prints the answer. The judge runs your program against a hidden
set of test data and returns a verdict. There is no user interface, no
database, no deployment, no second chance in the same contest.

That sounds narrow. It is — deliberately. The narrowness is what makes the
sport teachable: every problem is a self-contained modeling-and-implementation
exercise with an unarguable answer, and the feedback loop is seconds, not
release cycles.

How is this different from software engineering, the discipline most readers
arrive with? The two share a language and a debugging instinct, and differ
nearly everywhere else:

| Dimension      | Software engineering              | Competitive programming            |
| -------------- | --------------------------------- | ---------------------------------- |
| Goal           | sustain a system for years        | solve one problem in minutes       |
| Scale          | millions of lines, many owners    | one file, one author               |
| Requirements   | discovered, negotiated, evolving  | fixed, stated, exact               |
| Feedback       | users, incidents, reviews, months | judge verdict, seconds             |
| Success        | maintainability, reliability      | correctness under a clock          |
| Failure cost   | outages, debt, rework             | a wrong verdict on one submission  |
| Collaboration  | code review, pairing, standups    | one keyboard, three people, one clock |

The table is a caricature on purpose — real SWE teams borrow CP's
complexity thinking, and real CP eventually needs engineering hygiene (this
book's harness exists because of that). But the caricature names the actual
shift a new competitor must make: **in CP, the code is the cheap part.** The
expensive parts are the two that happen before it — understanding what is
being asked, and proving that your algorithm can finish inside the stated
limits. A team that spends five hours typing and zero hours modeling loses
to a team that spends one hour modeling and thirty minutes typing. You will
see exactly this happen in §1.5.

What carries over from SWE, and matters more than newcomers expect:
decomposition (split the problem until the pieces are boring), invariant
thinking (what is true before and after each step), and debugging discipline
(reduce the failure to a minimal case before changing code). What does not
carry over: the assumption that code can grow around a fuzzy spec. In CP the
spec is the statement, the tests are hidden, and the judge does not care
that your solution "mostly works."

## 1.2 The ICPC format — three people, one machine, five hours

This book is written for the International Collegiate Programming Contest
(ICPC), and the format deserves a slow read, because every quirk of it
shapes the technique the book teaches.

**The team.** Three contestants per team, one computer per team. Not three
computers — one. The machine is a shared, scarce resource, and the keyboard
is the bottleneck of the whole contest. Everything about team technique
follows from that single fact: if only one person can type at a time, the
other two must be producing something the typist can execute — a model on
paper, a traced example, a proof, a test case.

**The clock.** Five hours (300 minutes). Typically ten to twenty problems,
ranked roughly from easy to hard, though the ranking is never announced and
the middle of the pack is deliberately deceptive.

**The submissions.** One submission stream for the whole team. A submission
is a file uploaded to the judge system; the judge compiles it, runs it
against the test data, and returns a verdict (more on verdicts in §1.4).
Scoring is by number of problems solved; ties are broken by *penalty time* —
under the standard ICPC rule, each incorrect submission before a correct one
adds twenty minutes to that problem's clock. A team that blind-resubmits
five wrong versions of a problem it eventually solves has just been charged
an hour for the privilege. This is why §1.7 treats "read the verdict before
you resubmit" as a law, not a suggestion.

**The channel.** Teams do not talk to each other during the contest, and
communication with the outside world goes through the contest staff:
clarification requests about ambiguous statements are submitted (on paper or
through the judge system, depending on the site) and answered by officials.
No coaches, no internet forums, no friends. The statement you get is the
statement you get.

**The pipeline.** Campus or local contests feed regionals (or hosted
regionals), and the top regional teams advance to the World Finals. The
ladder is long — a team can spend years between its first campus contest and
a Worlds badge — which is why this book is organized as a curriculum and
not as a problem collection.

The format's quirks compound into a single lesson: **the contest is not a
typing race; it is a coordination problem with a compiler attached.** Teams
win by keeping every member productive while one pair of hands works, by
spending the penalty budget deliberately instead of hemorrhaging it, and by
treating the statement as the single source of truth.

## 1.3 The other circuits — and why ICPC is its own sport

ICPC is not the only competitive programming circuit, and knowing the
others tells you what ICPC uniquely trains.

**Codeforces** is the largest online circuit: rated rounds several times a
month, usually two hours each, typically ten-odd problems, divisions 1
through 4 by contestant rating. It is individual-first (team rounds exist,
but the culture is personal ratings and problemsetter lore), it runs
continuously, and its archive — tens of thousands of problems with
editorials — is the world's largest free practice corpus. Codeforces
optimizes for *solo breadth*: you see a problem, you have two hours, the
rating tells you the world where you stand.

**AtCoder** is the other great online circuit, Japanese-flavored and
notoriously clean: weekly contests (ABC for beginners, ARC and AGC for
harder fields), around a hundred minutes each, with a culture of rigorous
editorials and constraints that force you to think before you code. AtCoder
is where many competitors learn to *finish* problems — the contests are short
enough that a wrong model cannot be rescued by grinding.

**The IOI** (International Olympiad in Informatics) is the inverse of ICPC:
individual, elite, two five-hour days, three problems per day, partial
scoring, and a national team of four at the end. The IOI selects for raw
solo problem-solving depth; ICPC selects for something different.

**Why ICPC is its own sport.** Put the ingredients together — three people,
one machine, five hours, one submission stream, a penalty for wrong
submissions — and a skill profile emerges that no other circuit requires:
division of labor under a shared bottleneck; thinking on paper because the
keyboard is occupied; estimating difficulty and allocating time across
twenty minutes and twenty problems; submission discipline measured in
penalty minutes; and the ability to change strategy mid-contest without
losing momentum. A brilliant solo solver who has never learned to share a
keyboard will underperform their own rating in ICPC. This book teaches the
solo skills (Chapters 4–16 are a solo curriculum by necessity) *and* the
team skills (Chapters 17–19), because the format demands both.

## 1.4 Anatomy of a problem — statement, constraints, examples, judging

Before the tour, take the object apart. Every problem you will ever face in
this sport — in any circuit, in any archive — has the same four parts, and
each part is a different kind of information.

### 1.4.1 The statement: a story with the math inside

The statement is a short story — warehouse deliveries, temperature logs,
token games — with a precise mathematical question buried in it. The story
is decoration and context; the question is the payload. Finding the payload
is called **modeling**, and it is the single most valuable skill in the
sport (Chapter 9 is a full course on it). The tell that you have found it:
you can restate the question in one sentence with no nouns from the story
in it. *"Count the pairs of numbers whose sum is at most X"* is a model.
*"Figure out the best delivery plan for the warehouse"* is still a story.

### 1.4.2 The constraints: the setter's intent, in numbers

The constraints block — bounds on n, on the values, on the time limit, on
memory — is not administrative fine print. It is the setter telling you,
precisely, which algorithms survive. A constraint pair like *n ≤ 2·10⁵,
time limit 1 s* is a sentence in a language you do not read yet; Chapter 3
teaches you to read it fluently, and its thesis is that *constraints are
statements about algorithms*. For now, take one concrete taste from the
tour problem in §1.5: with n up to 200,000, the obvious "try every pair"
approach performs about 2·10¹⁰ pair tests at the maximum input. Contest
machines execute on the order of 10⁸–10⁹ simple operations per second
(Chapter 3 measures exactly what that means on real hardware), so the
obvious approach is minutes of work against a one-second limit. The
constraints just told you the intended solution is something roughly linear
or linearithmic — before you have written a line of code.

### 1.4.3 The examples: the format contract

The sample input/output pair is first and foremost a *format specification*:
exactly how the input is laid out, exactly what the output looks like,
whether multiple answers are allowed. It is also a sanity check on your
understanding — if your program disagrees with the sample, one of you is
wrong, and it is usually your reading of the statement. What the samples are
**not** is a test suite. They almost never include the maximum-size input,
the boundary cases, or the degenerate cases — and the judge's test data
includes all of them. The harness this book builds (§1.5, step 6) exists
precisely to close that gap: hand-derived edge cases, boundary cases, and
maximum-size cases, generated and checked before the contest ever sees them.

### 1.4.4 The judging: verdicts are information

The judge runs your program against the full test set and returns a verdict.
The standard vocabulary:

- **AC** (accepted): every test case passed. The only verdict that scores.
- **WA** (wrong answer): the program produced incorrect output on at least
  one test. Points to a logic bug, an overflow, a misread spec, or a
  formatting slip — the cause is usually discoverable by reproducing the
  failing case locally (which is why the harness matters).
- **TLE** (time limit exceeded): the program was too slow on at least one
  test. Points to the algorithm, not the code: the fix is a better
  complexity class (§1.4.2's arithmetic), not a faster compiler.
- **RE** (runtime error): the program crashed — out-of-bounds access,
  division by zero, stack overflow from recursion that is too deep. Points
  to memory safety and edge handling.
- Two more you will meet: **MLE** (memory limit exceeded) and **CE**
  (compilation error — the judge's compiler rejected your source, often
  because it is older or stricter than yours).

The judge sees bytes, not intentions. Output formatting is part of
correctness: print exactly what the statement asks. Some judges compare
output ignoring whitespace differences; others compare byte-for-byte. Never
rely on leniency you have not verified — the safe habit (Chapters 2 and 19
make it a discipline) is to match the stated format exactly, print with
`'\n'` rather than `endl` in loops, and treat a WA as a clue to be
reproduced locally before it is a mystery to be resubmitted against.

## 1.5 A tour of a solved problem — start to finish

Here is the whole loop, on one problem, at contest scale. This is the
chapter's centerpiece: read it the way you would read a solved problem in an
archive — statement first, then every decision after it, with the reasons.

### 1.5.1 The statement

> **OP 1.1 — Pairs under the limit** 🟢 (original problem written for this
> book). Tested program: `code/ch01_the_landscape/op1_1_pairs.cpp`.

**Definition.** Given n integers and a limit X, count the pairs of
positions (i, j) with i < j such that a[i] + a[j] ≤ X.
**Input.** First line: n and X. Second line: n integers a[0..n−1].
1 ≤ n ≤ 2·10⁵; 1 ≤ a[i] ≤ 10⁹; 1 ≤ X ≤ 10⁹.
**Output.** One integer — the number of such pairs.

**Worked example** (fixture `op1_1_pairs_example`):

```text
5 5
3 1 4 1 5
```

→ output `5`. The five pairs that qualify: (1,1), (1,3), (1,4), (1,3),
(1,4) — sums 2, 4, 5, 4, 5, all ≤ 5. The pairs that do not: (1,5), (1,5),
(3,4), (3,5), (4,5) — sums 6, 6, 7, 8, 9. Five of ten.

### 1.5.2 Step 1 — Read: what is asked, what the numbers say

The question is exact: count position pairs whose sum is at most X. No
optimization, no reconstruction, no "any valid answer" — the count is the
answer, so the judge compares one integer per test.

Now the constraints (§1.4.2). At the maximum, n = 2·10⁵, the number of
position pairs is C(200000, 2) = 19,999,900,000 — about 2·10¹⁰. Any
solution that examines every pair does 2·10¹⁰ units of work at the maximum
input: minutes on a contest machine, against a limit measured in seconds.
The constraint pair is telling you the intended solution is near-linear.
Hold that thought; the tour earns it.

### 1.5.3 Step 2 — Brute force first, and why it is not wasted time

The first program a careful competitor writes is the literal one:

```cpp
// brute force: every pair, literally
long long cnt = 0;
for (int i = 0; i < n; i++)
    for (int j = i + 1; j < n; j++)
        if (a[i] + a[j] <= X) cnt++;
```

This program is too slow for the maximum input — and it is still worth
writing, for two reasons. First, on small inputs (n ≤ 5,000, say) it is
instant, and it is *correct by construction*: there is no cleverness in it
to get wrong. Second, it becomes the **oracle** — the reference that the
clever program must be checked against. The book's harness keeps this
mechanism in Python (`tests/oracles.py`, function `brute_pairs`: a literal
double loop, no sort, no pointers), and the stress suite in §1.5.6 runs the
optimized program against it on hundreds of random inputs. A clever solution
that has never met a brute force is a hypothesis; this one is a theorem with
a proof-of-concept attached.

### 1.5.4 Step 3 — The idea: sort, then close a pincer

The brute force asks, for each element, "which partners are too big?" — and
answers by looking at every one. The sorted order makes that question
answerable in bulk. Sort the array, and watch two pointers walk inward from
the ends:

- **If a[lo] + a[hi] ≤ X**, then every element between lo and hi is ≤ a[hi]
  (sorted!), so every pair (lo, lo+1 … hi) also sums to ≤ X. The whole
  block of hi − lo pairs qualifies at once: count them, advance lo. One
  comparison discharges up to n pairs.
- **If a[lo] + a[hi] > X**, then the largest remaining element is too big
  even for the smallest remaining one. Every element k ≥ lo has a[k] ≥
  a[lo], so a[k] + a[hi] > X as well: hi has no partner at or above lo.
  Retire hi. (Partners below lo were settled already — each was "lo" at
  some earlier moment, against a hi at least as large as the current one,
  and was counted then.)

Each step either counts a whole block of pairs or retires one element, so
the scan is O(n) after the sort, and the sort is O(n log n) — comfortably
inside the budget the constraints demanded.

Is sorting legitimate? The problem counts pairs of *values*; a pair is two
elements, and sorting permutes the elements without changing which pairs of
values exist or what they sum to. The multiset of pairwise sums is
invariant, so counting pairs on the sorted array counts the original
pairs. The sorted order is not part of the answer — it is a lens that makes
the count computable in bulk.

### 1.5.5 Step 4 — Trace it by hand

Tracing is the paper work that makes the keyboard work. The example, sorted
to [1, 1, 3, 4, 5], with X = 5:

| lo | hi | a[lo] + a[hi] | test   | action            | cnt |
|----|----|---------------|--------|-------------------|-----|
| 0  | 4  | 1 + 5 = 6     | 6 > 5  | hi--              | 0   |
| 0  | 3  | 1 + 4 = 5     | 5 ≤ 5  | cnt += 3, lo++    | 3   |
| 1  | 3  | 1 + 4 = 5     | 5 ≤ 5  | cnt += 2, lo++    | 5   |
| 2  | 3  | 3 + 4 = 7     | 7 > 5  | hi--              | 5   |
| 2  | 2  | —             | lo = hi → stop | —          | 5   |

Read the two counting steps carefully, because this is where the bulk
trick pays: at (lo=0, hi=3), the count += 3 discharges pairs (0,1), (0,2),
(0,3) — sums 2, 4, 5 — in one comparison. At (lo=1, hi=3), cnt += 2
discharges (1,2), (1,3) — sums 4, 5. Total: 5, exactly the hand count from
§1.5.1, exactly what the fixture says. (The trace above was verified by
simulating the committed loop step by step in Python before publication —
the simulation and the hand trace agree line for line.)

### 1.5.6 Step 5 — Implement, and the trap the maximum springs

The committed program's core loop, byte for byte:

```cpp
    ll cnt = 0;
    int lo = 0, hi = n - 1;
    while (lo < hi) {
        if (a[lo] + a[hi] <= X) {
            // sorted: a[k] <= a[hi] for all k <= hi, so every pair
            // (lo, lo+1 .. hi) fits — count them all, advance lo
            cnt += hi - lo;
            lo++;
        } else {
            // the largest partner is too big for a[lo]; try one smaller
            hi--;
        }
    }
```

(`ll` is the program's alias for `long long`, the 64-bit integer type.
Chapter 2 §2.5 is the full course on when to reach for it; here is the
one rule you need now, and it is the whole reason the alias exists.)

The trap: **how big can the answer get?** Every pair qualifies at the
maximum: C(200000, 2) = 19,999,900,000. A 32-bit `int` holds up to
2,147,483,647 — the true answer is more than nine times that ceiling. Worse, in C++
signed overflow is *undefined behavior*: a program that accumulates the
count in an `int` is not merely "probably wrong on the big test," it is
making a promise the compiler is not obliged to keep — it might wrap, it
might appear to work on small inputs and fail on the judge's maximum, it
might do anything at all. So the counter is `long long`, and the max
fixture (§1.5.7) pins the exact maximum answer, 19999900000, as a committed
expected output. The rule of thumb — widen the accumulator the moment the
answer's combinatorics can outgrow 32 bits — is Chapter 2's "accountant's
rule," and this problem is its smallest honest example.

Two smaller notes from the same file, both foreshadowing Chapter 2: the
program opens with `ios::sync_with_stdio(false); cin.tie(nullptr);` — the
fast-I/O pair, because at n = 2·10⁵ the input is two hundred thousand
numbers and reading them slowly would itself cost time (§2.4 of Chapter 2);
and every pair sum is computed in `long long` even though 2·10⁹ barely
fits a 32-bit int — widen when the margin is thin, not when it is wide.

### 1.5.7 Step 6 — Test like the judge will

The harness under `code/ch01_the_landscape/` is the tour's closing move,
and it is the pattern every later chapter uses. Concretely:

- **Thirteen fixtures**, each a hand-derived input/expected-output pair,
  each cross-checked three ways before it is committed: the hand derivation
  (worked out in `tests/make_fixtures.py`, next to the value), an
  independent Python oracle (`tests/oracles.py` — the literal double loop
  and a sort-plus-binary-search count for OP 1.1), and the compiled program
  itself. A fixture is written only if all three agree.
- **The boundary cases the samples never show**: n = 1 (no pairs exist →
  0), a limit no pair reaches (→ 0), a limit every pair reaches (→ 6 =
  C(4,2)), and the exact-equality boundary — array [1, 5, 5], X = 6: the
  two pairs (1,5) sum to exactly 6 and count (≤, not <), while (5,5) = 10
  does not → 2.
- **The maximum-size fixture**: n = 200,000, every value 1, X = 2 — every
  pair sums to exactly 2 = X, so the answer is the full C(200000, 2) =
  19,999,900,000. This is the input the judge uses to catch narrow counters,
  and the sample never showed it.
- **The stress suites**: `stress_tests/stress_ops.py` (seed 101010) runs
  100 random instances per problem plus eight committed boundary cases per
  problem, against the oracles; `stress_tests/stress_scales.py` (seed 101111) runs 3 rounds
  at the stated maximum n = 2·10⁵ against the oracles that survive at that
  scale, and times every run — the slowest max-scale run is 0.016 s, more
  than sixty times inside a one-second limit.
- **The two-pass test runner**: `./run_tests.sh` compiles every program and
  runs every fixture twice — plain `-O2`, then with ASan/UBSan — reporting
  26/26 checks passing.

### 1.5.8 Step 7 — Submit, and read the verdict

On submission, this program earns **AC**: the committed fixtures are the
judge's test data in miniature, and the stress suites cover the space
between them. Had it been wrong, the verdict would have told the story —
and this problem's two classic failures are worth naming, because they are
the two most common verdicts in the sport:

- An `int` counter on the maximum input: undefined behavior (§1.5.6), and
  in practice a **WA** — the count wraps or misbehaves exactly on the test
  the samples never showed.
- The brute force at maximum n: 2·10¹⁰ pair tests against a one-second
  limit — a **TLE**, with the algorithm, not the code, as the culprit.

That is the whole loop: read, model, budget, implement, test, submit — and
a verdict that reads back as a diagnosis. §1.6 takes the loop's most
important stage, modeling, and gives it a second problem; Chapters 2 and 3
take the implementation and budget stages and turn them into disciplines.

## 1.6 The modeling mindset, operationalized

§1.5 modeled almost by reflex — the problem was short enough that the model
was visible on the first read. Real problems are not that polite. This
section takes one more problem and slows the modeling down, because the
habit it builds is the habit the whole book depends on: **the words in the
statement are the specification.** Not "roughly what it means" — the words.

### 1.6.1 The statement

> **OP 1.2 — The warm streak** 🟢 (original problem written for this book).
> Tested program: `code/ch01_the_landscape/op1_2_warm_streak.cpp`.

**Definition.** Given daily temperatures t[0..n−1], find the length of the
longest run of consecutive days on which each day is strictly warmer than
the day before it.
**Input.** First line: n. Second line: n integers t[0..n−1].
1 ≤ n ≤ 2·10⁵; 1 ≤ t[i] ≤ 10⁹.
**Output.** One integer — the length of the longest such run.

**Worked example** (fixture `op1_2_warm_streak_example`):
t = [5, 3, 4, 4, 6, 7, 2]. The runs are [5], [3, 4], [4, 6, 7], [2] — the
longest is [4, 6, 7], length **3**.

### 1.6.2 Two words decide the whole problem

Before coding, underline the statement's load-bearing words and ask what
each one forbids:

- **"consecutive"** — a run may not skip days. [4, 6, 7] qualifies; the
  subsequence [3, 4, 6, 7] (skipping the second 4) does not, no matter how
  increasing it looks. This kills every solution that treats the array as a
  set or a multiset.
- **"strictly"** — equal temperatures break the run. 4 → 4 is NOT warmer;
  a run ends there and restarts. This kills every solution that uses ≥.

Those two words are the entire model. Everything else — the one-pass loop,
the O(1) memory, the integer answer — follows from them plus the observation
that a run is delimited by the first day that is *not* strictly warmer than
its predecessor.

### 1.6.3 The implementation, and the fixtures that pin the misreadings

```cpp
    int best = 1, cur = 1;           // n >= 1: a single day is a run
    for (int i = 1; i < n; i++) {
        if (t[i] > t[i - 1]) cur++;  // strictly warmer: extend the run
        else cur = 1;                // plateau or drop: a new run starts here
        best = max(best, cur);
    }
```

One pass, O(n) time, O(1) extra memory — and the answer is at most n ≤
2·10⁵, so a 32-bit int suffices here. Contrast with OP 1.1, whose answer
reaches 19,999,900,000: **check the bound, do not reflexively widen — and
do not reflexively stay narrow.** The type follows from the arithmetic of
the answer, in both directions.

The committed fixtures pin each misreading with a case that fails *only*
that misreading:

| Fixture      | Input          | Expected | The misreading it kills              |
|--------------|----------------|----------|--------------------------------------|
| `plateau`    | [4, 4, 4, 4]   | 1        | ≥ instead of > (plateau-blind)       |
| `strict`     | [1, 1, 2, 3]   | 3        | counting the plateau as one run      |
| `reset`      | [1, 5, 2, 3, 4]| 3        | never resetting `cur` at a drop      |
| `increasing` | [1, 2, 3, 4, 5]| 5        | — (the happy path)                   |
| `decreasing` | [5, 4, 3, 2, 1]| 1        | — (every day breaks the run)         |

The `reset` fixture is the subtle one: a solver who increments on every
rise but never resets answers 4 (three rises, plus the first day), while
the true longest run is [2, 3, 4], length 3. The stress suite's boundary
list carries one more case with a story of its own — [9, 8, 1, 2, 3, 4],
where the answer is 4 and the *oracle's own first draft* answered 1,
because it forgot that the final run ends at the array's end, not at the
next run-start. The bug was caught before publication and the case is now
pinned; it is the harness doing its job on the harness (§1.5.7's
three-way check exists for exactly this).

### 1.6.4 The habit

The operational version of "model carefully," small enough to run on every
problem:

1. Restate the question in one sentence, with no nouns from the story.
2. Underline the load-bearing words ("consecutive", "strictly", "at most",
   "any valid", "modulo") and write down what each one forbids.
3. State the answer's shape — one integer? a reconstruction? any valid
   object? — because the shape decides how the judge compares.
4. Only then, choose data and algorithm.

Chapter 9 is the full course on this skill — three contest-hard problems
modeled from statement to solution. What §1.6 asks of you now is only that
the habit exists: on every problem in this book, the statement's words are
the spec, and your model is only as correct as your reading.

## 1.7 How a team plays

The format (§1.2) says three people, one machine, five hours. This section
is the first taste of the team curriculum (Chapters 17–19 build it out);
the point now is the division of labor that the single keyboard forces.

**The machine is a printer; the paper is the computer.** With one keyboard,
at most one person converts ideas into submissions at a time. The other two
are not idle — they are doing the work that does not need the keyboard:
reading new problems, modeling on paper, tracing examples, deriving test
cases, proving the greedy exchange, hunting the boundary case. A team that
treats the pen as scratch paper is a team with two idle members; a team
that treats the keyboard as the only place thinking happens is a team
typing in the dark.

**Roles, loosely held.** A workable default: one person drives the keyboard
for the team's current best candidate solution; one person reads and models
(§1.6's habit, at scale — two readers catch what one misses); one person
verifies — deriving edge cases, stress-checking ideas against small cases,
watching the clock. Roles rotate, especially when a problem needs everyone's
fresh eyes; the rotation itself is a Chapter 17 topic. What must not happen
is the default failure mode: all three around one screen, one voice, the
other two passive.

**Names and notes.** Give every problem a name ("the pairs problem", "the
streak") and keep a shared note — on paper — of what has been proven, what
has been tried, and what each verdict meant. The note is the team's memory
across five hours and across role rotations; without it, the team re-derives
its own dead ends.

**The five-hour arc.** The standard shape (Chapter 18 formalizes it): an
opening scan — every member reads a different slice of the problem set,
reports, and the team ranks by expected payoff; then easy problems solved
in parallel by independent pairs; then the middle of the pack, where the
modeling work (§1.5–1.6) earns the most; then an endgame with one rule
above all — *do not start anything you cannot finish*, and verify what is
working before the clock runs out.

**Submission discipline.** Read the verdict before you resubmit (§1.4.4).
A WA is a clue with a cause — reproduce it locally before changing code; a
TLE is an algorithm complaint — budget arithmetic (§1.4.2), not a faster
keyboard; a blind resubmit is a twenty-minute penalty purchase (§1.2). The
teams that finish top-of-region are not the fastest typists; they are the
teams that spend their penalty budget deliberately.

## 1.8 Chapter pitfalls checklist

The mistakes this chapter exists to prevent, each tied to something above:

1. **Solving before scanning.** Committing to problem one before every
   member has read every statement (§1.7's arc; Chapter 18).
2. **Modeling by vibes.** Skipping §1.6's word-level reading and coding the
   story's gist — the plateau-blind and reset-blind solvers are what that
   produces.
3. **Ignoring the constraints until TLE.** The budget arithmetic (§1.4.2,
   §1.5.2) takes thirty seconds and saves the hour you would have spent
   debugging a too-slow algorithm. Chapter 3 makes it a discipline.
4. **Narrow counters on combinatorial answers.** C(2·10⁵, 2) = 19,999,900,000
   does not fit 32 bits, and signed overflow is undefined behavior, not a
   wrapped number (§1.5.6). Widen when the combinatorics say so.
5. **Trusting the samples.** Samples show the happy path; the judge's data
   includes the maximum, the boundary, and the degenerate (§1.4.3,
   §1.5.7). Hand-build the cases the samples skip.
6. **Two people on one keyboard.** With one machine, the pen and the second
   reader are the other two members' jobs (§1.7).
7. **Blind resubmits.** Every wrong submission before the right one costs
   twenty penalty minutes (§1.2); the verdict is information, read it before
   you act on it.

## 1.9 Drills: predict, then run

Each drill is a prediction you should be able to make from the chapter
alone; every answer below was empirically reproduced before publication —
each is the verbatim output of a committed fixture or binary, and the
reproduce line says how.

**D1.** The tour example with X = 100 instead of 5 — same array
[3, 1, 4, 1, 5] — what does OP 1.1 print, and why?
**Answer:** `10`. The largest possible pair sum is 4 + 5 = 9 ≤ 100, so
every pair qualifies: C(5, 2) = 10 of 10. Reproduce:
`echo -e "5 100\n3 1 4 1 5" | ./build/op1_1_pairs`.

**D2.** The `exact` fixture — array [1, 5, 5], X = 6 — answers 2. Why not
3?
**Answer:** The two pairs (1,5) sum to exactly 6 = X, and ≤ counts
equality, so both count; the pair (5,5) sums to 10 > 6 and does not. 2 of
3. Reproduce: fixture `op1_1_pairs_exact` in
`code/ch01_the_landscape/tests/`.

**D3.** OP 1.2 on [4, 4, 4, 4] answers 1. Which word in the statement
forces that, and which one-word change to the code would answer 4?
**Answer:** **"strictly"** — 4 > 4 is false, so no run extends. Changing
`>` to `>=` would treat the plateau as one run and answer 4; the
`plateau` fixture exists to kill exactly that reading. Reproduce: fixture
`op1_2_warm_streak_plateau`.

**D4.** OP 1.2 on [1, 5, 2, 3, 4] answers 3. What would a solver who never
resets `cur` at a drop answer, and why is that wrong?
**Answer:** 4 — three rises (1→5, 2→3, 3→4) plus the first day, counting
every rise as one run. But the drop 5→2 breaks the run (§1.6.3): the true
longest run is [2, 3, 4], length 3. Reproduce: fixture
`op1_2_warm_streak_reset`.

**D5.** The maximum fixture — n = 200,000, every value 1, X = 2 — answers
19999900000. Why can that answer not live in a 32-bit `int`, and what is
the exact ceiling it exceeds?
**Answer:** Every pair sums to exactly 2 = X, so all C(200000, 2) =
200000·199999/2 = 19,999,900,000 pairs count. A 32-bit int tops out at
2,147,483,647 — the true answer is more than nine times the ceiling — and
C++ signed overflow is undefined behavior, so the counter must be
`long long`. Reproduce: fixture `op1_1_pairs_max`.

## 1.10 Where this chapter leads

The loop — read, model, budget, implement, test, submit — is the book's
spine, and this chapter walked it once at tour speed. Every chapter that
follows deepens one stage of it:

- **Chapter 2** takes *implement*: the C++ toolkit, the compile command,
  the integer types and the accountant's overflow rule (§1.5.6's trap,
  generalized), fast I/O, undefined behavior with real sanitizer output,
  and the two-pass test harness this chapter already ran.
- **Chapter 3** takes *budget*: the complexity ladder, the exact maximum n
  each tier supports, time and memory limits read as setter intent, and the
  commit-or-abandon decision under the contest clock. Its thesis —
  *constraints are statements about algorithms* — is §1.4.2's arithmetic,
  made precise.
- **Chapters 4–8** are the algorithm vocabulary the budget buys:
  mathematics, sorting and binary search (the two-pointer scan of §1.5 is
  its first relative), data structures, graphs, dynamic programming.
- **Chapter 9** takes *model*: the full course on §1.6's habit, with
  three contest-hard problems translated from story to structure.
- **Chapters 10–12** take the middle stages: the recurring solution
  patterns, the greedy proofs, the string algorithms.
- **Chapters 13–16** are the advanced toolkit: dynamic range queries,
  advanced graphs, specialized techniques, exact geometry.
- **Chapters 17–19** take *team*: the dynamics of three people and one
  machine, the five-hour strategy, and implementation under pressure —
  §1.7's first taste, built out.
- **Chapters 20–22** take the after: the practice habit, mock contests and
  training plans, and the road beyond this book.

One habit from this chapter is worth more than the map: before writing any
code — in this book, in any archive, in any contest — spend the thirty
seconds on the budget arithmetic (§1.4.2) and the word-reading (§1.6.4).
They cost nothing, they catch the two most expensive mistakes in the sport
(a too-slow algorithm chosen late; a misread spec shipped), and they work
even when you are wrong, because a wrong estimate made in thirty seconds
costs thirty seconds to discover.

The first chapter ends where the book begins: with a problem statement, a
pen, and one keyboard. Chapter 2 hands you the language.

*End of chapter. Code: `code/ch01_the_landscape/` — 2 programs (both
original problems), 13 hand-derived fixtures, 26/26 checks passing under
`./run_tests.sh` (each fixture run twice: plain `-O2` + ASan/UBSan), zero
warnings under `-Wall -Wextra`, 2 stress scripts (seed 101010 × 100
iterations per problem plus eight committed boundary cases per problem; seed
101111 × 3 rounds at the stated maximum scale, slowest max-scale run
0.016 s) cross-checking every answer against oracles that share no code
with the solutions — a literal O(n²) double loop plus a
sort-plus-binary-search count for OP 1.1, run-start gap arithmetic for
OP 1.2. Verification notes, honestly recorded: the two-pointer trace of
§1.5.5 was checked by simulating the committed loop in Python before
publication; the `streak_gaps` oracle's first draft dropped the final
run's gap (answering 1 where 4 was due on [9, 8, 1, 2, 3, 4]) and was
caught in review before any fixture ran, with the case now pinned in the
stress boundary list; a latent NameError in `make_fixtures.py` (a variable
defined only on the fixture-rewrite path) was caught in review before the
first run. All thirteen fixture expectations are hand-derived in
`tests/make_fixtures.py` and cross-checked against `tests/oracles.py`
before the programs are trusted.*
