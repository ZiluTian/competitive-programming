# Chapter 21 · Mock Contests & Training Plans

> The thesis of the chapter, the one sentence to memorize: **solving
> problems builds skill; sitting mocks builds a team — the difference is
> the clock, the machine, and the two people beside you.**

Chapter 20 gave the between-contest machinery: the practice loop, the
review scheduler, the notebook, the upsolving discipline. Part VI now
turns that machinery onto a calendar. A team can run a perfect practice
loop for a semester and still lose its first real contest, because
practice and contest are different skills: practice is modeling at your
own pace, contest is modeling *plus* the clock, *plus* one keyboard,
*plus* two other people whose estimates you must believe. Chapter 17
built the team, Chapter 18 built the clock, Chapter 19 built the
keyboard discipline, Chapter 20 built the habit — this chapter assembles
all four into the thing that tests them: **the mock contest**, run on a
schedule, judged honestly, reviewed as procedure, and fed into a training
plan. Chapter 22 points past the book; this chapter is where the book's
machinery meets a real clock.

Like Chapters 1, 2, 3, 17, 18, 19, and 20, this chapter cites no external
problems — same design, same reason: the skill is the procedure, and a
cited problem would be a solo artifact. So the chapter carries one
original problem, written for this book, that is the arithmetic anchor of
its scoreboard section: **the standings table** (§21.3) — the mock's
scoreboard, composing every team's score line (Chapter 17 §17.5's rule,
at league scale) and ranking it through the full tie-break chain with
dense ranks. The harness is the book's usual one: one program, five
hand-derived fixtures cross-checked against an independent oracle (a
different mechanism: per-team grouping without the chronological pass,
and O(t²) distinct-tuple ranking instead of sort-then-walk), **10/10
checks passing** under `./run_tests.sh` (each fixture twice — plain `-O2`
and ASan/UBSan), two stress suites (seed 212121 × 100 random leagues plus
six committed boundary cases; seed 212323 × 3 rounds at the stated
maximum of 26 teams and 100 submissions each, slowest max-scale run
0.004 s), and zero compiler warnings under `-Wall -Wextra`. Every quoted
output below is a verbatim capture of committed fixture output.

## 21.1 Why mocks beat solving alone — the transfer argument

Chapter 20's practice loop converts a struggle into a learned technique.
But a learned technique is not yet a *contest asset*: it is skill
exercised without a clock, without a single keyboard, without teammates.
The gap between the two is where teams lose contests they "should" have
won, and it is a gap of *transfer* — the skill learned in practice does
not automatically appear under contest conditions unless it has been
exercised under conditions that resemble them.

The transfer argument is the same arithmetic argument Chapter 17 §17.1
made about the three-person format, lifted to the practice level. Three
individuals who each solve hard problems alone still lose to a team that
practices *together*, because the contest scores the team's
coordination, not the sum of its members' solo skill: one keyboard
(§17.4's machine strategy), one voice (§17.3's names and notes), one
pacing plan (§18.4). Coordination is a skill like any other, and like any
other it only transfers under repetition in context. The mock is that
repetition in context.

Three consequences, each a section of this chapter:

1. **The mock is a rehearsal of the whole system, not a test of one
   part** — roles (§17.2), clock (§18), keyboard (§19), and habit (§20)
   are exercised together, so a failure localizes to the *interaction*,
   which is what a solo practice session can never surface (§21.2).
2. **The mock must be judged by the real rules, including the awkward
   ones** — the scoreboard (§21.3) is not decoration; the tie-break chain
   and the penalty rule are the contest's actual arithmetic, and a team
   that has never computed its own standings does not feel the penalty of
   a late WA (§21.3.1).
3. **The mock only pays if it is reviewed and scheduled** — an unscheduled
   mock is an event; a mock on the training plan (§21.6) with a
   post-mortem (§21.5) and an upsolve list (§20.6) is a training
   stimulus. The difference is the calendar.

## 21.2 Anatomy of an effective mock

A mock is only as good as its fidelity to the real format. The book's
checklist, each item a Chapter 17–20 procedure made concrete:

**The format.** Five hours (or the regional's actual length), one
problem set from a real archive or a past contest, the real verdict
model (AC / WA / the judge's actual feedback rules), and the real
scoreboard rules (§21.3). A mock that relaxes the rules — unlimited
submissions with no penalty, hints on demand, open notes when the real
contest is closed — is not a mock; it is a practice session with extra
steps, and it trains the wrong behavior.

**The environment.** The real hardware or a faithful stand-in: the
contest machine's compiler and flags, the judge's I/O conventions, the
submission flow (print, submit, verdict, back to work). Chapter 19's
discipline assumes an environment; the mock is where the environment's
quirks (the slow I/O of §19.6, the compiler's warnings, the judge's
output strictness) are met *before* the real contest meets them.

**The roles, exercised, not assumed.** The team sits in its §17.2 roles
for the full five hours: the keyboarder types, the algorithm lead models
and calls the pivots, the verifier attacks every candidate solution
before it is submitted. The mock is the only place the roles are *run*,
not described — a team that has read §17.2 but never sat a mock still
does not know who types when the verifier and the lead disagree.

**The clock, made public.** The §18.7 checkpoint schedule is posted where
the team can see it (15 / 60 / 120 / 180 / 240 / 270 / 300 minutes), and
the §18.5 stuck protocol is enforced: a problem that passes its stuck
budget is parked, not nursed. The mock's job is to make the clock
*feel* like the clock — the pressure that no practice session reproduces.

**The freeze and the endgame.** The final-hour discipline of §19.7 (the
freeze, the pre-final checklist, the two-submission rule) is run to the
letter. A mock that ends at minute 240 has not rehearsed the part of the
contest teams fail most.

The mock's product is not the rank — it is the *post-mortem input*
(§21.5): the verdict history, the stuck moments, the coordination
failures, the upsolve list. A mock without a post-mortem is a
measurement with no experiment attached.

## 21.3 The scoreboard — the chapter's arithmetic

A mock is judged by its scoreboard, and a scoreboard is arithmetic: every
team's score line composed from its submission log, then ranked. This
section is that arithmetic, and the chapter's one original problem makes
it executable. Every number below is captured from committed fixture
output or a verified reproduce command.

### 21.3.1 The rules — one score line per team, then the chain

The score line is Chapter 17 §17.5's rule, applied per team:

- **Solved** counts the problems with at least one acceptance. A second
  AC on an already-solved problem adds nothing to the score.
- **Penalty** is the sum, over solved problems, of (the minute of the
  *first* acceptance) + (20 × the number of WAs on that problem strictly
  *before* that first acceptance). WAs after the first AC are free; WAs
  on problems never solved are invisible. The 20-minute charge is
  *per-problem*: a WA on problem A never charges the acceptance of
  problem B.
- **Submissions** is the total count of every submission — including the
  "ignored" ones (the second AC, the post-AC WA). This is the key the
  tie-break chain uses, and it is why the score line must still *count*
  the events the score ignores.

The ranking is the standard tie-break chain, **solved descending, then
penalty ascending, then total submissions ascending, then team letter
ascending**, with **dense ranks**: teams tied on the first three keys
share a rank, and the next distinct key group gets rank + 1 — ranks are
never skipped. (The letter is a *display* tie-break only; it does not
affect the rank. Two teams with identical solved/penalty/subs are both,
say, rank 1, regardless of their letters.)

### 21.3.2 The statement

> **OP 21.1 — The standings table** 🟢 (original problem written for this
> book). Tested program:
> `code/ch21_mock_contests/op21_1_standings.cpp`.

**Definition.** Given the league's submission logs — `t` teams, each a
distinct letter A–Z, each with `k` submissions `PROBLEM MINUTE VERDICT`
(minutes strictly increasing per team, `PROBLEM` a letter A–Z, `VERDICT`
`AC` or `WA`) — compose each team's score line under the §21.3.1 rules
and print the dense-ranked standings.

**Input.** First line: `t` (1 ≤ t ≤ 26). Then, per team: a line
`LETTER K` (0 ≤ K ≤ 100), then K lines `PROBLEM MINUTE VERDICT`
(1 ≤ MINUTE ≤ 300, strictly increasing within the team).

**Output.** One line per team, in ranked order:
`<rank> <letter> solved:<s> penalty:<p> subs:<n>`, where rank is dense
(§21.3.1) and the display order within tied ranks is by letter.

**Worked example** (fixture `op21_1_standings_example`) — two teams;
team A's problem C gets a *second* AC after its first (the score ignores
it; the total-submissions key counts it):

```text
2
A 4
A 30 AC
B 60 AC
C 90 AC
C 95 AC
B 3
A 30 AC
B 60 AC
C 90 AC
```

→ captured output:

```text
1 B solved:3 penalty:180 subs:3
2 A solved:3 penalty:180 subs:4
```

Read the trace: both teams solve A, B, C — A at minutes 30/60/90, B at
the same 30/60/90 — so both have solved 3 and penalty 30+60+90 = 180.
The tie-break chain goes solved (tie), penalty (tie), then **subs**:
A submitted 4 times (the second AC on C at minute 95 counts as a
submission even though the score ignores it), B only 3. B's 3 < A's 4, so
B ranks first. The ranks are 1 and 2 — dense, because subs (one of the
three rank keys) differs; the sharing cases are pinned by the
`dense_rank` and `full_tie` fixtures.

### 21.3.3 The implementation — one pass per team, then sort and walk

The program is Chapter 17 §17.5's mechanism, looped over teams, then a
sort and a dense walk. Per team, the score line:

```cpp
        long long first_ac[26] = {};   // minute of the first AC; 0 = none
        int wa_before[26] = {};        // WAs strictly before that first AC
        int solved = 0;
        long long penalty = 0;
        for (int j = 0; j < k; j++) {
            char p;
            int m;
            string v;
            cin >> p >> m >> v;
            int pi = p - 'A';
            if (v == "AC") {
                if (first_ac[pi] == 0) {
                    first_ac[pi] = m;
                    solved++;
                    penalty += m;      // the AC's minute enters the penalty
                }
                // later ACs: score ignores them; subs counts them below
            } else { // WA
                if (first_ac[pi] == 0) wa_before[pi]++;
            }
        }
        // the Ch. 17 rule, completed: add the 20-minute WA charges
        for (int pi = 0; pi < 26; pi++) {
            if (first_ac[pi] != 0) penalty += 20 * wa_before[pi];
        }
        lines.push_back({solved, (int)penalty, k, x});
```

The `first_ac`/`wa_before` arrays are Chapter 17's: the first acceptance
fixes the minute, only the WAs *strictly before* it are counted, and the
20-minute charges are added in a second sweep once every first-AC is
known (a WA's charge depends on whether an AC came later, so it cannot
be decided at read time). The `k` passed into `lines` is the *total*
submission count — the tie-break key that counts what the score ignores.

The ranking is the sort, then the dense walk:

```cpp
    // the tie-break chain: solved desc, penalty asc, subs asc, letter
    sort(lines.begin(), lines.end(), [](const Line& a, const Line& b) {
        if (a.solved != b.solved) return a.solved > b.solved;
        if (a.penalty != b.penalty) return a.penalty < b.penalty;
        if (a.subs != b.subs) return a.subs < b.subs;
        return a.letter < b.letter;
    });
    // dense ranks: the counter increments exactly when the 3-key
    // tuple changes — rank = number of distinct tuples seen so far,
    // so tied teams share a rank and no rank is ever skipped (the
    // dense_rank fixture pins this: positions 3 and 4 must print as
    // ranks 2 and 3)
    int rank = 0;
    for (size_t i = 0; i < lines.size(); i++) {
        if (i == 0 || lines[i].solved != lines[i - 1].solved ||
            lines[i].penalty != lines[i - 1].penalty ||
            lines[i].subs != lines[i - 1].subs) {
            rank++;
        }
        cout << rank << ' ' << lines[i].letter << " solved:"
             << lines[i].solved << " penalty:" << lines[i].penalty
             << " subs:" << lines[i].subs << '\n';
    }
```

The sort's comparator is the tie-break chain verbatim — the first three
keys are the *rank* keys, the letter is the *display* tie-break. The dense
walk is the part worth staring at: `rank` is **not** the position `i + 1`
(that would be competition ranking, which skips). It is a counter that
increments only when the 3-key tuple changes, so a run of teams tied on
all three keys all print the same rank, and the next distinct tuple gets
exactly one higher. The `dense_rank` fixture pins the difference: teams
B and C tie on (solved 1, penalty 60, subs 1) and both print rank 1;
team A, on the next distinct tuple, prints rank **2** — not 3. A program
that printed positions would print 3 and 4 here, and a team reading its
own standings would see a rank jump that never happened.

### 21.3.4 The bound arithmetic — and the oracle's different mechanism

The type decision, in the house style (Chapter 1 §1.6.3): the worst
per-team penalty is 300 + 20·99 = **2,280** (99 WAs on the AC's own
problem, then an AC at minute 300), and the worst total submissions is
26·100 = **2,600** — every quantity in `int` with a ~940,000× margin to
int32's max (2,147,483,647). Chapter 19's constraint set needed int64
with 2.48% headroom; this one's bound licenses `int` with six orders of
magnitude to spare, and the header comment says which way this instance
cuts. (The `worst_penalty` scale case exercises the 2,280 bound as a
26-way full tie every round.)

The oracle does the same rule a different way, and the difference is
instructive. The C++ makes one chronological pass per team and ranks by
sort-then-walk. The oracle (`tests/oracles.py`) works the other way:

- **Score line:** it groups each team's submissions *by problem* (dict of
  lists), takes the first AC as the `min()` over that problem's AC
  minutes, and counts WAs by a strict-below filter — no chronological
  pass, no `first_ac` array. The same rule, a different mechanism
  (Chapter 17's oracle mechanism, reused because the per-team rule *is*
  Chapter 17's rule).
- **Ranking:** it computes each team's dense rank as
  `1 + |{distinct strictly-better stat tuples}|` — a set comprehension,
  O(t²), no sort and no walk. Counting *distinct tuples* is what makes it
  dense; counting better *teams* would be competition ranking and would
  skip. The `dense_rank` fixture is exactly where the two disagree, which
  is why it is a fixture and not just a stress case.

The stress suite checks the two mechanisms against each other on 100
random legal leagues (seed 212121) plus six boundary cases, and at scale
on 3 rounds of 26-team, 100-submission leagues (seed 212323), slowest
run 0.004 s.

But the program's real product is not the arithmetic — it is the
*standings the team reads at minute 240*. §21.1's second consequence,
made concrete: the team does not ask "are we doing okay?" — the
standings answer, in solved and penalty and subs, against the field. The
scoreboard is the mock's (§21.2) feedback instrument: what the team
submitted, converted into the exact numbers the contest will convert it
into, so the post-mortem (§21.5) reviews the real arithmetic and not a
gut feeling.

## 21.4 Running the mock — the procedure

A mock is run, not announced. The book's procedure, in contest order:

**Before (the setup).** Pick the set (a past regional, an archive
collection banded by §20.2's growth rule), post the §18.7 checkpoint
schedule, assign the §17.2 roles, and agree the judge's verdict model.
The verifier's kit (§17.2) is assembled: the edge-case list, the
brute-force-oracle habit, the stress-test scripts of the kind this book's
harnesses are made of.

**Hour 0 — the scan.** The §18.2 opening scan: read every statement,
name every problem, rank by payoff. The mock's first checkpoint (minute
15) asks whether the scan happened and the first target was picked.

**Hours 1–4 — the machine.** The two-lane §17.4 strategy on one
keyboard: the modeling lane explores while the keyboard lane implements
the committed problem, with the §18.5 stuck protocol enforcing the
pivots and the §18.4 pacing plan re-priced at every checkpoint. The
verifier attacks every candidate before submission (§19's edge list, the
brute-force alongside).

**The endgame.** The §19.7 freeze discipline: the final hour protects
the working ACs, the pre-final checklist runs, the two-submission rule
guards the last attempts. The mock ends when the real contest ends —
minute 300, not minute 240.

**Immediately after — the raw log.** The submission log (the exact input
to §21.3's program) and the verdict history are captured *before* memory
smooths them over. The standings are computed with the chapter's own
arithmetic, so the team sees its real rank, penalty, and the WAs that
cost it.

The procedure's discipline is the same as every procedure in this book:
run it the same way every time, so the *variation* the post-mortem
reviews is the team's, not the format's.

## 21.5 The post-mortem — reviewing a contest as procedure

The post-mortem is §17.6's retro and §20.3's loop, run on the team's own
contest instead of an author's editorial. It is a procedure with four
parts, in order:

**1. The standings, read honestly.** The §21.3 output is laid out: every
team's solved/penalty/subs, the rank, and the WAs that charged penalty.
The question is not "did we win?" but "where did the penalty come from,
and which unsolved problems were closest?" The scoreboard makes the
cost of every late WA and every resubmit visible as a number (§21.3.1's
arithmetic, felt).

**2. The verdict history, walked.** The submission log is replayed
problem by problem: what was attempted, what verdict, what the team
believed at each step. This is §18.6's "the verdict is data" applied to
the whole contest — every WA is a data point about a model that was
wrong, and the walk finds the *belief* that was wrong, not just the
wrong code.

**3. The stuck moments, dated.** The §18.5 pivots are located on the
clock: which problems passed their stuck budget, who called the pivot,
what was parked and whether it was ever revisited. A parked problem that
was never revisited is a pacing-plan failure (§18.4), not a modeling
failure, and the post-mortem says so.

**4. The upsolve list, assigned.** The unsolved problems become §20.6's
upsolve list — the only problem set guaranteed to sit at the team's
edge. Each gets an owner and a week in the §21.6 plan, and each is run
through §20.3's full loop (cold re-solve, editorial, reimplement). The
post-mortem's output is the *next* training stimulus, not a verdict on
the last one.

The post-mortem's tone is §17.6's: analysis, not trial. The retro is
where the team finds the one fixable thing — the verifier who did not
attack the edge case, the scan that skipped a problem, the stuck budget
spent on a problem that should have been parked — and writes it into the
notebook (§20.5) as the next plan's input. A post-mortem that produces no
notebook entry and no upsolve assignment did not happen.

## 21.6 The training plan — weekly and monthly

The mock is one node in a schedule; the schedule is the training plan.
The book's plan binds Chapter 20's habit to a calendar, at two
frequencies:

**The weekly loop** (the habit, scheduled):

- **Two practice sessions** (§20.3's loop on the growth band, §20.2),
  each ending with notebook entries (§20.5) and scheduler reviews
  (§20.4's queue computed, not felt).
- **One upsolve block** (§20.6): at least one unsolved problem from the
  most recent contest or mock, run through the full loop.
- **One pattern-recognition drill** (band 2's §20.7 skill): many
  statements, few implementations, all naming the structure — the
  §18.3 smell test at speed.

**The monthly loop** (the team, tested):

- **One mock** (§21.4), run to the real format, judged by the real
  scoreboard (§21.3), followed within the week by the post-mortem
  (§21.5) and the upsolve assignments it produces.
- **One plan review:** the §20.2 band choices re-checked against the
  month's solve rates (are the growth-band problems still 20–50%?), the
  §20.7 band progression re-assessed (has a band below become grinding,
  a band above become warm-up?), and the next month's mocks scheduled
  against the real contest calendar.
- **One tooling review:** the harnesses, the stress scripts, the
  verifier's edge list — the infrastructure this book is made of — kept
  sharp, because the next mock's verdicts depend on them.

The plan's cadence is the point: the mock is monthly so the post-mortem
and upsolve cycle (§21.5, §20.6) has a month to consume its output; the
practice sessions are weekly so the habit (§20.1) survives the gaps
between mocks. A team that mocks weekly has no time to upsolve; a team
that never mocks never transfers. The monthly mock with a weekly
practice spine is the balance.

One more rule keeps the plan honest: **the plan is written down**
(§20.5's notebook, section 4), with the mocks dated against the real
contest calendar. A training plan that lives in memory is §20.1's
mood-driven practice at the team scale, and moods do not accumulate.

## 21.7 The progression path — beginner to regional to world finals

§20.7 described the climb in four structural bands (implementation,
modeling, combination-and-proof, invention). This section is the same
climb seen as a *contest* progression — what a team can actually do at
each stage, and what the next stage demands. The description is
structural (platform ratings and regional difficulty vary; the *shape* of
the climb does not):

- **Stage 1 — finish contests.** The skill is surviving the format: the
  scan (§18.2), one keyboard (§17.4), the clock respected (§18), and
  enough band-1 implementation (§20.7) to convert models to ACs. The
  milestone is a *complete* contest — every problem attempted, the
  scoreboard filled in (§21.3), the post-mortem run (§21.5) — not a
  rank. A team that finishes its first mock honestly has cleared stage
  1, whatever the standings say.
- **Stage 2 — solve the field's middle.** The skill is the §20.7 band-2
  modeling at speed: the growth band (§20.2) consumed through the
  upsolve loop (§20.6), the smell test producing named tools on most
  statements. The milestone is solving the *median* problem set of a
  real regional — the problems the middle of the field solves — with the
  penalty arithmetic (§21.3.1) felt as cost. The monthly mock (§21.6)
  is where this is measured against a field, not against last month.
- **Stage 3 — place at the regional.** The skill is §20.7 band-3
  combination-and-proof: composing tools under the stuck protocol
  (§18.5), the pacing plan (§18.4) holding under pressure, the verifier
  (§17.2) catching what the keyboard misses. The milestone is a regional
  *placement* — a rank in the top tier of the field — which is stage 2's
  modeling plus stage 1's discipline plus the coordination (§17) that
  only mocks rehearse.
- **Stage 4 — contend at the world finals.** The skill is §20.7 band-4
  invention plus depth: the team's own techniques (§20.5's notebook
  entries with no archive name), the hard problems that decide a final,
  and five hours of sustained peak (§17.6's emotional arc managed). The
  milestone is contending — solving the problems that decide the top of
  the field — which is stage 3's combination plus the invention that has
  no band to climb into.

The climb's honest mechanics, as in §20.7: a stage is moved by
*consuming its edge* (the upsolve rate at the stage above, §20.6), not by
time served, and the consumption is only real when §20.3's step 4
reimplements. The mock is the stage-gate: a team that cannot finish a
mock honestly has not cleared stage 1, no matter its archive rating, and
a team that places at regionals has earned stage 3's label whether or
not any platform agrees. The progression path is the §21.6 plan run
against the real contest calendar, year after year.

## 21.8 Chapter pitfalls checklist

The mistakes this chapter exists to prevent, each tied to something
above:

1. **The relaxed mock.** Unlimited submissions, no penalty, hints on
   demand — a practice session with extra steps, training the wrong
   behavior (§21.2).
2. **Roles assumed, not run.** The team has read §17.2 but never sat a
   mock, so it still does not know who types when the lead and the
   verifier disagree (§21.2).
3. **The mock without the freeze.** It ends at minute 240, so the
   endgame discipline (§19.7) — the part teams fail most — is never
   rehearsed (§21.2).
4. **The scoreboard as decoration.** The team never computes its own
   standings, so the penalty of a late WA (§21.3.1) is never felt as a
   number (§21.2, §21.3).
5. **Competition ranks read as dense.** A standings printer that shows
   positions (1, 1, 3, 4) instead of dense ranks (1, 1, 2, 3) shows a
   rank jump that never happened (§21.3.3).
6. **The post-mortem as trial.** Blame instead of §17.6's analysis; no
   notebook entry, no upsolve assignment — the retro did not happen
   (§21.5).
7. **The unscheduled mock.** An event, not a training stimulus; the
   difference is the calendar (§21.1, §21.6).
8. **Mocking without upsolving.** The contest is run, the rank is read,
   and the unsolved list is never consumed (§20.6) — the measurement
   with no experiment attached.

## 21.9 Drills: predict, then run

Each drill is a prediction you should be able to make from the chapter
alone; every answer below was empirically reproduced before publication
— each is the verbatim output of a committed fixture, and the reproduce
line says how.

**D1.** The worked example of §21.3.2: two teams, both solving A, B, C
at the same minutes, but team A also submits a second AC on C. What is
the full output, and why does B rank above A?
**Answer:**
`1 B solved:3 penalty:180 subs:3 / 2 A solved:3 penalty:180 subs:4`.
Both have solved 3 and penalty 180 (30+60+90); the chain goes to subs,
where A's second AC counts as a submission (4) against B's 3, so B's 3 <
A's 4 ranks B first. The ranks are 1 and 2 because subs — a rank key —
differs. Reproduce: fixture `op21_1_standings_example`.

**D2.** Teams B and C both solve one problem with penalty 60 and 1
submission; team A solves one with penalty 70 and 2 submissions. B and C
tie on all three rank keys. What rank does A print, and why does it
matter that it is not 3?
**Answer:** rank **2**. Dense ranks count *distinct tuples*, not
positions: B and C share the (1, 60, 1) tuple at rank 1, and A's
(1, 70, 2) is the next distinct tuple, so it gets rank 1 + 1 = 2. A
competition-ranked printer would show positions 3 and 4, inventing a
rank jump; the dense rule never skips. Reproduce: fixture
`op21_1_standings_dense_rank` (which also pins D's cross-problem WA: a WA
on problem A never charges the AC of problem B, so D's penalty is 200,
not 220).

**D3.** A team's log is `A AC@50` then `A WA@100` — a wrong submission
on the *same* problem, *after* its first acceptance. What is its
penalty, and which rule gives it?
**Answer:** penalty **50** (solved 1, subs 2). The 20-minute charge
applies only to WAs *strictly before* the first acceptance; the WA at
minute 100 is after, so it is free. The `wa_free` fixture pins exactly
this. Reproduce: fixture `op21_1_standings_wa_free`.

**D4.** Three teams each solve one problem with penalty 50 and 1
submission, with letters C, A, B (in input order). What are their ranks,
and in what order do they print?
**Answer:** all rank **1**, printing in letter order A, B, C. They tie
on all three rank keys, so dense ranking gives them the same rank, and
the letter is the *display* tie-break only. The `full_tie` fixture pins
it. Reproduce: fixture `op21_1_standings_full_tie`.

**D5.** Two teams submit only WAs — no acceptances at all. What do their
score lines and ranks say?
**Answer:** both `solved:0 penalty:0`, and (with identical submission
counts) both rank **1**. A WA on a never-solved problem is invisible to
the score (§21.3.1), so the score line is all zeros; tied on all three
keys, they share rank 1. The `nobody_solves` fixture pins it (with both
teams at 2 submissions, so the tie is on all three keys). Reproduce:
fixture `op21_1_standings_nobody_solves`.

## 21.10 Where this chapter leads

This chapter gave the team its calendar: the transfer argument (§21.1),
the anatomy of an effective mock (§21.2), the standings table that turns
the submission log into the contest's real arithmetic (§21.3), the
procedure for running a mock (§21.4), the post-mortem as procedure
(§21.5), the weekly/monthly training plan (§21.6), and the contest
progression path (§21.7). The chapter that follows points past the book:

- **Chapter 22** — Resources & Going Beyond: the archives, the canonical
  references, the communities, and the sustainable routine that outlasts
  the book — where §20.7's band-4 invention skill and §21.7's stage-4
  contention begin, and where this book's machinery is handed to the
  reader's own calendar.
- **Chapter 17 stays load-bearing**: the roles (§17.2), the machine
  strategy (§17.4), and the penalty budget (§17.5) are what the mock
  (§21.4) rehearses and the scoreboard (§21.3) scores — the mock is the
  team's procedures run against a clock.
- **Chapter 1 stays load-bearing**: the six-stage loop (read → model →
  budget → implement → test → submit) is what every mock problem runs
  through, and the predict-run-verify discipline that every fixture in
  this book obeys — including the standings program whose dense-rank bug
  the oracle caught (§21.3.4) — is the same discipline §21.1 named as the
  transfer's precondition.

The habit this chapter asks of you is small and scheduled: **run one mock
this month.** Pick a past set, sit the full five hours in your roles,
compute the standings with real arithmetic, hold the post-mortem, and
assign the upsolve list. The scoreboard is cheap on a Saturday; in five
months it is the difference between a team that practiced and a team that
arrives.

*End of chapter. Code: `code/ch21_mock_contests/` — 1 program (the
original problem), 5 hand-derived fixtures, 10/10 checks passing under
`./run_tests.sh` (each fixture run twice: plain `-O2` + ASan/UBSan),
zero warnings under `-Wall -Wextra`, 2 stress scripts (seed 212121 ×
100 random legal leagues — distinct team letters, strictly increasing
minutes per team, 0–100 submissions — plus six committed boundary cases:
single team, the 2,280-penalty bound shape, same-problem free WAs, the
second-AC-free-in-score ranking flip, all-26 full tie, and a dense-ranks-
never-skip case; seed 212323 × 3 rounds × 3 cases at the stated maximum
of 26 teams and 100 submissions — max-log, worst-penalty full tie at the
2,280 bound, and mixed stat-groups; slowest max-scale run 0.004 s)
cross-checking every answer against an oracle that shares no code with
the solution: per-team grouping by problem without the chronological
pass for the score line, and O(t²) distinct-tuple set ranking instead of
sort-then-walk. Verification notes, honestly recorded: every fixture
expectation is hand-derived in `tests/make_fixtures.py` (the derivations
are written out next to each value) and cross-checked against the oracle
before the program is trusted; the worked example of §21.3.2 and all five
drill answers are verbatim captures of committed fixture output. The
dense-rank rule was caught by exactly this discipline during development
— the first program printed competition ranks (positions 3 and 4 where
dense ranks 2 and 3 belong), and the oracle's distinct-tuple mechanism
disagreed with the hand derivation until the program's `rank = i + 1`
was corrected to a counter that increments only on a tuple change
(§21.3.3).*
