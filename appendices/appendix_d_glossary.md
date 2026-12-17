# Appendix D · The Glossary

> The one sentence to use it by: **a term defined once here is a term
> the book never has to re-explain — the glossary is the shared
> vocabulary the whole book is written in.**

This appendix collects the book's jargon in one place: the notation the
book establishes and uses everywhere (§D.1), the contest results and
scoreboard language (§D.2), the algorithm and data-structure vocabulary
(§D.3), and the math terms (§D.4). Each book-specific term is
cross-referenced to the chapter that establishes it; the standard
contest and math terms are defined the way the field defines them. The
glossary is a reference, not a tutorial — the chapter cross-reference is
where the term is taught and tested.

## D.1 The book's own notation

Terms this book establishes and uses from there on (Ch. 1 §1.3 states
the first four).

- **OP x.y** — an *original problem* written for this book. Each carries
  a committed, tested solution under `code/` and a committed fixture for
  every worked example. (Ch. 1)
- **P x.y** — a *cited problem*: a real problem from CSES, Codeforces,
  LeetCode, or AtCoder, with a paraphrased statement, a verified link,
  and the chapter's tested solution. (Ch. 1; each technical chapter)
- **Drill** — a prediction you make from the prose alone, then reproduce
  with a committed binary or fixture. Every drill answer in the book was
  empirically reproduced before publication. (Ch. 1)
- **Difficulty tag** — the 🟢🟡🔴 scale: 🟢 routine, 🟡 needs a real
  idea, 🔴 contest-hard. (Ch. 1)
- **Fixture** — a committed `.in`/`.out` pair: the exact input and the
  exact expected output, verified before publication. Quoted output in
  the book is a fixture capture. (Ch. 1; every chapter's `tests/`)
- **Oracle** — an independent cross-check in a stress test that shares
  no code with the solution: a different mechanism over the same rule,
  so a bug in one is not mirrored in the other. (every chapter's
  `stress_tests/`)
- **Stress test** — randomized testing: many random *legal* instances,
  the solution checked against the oracle on each, plus committed
  boundary cases. (every chapter's `stress_tests/`)
- **Harness** — a chapter's test rig: `run_tests.sh` compiles every
  solution (`-std=c++20 -O2 -Wall -Wextra`), diffs stdout against the
  fixtures, and runs the stress suites. (every chapter's `code/`)
- **Colophon** — the verification-notes section at a chapter's or
  appendix's end: the harness statistics, and an honest record of how
  each claim was backed. (Ch. 22; the appendices)
- **The loop (six stages)** — read, model, budget, implement, test,
  submit: the book's smallest unit, run on every problem. (Ch. 1)
- **Roles** — the three-person team's jobs: the *primary keyboarder*
  (converts models into code), the *algorithm lead* (decides what to
  build), and the *verifier* (tests before submit). (Ch. 17 §17.2)
- **Growth band / growth zone** — the next rating tier up: problems you
  solve 20–50% of. The band practice should target, not the band you
  already own. (Ch. 20 §20.2)
- **Practice loop** — attempt → struggle → editorial → *reimplement from
  scratch*. The four steps of productive practice. (Ch. 20 §20.3)
- **Upsolve** — solving, after the contest, a problem you could not
  solve during it. The growth metric (Ch. 20 §20.6).
- **Review scheduler / spaced repetition** — the technique-review plan:
  intervals 1, 3, 7, 15, 31 days; a miss demotes, five successes
  graduate. (Ch. 20 §20.4)
- **Post-mortem** — the review after a contest: standings read
  honestly, verdict history walked, stuck moments dated, the upsolve
  list assigned. (Ch. 21 §21.5)
- **Mock contest** — a simulated contest run under real rules (the
  clock, the machine, the roles run not assumed). (Ch. 21 §21.4)

## D.2 Contest results & scoreboard jargon

The judge's verdicts and the scoreboard language a team lives by.

- **AC (Accepted)** — the submission passed every test case.
- **WA (Wrong Answer)** — the submission compiled and ran but produced
  incorrect output on at least one test.
- **TLE (Time Limit Exceeded)** — the submission exceeded the time limit
  on at least one test.
- **RE (Runtime Error)** — the submission crashed on at least one test
  (segmentation fault, failed assertion, division by zero).
- **MLE (Memory Limit Exceeded)** — the submission exceeded the memory
  limit on at least one test.
- **CE (Compile Error)** — the submission failed to compile.
- **Verdict** — the judge's result for one submission: one of
  AC / WA / TLE / RE / MLE / CE.
- **ICPC** — the International Collegiate Programming Contest: the
  format this book targets (three per machine, one machine, five hours,
  one submission stream).
- **Editorial** — the official or community solution-and-explanation
  published after a contest; the step-3 reading of the practice loop.
- **Subtask** — a partial-score grouping of test cases; passing some
  tests earns partial credit.
- **Scoreboard / standings** — the live ranking of teams by problems
  solved and penalty. (Ch. 21 §21.3)
- **Penalty** — the tie-break added for wrong submissions: in ICPC, 20
  minutes per WA before a problem's first AC. (Ch. 17 §17.5)
- **Freeze** — the end-of-contest scoreboard freeze: late submissions
  stop updating the standings, protecting the endgame. (Ch. 19 §19.7)

## D.3 Algorithm & data-structure terms

One-line definitions; the cross-reference is where the term is derived
and tested.

- **Dynamic programming (DP)** — solving by combining answers to
  overlapping subproblems. (Ch. 8)
- **Greedy** — building a solution step by step, each time taking the
  locally best option; correct only with a proof. (Ch. 11)
- **Exchange argument** — the greedy optimality proof: swap any optimal
  solution toward the greedy choice without making it worse. (Ch. 11)
- **Two pointers** — advancing two indices toward or away from each
  other to scan in O(n). (Ch. 5)
- **Sweep line** — sorting events and sweeping across them to compute
  in O(n log n). (Ch. 16)
- **Binary search / bisect** — halving a sorted search space in
  O(log n). (Ch. 5)
- **Segment tree** — a tree supporting range queries and point updates
  in O(log n). (Ch. 6, Ch. 13)
- **BIT / Fenwick tree** — a compact tree for prefix sums and point
  updates in O(log n). (Ch. 6)
- **DSU / union–find** — disjoint-set union: merge groups and answer
  "same group?" in near-O(1) (O(α(n))). (Ch. 6 §6.4)
- **Coordinate compression / discretization** — mapping large coordinate
  values to dense ranks `0..n−1` so they index an array. (Ch. 16)
- **Prefix sum** — an array of cumulative sums; O(1) range-sum queries.
- **Difference array** — the prefix-sum inverse; O(1) range updates,
  one prefix-sum pass to read back.
- **Hash map / hash set** — key→value and key-only containers with
  O(1) amortized operations. (Ch. 6)
- **Convex hull** — the smallest convex polygon containing a point set.
  (Ch. 16 §16.5)
- **Rotating calipers** — a pair of parallel lines rotated around a
  convex hull to compute its diameter and width. (Ch. 16 §16.5.2)
- **Bitmask** — an integer encoding a subset; DP over subsets runs in
  O(2ⁿ). (Ch. 8)
- **Popcount** — the number of set bits in an integer.
- **Topological sort** — a linear order of a DAG's vertices consistent
  with its edges. (Ch. 7)
- **Dijkstra** — single-source shortest paths with non-negative weights,
  O(E log V). (Ch. 7)
- **Bellman–Ford** — single-source shortest paths that handles negative
  weights and detects negative cycles. (Ch. 7)
- **Floyd–Warshall** — all-pairs shortest paths in O(V³). (Ch. 7)
- **Sieve** — precomputing a property (primes, divisor counts) for every
  value up to n in near-linear time. (Ch. 4)

## D.4 Math & number-theory terms

- **Mod / modulo** — the remainder after division; arithmetic "mod m"
  wraps at m.
- **Modular inverse** — a⁻¹ mod m with a·a⁻¹ ≡ 1 (mod m); exists iff
  gcd(a, m) = 1. (Ch. 4 §4.5)
- **gcd (greatest common divisor)** — Euclid: gcd(a, b) = gcd(b, a mod
  b). (Ch. 4)
- **lcm (least common multiple)** — lcm(a, b) = a·b / gcd(a, b).
- **φ (Euler's totient)** — the count of integers in 1..m coprime to m;
  φ(n) = n · ∏ₚ (1 − 1/p). (Ch. 4 §4.5)
- **Prime / composite** — a number > 1 with no divisors but 1 and
  itself / a number with a divisor other than 1 and itself.
- **Binomial coefficient C(n, k)** — the number of ways to choose k
  items from n; n! / (k!·(n−k)!). (Ch. 4 §4.6)
- **Factorial n!** — the product 1·2·…·n, with 0! = 1.
- **Catalan number Cₙ** — C(2n, n)/(n + 1); counts bracket sequences,
  balanced trees, and more. (Ch. 4 §4.7.2)
- **0-indexed / 1-indexed** — whether the first element sits at index 0
  or at position 1; the book's C++ code is 0-indexed.

## D.5 Pitfalls checklist

1. **A term used before it is defined.** The glossary exists so the
   book never re-explains; a reader meeting an undefined term should
   find it here, not guess.
2. **The glossary as a tutorial.** Each entry is a one-line definition
   plus a chapter cross-reference; the chapter is where the term is
   derived and tested, not this page.
3. **Book notation read as standard notation.** OP, P, drill, fixture,
   oracle, colophon, growth band are *this book's* terms (§D.1); the
   standard contest and math terms (§D.2–D.4) are defined the way the
   field defines them.
4. **A definition that drifts from the chapter.** Every book-specific
   definition here matches the cited chapter's usage; if a chapter
   changes a term, the glossary entry changes with it.

## D.6 Colophon

*End of appendix. This is a reference sheet, not a code artifact: every
book-specific term (§D.1) is cross-referenced to the chapter that
establishes it and matches that chapter's usage (the OP/P/drill/
difficulty-tag conventions are Ch. 1 §1.3's; the roles are Ch. 17
§17.2's; the growth band, practice loop, upsolve, and review scheduler
are Ch. 20's; the post-mortem and mock are Ch. 21's); the contest
verdicts and scoreboard terms (§D.2) are the field's standard meanings,
with the ICPC penalty (20 minutes per pre-AC WA) and the freeze
matching Ch. 17 §17.5 and Ch. 19 §19.7; the algorithm and math terms
(§D.3–D.4) are one-line definitions pointing to the chapters that
derive them. Verification notes, honestly recorded: no formula or
claim here is original to this appendix — it collects and cross-
references what the chapters already establish and test.*