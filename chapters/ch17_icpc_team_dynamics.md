# Chapter 17 · ICPC Team Dynamics

> The thesis of the chapter, the one sentence to memorize: **with one
> keyboard per team, the bottleneck is never the code — it is the share of
> attention. Teams win by keeping every mind on a different problem while
> the hands execute what the paper has already proven.**

This chapter opens Part V — Contest Strategy & Teamwork — and it is the
first chapter of the book that is not about algorithms. It is about the
three humans attached to one machine, and it is the chapters after the
technique ones: by now you know the vocabulary (Chapters 4–8), the modeling
habit (Chapters 9–12), and the advanced toolkit (Chapters 13–16). What you
do not yet have is a way to spend five hours of three people's attention
where it earns the most points. Chapter 17 is the team half of that answer;
Chapter 18 is the clock half; Chapter 19 is the keyboard half.

Like Chapters 1, 2, and 3, this chapter cites no external problems — that
is the design, and the reason is different here. The skill this chapter
teaches is coordination, and a cited problem would be a solo artifact: it
cannot show you how three people divide a five-hour clock. So the chapter
carries one original problem, written for this book, that is the arithmetic
anchor of its submission-discipline section: **the penalty budget** (§17.5)
— a program that turns a contest's submission log into the exact score line
the ICPC judges compute. The harness is the book's usual one: one program,
six hand-derived fixtures cross-checked against an independent oracle,
**12/12 checks passing** under `./run_tests.sh` (each fixture twice — plain
`-O2` and ASan/UBSan), two stress suites (seed 171717 × 100 random logs
plus eight committed boundary cases; seed 171818 × 3 rounds at the stated
maximum of 300 submissions, slowest max-scale run 0.002 s), and zero
compiler warnings under `-Wall -Wextra`. Every quoted output below is a
verbatim capture of committed fixture output.

## 17.1 Why three individuals lose — the format's arithmetic

Chapter 1 §1.2 stated the format's facts: three contestants, one computer,
five hours, one submission stream, twenty penalty minutes per wrong
submission before the accepted one. This section turns those facts into
arithmetic, because the format's arithmetic is the whole justification for
everything else in the chapter.

Start from the bottleneck. A solution reaches the judge through exactly one
keyboard. At any instant, one person is typing; the other two are not. The
format therefore splits every team's work into two classes:

- **Keyboard work** — converting a finished model into compilable code, and
  submitting. Serial by the rules of the format.
- **Paper work** — reading statements, modeling, tracing examples, deriving
  test cases, proving arguments, analyzing verdicts. Parallelizable without
  limit: it needs minds and pens, not the machine.

A team's five-hour output is bounded by how much paper work it completes
per keyboard minute. That single sentence is the chapter, and every
technique below is a way of obeying it. Three configurations, three
outputs:

| Configuration             | What the three do                                  | What the team produces            |
| ------------------------- | -------------------------------------------------- | --------------------------------- |
| Serial solvers            | one solves at a time; the other two watch          | one solution at a time; two idle  |
| One keyboard, one mind    | the typist solves alone; the others drift          | the typist's rate — two minds lost |
| The two-lane team         | one pair types the proven model; the third models the next problem on paper | the keyboard never idles; the next solution is already modeled |

The third row is not a personality trait — it is a procedure, and the rest
of this chapter is the procedure: roles (§17.2), the communication
discipline that makes role-switching cheap (§17.3), the exploration
strategy that keeps the paper lanes busy (§17.4), the submission economics
that keep the keyboard lane from burning penalty minutes (§17.5), and the
momentum management that keeps all three lanes running for five hours
(§17.6).

One more consequence of the format's arithmetic, stated here so it can be
used later: **the score sees only solved problems** (§17.5.4 computes it
exactly). A problem the team never solves contributes zero — no matter how
many wrong submissions it consumed, how much time it ate, how close the
team got. The score is blind to effort and blind to waste. Every strategy
in Chapters 18–19 exists to compensate for that blindness, because the
judge will not.

## 17.2 The roles — keyboarder, algorithm lead, verifier

The outline's three roles, named as the literature names them: the
**primary keyboarder**, the **algorithm lead**, and the **verifier /
researcher**. The names matter less than the fact that they are explicit.
Roles that emerge by accident are roles that collide at minute 180; roles
that are named can be handed off in one sentence.

**The primary keyboarder** converts models into code. The craft here is
Chapter 19's subject — writing robust code fast, with the defensive habits
(named constants, edge-case lists) that survive pressure. During a solve,
the keyboarder is not the solver: the solver's work happened on paper, and
the keyboarder's job is to execute it without re-litigating it. The moment
the keyboarder starts "just trying things" at the keyboard, the team has
backslid into configuration two of §17.1's table.

**The algorithm lead** owns the model. This is the §1.6 habit of Chapter 1
at team scale: read the statement word by word, restate the question in one
sentence with no story nouns in it, choose the structure, state the
invariant, and hand the keyboarder a model complete enough that the
keyboarder never has to ask "but what does the problem actually want?" The
lead is also the team's memory of *why* — the person who can say, at minute
240, whether the current approach was proven or merely preferred.

**The verifier / researcher** works against the model, not with it. Three
standing jobs: derive the edge cases the samples do not show (the maximum
input, the boundary, the degenerate case — Chapter 1 §1.4.3's gap, closed
on paper); build the small cases the team's brute force can check (the
harness discipline of Chapters 1–3, practiced as a contest skill); and watch
the clock and the verdict history, reporting in numbers ("forty minutes on
B, three WAs, the last one was an off-by-one in the loop bound"). The
verifier is the team's immune system: every AC the team ships was survived
because someone was trying to kill it first.

**Rotation.** Roles rotate — at minimum between problems, and any time a
member is visibly stuck in one. The cheap protocol: a handoff is one
sentence plus one artifact. "Ana is driving; Sam takes the lead on C; her
notes are on the sheet." The artifact is what makes rotation cheap: a team
with good notes can swap any two members' roles in under a minute, because
the state of the work lives on paper, not in one person's head. Rotation is
also a training drill (§17.7) — a team that has never rotated has no idea
whether it can.

What the roles are **not**: they are not a hierarchy of voices. The verifier
can overrule the algorithm lead's confidence with a counterexample; the
keyboarder can stop a solve to point out that the model does not compile
against the stated I/O format. Explicit roles, equal votes — the structure
that keeps §17.6's conflicts resolvable by evidence instead of volume.

## 17.3 Communication under pressure — names, notes, one voice

Five hours of three people is roughly nine hours of conversation compressed
into a shared clock, under stress, with incomplete information. Three
mechanisms keep that conversation from eating the team.

**Names.** Every problem gets a name in the opening scan, and the name is
used for the rest of the contest: "the warehouse problem", "the tree DP",
"the geometry one". Names exist because statements are long and memory is
not: at minute 200, "the problem about the trucks" beats re-reading ten
statements, and beats "uh, the second-hard one". The naming happens once,
in the scan, and it is the cheapest coordination device the team owns.

**Notes.** One shared sheet (or one screen, if the site allows — the
format's paper discipline survives it) records four things, and only four:

1. the **model** of each attempted problem — the one-sentence restatement
   and the chosen structure (§17.2's algorithm-lead output);
2. what has been **proven** — invariants, edge cases derived, small cases
   checked, and by whom;
3. what has been **tried and failed**, with the verdict — "B: two WAs,
   both TLE on the large case, the O(n²) inner loop is the suspect";
4. the **clock state** — time elapsed, problems solved, current targets.

The notes are the team's memory across rotations and across the five hours;
a team without them re-derives its own dead ends (the failure mode named in
§17.8). The discipline is brevity: a note is a line, not a paragraph, and a
note is written the moment something is proven — not "later", because
later is where proven things go to die.

**One voice.** Simultaneous speech is noise: three people talking is one
message, not three. The protocol is a single speaker at a time, with
explicit handoffs — "I'm done with B, handing it to Sam" — and short
sentences made of numbers and nouns, not adjectives: not "B is being really
stubborn" but "B, 40 minutes, 3 WAs, parking it". Under pressure the team's
vocabulary should sound like a pit crew: short, named, numeric. The pit
crew analogy is exact — a pit stop is three people, one car, one keyboard-
shaped bottleneck, and nobody debates the plan at the moment of the stop.

## 17.4 The machine strategy — parallel exploration on one keyboard

With the roles and the communication in place, §17.1's third row becomes a
procedure. The team runs two lanes:

**The typing lane** executes one model at a time: the algorithm lead's
current model, typed by the keyboarder, reviewed by the verifier's edge
list before submission (the pre-submission check: samples first, then the
hand-built edge cases — Chapter 19's discipline, in miniature). The lane
is deliberately serial, because the format makes it so; its job is to never
be the reason a proven model waits.

**The modeling lane** runs in parallel, and it is where the team's future
comes from. While the typing lane works, the remaining members explore:
reading new statements, modeling on paper, tracing small cases, deriving
brute-force checks. Exploration is cheap on paper and expensive at the
keyboard, so the lane order is fixed: **paper first, keyboard only for what
paper has proven.** A model that has not survived a five-minute paper trace
does not reach the keyboard; a model that has, goes there immediately.

The interaction between lanes is the handoff: when the modeling lane
finishes a model, it announces it (one voice, §17.3) and the typing lane
queues it; when the typing lane finishes a solve, it reports the verdict
and the clock state, and the modeling lane's next target is re-ranked
(Chapter 18's arithmetic). The team's throughput is the typing lane's rate
— but its *score* is the modeling lane's accuracy, because a keyboard can
only type what a mind has already figured out.

Two failure modes to name, because both are common and both are silent:

- **The crowd.** The typing lane attracts an audience — the modeler leans
  over the shoulder, comments, "just try this". One voice is lost, the
  modeler's parallel exploration stops, and the team is back to one mind at
  the keyboard. The fix is physical as well as procedural: the modeler
  works at the paper end of the table, and the handoff is explicit.
- **The queue jam.** The modeling lane produces models faster than the
  typing lane can ship them, and untried models pile up. The fix is the
  verifier's: every queued model carries its edge-case list and its
  brute-force check, so the typing lane never waits on uncertainty — and
  the team caps the queue at one, because a model nobody is looking at is
  a model whose claims are going stale.

(ICPC's one-machine rule is what makes this lane structure necessary. Team
Codeforces rounds on multi-machine sites have a different geometry — two
people can type simultaneously — and the strategies diverge there; this
book's strategy is the one-machine strategy, because that is the format's
arithmetic, §17.1.)

## 17.5 The penalty budget — the chapter's arithmetic

§17.1 ended with a claim the judge enforces but never explains: the score
sees only solved problems, and wrong submissions cost twenty minutes each.
This section makes that claim computable — with the chapter's one original
problem, and every number below captured from committed fixture output.

### 17.5.1 The rule

The standard ICPC scoring model, stated precisely:

- The team is ranked by **problems solved** (most first).
- Ties are broken by **penalty time**: for each solved problem, the minute
  of its **first accepted submission**, plus **twenty minutes for every
  incorrect submission before that acceptance**; the team's penalty is the
  sum over solved problems.
- Consequences, all of them load-bearing: a WA **after** the first AC costs
  nothing; a problem **never solved** contributes nothing at all; and a WA
  before the AC costs exactly twenty minutes — so the value of information
  before a resubmit is measurable in minutes (§17.5.4).

### 17.5.2 The statement

> **OP 17.1 — The penalty budget** 🟢 (original problem written for this
> book). Tested program: `code/ch17_icpc_team_dynamics/op17_1_penalty.cpp`.

**Definition.** Given the contest's submission log — chronological, each
line `PROBLEM MINUTE VERDICT` with minutes strictly increasing — compute
the score line: per solved problem, the letter, the minute of its first
accepted submission, the number of WAs strictly before that acceptance, and
the problem's penalty (minute + 20 × WAs); then the number of problems
solved and the team's total penalty.
**Input.** First line: k, the number of submissions (0 ≤ k ≤ 300). Then k
lines `X M V`: X is a letter A–Z, M the minute (1 ≤ M ≤ 300), V the verdict
(`AC` or `WA`). Minutes are strictly increasing — the log is the team's
submission timeline.
**Output.** For each solved problem, in alphabetical order: `X t w p`.
Then `solved: s` and `penalty: P`. Problems never solved produce no lines.

**Worked example** (fixture `op17_1_penalty_example`) — a nine-submission
contest:

```text
9
B 30 WA
A 45 AC
B 55 WA
B 80 AC
C 120 WA
C 150 AC
D 200 WA
E 250 WA
F 290 AC
```

→ captured output:

```text
A 45 0 45
B 80 2 120
C 150 1 170
F 290 0 290
solved: 4
penalty: 625
```

Read the arithmetic line by line: A solved clean at 45 (45 + 20·0). B took
two WAs (minutes 30, 55) before its acceptance at 80 → 80 + 20·2 = 120. C
took one WA → 150 + 20 = 170. F solved clean at 290. D and E were submitted
and wrong, and were never solved — and the score line does not mention them
at all. Four solved, penalty 45 + 120 + 170 + 290 = 625.

### 17.5.3 The implementation — one chronological pass

The log is already sorted by minute, so the program needs no sort and no
second pass: one sweep, with two 26-slot arrays.

```cpp
    ll first_ac[26] = {};   // minute of the first AC per problem; 0 = none
    int wa_before[26] = {}; // WAs strictly before that first AC
    for (int i = 0; i < k; i++) {
        char x;
        int m;
        string v;
        cin >> x >> m >> v;
        int p = x - 'A';
        if (v == "AC") {
            // only the FIRST AC counts: later ACs of a solved problem are
            // ignored (the score already banked t)
            if (first_ac[p] == 0) first_ac[p] = m;
        } else { // WA
            // only WAs BEFORE the first AC cost 20 minutes each
            if (first_ac[p] == 0) wa_before[p]++;
        }
    }
```

Two sentinel choices carry the whole rule. Minutes start at 1, so `0` is a
safe "no AC yet" marker — and it does double duty: while `first_ac[p] == 0`,
a WA counts toward the penalty; the instant the first AC lands, the counter
freezes, which is exactly the rule "WAs after the first AC cost nothing".
A second AC on the same problem is ignored for the same reason: the score
banked t already. The output sweep over the 26 letters produces the
alphabetical order for free, and unsolved problems (`first_ac[p] == 0`)
print nothing.

One bound check, in the house style (Chapter 1 §1.6.3: check the bound, do
not reflexively widen — and do not reflexively stay narrow). The worst legal
log is 299 WAs on one problem followed by the AC at minute 300: penalty
300 + 20·299 = **6,280**, pinned by the `max` fixture. That is three orders
of magnitude inside 32-bit range — the bound arithmetic licenses an `int`
accumulator here, unlike OP 1.1's 19,999,900,000 maximum. The program
accumulates in `long long` anyway, and the reason is reuse: the same
calculator run on a practice log with ten thousand submissions needs no
rewrite. Know the bound — it tells you the program is sound today; widen
cheaply — it tells you the program survives tomorrow.

The stress suites check the rule from the other side: the oracle
(`tests/oracles.py`) never makes a chronological pass. It groups the log by
problem, takes the first acceptance as the *minimum* AC minute, and counts
WAs by filtering minutes strictly below it — a different mechanism over the
same rule, so an implementation bug in either direction shows up as a
mismatch. 100 random logs (seed 171717) plus eight committed boundary
cases — the empty log, all-WA logs, WAs after the AC, double acceptances,
interleaved runs, a ten-WA solve, and two full 26-problem logs — and three
rounds at the maximum 300 submissions (seed 171818), all green.

### 17.5.4 What the score does not see

The `unsolved` fixture is the chapter's strategic point in two lines. A
team submits eight wrong solutions across two problems and never solves
either; the score line reads:

```text
solved: 0
penalty: 0
```

Zero. The judge charges nothing for the eight submissions, the hours of
attention, the momentum they consumed. **The penalty budget is complete as
a scoring model and incomplete as a strategy model: it prices solved
problems and free solves, and it never prices time spent.** That missing
price is the most expensive number in the sport — and imposing it yourself
is exactly what the stuck protocol of Chapter 18 is for. Concretely, the
budget makes three contest decisions arithmetic instead of feelings:

1. **The resubmit decision.** A resubmit that is wrong costs twenty penalty
   minutes *and* the keyboard time it took. A resubmit preceded by a real
   diagnosis (the verdict reproduced locally, the cause found) is worth far
   more than its twenty minutes; a blind resubmit is a twenty-minute donation
   plus a time donation, made to nobody.
2. **The parking decision.** A problem at three WAs and forty minutes has
   consumed forty minutes of the only resource the score does not track.
   Parking it is not losing — it is refusing to pay the invisible price
   twice (§17.6's morale section is where parking gets its emotional cover).
3. **The endgame decision.** With minutes left, a solved-and-stable problem
   is worth protecting; a half-solved one is worth the remaining time only
   if the remaining gap is modelable in the time left. The budget tells you
   what an AC is worth at the margin: it moves the solve count and adds its
   penalty line — nothing more.

That is the chapter's one program doing the chapter's real work: not
computing scores for the judges (they do that), but giving the team a
measurable price for the decisions the score leaves unpriced.

## 17.6 Conflict, momentum, morale — the five-hour emotional arc

Teams do not lose contests in the model stage; they lose them in the
hours 2–4, when the modeling is hard, the verdicts are mixed, and three
people have been sharing one keyboard for two hours. The emotional arc has
a shape, and the shape is predictable enough to manage.

**Hour 1 — confidence.** The easy problems fall; the team is fast and
certain. The risk is overconfidence: the scan (§17.4's opening) gets
skipped, and the team commits to the first problem that looks fun instead
of the first that pays. The discipline: the scan happens even when hour 1
is going well, because hour 1 is exactly when the team can afford it.

**Hours 2–3 — the grind.** The middle of the pack: hard-ish problems,
longer models, the first real WAs. This is where conflict lives — two
members disagree about which problem to attack, or about whether the
current approach is right. The resolution protocol is evidence, not volume:
the disagreement is settled by the cheapest experiment that distinguishes
the options (a five-minute paper trace, a brute-force check on a small
case, one diagnostic submission with a hypothesis attached). If the
evidence cannot be had in ten minutes, the problem is **parked** — named,
noted with its current state (§17.3's note item 3), and released. Parking
is not failure; §17.5.4 just computed what unparking costs.

**Hour 4 — triage.** The solve count is known; the remaining time is
scarce. The team's job inverts: from "solve everything possible" to "spend
the remaining minutes where the marginal solve is most likely". The
verifier's clock reports become the team's steering wheel, and the
algorithm lead's job is to say no — to the attractive new idea, to the
problem that "only needs twenty more minutes", to the resubmit without a
diagnosis.

**Hour 5 — resolve.** The endgame rule (§17.4's queue, §17.8's item 7):
nothing is started that cannot be finished. Working solutions are protected
(no changes without a reproduction and a fix), the last submissions go to
the highest-confidence candidate, and the final minutes are spent verifying
what is already AC rather than gambling it.

**Momentum** is the fuel of the arc, and it is asymmetric: one early AC
lifts the whole team; three WAs on "an easy" problem drain it. The restart
ritual for a drained team is mechanical, not motivational: park the problem
with a full note, switch roles (§17.2's handoff), and take the highest-
confidence parked model from the queue. Momentum comes from shipped things,
so the cure for a stalled team is always a smaller shipped thing.

**Morale after the clock.** The retro is analysis, not trial: what models
were right, what the verdict history says, what the drill list (§17.7)
should add. Blame is structurally unavailable — the format gave the team
one keyboard, and every failure below is a procedure failure, which is a
fixable thing. Teams that survive five hours together and retro honestly
are the teams that advance.

## 17.7 Team drills that build instinct

Every procedure above is a drill before it is a habit. Four drills, in the
order teams should run them — each isolates one lane, and each is cheap
enough to run weekly:

**Pair keyboarding (the typing lane).** Two members, one keyboard, one
problem: the *driver* types, the *navigator* describes — without touching
the keyboard and without looking at the code the driver is not allowed to
see. Swap every ten minutes. What it builds: the keyboarder's discipline of
executing a model instead of re-solving it (§17.2), and the navigator's
precision — "describe the loop, not the variable names" — which is exactly
the skill the algorithm lead needs to hand off a model.

**Blind keyboarding (the handoff, hardened).** The navigator writes the
full solution on paper; the driver types it without seeing the paper; at
the end they compare with the written version. What it builds: the note
discipline of §17.3 at its extreme — if a written model cannot be typed by
a stranger, the model was not finished. Do this once a month; it is humbling
by design.

**The paper contest (the modeling lane).** The whole team solves a problem
set on paper — no machine at all — with one member acting as the "judge",
handing back verdicts for the paper solutions' outputs on small cases.
What it builds: modeling and edge-case derivation at full speed, with the
keyboard bottleneck removed entirely, so the team feels what unlimited
parallel paper work looks like — and then experiences the squeeze of
converting it all to one submission stream at the end.

**Role-swap sprints (the rotation).** A timed mini-contest (three problems,
sixty minutes) in which the team *must* rotate roles at announced intervals
— every fifteen minutes, whoever is driving becomes the verifier, and so
on. What it builds: the one-sentence handoff and the note sheet as load-
bearing infrastructure; a team that cannot rotate has no idea what its notes
are worth until this drill tells it.

The drills are not extras for the strong team — they are the training
version of the format's arithmetic. A team that has never pair-keyboarded
will crowd the keyboard under pressure (§17.4); a team that has never
rotated will lose its notes at the first handoff. Run them until the
procedure is boring, because under pressure the team runs on boredom.

## 17.8 Chapter pitfalls checklist

The mistakes this chapter exists to prevent, each tied to something above:

1. **The crowd.** One keyboard, three people leaning on it (§17.4). The
   paper lanes exist to be used; an unused modeler is a wasted mind.
2. **Emergent roles.** Nobody was named driver/lead/verifier, so at minute
   180 three people think they are the algorithm lead (§17.2).
3. **Nameless problems.** "That warehouse one" costs ten seconds of re-
   reading per reference; names cost ten seconds per problem, once (§17.3).
4. **Notes as an afterthought.** The team reconstructs its own dead ends
   because nothing was written down when it was proven (§17.3).
5. **Blind resubmits.** Twenty penalty minutes plus keyboard time, donated
   to nobody — the budget of §17.5 prices it exactly.
6. **The invisible price.** Unsolved WAs cost the score nothing and the
   clock everything; a team that ignores this pays twice on every stuck
   problem (§17.5.4).
7. **No endgame rule.** Hour 5 starts a new problem at minute 280 (§17.6).
8. **Unrotated state.** The team's knowledge lives in one member's head,
   and rotation reveals it was never written down (§17.2, §17.7).

## 17.9 Drills: predict, then run

Each drill is a prediction you should be able to make from the chapter
alone; every answer below was empirically reproduced before publication —
each is the verbatim output of a committed fixture or binary, and the
reproduce line says how.

**D1.** The worked contest of §17.5.2 — nine submissions, four solves.
What are the four penalty lines and the team total?
**Answer:** `A 45 0 45 / B 80 2 120 / C 150 1 170 / F 290 0 290`,
`solved: 4`, `penalty: 625`. B's acceptance at minute 80 is preceded by two
WA submissions (30, 55) → 80 + 40 = 120; D and E were never solved and are
invisible. Reproduce: fixture `op17_1_penalty_example`.

**D2.** A problem gets a WA at minute 10, an AC at 20, and two more WAs at
30 and 40. What penalty does it contribute?
**Answer:** 40. Only WAs strictly before the first acceptance count: one WA
→ 20 + 20·1 = 40. The WAs after the AC cost nothing — the score banked t
at minute 20. Reproduce: fixture `op17_1_penalty_wa_after_ac` (the two
extra WAs are in the committed stress boundary list; the fixture itself is
the one-WA-after case).

**D3.** A team submits eight wrong solutions across two problems and
solves neither. What does the score line say?
**Answer:** `solved: 0`, `penalty: 0` — and that zero is the chapter's
strategic point: the eight submissions cost the score nothing and the team
eight submissions' worth of clock (§17.5.4). Reproduce: fixture
`op17_1_penalty_unsolved`.

**D4.** A problem takes four WAs (minutes 20, 40, 60, 80) and an AC at
minute 100. Another problem is AC'd clean at 110 with one WA after it.
What is the full output?
**Answer:**
`B 100 4 180 / Z 110 0 110 / solved: 2 / penalty: 290`. The first problem:
100 + 20·4 = 180. The second: the WA at 130 is after the AC → 110 + 0.
Alphabetical order puts B first. Reproduce: fixture
`op17_1_penalty_multiwa`.

**D5.** What is the largest possible penalty under the stated constraints
(300 submissions, minutes 1–300), and which log achieves it?
**Answer:** 6,280, achieved by 299 WAs on one problem at minutes 1–299 and
the AC at minute 300: 300 + 20·299 = 6,280, with `solved: 1`. No legal log
scores higher — and 6,280 is three orders of magnitude inside 32-bit range,
which is why §17.5.3's bound check licenses the accumulator it licenses.
Reproduce: fixture `op17_1_penalty_max`.

## 17.10 Where this chapter leads

This chapter gave the team's procedure: roles with one-sentence handoffs
(§17.2), names and notes (§17.3), two lanes with paper-first discipline
(§17.4), a priced view of every submission decision (§17.5), and a managed
emotional arc (§17.6). The chapters that follow spend the procedure:

- **Chapter 18** takes the clock: the opening scan and difficulty ranking,
  the two-minute smell test, the stuck protocol that gives §17.5.4's
  invisible price its formal rules, and the debugging discipline (binary-
  search debugging, minimal reproducers) that makes §17.5's resubmit
  decision affordable.
- **Chapter 19** takes the keyboard: robust code written fast, assertions
  and self-checks during the contest, systematic testing (samples, then the
  edge-case list the verifier derives), and the final-submission discipline
  that protects an AC.
- **Chapter 1** stays relevant: the six-stage loop (read → model → budget →
  implement → test → submit) is what the lanes of §17.4 are industrializing,
  and the penalty budget of §17.5 is the budget stage of that loop, priced
  in the only currency the judge counts.

The habit this chapter asks of you is small and strange: **practice the
handoff before you need it.** Run one drill this week — pair keyboarding,
ten minutes, one swap — and write one sentence of notes per problem you
solve. The procedure is cheap on a Tuesday; it is the difference between
three individuals and one team on the Saturday five hours after the format
has already decided the bottleneck.

*End of chapter. Code: `code/ch17_icpc_team_dynamics/` — 1 program (the
original problem), 6 hand-derived fixtures, 12/12 checks passing under
`./run_tests.sh` (each fixture run twice: plain `-O2` + ASan/UBSan), zero
warnings under `-Wall -Wextra`, 2 stress scripts (seed 171717 × 100 random
chronological logs plus eight committed boundary cases — empty log, all-WA,
WAs after the AC, double acceptances, interleaved runs, a ten-WA solve, two
full 26-problem logs; seed 171818 × 3 rounds at the stated maximum of 300
submissions, slowest max-scale run 0.002 s) cross-checking every answer
against an oracle that shares no code with the solution — the oracle groups
the log by problem and takes the first acceptance as a minimum with a
strict-below WA filter, where the C++ makes one chronological pass with
per-problem state. Verification notes, honestly recorded: every fixture
expectation is hand-derived in `tests/make_fixtures.py` (the derivations
are written out next to each value) and cross-checked against
`tests/oracles.py` before the program is trusted; the worked example of
§17.5.2 and all five drill answers are verbatim captures of committed
fixture output.*
