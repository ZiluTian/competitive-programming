# Chapter 20 · Building a Practice Habit

> The thesis of the chapter, the one sentence to memorize: **skill is
> not accumulated by solving problems — it is accumulated by repeating
> what you struggled with, on a schedule, until the struggle
> disappears.**

Chapters 1–19 built the craft and the contest machine. Part VI asks the
question that decides whether either survives the semester: what happens
*between* contests? A team that practices randomly accumulates solved
problems; a team that practices on a system accumulates skill — and the
difference is not effort, it is structure. This chapter is the structure:
how to choose what to practice (§20.2), how to run a practice session so
the learning sticks (§20.3), how to schedule the repetitions (§20.4 —
the chapter's arithmetic anchor), what to write down (§20.5), why
upsolving beats grinding (§20.6), and what each rating band means on the
way up (§20.7). Chapter 21 turns the habit into a training plan; Chapter
22 points past the book.

Like Chapters 1, 2, 3, 17, 18, and 19, this chapter cites no external
problems — same design, same reason: the skill is the routine, and a
cited problem would be a solo artifact. So the chapter carries one
original problem, written for this book, that is the arithmetic anchor
of its spaced-repetition section: **the review scheduler** (§20.4) — a
program that turns a practice log into today's review queue, on the
book's interval schedule. The harness is the book's usual one: one
program, six hand-derived fixtures cross-checked against a two-pass
oracle (graduation scan, then list-based replay — no shared code with
the C++'s single incremental pass), **12/12 checks passing** under
`./run_tests.sh` (each fixture twice — plain `-O2` and ASan/UBSan), two
stress suites (seed 202020 × 100 random legal logs plus seven committed
boundary cases; seed 202121 × 3 rounds at the stated maximum of 300 log
entries, slowest max-scale run 0.002 s), and zero compiler warnings
under `-Wall -Wextra`. Every quoted output below is a verbatim capture
of committed fixture output.

## 20.1 Why habits beat motivation — the durability argument

Motivation is a mood: it arrives with results (an AC, a rank, a compliment)
and leaves with the next bad contest. A five-month preparation cannot be
built on a mood, because the mood's correlation with effort is exactly
zero on the days it is absent. Habits are the alternative, and the
argument for them is the same arithmetic argument Chapter 17 made about
the keyboard: **what is scheduled survives; what depends on feeling does
not.**

The book you are reading is itself the argument, at chapter scale. Every
chapter runs the same loop — read the goal, *predict* the answer, *run*
the code, *verify* the prediction — and every worked example, drill, and
fixture in this book was empirically reproduced before publication, not
remembered as believed. That predict-run-verify loop is the micro-form of
the practice habit; the weekly schedule of §20.4 is its macro-form. A
team that internalizes the loop does not need to feel prepared to practice
well, because the practice is infrastructure: it happens on Tuesday
whether or not Tuesday feels productive.

Three consequences, each a section of this chapter:

1. **The choice is structural, not motivational** — what you practice is
   decided by your band and the growth rule (§20.2), not by what you feel
   like practicing (§20.6 shows why the feeling is usually wrong).
2. **The session is a procedure, not a mood** — attempt, struggle,
   editorial, reimplement (§20.3): four steps with thresholds, so a
   session has a shape even on a bad day.
3. **The repetition is scheduled, not remembered** — the review queue is
   computed (§20.4), because "I'll revisit that technique sometime" is
   the sentence with which forgotten techniques are born.

## 20.2 Choosing problems by rating band — the growth zone

Every problem archive is implicitly banded: each problem has a difficulty
that a population of solvers reveals, and your own history reveals which
bands you solve. The choice rule this book uses is a solve-rate rule,
stated as a heuristic (it is advice, not a measurement):

- **Your band** is the set of problems you solve 60–80% of the time —
  hard enough to require real work, easy enough to finish.
- **The growth band** is the next tier up: problems you solve 20–50% of
  the time. This is where practice pays, because every attempt is at the
  edge of your current ability — the friction *is* the curriculum.
- **Grinding below your band** (solving 95%+) feels good and teaches
  little: it reinforces what already exists. It is rest, disguised as
  work — and rest is legitimate, just not to be mistaken for training.
- **Flailing far above your band** (solving <5%) is the same error in
  the other direction: the gap is too wide for the attempt to teach, and
  the session ends in editorial-reading, which §20.3 explains is the
  *last* step, not the first.

The band arithmetic has one more use: it is the input to the session
budget. A practice session chooses problems from the growth band, with
your band as the warm-up and the problem below-last-solved as the
fallback when the growth band is flailing (§20.3's struggle threshold is
what keeps "flailing" from becoming the whole session).

Two honest caveats. **Bands are population-relative** — a problem's
difficulty moves with the solver population, and your personal solve
rates are the only ones that matter for *your* choice; archive ratings
are a starting estimate, your log is the measurement. And **the bands
overlap in technique space** — a "hard" problem can be easy for you if
it happens to be built from your strongest techniques, which is exactly
why the notebook of §20.5 (what techniques exist, where they are strong)
is what makes band choices smarter over time, not just the raw solve
rate.

## 20.3 The practice loop — attempt, struggle, editorial, reimplement

One practice problem runs a four-step loop, and the order is the whole
point:

**Step 1 — Attempt (timeboxed).** The problem from the growth band
(§20.2), read with the §18.2 scan discipline (restate, name the
structure) and attempted alone. The attempt is real: a solution is
written or a decision is made that it cannot be — no peeking, no
editorial, no hints. The attempt's product is not necessarily code; it
is *knowledge of where the wall is*.

**Step 2 — Struggle (thresholded).** If the attempt stalls, struggle —
but struggle is thresholded, not infinite. The book's threshold: the
§18.3 two-minute smell test, scaled to practice — if two minutes of
focused work produce neither a restatement nor a named structure, the
struggle becomes editorial-reading, because past that point the work is
no longer modeling, it is guessing. The threshold exists because
unthresholded struggle is the most expensive form of not-learning: hours
pass, the wall is felt, and nothing is added. (The stuck protocol's
2×-estimate trigger, §18.5, is the contest-time form of the same rule.)

**Step 3 — Editorial (for gaps, not answers).** The editorial is read
*after* the struggle, and its job is narrow: find what the attempt did
not know — the technique that was missing, the observation that was
missed, the model that was wrong. Reading the editorial first inverts
the learning: an answer read before the struggle is a answer memorized,
and memorized answers do not survive the next problem that needs them.
The editorial's output is a *note* (§20.5): the technique's name, the
key observation, and the one sentence that makes it click.

**Step 4 — Reimplement from scratch.** The step that makes the problem
yours: close the editorial, delete the attempt, and write the solution
again from the note alone. This is the loop's load-bearing wall, and it
is the step teams skip, because reimplementation is the only step that
feels like it is not working — it is the step that *is* working. A
problem reimplemented from scratch is a learned problem: the technique
has moved from recognized (editorial) to recalled (your hands). A
problem merely read is a remembered problem, and memory of editorials
has a half-life of about one week.

The loop's rhythm is the habit: every practice problem, every time, no
exceptions for "easy" ones (an easy problem's loop takes ten minutes and
still teaches the reimplementation discipline). The loop is also the
bridge to Chapter 21's mock contests: a mock is the same loop run against
a clock, and the post-mortem is the loop's step 3 run on the team's own
contest instead of an author's editorial.

## 20.4 Spaced repetition — the chapter's arithmetic

§20.3's loop learns a technique once. Forgetting is the default — a
technique learned today is half-remembered in a week unless it is
*repeated on a schedule*. This section is the schedule, and the chapter's
one original problem makes it executable. Every number below is captured
from committed fixture output or a verified reproduce command.

### 20.4.1 The rule — intervals, demotion, graduation

The book's schedule, committed as constants (the harness pins them):

- **Intervals: 1, 3, 7, 15, 31 days.** After a technique's first
  successful review, the next review is due 1 day after the *learn* day;
  after the first success, 3 days after *that* day; then 7, 15, 31 —
  each success re-anchors the schedule at its own day (a rolling
  schedule, not fixed calendar dates). The intervals roughly double each
  time: the schedule is Ebbinghaus-shaped, and the shape is the point —
  reviews get rarer exactly as the memory gets stronger.
- **Demotion:** a MISSED review resets the schedule — the interval
  index goes back to zero and the next review is due 1 day after the
  miss. A technique that is missed does not drift; it starts over. (This
  is the rule that makes the schedule honest: the queue is not a
  monument to intentions, it is a live model of what is actually
  remembered.)
- **Graduation:** five successful reviews graduate a technique — it
  leaves the queue. The full on-time span is 1+3+7+15+31 = **57 days**:
  a technique reviewed exactly on schedule is done after nearly two
  months. (Real spaced-repetition systems resurface graduated items
  quarterly; the book's program stops at graduation, and post-
  graduation events — including misses — are ignored. Graduation is
  absorbing.)

A technique is **due** today when its next-due day is today or earlier;
the **overdue** amount is today minus the due day. Today's review queue
is the due techniques, most overdue first, ties broken alphabetically —
the queue is the day's practice plan, and §20.1's "scheduled, not
remembered" is now literal: the plan is computed, not felt.

### 20.4.2 The statement

> **OP 20.1 — The review scheduler** 🟢 (original problem written for
> this book). Tested program:
> `code/ch20_practice_habit/op20_1_review_scheduler.cpp`.

**Definition.** Given the practice log — chronological, each line
`LETTER DAY EVENT`, days strictly increasing, LETTER a technique name
A–Z, EVENT one of `LEARN`, `REVIEW_OK`, `REVIEW_MISSED` — and today's
day number D, compute per-technique state under the §20.4.1 schedule,
then today's review queue.

**Input.** First line: m and D (0 ≤ m ≤ 300 entries; 0 ≤ D ≤ 10⁶).
Then m lines `X day EVENT` (0 ≤ day ≤ 10⁶). Each technique appears at
most once per day; its first event is always `LEARN`.

**Output.** One line per technique that appears in the log, alphabetical:
`X GRADUATED -`, or `X next:<d> overdue:<o>` if due (o = D − d), or
`X next:<d> overdue:-` if not yet due. Then `queue: k`, then k lines
`X <o>` — the due techniques, most overdue first, ties alphabetical.

**Worked example** (fixture `op20_1_review_scheduler_example`) — three
techniques, eight entries, today = day 20:

```text
8 20
A 1 LEARN
B 2 LEARN
A 5 REVIEW_OK
B 6 REVIEW_OK
C 7 LEARN
A 8 REVIEW_OK
B 9 REVIEW_OK
C 20 REVIEW_MISSED
```

→ captured output:

```text
A next:15 overdue:5
B next:16 overdue:4
C next:21 overdue:-
queue: 2
A 5
B 4
```

Read the trace line by line: A learned day 1, due day 2; its first
success on day 5 re-anchors at +3 → due 8; the second success on day 8
re-anchors at +7 → due 15. B mirrors A one day later → due 16. C
learned day 7 (due 8) and **missed** — the demotion rule resets it to
due 21, which is tomorrow, so C is not due today (`overdue:-`). The
queue holds the two due techniques, most overdue first: A (5 days),
then B (4).

### 20.4.3 The implementation — one pass, per-technique state

The log is chronological, so the program needs no sort: one sweep with
three 26-slot arrays — the same shape as Chapter 17's penalty log,
because the shape is right for logs:

```cpp
    // the book's schedule: 1, 3, 7, 15, 31 days (Ch. 20 §20.4.1)
    const int IV[5] = {1, 3, 7, 15, 31};
    int idx[26] = {};        // interval index = successful reviews done
    long long due[26] = {};  // next-due day (0 = never set; days >= 1
                             // after LEARN, so 0 is a safe sentinel)
    bool grad[26] = {};
```

and the event handling, where each rule is one branch:

```cpp
        if (grad[p]) continue;   // post-graduation events are ignored
        if (ev == "LEARN") {
            idx[p] = 0;
            due[p] = day + IV[0];          // first review: +1 day
        } else if (ev == "REVIEW_OK") {
            idx[p]++;
            if (idx[p] >= 5) {
                grad[p] = true;            // five successes: graduated
            } else {
                due[p] = day + IV[idx[p]]; // rolling: re-anchor at this day
            }
        } else { // REVIEW_MISSED: demote — the schedule starts over
            idx[p] = 0;
            due[p] = day + IV[0];
        }
```

Three details carry the rules. **The rolling re-anchor** — `due = day +
IV[idx]` uses the *event's* day, not the previous due day, so an early
or late review still advances the schedule from where it actually
happened. **Graduation is absorbing** — the `grad[p]` check is the
first line of the handler, so events after the fifth success (including
misses) change nothing; the `post_graduation` fixture pins exactly this
(a MISSED two days after graduation leaves the technique GRADUATED).
**The demotion is a reset, not a penalty** — a miss does not push the
due day back by an interval; it restarts the schedule at +1, which is
the honest model of a forgotten technique.

The queue's sort is the one place the program is more than a sweep: due
techniques are collected as `(-overdue, letter)` pairs and sorted
ascending — which sorts by overdue descending, ties by letter ascending,
in one comparison. The `due_tie` fixture pins both halves of that rule:
two techniques due exactly today (overdue 0 each) come out alphabetically.

### 20.4.4 The bound arithmetic — and why the queue is the product

The type decision, in the house style (Chapter 1 §1.6.3): next-due ≤
10⁶ + 31 and overdue ≤ D ≤ 10⁶, so every quantity lives in `int` with
roughly 2,000× margin to int32's max (2,147,483,647). Chapter 19's
constraint set needed int64 with 2.48% headroom; this one's bound
licenses `int` and the program stays in `int` — the rule cuts both ways,
and the header comment says which way this instance cuts.

The oracle does the same rule a different way, and the difference is
instructive: the C++ makes one incremental pass with counter state;
the oracle (`tests/oracles.py`) works in **two passes per technique** —
a graduation scan (count OKs since the last reset; five means graduated,
and the scan stops, because graduation is absorbing), then, only when
there is no graduation, a full replay keeping a *list* of review days
with next-due read off the list's length and last element. Decision-
then-replay with list state, versus one pass with counters — and the
stress suite checks both mechanisms against each other on 100 random
legal logs (seed 202020) plus seven boundary cases, and at scale on 3
rounds of 26-technique, 300-entry logs (seed 202121), slowest run
0.002 s.

But the program's real product is not the arithmetic — it is the last
four lines of output: **the queue is the day's practice plan.** §20.1's
third consequence, made concrete: the team does not ask "what should I
review today?" — the log answers, in minutes of overdue, in the order
the memory needs. The scheduler is the notebook's (§20.5) executive
branch: what is written down, scheduled, and computed instead of
remembered.

## 20.5 The notebook — the journal that makes repetition possible

Spaced repetition needs a record: the scheduler's input is a *log*, and
a log is only as good as what goes into it. The notebook is the team's
(or the individual's) persistent record, and it has four sections —
each one feeding a machinery this book already built:

**1. The technique index.** Every technique the team has learned, with
its one-sentence click (the §20.3 step-3 editorial output), the problems
where it appeared, and its review state (the scheduler's log). This is
the §17.3 note sheet's long-term twin: contest notes record what was
proven *during* a contest; the index records what exists *across*
contests. A technique with no index entry does not exist for planning
purposes — it exists only in the member who happened to learn it, which
is the single-person-knowledge failure §17.2 named.

**2. The struggle log.** The problems that stalled, *why* they stalled
(the wall, not the solution — §20.3 step 1's product), and what the
editorial added. This is the growth-band raw material (§20.2): the
wall is the curriculum, and the log is where walls are kept. A struggle
log entry reads "tree DP on paths — missed the rerooting trick;
editorial: the contribution of a subtree is independent of the parent"
— the wall, named, in one line.

**3. The reimplementation record.** Every §20.3 step-4 reimplemention:
the problem, the date, whether it was clean or needed peeking. This is
the honesty section — it is what keeps the loop honest, because a
reimplementation that needed peeking is a technique that is not yet
learned, and the scheduler (§20.4) gets its next review from exactly
this record.

**4. The contest post-mortems.** After every contest (practice or real):
the §17.6 retro's output — what models were right, what the verdict
history said, what the drill list should add. Chapter 21 makes the
post-mortem a procedure; the notebook is where it is stored.

The notebook's discipline is the same as §17.3's: a line, not a
paragraph; written the moment something is learned, not "later"; and
read at every planning session — the notebook is not an archive, it is
the input to §20.2's band choices and §20.4's schedule.

## 20.6 Upsolving — why it beats random grinding

**Upsolving** is solving, after a contest, the problems the team did
not solve during it. The discipline: every contest ends with the
unsolved list, and the week after contains at least one upsolve per
unsolved problem — run through §20.3's full loop (attempt the
re-solve cold first, if the contest attempt was a struggle; editorial;
reimplement).

Why upsolving beats grinding, in one sentence: **the unsolved list is
the only problem set guaranteed to sit exactly at the team's edge** —
those problems were hard *for this team, on this day*, with this team's
preparation, which is the operational definition of the growth band
(§20.2). Random grinding samples the archive's difficulty distribution,
most of which is below or far above the edge; the unsolved list is the
edge, pre-filtered by the only measurement that matters — the team's own
attempt.

The metrics follow: a team's **upsolve rate** (solved-after / unsolved-
during, per contest) is the growth instrument. A high upsolve rate means
the loop is running and the edge is being consumed; a zero rate means
the post-contest week happened but the loop did not. The rate is also
the honest answer to "are we improving?" — more honest than rank,
because rank measures the field as well as the team, while the upsolve
rate measures only the team's consumption of its own edge.

Two rules keep the discipline from rotting. **No upsolve without the
loop** — an upsolve that is editorial-reading is §20.3's inverted loop
(memorized, not learned) and does not count toward the rate. **The rate
is per-team, logged in the notebook (§20.5 section 4)** — an upsolve
rate nobody records is a mood, and §20.1's argument applies: moods do
not accumulate.

## 20.7 Rating progression — what each band means

The bands of §20.2, seen from above — what moving up a band actually
means, and what each band's skill looks like. The description is
structural (platform ratings differ; the *shape* of the climb does not):

- **Band 1 — implementation.** The skill is transcription: a proven
  model becomes correct code without losses. The contest skill is
  Chapter 19's discipline (named constants, the edge list, the killers
  catalog); the practice skill is §20.3's loop run on band-1 problems
  until the loop is boring. Progression signal: first-submission rate on
  band-1 problems approaching 100%.
- **Band 2 — modeling.** The skill is §18.3's smell test at speed:
  recognizing the structure family and the tool inside it from the
  statement. The contest skill is Chapter 18's scan and pacing; the
  practice skill is pattern recognition drills — many statements, few
  implementations, all naming the structure. Progression signal: the
  two-minute restatement (§18.3) produces a named tool on most growth-
  band statements.
- **Band 3 — combination and proof.** The skill is composing two or
  more tools (greedy + DP, graph + counting) and *proving* the
  composition works — the §18.4 exchange argument's home band. The
  contest skill is the stuck protocol applied to multi-tool models; the
  practice skill is Chapter 11's proof discipline run on own
  compositions. Progression signal: models survive the verifier's
  edge-case attack (§17.2) without rework.
- **Band 4 — invention.** The skill is the team's own: techniques the
  archive does not band, because the team wrote them. The contest skill
  is §17.4's modeling lane running unstructured exploration; the
  practice skill is contributing — writing problems, editorials, and
  tools for others (Chapter 22's territory). Progression signal: the
  notebook (§20.5) contains techniques with no archive name.

The climb's honest mechanics: a band is moved by *consuming its edge*
(§20.6's upsolve rate at the band above), not by time served — and the
consumption is only real when §20.3's step 4 runs, because a technique
that is not reimplemented is not moved into the band, only near it.
This is why the chapter's thesis names repetition: the climb is the
schedule of §20.4 run at the growth band, month after month, until the
band below is grinding and the band above is warm-up.

## 20.8 Chapter pitfalls checklist

The mistakes this chapter exists to prevent, each tied to something
above:

1. **Mood-driven practice.** The session happens when it feels like it —
   which is never on the days that matter (§20.1).
2. **Grinding the comfortable.** Band-1 problems at band-2 speed feel
   like training and are rest (§20.2).
3. **Unthresholded struggle.** Hours against a wall with no restatement
   and no named structure — the most expensive form of not-learning
   (§20.3).
4. **Editorial-first.** The answer read before the struggle; memorized,
   not learned (§20.3).
5. **Skipped reimplemention.** The problem read, understood, and filed —
   and forgotten in a week, because recognition was never converted to
   recall (§20.3).
6. **Remembered reviews.** "I'll revisit that technique sometime" —
   the sentence with which forgotten techniques are born; the queue is
   computed, not felt (§20.4).
7. **The notebook as archive.** Written but never read — the band
   choices and the schedule both take input from it (§20.5).
8. **Upsolving without the loop.** Editorial-reading counted as
   upsolving; the rate becomes a mood (§20.6).

## 20.9 Drills: predict, then run

Each drill is a prediction you should be able to make from the chapter
alone; every answer below was empirically reproduced before publication
— each is the verbatim output of a committed fixture, and the reproduce
line says how.

**D1.** Three techniques, the worked log of §20.4.2, today = day 20.
What is the full output?
**Answer:**
`A next:15 overdue:5 / B next:16 overdue:4 / C next:21 overdue:- /
queue: 2 / A 5 / B 4`. A's second success re-anchored at day 8 + 7 = 15;
B mirrors it at 16; C's miss demoted it to 21 (tomorrow — not due). The
queue holds the two due techniques, most overdue first. Reproduce:
fixture `op20_1_review_scheduler_example`.

**D2.** A technique reviewed exactly on schedule — learn day 1, successes
on days 2, 5, 12, 27, 58. When does it graduate, and what is the total
on-time span?
**Answer:** it graduates at the fifth success (day 58), and the span is
**57 days** — 1+3+7+15+31, the five intervals summed. After day 58 the
technique is `GRADUATED -` and leaves the queue. Reproduce: fixture
`op20_1_review_scheduler_graduated`.

**D3.** A technique learned day 1, one success day 3, then a MISSED
review day 10. Today is day 12. What is its state?
**Answer:** `next:11 overdue:1` — the miss demoted the schedule to day
10 + 1 = 11, and today (12) is one day past it, so it is due and one day
overdue; the queue holds it as `A 1`. The miss did not push the due day
back by an interval; it restarted the schedule. Reproduce: fixture
`op20_1_review_scheduler_demoted`.

**D4.** A technique graduates on day 58 (the D2 log). On day 61 it
receives a `REVIEW_MISSED`. What is its state on day 62?
**Answer:** still `GRADUATED -`, queue empty. Graduation is absorbing:
the program's first handler branch ignores every post-graduation event,
misses included — a graduated technique does not demote. Reproduce:
fixture `op20_1_review_scheduler_post_graduation`.

**D5.** Two techniques are both due exactly today (overdue 0 each).
What order does the queue print them in, and which fixture pins it?
**Answer:** alphabetical — the queue sorts by overdue descending, ties by
letter ascending, so the earlier letter prints first (both with overdue
0). Fixture `op20_1_review_scheduler_due_tie` pins it: A and B both due
day 5 with today = 5, output `A 0` then `B 0`. Reproduce: that fixture.

## 20.10 Where this chapter leads

This chapter gave the between-contest machinery: the durability argument
(§20.1), the band-and-growth-zone choice rule (§20.2), the four-step
practice loop with its thresholds (§20.3), the review scheduler that
turns the notebook into a computed plan (§20.4), the notebook's four
sections (§20.5), the upsolving discipline and its metric (§20.6), and
the structural view of the climb (§20.7). The chapters that follow run
the machinery on a schedule and point past the book:

- **Chapter 21** — Mock Contests & Training Plans: the weekly/monthly
  team plan, running effective mocks (format, rules, judging,
  post-mortems), reviewing a contest as procedure, and the progression
  path from beginner to regional to world finals. Chapters 17–19's
  contest procedures and this chapter's habit, exercised on a calendar.
- **Chapter 22** — Resources & Going Beyond: the archives, the
  canonical references, the communities, and the sustainable routine
  that outlasts the book — where §20.7's band-4 invention skill begins.
- **Chapter 1 stays load-bearing**: the six-stage loop (read → model →
  budget → implement → test → submit) is what §20.3's practice loop
  rehearses without a clock, and the predict-run-verify discipline that
  every fixture in this book obeys is the same discipline §20.1 named as
  the habit's micro-form.

The habit this chapter asks of you is small and scheduled: **start the
log today.** One technique index entry, one struggle line, one review
entry — and run the scheduler's rule by hand once (intervals 1, 3, 7,
15, 31; a miss restarts; five successes graduate). The notebook is cheap
on a Tuesday; in five months it is the difference between a team that
practiced and a team that improved.

*End of chapter. Code: `code/ch20_practice_habit/` — 1 program (the
original problem), 6 hand-derived fixtures, 12/12 checks passing under
`./run_tests.sh` (each fixture run twice: plain `-O2` + ASan/UBSan),
zero warnings under `-Wall -Wextra`, 2 stress scripts (seed 202020 ×
100 random legal logs — strictly increasing days, LEARN-first per
technique, D spanning past/at/random regimes — plus seven committed
boundary cases: empty log, graduation absorbing a later miss, demote-
then-graduate, learn-today-not-due, all-26-due, not-due-at-all, and a
three-way queue tie; seed 202121 × 3 rounds × 3 cases at the stated
maximum of 300 log entries with 26 techniques — dense-due, sparse, and
wide-span at the 10⁶ bound, slowest max-scale run 0.002 s)
cross-checking every answer against an oracle that shares no code with
the solution: a two-pass mechanism per technique (graduation scan, then
list-based replay of the full log with next-due read off the review-day
list) versus the C++'s single incremental pass with counter state.
Verification notes, honestly recorded: every fixture expectation is
hand-derived in `tests/make_fixtures.py` (the derivations are written
out next to each value) and cross-checked against the oracle before the
program is trusted; the worked example of §20.4.2 and all five drill
answers are verbatim captures of committed fixture output.*
