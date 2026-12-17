# Chapter 18 · Contest Strategy & Time Management

> The thesis of the chapter, the one sentence to memorize: **the clock is
> the only resource the score cannot see you spend — so budget it in
> minutes, checkpoint it hourly, and let the arithmetic of cheap-first
> decide what you attempt.**

Chapter 17 gave the team its procedure: roles, names, notes, two lanes,
and a priced view of every submission. This chapter spends that procedure
on the second half of Part V's problem — the clock. Chapter 17 §17.5.4
computed the fact this chapter is built on: the judge charges nothing for
time spent on unsolved problems. The score sees solves; the clock sees
everything else. A team that does not price the clock pays for every
minute of it twice — once in attention, and once in the solves that
attention never reached.

Like Chapters 1, 2, 3, and 17, this chapter cites no external problems —
same design, same reason: the skill is spending, not solving, and a cited
problem would be a solo artifact. So the chapter carries one original
problem, written for this book, that is the arithmetic anchor of its
pacing section: **the pacing plan** (§18.4) — given estimated solve costs
and the remaining time, decide which problems the team attempts, in what
order, with a proof that the decision is optimal. The harness is the
book's usual one: one program, six hand-derived fixtures cross-checked
against independent oracles (one binary-search mechanism for the output,
one exhaustive-enumeration mechanism for the optimality claim itself),
**12/12 checks passing** under `./run_tests.sh` (each fixture twice —
plain `-O2` and ASan/UBSan), two stress suites (seed 181818 × 100 random
instances plus six committed boundary cases; seed 181919 × 3 rounds at
the stated maximum of 26 problems, slowest max-scale run 0.002 s), and
zero compiler warnings under `-Wall -Wextra`. Every quoted output below
is a verbatim capture of committed fixture output.

## 18.1 The clock — the resource the scoreboard cannot see

Three hundred minutes, one keyboard, one submission stream (Chapter 17
§17.1's arithmetic, now looked at from the time side). Of the 300, plan
for the following spends:

| Spend                    | Typical share | What it buys                          |
| ------------------------ | ------------- | ------------------------------------- |
| Opening scan             | ~15 min       | the map: every problem named, ranked  |
| Solves (model + type)    | ~200 min      | the solves — the only score           |
| Debugging                | ~60 min       | WAs converted into ACs                |
| Reserve                  | ~25 min       | the endgame: protection, last shots   |

The table is a budget, not a prophecy — but a team without one discovers
the real spends only at minute 280, and the reserve column is where that
discovery goes to die. The structural fact to internalize now: **of the
300 minutes, the score converts only the solve minutes.** Scan minutes
convert indirectly (they find the solves); debugging minutes convert
conditionally (only when a diagnosis lands); reserve minutes convert
whenever the team needs them. Every strategy below exists to move
minutes from the columns that do not convert into the column that does.

One consequence deserves its own sentence, because Chapters 17–19 all
rest on it: the clock is *private*. The scoreboard shows solves,
submissions, and standings — never where your 300 minutes went. A team
that watches only the scoreboard is driving with the hood up. The
verifier's clock reports (§17.2) are the team's only instrument panel,
and this chapter is the manual for reading them.

## 18.2 The opening scan — read everything, rank everything

The first fifteen minutes are spent the same way every contest, and the
way is a procedure, not a mood:

1. **Read every statement** — all of them, in order, without solving any.
   Reading is cheap on paper (§17.4's modeling lane) and the scan is the
   one place where reading *everything* beats reading *promisingly*: the
   easy problem that pays is usually hiding behind a statement that looks
   hard.
2. **Name every problem** (§17.3's naming discipline): "the warehouse
   one", "the tree DP", "the geometry one". Names are the scan's lasting
   artifact — every later reference costs ten seconds instead of a
   re-read.
3. **Rank by payoff, not by comfort.** Each problem gets two estimates,
   written down: *difficulty* (how long the model will take, §18.3's
   smell test) and *payoff* (what solving it is worth — for ICPC, every
   solve is worth one solve; the differentiation is in difficulty, so
   the ranking is effectively by estimated cost, cheapest first).
4. **Pick the first target as the cheapest plausible solve** — and say
   the pick out loud, with the reason: "B first — it's the counting one,
   ten minutes of model, then fifteen of typing." A named pick with a
   stated cost is a checkpoint the team can be held to (§18.5); a
   drifted pick is how minute 60 arrives with nothing solved.

The scan's failure mode is the one Chapter 17 §17.6 named for hour 1:
confidence skips the scan, and the team commits to the first problem
that looks *fun* instead of the first that pays. The scan is the
antidote, and it is affordable precisely when the team feels fast —
which is hour 1.

The scan also produces the ranking the pacing plan consumes (§18.4):
by its end, the team has n problems with difficulty estimates and a
target order. That is the input to the chapter's one program.

## 18.3 Difficulty estimation — the two-minute smell test

Estimates are only as good as the procedure that makes them, and the
procedure is a two-minute smell test run *on paper* before any keyboard
time is spent:

- **Minute 0–1: restate.** Say the question in one sentence with no
  story nouns in it (§17.2's algorithm-lead discipline). If the team
  cannot restate it in two minutes, the statement is not understood —
  and a problem that is not understood is not "medium difficulty", it is
  unpriced.
- **Minute 1–2: name the structure.** Which family does it smell like —
  greedy, DP, graphs, geometry, strings, constructive? Name the family,
  then name the *specific* tool inside it ("it's a DP, and the state is
  the last two rows"). A family without a tool is a guess; a family with
  a tool is a model.
- **Then price it.** The estimate is model minutes + typing minutes +
  a debugging reserve (Chapter 3 §3.6's bands, applied to the clock:
  a price with a 2× margin is FITS-quality confidence; a price that
  lands within 2× of the remaining clock is TIGHT — proceed, but the
  stuck protocol's triggers are armed).

The smell test's real product is the *decision to price or to pass*:
if two minutes produce neither a restatement nor a family, the problem
is parked as **unpriced** — noted, named, and released — rather than
absorbed as an unbounded cost. An unpriced problem is the pacing plan's
worst enemy: it has no cost, so the arithmetic cannot see it, so it
consumes whatever the team gives it.

Two calibration facts, from the teams that do this well: estimates run
*low* (the model is never quite as clean as the paper says), and the
error is asymmetric in its cost — a problem estimated at 20 that takes
40 costs the team 20 minutes of *other* problems' solves. So when in
doubt, price the upper band. The pacing plan (§18.4) is then honest
about the budget, because its input is the team's best estimate, priced
with the doubt included.

## 18.4 The pacing plan — the chapter's arithmetic

§18.2's scan produces estimates; this section turns them into a plan —
and proves the plan is the best plan. This is the chapter's one original
problem, and every number below is captured from committed fixture
output.

### 18.4.1 The rule

The setting, stated as the contest experience is: at some checkpoint,
the team has **n unsolved problems**, each with an estimated solve cost
in minutes, and **T minutes remaining** on the clock. Which problems
should the team attempt, and in what order?

The answer is the cheapest-first greedy, and it is provably optimal for
the objective that matters:

> **Sort the problems by estimated cost, ascending. Take the longest
> prefix whose cumulative cost fits in T; that prefix is the attempt
> plan, in that order.**

Why it is optimal — the exchange argument, in the style of Chapter 11's
greedy proofs: any plan that attempts k problems spends at least the sum
of the k cheapest costs (costs are positive, so adding problems only
adds cost). If the k cheapest already exceed T, *no* k problems fit —
so the maximum number of attempts is exactly the length of the greedy
prefix. And within the prefix, cheapest-first is the order that keeps
every intermediate checkpoint alive: if a later problem finishes early,
the slack is already banked; if the team must abandon mid-plan, the
abandoned problem is the most expensive one — the one the arithmetic
predicted would be hardest.

The objective deserves one honest caveat: maximizing *attempts* is not
maximizing *expected solves* — a problem with a 90% model-confidence is
worth more than one with a 30% guess, and pure cost-sorting is
confidence-blind. The plan is the skeleton; the team's confidence
adjusts it (§18.5's stuck protocol is where the adjustment lives). What
the arithmetic gives, unadjustably, is the bound: **no ordering can
attempt more problems than the cheapest-first prefix does.**

### 18.4.2 The statement

> **OP 18.1 — The pacing plan** 🟢 (original problem written for this
> book). Tested program: `code/ch18_contest_strategy/op18_1_pacing.cpp`.

**Definition.** Given n unsolved problems (each a letter A–Z and an
estimated solve cost in minutes) and the remaining time T, output the
cheapest-first attempt plan: one line per problem in plan order — the
letter, the cost, the cumulative cost so far, and `ATTEMPT` if the
cumulative fits in T or `SKIP` if it does not — then the number of
problems attempted and the slack (T minus the cumulative cost of the
last attempted problem).

**Input.** First line: n and T (1 ≤ n ≤ 26; 0 ≤ T ≤ 300). Then n lines
`X C`: the problem's letter and its estimated cost (1 ≤ C ≤ 300).

**Output.** n lines `X C cum V` in plan order (V = `ATTEMPT` or
`SKIP`), then `plan: k` and `slack: s`.

**Worked example** (fixture `op18_1_pacing_example`) — the checkpoint
arithmetic at minute 200 of a contest: five unsolved problems, 100
minutes left.

```text
5 100
B 40
A 30
C 90
D 20
E 60
```

→ captured output:

```text
D 20 20 ATTEMPT
A 30 50 ATTEMPT
B 40 90 ATTEMPT
E 60 150 SKIP
C 90 240 SKIP
plan: 3
slack: 10
```

Read it as the team reads it: sorted by cost, D (20), A (30), B (40),
E (60), C (90). The cumulative column is the checkpoint arithmetic —
after D and A, 50 minutes gone; after B, 90; E would need 150, over the
clock, so it is skipped, and C (240) with it. The plan attempts three
problems in cheapest-first order, with 10 minutes of slack. Note what
the plan does *not* say: it does not say E and C are unworth — it says
they do not fit, and the slack is the team's reserve to spend on a
diagnosis or a re-estimate (§18.5).

### 18.4.3 The implementation — sort, sweep, decide

The whole program is a sort and one linear sweep:

```cpp
    // sort by cost; ties by input index — the pair makes it automatic
    sort(order.begin(), order.end());
    int cum = 0, last = 0, plan = 0;  // max cum = 7,800 (header bound)
    for (int i = 0; i < n; i++) {
        int c = order[i].first;
        cum += c;
        bool attempt = (cum <= T);    // equality counts (Ch. 3 §3.2 habit)
        if (attempt) {
            plan++;
            last = cum;
        }
        cout << id[order[i].second] << ' ' << c << ' ' << cum
             << (attempt ? " ATTEMPT" : " SKIP") << '\n';
    }
```

Three details carry the rules. **The pair `(cost, index)`** breaks cost
ties by input order automatically — no comparator, no second sort, and
the plan is deterministic (the `ties` fixture pins it: three problems at
cost 10 and T = 20 attempt A and B, skip C). **Equality counts**:
`cum <= T`, because a plan that lands exactly on the clock is a plan
that fits — the `exact_fit` fixture pins the boundary (cum 60 == T 60,
ATTEMPT, slack 0), the same equality rule Chapter 3 §3.2 established
for the fits ladder. And **the SKIP lines stay in the output**: the plan
shows the whole ranking, not just the attempted prefix, because the
skipped problems are the parked queue (§18.5) — visible, priced, and
ready to re-enter if an estimate changes.

The bound check, in the house style (Chapter 1 §1.6.3): the largest
cumulative cost is 26 × 300 = 7,800 and T ≤ 300, so every quantity
lives in `int` with more than three orders of magnitude of margin —
where OP 1.1's maximum (19,999,900,000) required `long long` and OP
17.1's bound (6,280) licensed `int` while the program widened anyway
for reuse. Three chapters, three answers, one rule: **the type follows
from the arithmetic, and the arithmetic is checked, not guessed.**

### 18.4.4 Optimality, verified — and what slack is for

The greedy's optimality is not asked to be believed; the harness checks
it two ways. For every random instance in the stress suite (n ≤ 12),
the oracle **enumerates every subset** and confirms no subset of size
k+1 fits when the plan attempts k — the exhaustive check of §18.4.1's
bound, run 100 times per seed. For the max fixture (n = 26, too big to
enumerate), the check is the **exchange bound** itself: the plan's k
must satisfy sum(k cheapest) ≤ T < sum(k+1 cheapest) — cheap, exact,
and the same inequality the proof uses.

And the max fixture is worth its own paragraph, because it is the
triangular-number boundary in contest clothing: 26 problems with costs
1 through 26 and T = 300. The cumulative after k problems is
k(k+1)/2; k = 24 gives exactly 300 — the equality boundary again,
ATTEMPT — while k = 25 gives 325, over the clock. **Plan: 24, slack:
0.** A five-hour contest spent on 26 one-minute-to-26-minute problems
attempts 24 of them, to the minute. That is the arithmetic of "the
cheapest things first" at its cleanest.

Slack deserves its own sentence of definition, because the fixtures
draw the distinction precisely: slack is **unspent time**, not unspent
ambition. `nothing_fits` (T = 0) reports slack 0 — the clock is gone;
`one_over` (one problem costing 6, T = 5) reports slack 5 — the full
clock, because nothing was consumed. Slack is the reserve the plan did
not commit: it is what §18.5's stuck protocol spends on diagnoses, and
what §17.6's hour-5 resolve protects.

## 18.5 The stuck protocol — when to pivot, who pivots, how to park

The pacing plan is computed once, at a checkpoint; the clock does not
obey it. Estimates are low (§18.3), models are wrong, and a problem
that "should be 20" is at minute 35 with two WAs. This section is the
formal rule for that situation — the stuck protocol that Chapter 17
§17.5.4's invisible price demanded: unsolved time costs the score
nothing, so the protocol's job is to stop paying it.

**The trigger — a number, not a feeling.** Each attempted problem
carries its estimate (the plan's cost column) and a **stuck budget:
2× the estimate, capped at 30 minutes** — Chapter 3 §3.6's 2× band,
applied to the clock. At 2× the estimate with no AC, the problem's
model is *falsified by evidence*: either the model is wrong, or the
estimate was wrong, and continuing blind pays the invisible price
again. The trigger fires on the number: "B was priced 20, it is at 40,
two WAs — the budget is spent."

**Who pivots — the verifier calls it.** The algorithm lead owns the
model and is structurally the most invested in it (sunk-cost is a
team-wide disease, and the lead has the most symptoms); the verifier,
whose job is evidence not attachment (§17.2), makes the call: "B is at
its budget, park it." The keyboarder executes the pivot without
relitigating it (§17.2) — a pivot decided by volume is a pivot
postponed.

**How to park — the note, in one line.** Parking writes §17.3's note
item 3 in one line: what was tried, the last verdict, the suspect.
"B: 2 WAs, both TLE on the large case, O(n²) inner loop suspect —
revisit with the pricing from the scan." A parked problem is not a
lost problem: it re-enters the plan when (a) its estimate is revised,
(b) a teammate's parallel exploration produces the missing insight, or
(c) the clock forces triage (§18.7's hour 4) and the re-estimate says
it is now the cheapest fit. Parking with a note is the difference
between a queue and a graveyard.

**The pivot itself** takes the next ATTEMPT from the plan — and here
the pacing plan earns its keep: the team is not wandering, it is
executing a ranked order with a stated reason for every skip. If the
plan's prefix is exhausted (everything left is SKIP), the team falls
back to the parked queue re-priced by confidence, which is the one
place judgment overrides arithmetic — with the caveat of §18.4.1: the
arithmetic bound still holds, so overriding it must be a *deliberate*
trade (a 90%-confidence 40-minute model beats a 30%-confidence
15-minute guess) and never a drift.

The protocol's summary, for the note sheet's header: **price it,
attempt it, at 2× or 30 minutes park it with a line, pivot to the
plan's next, re-price the queue at every checkpoint.** Four sentences,
one per decision the protocol owns.

## 18.6 Debugging efficiently — the verdict is data

§18.5 parks problems whose models are falsified; this section is for
the other failure: a model that is right and a program that is wrong —
the WA or RE that stands between a typed solution and its AC. Debugging
is where the reserve column (§18.1) goes, and it has a discipline that
turns it from wandering into search.

**Binary-search debugging.** A wrong program is a monotone function of
its input in one specific sense: if it fails on n = 1000, the bug is
present at n = 1000 — but "present" is not "located". The technique is
bisection on the *artifact*: halve the input (the small case that still
fails), halve the program (comment out the second half of the solve,
or print intermediate state at the midpoint), and repeat. Each
iteration costs one run and halves the suspect region; a 300-line
program is located in under ten runs. The prerequisite is the harness
discipline of Chapters 1–3 — a brute force to check against — because
bisection needs a *correct oracle* at every step, and the team's own
brute force is the one it controls.

**Minimal reproducers.** Every debugging session ends with one: the
smallest input that still shows the bug, written down (the note's item
3, again). A minimal reproducer is worth three paragraphs of
description, because it converts "B is wrong" into "B is wrong on n =
2 with two equal elements" — a sentence that names the suspect (the
tie-handling code) and gives the fix a target. The reproducer is also
the fix's test: after the change, it must pass, and it must be added to
the team's edge-case list (§19's subject) so the same bug cannot
return silently.

**Reading the test data.** A WA is a message, if it is read. The
discipline, in order: (1) reproduce the failure locally on the
smallest case that shows it — never debug against the judge's
black box; (2) compare the program's output to the brute force's on
that case, and find the *first* differing position — the first
difference is the bug's fingerprint, and everything after it is
contamination; (3) state the hypothesis in one sentence before
changing code ("the loop bound excludes the last element") — a change
without a hypothesis is a resubmit gamble, and §17.5.4 priced those at
twenty minutes each. The verdict history the verifier keeps (§17.2)
feeds this directly: "three WAs, the last one shifted by one" is a
sentence with a hypothesis already inside it.

The section's contract with §18.5: debugging that follows this
discipline converts reserve minutes into ACs at a measurable rate, and
the stuck budget's 30-minute cap is generous *because* the discipline
makes 30 minutes enough — a team that bisections and writes
reproducers does not need a fourth hour on one problem.

## 18.7 Checkpoints across the five hours — the plan, timed

The pacing plan is computed at checkpoints, and the checkpoints are
fixed — the schedule the team commits to at minute 0, written on the
note sheet (§17.3's item 4):

| Minute | Checkpoint        | The question the checkpoint asks                       |
| ------ | ----------------- | ------------------------------------------------------ |
| 15     | scan done         | every problem named, ranked, first target picked?      |
| 60     | first AC          | at least one solve shipped? the team's momentum is live? |
| 120    | re-plan           | re-run the pacing plan: re-price the queue, re-pick    |
| 180    | half-clock audit  | solve count vs. expectation; stuck budget spent?       |
| 240    | triage            | hour 4 (§17.6): protect what works, spend on the best marginal solve |
| 270    | resolve           | nothing started that cannot be finished (§17.6)        |
| 300    | end               | verify the ACs; no new submissions in the last minutes |

The checkpoint's power is that it is **scheduled conflict**: the
disagreements §17.6 named for hours 2–3 get a standing appointment
instead of erupting mid-solve. At minute 120 the team re-runs the
pacing plan on revised estimates — the plan's input changed (some
problems solved, some parked, some re-priced), so the plan changes
with it, and the change is made by arithmetic in front of everyone
rather than by drift in private. The minute-180 audit is the stuck
protocol's roll call: every attempted problem's budget status, every
park's note, every re-entry decision — twenty minutes, numbers only.

And the checkpoint schedule is itself a pacing plan: the minutes are
costs, the questions are the cumulative checks, and the reserve
(§18.1's 25 minutes) is what remains when the team follows the
schedule — which is why the schedule ends at 270 with resolve, not at
300 with a gamble. The last half hour belongs to the ACs that exist.

## 18.8 Chapter pitfalls checklist

The mistakes this chapter exists to prevent, each tied to something
above:

1. **No scan, no ranking.** Minute 60 arrives with the team deep in the
   first problem that looked fun (§18.2).
2. **Unpriced problems.** A problem absorbed without a cost estimate
   consumes whatever the team gives it — the arithmetic cannot see it
   (§18.3).
3. **Estimates without doubt.** Pricing the low band and acting like
   it is the high band; the asymmetry costs other solves (§18.3).
4. **Sticking past the budget.** Continuing a falsified model because
   the model's author is attached — the trigger is a number, and the
   caller is the verifier (§18.5).
5. **Parking without a note.** The parked problem re-derives its own
   dead end at the re-plan, or dies unrevivable (§18.5).
6. **Debugging the black box.** Waits for judge verdicts instead of
   reproducing locally; every cycle costs a submission and the
   hypothesis never forms (§18.6).
7. **Changes without hypotheses.** The resubmit gamble — twenty
   penalty minutes plus clock, donated to nobody (§18.6, §17.5.4).
8. **Checkpoints as suggestions.** The re-plan at minute 120 happens
   "when there's time" — there is never time, and the drift is the
   schedule (§18.7).

## 18.9 Drills: predict, then run

Each drill is a prediction you should be able to make from the chapter
alone; every answer below was empirically reproduced before publication
— each is the verbatim output of a committed fixture or binary, and the
reproduce line says how.

**D1.** At minute 200: five unsolved problems — B 40, A 30, C 90, D 20,
E 60 — and 100 minutes left. What is the plan?
**Answer:** sorted by cost: D 20, A 30, B 40, E 60, C 90. Cumulative:
20, 50, 90, 150, 240 — ATTEMPT through B (cum 90 ≤ 100), SKIP from E
(150 > 100). `plan: 3`, `slack: 10`. Reproduce: fixture
`op18_1_pacing_example`.

**D2.** Three problems cost 30, 20, 10 and T = 60. The last attempt
lands exactly on the clock. ATTEMPT or SKIP — and what is the slack?
**Answer:** ATTEMPT, all three; `slack: 0`. Equality counts: a plan
that lands exactly on the clock fits (the Chapter 3 §3.2 rule), and
slack is unspent *time* — there is none. Reproduce: fixture
`op18_1_pacing_exact_fit`.

**D3.** Two problems cost 5 and 7 with T = 0. What are the plan and
the slack? Now one problem costs 6 with T = 5. What are they?
**Answer:** first: both SKIP, `plan: 0`, `slack: 0` — the clock is
gone. Second: SKIP, `plan: 0`, `slack: 5` — the full clock, because
nothing was consumed. Slack is unspent time, and the two cases differ
in whether any time existed to spend. Reproduce: fixtures
`op18_1_pacing_nothing_fits` and `op18_1_pacing_one_over`.

**D4.** Three problems all cost 10 (input order A, B, C) and T = 20.
Which are attempted?
**Answer:** A and B — cost ties break by input order, so the plan is
deterministic: A (cum 10, ATTEMPT), B (cum 20 == T, ATTEMPT), C (cum
30, SKIP). `plan: 2`, `slack: 0`. Reproduce: fixture
`op18_1_pacing_ties`.

**D5.** At the constraint maximum: 26 problems with costs 1 through 26
(in order), T = 300. How many are attempted, and why is that optimal?
**Answer:** 24 — the cumulative after k problems is the triangular
number k(k+1)/2; k = 24 gives exactly 300 == T (ATTEMPT), k = 25 gives
325 > T (SKIP). Optimal by the exchange bound: any 25 problems cost at
least the 25 cheapest, 325 > 300, so no 25-set fits. `plan: 24`,
`slack: 0`. Reproduce: fixture `op18_1_pacing_max` (the exhaustive
optimality check runs at n ≤ 12 in the stress suite; at n = 26 the
exchange bound carries the weight).

## 18.10 Where this chapter leads

This chapter gave the team its clock: the scan and the ranking
(§18.2), the smell test that prices problems (§18.3), the pacing plan
with its optimality proof (§18.4), the stuck protocol that formalizes
Chapter 17's invisible price (§18.5), the debugging discipline that
makes the reserve affordable (§18.6), and the checkpoint schedule that
keeps all of it honest for five hours (§18.7). The chapter that follows
takes the keyboard half of Part V:

- **Chapter 19** — Implementation Under Pressure: robust code written
  fast (named constants, edge-case lists), assertions and self-checks
  during the contest, systematic testing (samples, then the edge cases
  the verifier derives), the common killers (WA from overflow, TLE from
  I/O, RE from bounds), and the final-submission discipline that
  protects an AC. The pacing plan decides *what* to attempt; Chapter 19
  decides how the attempt ships without breaking what already works.
- **Chapter 17 stays load-bearing**: the penalty budget (§17.5) prices
  the resubmits this chapter's stuck protocol avoids, and the two lanes
  (§17.4) are what the modeling lane executes while the typing lane
  spends the pacing plan's minutes.

The habit this chapter asks of you is small and numerical: **price every
problem you attempt, and write the price on the note sheet.** At the
next practice, run the two-minute smell test on one problem you have
not solved, write down model + typing + reserve minutes, and at the
next checkpoint re-run the pacing arithmetic on your remaining
problems. The plan is cheap on a Tuesday; at minute 240 of a five-hour
contest it is the difference between a team that finishes its solves
and a team that finishes its problems.

*End of chapter. Code: `code/ch18_contest_strategy/` — 1 program (the
original problem), 6 hand-derived fixtures, 12/12 checks passing under
`./run_tests.sh` (each fixture run twice: plain `-O2` + ASan/UBSan),
zero warnings under `-Wall -Wextra`, 2 stress scripts (seed 181818 ×
100 random instances plus six committed boundary cases — T = 0, a
single over-cost problem, the equality tail, all-ties, a single
problem, a cost above T — with the plan output AND the exhaustive
optimality checked every iteration; seed 181919 × 3 rounds × 3 cases at
the stated maximum of n = 26, slowest max-scale run 0.002 s)
cross-checking every answer against oracles that share no code with the
solution — one binary-search prefix mechanism for the plan output, one
subset-enumeration mechanism for the optimality bound, and the exchange
bound for the n = 26 cases. Verification notes, honestly recorded:
every fixture expectation is hand-derived in `tests/make_fixtures.py`
(the derivations are written out next to each value) and cross-checked
against `tests/oracles.py` before the program is trusted; the worked
example of §18.4.2 and all five drill answers are verbatim captures of
committed fixture output.*
