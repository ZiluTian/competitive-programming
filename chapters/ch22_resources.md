# Chapter 22 · Resources & Going Beyond

> The thesis of the chapter, the one sentence to memorize: **a book is a
> starting hand, not a finish line — the team that keeps the routine
> after the last page is the team the book was written for.**

This is the last chapter. Chapters 1–21 built the craft (Parts I–IV),
the contest machine (Part V), and the practice habit and calendar (Part
VI). What remains is the question the whole book has been circling: what
happens *after* the book? A team that finishes a 22-chapter volume and
stops has misunderstood every chapter in it — the craft is not a
curriculum to complete but a routine to keep, and the routine outlasts
the book only if the team has somewhere to go. This chapter is the
handoff: the archives where the practice continues (§22.2), the
canonical references that stand behind it (§22.3), the community that
keeps it current (§22.5), and the sustainable routine that makes it last
(§22.4 and §22.6 — the chapter's arithmetic anchor). After this chapter
come the appendices: the contest template (A), the complexity cheat
sheet (B), the formula reference (C), the glossary (D), and the selected
problems with full solutions (E) — the tools the team carries forward.

Like Chapters 1, 2, 3, 17, 18, 19, 20, and 21, this chapter cites no
external problems as testable fixtures — same design, same reason: the
skill is the routine, and the resources below are named as *places to
go*, not as problems to solve here. So the chapter carries one original
problem, written for this book, that is the arithmetic anchor of its
sustainable-routine section: **the sustainable routine** (§22.4) — a
greedy that makes every week of a practice season sustainable under a
weekly threshold, with an exchange-argument optimality proof in the style
of Chapter 11 and Chapter 18 §18.4. The harness is the book's usual one:
one program, six hand-derived fixtures cross-checked against an
independent oracle (a different mechanism: weeks formed by index ÷ 7, and
a max-heap incremental largest-extraction instead of sort-then-scan),
**12/12 checks passing** under `./run_tests.sh` (each fixture twice —
plain `-O2` and ASan/UBSan), two stress suites (seed 222222 × 100 random
seasons plus seven committed boundary cases; seed 222424 × 3 rounds at
the stated maximum of 365 days, slowest max-scale run 0.002 s), and zero
compiler warnings under `-Wall -Wextra`. Every quoted output below is a
verbatim capture of committed fixture output.

## 22.1 The handoff — why the book ends here

Every chapter in this book has been a bridge to a practice that outlasts
it. Chapter 1's six-stage loop is a habit, not a chapter. Chapter 11's
exchange arguments are a way of proving, not a theorem to memorize.
Chapter 20's practice loop and Chapter 21's mock are routines, not
events. The book's structure is the argument: the craft is *procedures
the team runs*, and a procedure is only learned when it survives the
context that taught it. So the book ends not with a conclusion but with
a handoff — the resources, the references, the community, and the
routine that let the procedures keep running after the last page.

The handoff has a failure mode the book exists to prevent: the team that
*finishes* the book and stops. Finishing a book feels like arrival, but
competitive programming has no arrival — the archives keep adding
problems, the techniques keep deepening, and the field keeps moving. A
team that treats the book as a finish line treats the routine as
optional, and §20.1's argument applies at the book scale: what depends
on feeling (the burst after finishing) does not survive; what is
scheduled (the routine) does. This chapter is the bridge across that gap.

Three consequences, each a section of this chapter:

1. **The practice needs a place** — the archives (§22.2) are where the
   problems come from after the book's problems are exhausted; the book
   taught the loop, the archives feed it.
2. **The practice needs a canon** — the references (§22.3) are where the
   techniques are written down when the team meets one it has not seen;
   the book is a starting canon, not the whole one.
3. **The practice needs a rhythm** — the sustainable routine (§22.4,
   §22.6) is what makes the whole thing last: a schedule the team can
   keep after the motivation of "finishing the book" fades.

## 22.2 The archives — where the practice continues

The book's problems are teaching problems; the archives are the real
field. The team's practice after the book runs on these, and each has a
character worth knowing (the descriptions are of the real platforms; the
*shape* of each is stable even as the specifics move):

**Codeforces** — the largest and most active archive: a constant stream
of rated contests (Div. 1–4), an enormous problem set searchable by
topic and rating, and a strong editorial culture (most contests publish
editorials, and the discussion threads are part of the learning). It is
the default home for the §20.2 growth-band practice and the §21.6
monthly mocks; its rating system is the common lingua franca the §20.7
bands borrow.

**AtCoder** — the archive of clean, well-specified problems and the
AtCoder Regular/Beginner Contest series; its problems are prized for
tight statements and for the editorial culture that explains *why* a
solution works, not just that it does. The beginning contests are a
gentle on-ramp; the regular contests are a solid growth-band source.

**USACO** — the USA Computing Olympiad's archive and, more than the
archive, the **USACO Guide**: a structured, topic-by-topic curriculum
with problems linked to each section. For a team working through a
technique systematically, the Guide is the §20.3 practice loop's
problem source — it supplies the growth-band problems a topic needs.

**Past ICPC regionals and World Finals** — the real contests, archived
and playable (Codeforces Gym hosts many; the ICPC site hosts the
official set). These are the §21.4 mocks' source of truth: a past
regional is the most faithful problem set a team can practice on,
because it was written to be a contest. The §21.7 progression path is
measured against exactly these.

The archives' discipline is the §20.2 band rule applied at scale: the
team does not solve everything, it solves *its edge* — the growth-band
problems (§20.2) and the unsolved list (§20.6) — and it logs every one
in the notebook (§20.5) so the §20.4 scheduler can keep the techniques
alive. The archive is infinite; the routine is not, and the routine is
what makes the infinite tractable.

## 22.3 The canonical references — the standing canon

Behind the practice stands a canon: the written-down techniques the team
reaches for when it meets a problem it has not seen. The book is a
starting canon; these are the standing ones (all real, all free or
standard):

**CP-Algorithms** (cp-algorithms.com) — the encyclopedic reference:
nearly every standard competitive-programming technique, written down
with complexity, correctness sketches, and implementations. It is the
§20.3 step-3 editorial's long-term twin — where a technique's *key
observation* is written out, to be read, noted (§20.5), and scheduled
(§20.4).

**The USACO Guide** (usaco.guide) — the structured curriculum (§22.2):
topic by topic, with the theory and the problems together. Where
CP-Algorithms is the encyclopedia, the Guide is the syllabus.

**Competitive Programmer's Handbook** (Antti Laaksonen) — the book-length
treatment of the core techniques (complexity, string algorithms, graph
algorithms, the patterns this book's Parts II–IV cover), with the
proofs written out. It is the closest companion to this book's technical
chapters, and the place a team goes when a chapter's §11-style proof
needs the full treatment.

**cppreference.com** — the C++ reference the keyboarder (§17.2) reaches
for: the standard library's exact semantics, the containers, the
algorithms. Chapter 2's toolkit assumes it; the team that knows where to
look types faster.

**The editorials themselves** — the culture, not just the documents.
Codeforces and AtCoder editorials, and the discussion threads under
them, are where new techniques and new angles appear first. Reading
editorials is a §20.3 step-3 skill (read for the gap, not the answer),
and the habit of reading *why* a solution works is what keeps a team
current (§22.5).

The canon's discipline is the notebook's (§20.5): a technique met is a
technique indexed — its one-sentence click, the problems where it
appeared, its review state in the §20.4 scheduler. A reference nobody
notes is a reference nobody uses; the canon becomes the team's only
through the notebook.

## 22.4 The sustainable routine — the chapter's arithmetic

§22.1's third consequence: the practice needs a rhythm, and a rhythm is
sustainable only if no week of it burns the team out. This section is
that arithmetic, and the chapter's one original problem makes it
executable. Every number below is captured from committed fixture output
or a verified reproduce command.

### 22.4.1 The rule — thresholds, rest days, and the exchange argument

The setting, stated as the routine is kept:

- A **season** is `n` consecutive days of practice, day `i` carrying
  `d[i]` practice sessions (0 ≤ d[i] ≤ 10).
- A **week** is a consecutive block of at most 7 days: week *k* is days
  [7k, min(7k+7, n)). The trailing **partial week** (fewer than 7 days,
  when n is not a multiple of 7) is a week too — the whole season must
  be sustainable, partial week included.
- A week is **sustainable** when its total sessions are ≤ L, the weekly
  sustainability threshold (0 ≤ L ≤ 70, since the largest week total is
  7·10 = 70).
- A **rest day** zeroes one day's count, at a cost of one rest. A rest
  day affects only its own week's total.

The question: the **minimum total rest days** that makes every week of
the season sustainable.

The method is a greedy with an optimality proof. Weeks are independent
(a rest day touches only its own week), so the answer is the sum of the
per-week minima. Within a week, **rest the largest days first** — each
rest removes the most total per rest used — stopping the moment the week
total is ≤ L. The optimality is an exchange argument in the style of
Chapter 11 and Chapter 18 §18.4: take any optimal plan that rests a
*smaller* day while a *larger* day stays active; swap the two (rest the
larger instead). The count of rests is unchanged, and the remaining week
total is no larger (the swapped-out day was at least as big), so the
swapped plan is still feasible and no worse — repeating the swap turns
any optimal plan into the largest-first greedy, which is therefore
optimal.

### 22.4.2 The statement

> **OP 22.1 — The sustainable routine** 🟡 (original problem written for
> this book). Tested program:
> `code/ch22_resources/op22_1_sustainable.cpp`.

**Definition.** Given a practice season — `n` days with daily session
counts `d[i]` — and a weekly sustainability threshold `L`, find the
minimum total rest days that makes every week (blocks of at most 7 days,
trailing partial week included) sustainable (week total ≤ L).

**Input.** First line: `n` and `L` (1 ≤ n ≤ 365; 0 ≤ L ≤ 70). Then n
integers `d[0..n-1]` (0 ≤ d[i] ≤ 10), in day order.

**Output.** One integer: the minimum total rest days.

**Worked example** (fixture `op22_1_sustainable_example`) — a 9-day
season, threshold 12:

```text
9 12
8 1 6 2 7 0 3 4 5
```

→ captured output:

```text
2
```

Read the trace: week 0 is days 0–6, `[8,1,6,2,7,0,3]`, total 27 — over
the threshold 12, so rest the largest days: rest the 8 (total 19), rest
the 7 (total 12 ≤ 12). Two rests. Week 1 is the partial week, days 7–8,
`[4,5]`, total 9 ≤ 12 — no rests. The minimum total is 2 + 0 = **2**.

### 22.4.3 The implementation — per-week greedy, largest first

The program is one sweep over the weeks, each week a copy-sort-descend-
subtract loop:

```cpp
    int total = 0;
    // weeks are consecutive blocks of at most 7 days; the trailing
    // partial week is a week too (the whole season must hold)
    for (int start = 0; start < n; start += 7) {
        int end = min(start + 7, n);
        vector<int> week(d.begin() + start, d.begin() + end);
        int sum = accumulate(week.begin(), week.end(), 0);
        if (sum <= L) continue;   // already sustainable: no rests here
        // exchange argument: rest the LARGEST days first — each rest
        // removes the most sum per rest — until the sum is <= L
        sort(week.begin(), week.end(), greater<int>());
        int rests = 0;
        for (int x : week) {
            if (sum <= L) break;
            sum -= x;             // rest this day (largest first)
            rests++;
        }
        total += rests;
    }
    cout << total << '\n';
```

Three details carry the rules. **The partial week is a week** — the loop
runs `start += 7` to `n`, and `end = min(start + 7, n)` makes the last
week whatever days remain, so a 10-day season has a 7-day week and a
3-day week, both held to the threshold (the `partial_week` fixture pins
this: the 3-day week needs 2 rests). **The `sum <= L` check is
inclusive** — a week totalling exactly L is sustainable and rests
nothing (the `exact_boundary` fixture pins the ≤ boundary and the one-
over case). **The greedy stops the moment it is feasible** — the
`if (sum <= L) break` means an overshoot does not add rests: resting a
day worth 5 to remove a 1-unit overage is one rest, not five.

### 22.4.4 The bound arithmetic — and the oracle's different mechanism

The type decision, in the house style (Chapter 1 §1.6.3): at most
ceil(365/7) = **53 weeks**, at most n = **365** rests, every quantity in
`int` with a ~5.9-million-fold margin to int32's max (2,147,483,647).
Chapter 19's constraint set needed int64 with 2.48% headroom; this one's
arithmetic says `int` with no overflow interest at all — the boundary
that matters here is the `<= L` comparison and the partial trailing week,
not the range, and the header comment says which way this instance
cuts.

The oracle does the same rule a different way, and the difference is
instructive. The C++ copies each week, sorts it descending, and subtracts
the largest. The oracle (`tests/oracles.py`) works the other way: it
forms the weeks by **index ÷ 7** (a different way of grouping the days
than the C++'s start/end loop — the partial week falls out of the
integer division naturally), and within a week it uses a **max-heap**:
push every count, pop the largest and subtract it from the running total
until the total is ≤ L, counting the pops. Incremental largest-
extraction versus sort-once-then-scan — a different mechanism over the
same exchange-argument rule.

The stress suite checks the two mechanisms against each other on 100
random legal seasons (seed 222222) plus seven boundary cases, and at
scale on 3 rounds of 365-day seasons (seed 222424), slowest run 0.002 s.

But the program's real product is not the arithmetic — it is the
*threshold the team sets for itself*. §22.1's third consequence, made
concrete: the team does not ask "am I practicing enough?" — it sets L,
the weekly total it can sustain without burning out, and the routine is
sustainable exactly when no week crosses it. The greedy's lesson is the
chapter's lesson in one line: **when a week is over budget, rest the
biggest days first** — sustainability is not doing less everywhere, it is
cutting the load where cutting hurts the total least. A routine that
survives a semester is not one that is easy every day; it is one whose
heavy days are deliberately rested so the week holds.

## 22.5 The community — staying current, and not alone

The routine lasts longer with other people in it, and the competitive
programming community is large, global, and generous. The community's
value is threefold (the description is of the real community; the
specifics — server names, handle culture — move, the shape does not):

**Staying current.** New techniques and new angles appear first in
contest editorials and in the discussion around them (§22.3's editorial
culture). A team plugged into the community — reading editorials,
following the contests on the platforms (§22.2), watching what the
strongest teams do — sees the field move instead of being moved by it.
The §20.7 band-4 invention skill (writing techniques the archive does
not yet band) begins by seeing where the archive's edge is.

**Not alone.** The §17.6 emotional arc — the conflict, the momentum, the
morale of a five-hour contest — is lighter when the team knows it is not
the only team that has been stuck at minute 240. University ICPC teams,
the platform communities, and the open problem-set culture all carry the
same truth: every team's struggle is someone else's solved problem, and
the willingness to ask (and to answer) is what keeps a team in the
game.

**The team as teacher.** The community's deepest resource is the team
itself becoming a resource: the notebook (§20.5) a team keeps becomes
someone else's starting hand; a problem a team writes (§20.7 band 4)
becomes someone else's growth-band problem; an editorial a team writes
becomes the §20.3 step-3 reading for the next team. This is the book's
own logic turned outward — every chapter here is someone's handoff, and
the team that has taken the book's hand is now positioned to pass it.

The community's discipline is the same as everything in this book: show
up on schedule. The team that reads editorials only after a loss and
asks questions only when stuck is practicing the mood, not the routine
(§20.1). The team that reads one editorial a week, asks one question a
week, and answers one a week is practicing the habit — and the habit is
what outlasts the book.

## 22.6 The routine that outlasts the book

Putting the chapter together: the sustainable long-term routine is the
§20.4 scheduler, the §21.6 training plan, and the §22.4 threshold, run
on a calendar that does not end with the book. The book's routine, stated
as the team keeps it after the last page:

**Daily** — the §20.4 review queue, computed not felt: the techniques
due today, most overdue first. The scheduler's log (§20.5) is kept
current, because the queue is only as good as the log.

**Weekly** — the §21.6 weekly loop: two practice sessions on the growth
band (§20.2, §20.3's loop), one upsolve block (§20.6), one
pattern-recognition drill (§20.7 band 2). And the §22.4 threshold: the
week's total practice load is held ≤ L, with the heavy days rested first
when the week runs over.

**Monthly** — the §21.6 monthly loop: one mock (§21.4), judged by the
real scoreboard (§21.3), followed within the week by the post-mortem
(§21.5) and the upsolve assignments it produces. The §20.2 band choices
re-checked against the month's solve rates; the next month's mocks
scheduled against the real contest calendar (§22.2's archives).

**Per technique** — the §20.4 schedule: intervals 1, 3, 7, 15, 31 days,
a miss demoting, five successes graduating. The notebook (§20.5) is the
technique's permanent record, and the scheduler is its executive branch.

The routine's durability is the §22.4 arithmetic at the life scale: a
routine is sustainable when no week crosses its threshold L, and the
threshold is set not at the maximum the team can survive once but at the
total the team can keep every week. The team that calibrates L to
sustainability — resting the heavy days, keeping the queue, running the
mocks — is the team the §20.1 durability argument was always about, and
the team for whom the book was a starting hand rather than a finish
line.

## 22.7 The final word — where to go from here

The book began (Chapter 1) with a six-stage loop — read, model, budget,
implement, test, submit — and a claim that competitive programming is a
craft of procedures, not a talent. Twenty-two chapters later, the claim
is the handoff: the procedures are the team's, the craft is the routine,
and the routine outlasts the book only if the team keeps it on a
calendar after the motivation of finishing fades.

Where to go from here, in the book's own terms:

- **Keep the loop.** Every problem, every time: attempt, struggle,
  editorial, reimplement (§20.3). The loop is the book's smallest unit
  and the largest commitment.
- **Keep the schedule.** The §20.4 queue, the §21.6 plan, the §22.4
  threshold. Scheduled, not felt (§20.1).
- **Keep the notebook.** The technique index, the struggle log, the
  reimplementation record, the post-mortems (§20.5). The notebook is the
  memory the routine runs on.
- **Keep the team.** The roles (§17.2), the machine (§17.4), the clock
  (§18), the keyboard (§19), the mocks (§21). A team is the book's
  largest unit and its hardest-won asset.
- **Pass the hand.** Write a problem, write an editorial, answer a
  question, teach a newcomer (§22.5). The book is a handoff; the team
  that has taken it is now positioned to pass it on.

The appendices that follow are the tools for the road: the contest
template (A) the keyboarder pastes at minute 0, the complexity cheat
sheet (B) the scan consults at minute 15, the formula reference (C) and
glossary (D) the notebook links to, and the selected problems with full
solutions (E) the upsolve list starts from. They are not the end of the
book; they are the pack the team carries past it.

The last sentence the book leaves with is the first one it wrote: the
craft is procedures, and the procedure that matters most is the one the
team runs after everything else is done. Start the log today. Run the
queue tomorrow. The book is finished; the routine is not.

## 22.8 Chapter pitfalls checklist

The mistakes this chapter exists to prevent, each tied to something
above:

1. **Finishing and stopping.** The book treated as a finish line; the
   routine treated as optional (§22.1).
2. **Solving everything.** The archive is infinite and the routine is
   not; the team solves its edge (§20.2), not the archive (§22.2).
3. **The canon nobody notes.** A reference read but never indexed in the
   notebook (§20.5) is a reference unused (§22.3).
4. **The unsustainable week.** A practice load above the team's
   sustainable threshold L — intensity that burns out instead of
   compounding (§22.4).
5. **Resting the small days.** Cutting the load where it hurts the total
   most instead of resting the biggest days first (§22.4's exchange
   argument).
6. **The community as mood.** Reading editorials and asking questions
   only after a loss — the mood, not the routine (§22.5).
7. **The routine without a calendar.** The plan in memory, not written
   down (§20.5, §21.6); a mood at the life scale (§22.6).
8. **The appendices as the end.** The tools (A–E) treated as the
   destination rather than the pack carried past it (§22.7).

## 22.9 Drills: predict, then run

Each drill is a prediction you should be able to make from the chapter
alone; every answer below was empirically reproduced before publication
— each is the verbatim output of a committed fixture, and the reproduce
line says how.

**D1.** The worked example of §22.4.2: a 9-day season, threshold 12,
days `[8,1,6,2,7,0,3,4,5]`. What is the minimum total rest days?
**Answer:** **2**. Week 0 (days 0–6) totals 27 — over 12, so rest the
largest: the 8 (→19), then the 7 (→12 ≤ 12); 2 rests. Week 1 (the
partial week, days 7–8) totals 9 ≤ 12; 0 rests. Total 2. Reproduce:
fixture `op22_1_sustainable_example`.

**D2.** A full week totals exactly L. Is it sustainable, and how many
rests does it need? Now a week totals L + 1.
**Answer:** the week totalling exactly L **is** sustainable (the `<=` is
inclusive) and needs **0** rests; the week totalling L + 1 needs **1**
rest (rest the largest day, which removes at least 1, and the greedy
stops the moment the total is ≤ L — the overshoot does not add rests).
The `exact_boundary` fixture pins both halves. Reproduce: fixture
`op22_1_sustainable_exact_boundary`.

**D3.** A 10-day season with threshold 10: a full week of sevens
(`[3,3,3,3,3,3,3]`) and a trailing 3-day week of eights (`[8,8,8]`).
Does the partial week count, and what is the total?
**Answer:** the partial week **counts** (the whole season must be
sustainable), and the total is **6**. The full week totals 21 — rest the
threes: 21→18→15→12→9 ≤ 10, so 4 rests. The partial week totals 24 —
rest the eights: 24→16→8 ≤ 10, so 2 rests. Total 4 + 2 = 6. Reproduce:
fixture `op22_1_sustainable_partial_week`.

**D4.** The threshold is L = 0, and a week is `[3,0,2,0,0,0,0]`. How
many rests, and why?
**Answer:** **2**. With L = 0 a week is sustainable only if every day is
0, so the rests equal the count of *positive* days: rest the 3 (→2),
rest the 2 (→0 ≤ 0). The greedy zeroes each positive day largest-first
and never rests a 0-day (zeroing a 0 would not lower the total, and the
greedy stops as soon as it is feasible). Reproduce: fixture
`op22_1_sustainable_zero_threshold`.

**D5.** A season of a single day, n = 1, threshold 5, count `[10]`. What
is the output, and what boundary does it pin?
**Answer:** **1**. A 1-day season is a single (partial) week totalling
10 — over 5 — so one rest (the 10 → 0 ≤ 5). It pins the smallest legal
season (n = 1): one day, one week, one rest. Reproduce: fixture
`op22_1_sustainable_single_day`.

## 22.10 Colophon

*End of chapter. Code: `code/ch22_resources/` — 1 program (the original
problem), 6 hand-derived fixtures, 12/12 checks passing under
`./run_tests.sh` (each fixture run twice: plain `-O2` + ASan/UBSan),
zero warnings under `-Wall -Wextra`, 2 stress scripts (seed 222222 ×
100 random legal seasons — 1 ≤ n ≤ 365, 0 ≤ L ≤ 70, 0 ≤ d[i] ≤ 10 —
plus seven committed boundary cases: single day, zero threshold with
positive days, a week exactly at L, a week one over L, a partial week
needing rests, all zeros, and max load at a low threshold; seed 222424 ×
3 rounds × 3 cases at the stated maximum of 365 days — max-load at L = 0,
random fill, and sparse-with-high-L; slowest max-scale run 0.002 s)
cross-checking every answer against an oracle that shares no code with
the solution: weeks formed by index ÷ 7 and a max-heap incremental
largest-extraction per week versus the C++'s sort-once-then-scan.
Verification notes, honestly recorded: every fixture expectation is
hand-derived in `tests/make_fixtures.py` (the derivations are written out
next to each value) and cross-checked against the oracle before the
program is trusted; the worked example of §22.4.2 and all five drill
answers are verbatim captures of committed fixture output. The exchange
argument (§22.4.1) is the same style Chapter 11 and Chapter 18 §18.4
used — the largest-first greedy is optimal because any plan resting a
smaller day while a larger stays can be swapped without increasing the
count or the remaining total.*
