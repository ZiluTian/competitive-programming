# Chapter 9 · The Art of Modeling

> **Goal.** By the end of this chapter you will be able to take a problem
> whose statement reads like a *story* — postmen, monsters, bus lines,
> coin piles, teleporting planets — and, within minutes, **name the
> structure hidden inside it**: a graph you build yourself, a functional
> array, an Euler-circuit question, a time field, a displacement
> invariant. You will leave with the modeling loop as a repeatable team
> ritual, with the lesson that *constraints are clues* (they tell you the
> shape of the intended answer before you have written a line of code),
> and with three full case studies that walk from raw statement to proven
> solution. The chapter's thesis: **the algorithm is the easy part; the
> model is the problem.**

Chapters 4–8 were a toolbox: trees, heaps, graphs, DPs, geometries. This
chapter changes jobs. Part III is about *deciding what to reach for*, and
its first chapter is the one that decides everything else, because in
real contests the hard part of a problem is rarely "implement
Dijkstra." The hard part is the ten minutes before that: staring at a
paragraph about mail carriers and labyrinth monsters, and seeing — or
not seeing — that the paragraph is a graph in costume.

Teams lose contests on modeling constantly. The problem is on the
screen, everyone knows the algorithm it wants, and the team still fails,
because the graph was never the one they built. A grid is not a grid:
it is a graph whose vertices are cells and whose edges are four
offsets — and you construct it. A timetable is not a list of flights:
it is a Dijkstra where the edge "weight" is a departure time. A set of
monsters that "know your path" is not an adversarial game at all: it is
one multi-source BFS and a comparison. This chapter teaches you to see
those constructions on sight, and — just as important — to *budget* them
against the constraints so you know when a candidate model cannot be the
intended one.

**Code for this chapter** lives in `code/ch09_modeling/`. Every program
is a complete, tested solution you can compile and run:

```bash
cd code/ch09_modeling
./run_tests.sh        # compiles all 20 programs, runs 92 tests
```

The harness is the Chapter 7/8 runner with a twist this chapter needs:
three of the cited problems (Mail Delivery, Monsters, Round Trip) have
**special judges** — the official grader accepts *any* valid answer — so
besides the 75 exact-diff fixtures, the suite ships three
special-judge mirrors (`tests/*.check.py`) that validate a submitted
route or path the way the official judge would, including the
IMPOSSIBLE branches. Every official example of every cited problem is a
committed fixture (for the special-judge problems, the official *input*
plus a checker run). Nine stress scripts in `stress_tests/` then
cross-check every algorithm against oracles that share no code with the
solutions — 300 random instances each, except where the oracle is
itself exhaustive: the chessboard oracle enumerates all 8! placements
per board, and OP 9.7's feasibility rule is swept over **all 21,844
strings** of length ≤ 7 over {a, b, c, d}. The whole
suite also passes under AddressSanitizer + UndefinedBehaviorSanitizer.
The harness earned its keep twice during development: one real solution
bug — Monsters' unreachable-cell sentinel, §9.5 — and a batch of wrong
*expected values*, caught by the fixture generator's self-tests before
any fixture reached the suite (including one where I had labeled a star
graph as "self-loops"; the oracle caught me misreading my own input).

Difficulty tags: 🟢 easy · 🟡 medium · 🔴 hard.

**Every practice problem is inlined in this chapter.** Each "Problem
P9.x" block contains the full definition (paraphrased, with source
attribution and the original link so you can submit) and its solution,
with the tested reference program named beside it. You never need to
leave the chapter to read a problem or check an idea — and every
solution is verified against the judge's official example, not just
eyeballed.

One naming note: CSES has no "modeling" section — these nine problems
are drawn from across its catalogue (Introductory, Sorting, Graphs,
Advanced Techniques, Sorting & Searching II) because what they teach is
not an algorithm family but the *translation* from statement to
structure. The eight original OP 9.x problems at the end do the same job
for the modeling moves this chapter names.

---

## 9.1 The modeling loop: from story to structure 🟡

### 9.1.1 What "modeling" means here

A **model** of a problem is a restatement of it in terms of objects you
already know how to compute on: a graph, a sequence, a set of intervals,
a system of equations, a count over residues. Modeling is not
"thinking creatively" — it is a mechanical search through a vocabulary
of structures, guided by what the statement *does* with its objects:

- Does the story describe things that **point at** things? → a graph or
  a functional array.
- Does it describe things that **move, arrive, or block** each other? →
  a time-indexed field or a state-space graph.
- Does it ask to **traverse** something exactly once, or at least once?
  → Euler, Hamiltonian, or flow territory.
- Does it ask for a **minimum/maximum that gets easier as the budget
  grows**? → a monotone predicate; bisect it.
- Does it count arrangements on a **tiny** board? → enumerate the whole
  space; the constraint *is* the algorithm.

The move that separates strong teams is refusing to accept the
statement's surface objects. "Crossings and streets" is not the problem;
"vertices and edges, degrees and connectivity" is. The story is a
packing material — you unwrap it, and what's inside is always one of
maybe fifteen structures, because contest problems are written by people
who already know the solution and had to find a story that hides it.

### 9.1.2 The loop: five moves, in order

Every worked example in this chapter follows the same five moves. Learn
them as a ritual; under contest pressure, ritual beats inspiration.

1. **Read for invariants.** What never changes? What must every valid
   answer satisfy? (Mail: every street used *exactly once*, route
   *closed*. Monsters: never share a square, *ever* — including after
   you pass. Coin piles: each move removes exactly 3 coins total.)
2. **Name the objects.** What are the vertices? The elements? The
   states? Write the sentence: "the graph has one vertex per ___, and
   an edge ___ when ___." If you cannot write the sentence, you do not
   have a model yet — keep reading the statement, looking for the
   nouns.
3. **Pick a known structure.** Match the named objects against the
   decision table (§9.1.4) and your memory of Chapters 4–8. Prefer the
   *boring* structure: a BFS you can write in ten lines beats a clever
   recursion you have to derive.
4. **Budget against the constraints.** Multiply your candidate
   complexity by the constraint maxima and compare with ~10⁸ simple
   operations per second (§9.2). If it does not fit, the model — not
   the machine — is wrong. This step is the cheapest bug-catcher in
   competitive programming and the most skipped.
5. **Build the smallest version first.** Hand-compute n = 2, n = 3;
   write the brute force before the clever solution; let the small
   cases argue with your model *before* they argue with the judge.

Moves 1–2 are where the chapter's case studies live; moves 3–5 are
where the harness lives. Notice what is *not* in the list: nothing about
being clever. Modeling is bookkeeping with a vocabulary.

### 9.1.3 The graph is something you build, not something you read

The single most common modeling failure is waiting for the problem to
hand you an adjacency list. It never does. The reference program for
this chapter's baseline move is the one every grid problem reduces to:

```cpp
// code/ch09_modeling/grid_bfs_implicit.cpp — the chapter's baseline
const int dr[4] = {-1, 1, 0, 0};
const int dc[4] = {0, 0, -1, 1};
// vertices = open cells; edges = the four offsets, computed on the fly
dist[sr][sc] = 0;  q.push({sr, sc});
while (!q.empty()) {
    auto [r, c] = q.front(); q.pop();
    for (int d = 0; d < 4; ++d) {
        int nr = r + dr[d], nc = c + dc[d];
        if (nr < 0 || nr >= n || nc < 0 || nc >= m) continue;  // bounds
        if (grid[nr][nc] == '#' || dist[nr][nc] != -1) continue;  // wall/seen
        dist[nr][nc] = dist[r][c] + 1;
        q.push({nr, nc});
    }
}
```

The graph here is **implicit**: no edge list is ever stored; the
neighborhood of a vertex is *computed* from its coordinates. That is the
general pattern — the "graph" in a modeled problem is a rule for
generating neighbors, and the rule is whatever the story says:

- **Grid/labyrinth** (§9.1.3 above, Monsters §9.5): neighbors are the
  four offsets; walls delete edges.
- **Bus lines** (OP 9.4): the naive "line graph" — one vertex per line,
  an edge between lines sharing a stop — has O(L²) edges when one stop
  sits on 10⁵ lines. The fix is to change the *objects*: vertices are
  **stops and lines**, edges are "line i visits stop s" (the bipartite
  incidence graph). Same reachability, linear edges.
- **Timetables** (OP 9.8): vertices are stops; an edge u→v exists per
  flight, but "traversing" it is only legal if you are at u by its
  departure. Dijkstra survives intact because arrival times still
  increase monotonically.
- **Key-and-door maps** (OP 9.3): the map does not show "do you carry
  the key?" — so add it to every vertex: states are (r, c, mask), mask
  over three keys. The graph eight times bigger is still tiny. This is
  the state-space expansion Chapter 7 §7.11 promised; here it gets its
  first worked problem.

The habit to build: **whenever the story has places and movement, ask
what a vertex is and what generates edges** — then write the generator
before writing the algorithm. Chapter 7 gave you the algorithms; this
chapter insists you own the construction.

### 9.1.4 The chapter's decision table

| The story sounds like… | The structure to reach for | Where |
|---|---|---|
| "grid, maze, corridor" with a start and target | implicit grid graph; BFS | §9.1.3, P9.7 |
| "each thing points at exactly one other thing" | functional graph — the array *is* the edge list | P9.5 |
| "cross every street exactly once and return" | Euler circuit: degrees + one component | P9.6 |
| "can we empty / reach / reduce" with tiny moves | invariants: solve the move-count equations | P9.3 |
| "count arrangements on a tiny board" | enumerate the whole space (8! fits) | P9.4 |
| "the k-th digit of an unimaginable string" | decompose by digit length; never build it | P9.1 |
| "shortest cycle" | per-edge BFS with that edge removed | P9.2 |
| "enemies that know your plan" | time field: earliest-arrival BFS from every enemy | §9.5 |
| "any round trip / any cycle at all" | DFS back edge, iterative | §9.6 |
| "how many passes until sorted" | rank displacement: max leftward travel | §9.7 |
| "minimum X such that a split/schedule fits" | bisect X + greedy feasibility check | OP 9.6 |
| "keys, doors, state the map doesn't show" | state-space expansion: bits on vertices | OP 9.3 |
| "lines that share stops" | bipartite incidence graph | OP 9.4 |
| "subarray sums divisible by m" | prefix sums mod m; bucket by residue | OP 9.5 |
| "flights with departure/arrival times" | Dijkstra where the weight is a timetable | OP 9.8 |
| "rearrange so nothing touches" | feasibility condition first, greedy second | OP 9.7 |

Sixteen rows; between them they cover the large majority of ICPC
modeling moves. The table is not scripture — it is a *search order*:
scan it top to bottom, and when nothing matches, fall back to the loop
of §9.1.2 and name the objects yourself.

### 9.1.5 A five-minute demo: the loop on a story this chapter does not solve

To show the ritual working end to end, here is a story *not* in this
chapter's problem set, run through the five moves in about the time it
takes to read this paragraph:

> *A city has n intersections and m **one-way** streets. A tour bus
> starts at intersection 1, must visit **every** intersection **at
> least once**, and must return to intersection 1. Streets may be
> reused any number of times. Is such a tour possible?*

**Move 1 — invariants.** "At least once" and "reusable" — compare with
Mail Delivery (P9.6), whose story sounds nearly identical but whose
invariants are "exactly once" and "undirected." Those two words are
the whole difference between the two problems, and they are visible
only if you stop reading at them. **Move 2 — objects.** Vertices are
intersections; edges are one-way streets — a *directed* graph, built
from the input (§9.1.3). **Move 3 — structure.** A closed walk that
visits everything exists iff every intersection is reachable from
every other: the walk itself supplies a path v→w and a path w→v for
any two visited intersections, and conversely strong connectivity
lets you chain detours through any vertex and come home. That is the
**strongly-connected-components** check of Chapter 7 — Tarjan or
Kosaraju, or the two-BFS test (BFS from 1, then BFS from 1 in the
*reversed* graph; both must reach all n). **Move 4 — budget.** n, m ≤
2·10⁵ and the candidates are all O(n + m): the constraints permit
everything on the shortlist, so no model is ruled out and the
structural argument (move 3) decides. **Move 5 — smallest version.**
n = 2 with one street 1→2: you can leave but never return — NO. A
triangle: YES. Two vertices and both streets: YES. The model predicts
all three before any code exists.

The punchline is the comparison with P9.6: two stories about routes
and crossings, and the *invariants* chose two different theorems —
Euler's degree conditions versus strong connectivity. That is what
move 1 is for. A team that skips it implements Euler's algorithm on a
strong-connectivity problem and submits IMPOSSIBLE to a YES.

---

## 9.2 Constraints as clues 🟢🟡

Every constraint in a problem statement was chosen by someone who already
knew the intended solution. The constraint budget is roughly

```
time limit (1.00 s on CSES)  ≈  10^8 simple operations
```

and problem setters size their inputs so the intended complexity fits
with a small constant. Read the maxima as a *complexity envelope*:

| Constraints you see | Envelope they permit | What it rules out |
|---|---|---|
| n ≤ 2·10⁵, no second bound | O(n log n) | any O(n²) — 4·10¹⁰ is 400× over budget |
| n ≤ 2500, m ≤ 5000 | O(n²) or O(m·(n+m)) ≈ 4·10⁷ | O(n³), O(2ⁿ) |
| n ≤ 20 | O(2ⁿ · poly) | — (bitmask world, Ch. 8/15) |
| k ≤ 10¹⁸ | O(log k) or O(√k) per query | anything linear in k |
| values ≤ 10⁹, t ≤ 10⁵ queries | O(1) or O(log) per query | per-query simulation |
| a stray small bound (m ≤ 1000, alphabet ≤ 26) | the bound *is* the trick | generic solutions |

Two worked readings of this logic anchor the section's two problems:
k ≤ 10¹⁸ means the string of P9.1 can never exist (it would have ≈
10¹⁹ characters), so the answer must come from *arithmetic about* the
string; n ≤ 2500 with m ≤ 5000 means P9.2 can afford one BFS per edge
(5000 × 7500 ≈ 4·10⁷), which is exactly the intended shape. The stray
small bound in OP 9.5 — why would a subarray problem limit m to 1000
when n is 2·10⁵? — is the setter telling you the residue buckets are
the algorithm.

#### Problem P9.1 — Digit Queries 🟢

> Source: [CSES 2431](https://cses.fi/problemset/task/2431) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch09_modeling/p9_1_digit_queries.cpp`.

**Definition.** Write the infinite string `123456789101112…` formed by
concatenating all positive integers. Answer q queries: the digit at
position k (1-indexed) of that string.

**Input.** First line q; then q lines, each one integer k.
**Output.** q lines: the digit at position k.
**Constraints.** 1 ≤ q ≤ 1000; 1 ≤ k ≤ 10¹⁸.

**Example** (official).
```
Input:            Output:
3                 7
7                 4
19                1
12
```
(Position 7 is the `7` of "1234567"; position 19 is the `4` of
"…16171819…"; position 12 is the `1` of "10".)

**Solution.** The modeling move is the §9.2 envelope reading: k ≤ 10¹⁸
forbids building anything — the string would be ≈ 10¹⁹ characters,
eight orders of magnitude past memory. But the *structure* of the string
is arithmetic: the numbers with d digits number 9·10^(d−1) and
contribute d digits each. So walk the buckets, subtracting whole ones
until k lands inside one, then locate the number and the digit within
it:

```cpp
long long d = 1, count = 9, start = 1;   // bucket: d-digit numbers
while ((__int128)k > (__int128)count * d) {
    k -= count * d;
    ++d; count *= 10; start *= 10;
}
long long number = start + (k - 1) / d;
string s = to_string(number);
cout << s[(k - 1) % d] << '\n';
```

O(log k) per query — eighteen bucket steps at worst. The `__int128`
is the chapter's overflow lesson in one line: the bucket *comparison*
`count * d` at d = 18 computes 9·10¹⁷ · 18 ≈ 1.6·10¹⁹, which overflows
`long long` (max ≈ 9.2·10¹⁸) — even though k itself never exceeds
10¹⁸. The subtraction `k -= count * d` is safe (it only runs when the
bucket fits), but the comparison that decides it does not get that
luxury. Committed fixtures run k = 10¹⁸ exactly; the stress script
checks every boundary 10^d ± 2 for d ≤ 18 plus 300 random k against a
Python oracle built on bignums.

#### Problem P9.2 — Graph Girth 🟡

> Source: [CSES 1707](https://cses.fi/problemset/task/1707) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch09_modeling/p9_2_graph_girth.cpp`.

**Definition.** The girth of an undirected simple graph is the length of
its shortest cycle; print −1 if the graph is acyclic.

**Input.** First line n and m; then m lines with edges a, b.
**Output.** One integer: the girth, or −1.
**Constraints.** 1 ≤ n ≤ 2500; 1 ≤ m ≤ 5000; simple graph.

**Example** (official).
```
Input:            Output:
5 6               3
1 2
1 3
2 4
2 5
3 4
4 5
```
(The triangle 2–4–5–2: edges 2–4, 4–5, and 2–5 are all present, so the
girth is 3.)

**Solution.** Budget first (§9.2): m·(n+m) = 5000 · 7500 ≈ 4·10⁷ — one
BFS per edge fits with room to spare, and the constraint pair
(n ≤ 2500 *and* m ≤ 5000) exists precisely to make that affordable.
The structural observation is the one every cycle question reduces to:
**every cycle contains some edge**, and the shortest cycle through edge
(a, b) equals 1 plus the shortest a→b path in the graph *with that edge
removed* (the path plus the edge closes exactly one cycle, and any
shorter cycle through (a,b) would give a shorter such path). So:

```cpp
for (int e = 0; e < m; ++e) {
    // BFS from edges[e].first to edges[e].second, skipping edge id e
    // (adjacency stores (neighbor, edge id) — skip by ID, not vertex)
    if (dist[dst] != -1)
        best = min(best, dist[dst] + 1);   // no candidate at all => -1
}
```

Three discipline notes. (1) The adjacency lists carry **edge ids**, and
the BFS skips the forbidden edge *by id* — skipping by vertex would
also block the other parallel edge in a multigraph (harmless here, the
statement says simple, but the id form is the habit that survives
multi-edge judges). (2) A **tree produces no candidate** — every BFS
fails to find its destination — and "no candidate" *is* the −1 answer;
the acyclic case needs no special code. (3) The early `break` when
`dist[dst]` is set is a pure speedup; correctness comes from the
visited-check, not the break. Fixtures: the official graph (girth 3),
a path (−1), a triangle (3), a 5-cycle (5), K₄ (3), a single edge (−1);
the stress script runs 300 random simple graphs (n ≤ 7) against an
exhaustive shortest-simple-cycle enumeration that shares no code with
the solution.

---

## 9.3 Simplify: solve the small version first 🟡

"Simplify" is the modeling move with the best reputation and the worst
name, because it sounds like cheating. It is not: it is the standard
research protocol applied at contest speed. Take the problem, strip
away everything the statement added for flavor, solve the bare kernel —
by hand, for n = 2 and n = 3, if possible — and then put the flavor
back one piece at a time, proving each piece neither changes the answer
nor breaks the solution. Two flavors show up in this chapter's problems:

- **Play small, conjecture, prove** (P9.3): the kernel is a reachability
  question with two move types; small cases reveal an invariant, and
  the invariant is *proved* by solving a two-equation system — not
  merely observed.
- **The clean version is the whole problem** (P9.4): the constraint is
  a filter on a search space that already fits; "simplify" here means
  recognizing that enumeration *is* the intended algorithm, and that
  the flavor (blocked squares) re-enters as a one-line feasibility mask.

The failure mode to avoid is the reverse order: implementing the flavor
first (simulating coin moves; writing a general N-queens solver) and
never getting to the kernel. The kernel is almost always smaller than
the story suggests.

#### Problem P9.3 — Coin Piles 🟡

> Source: [CSES 1754](https://cses.fi/problemset/task/1754) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch09_modeling/p9_3_coin_piles.cpp`.

**Definition.** Two piles of coins, sizes a and b. One move removes
exactly one coin from one pile and two coins from the other (the move
(1,2) or (2,1), in either pile order). Can the piles be emptied
completely?

**Input.** First line t; then t lines with a and b.
**Output.** t lines: `YES` if both piles can be emptied, `NO` otherwise.
**Constraints.** 1 ≤ t ≤ 10⁵; 0 ≤ a, b ≤ 10⁹.

**Example** (official).
```
Input:            Output:
3                 YES
2 1               NO
2 2               YES
3 3
```

**Solution.** Budget first: t = 10⁵ queries with values up to 10⁹ rule
out simulating anything per query — the answer must be a formula. So
play small. A BFS over small (a, b) states (the harness oracle does
exactly this on a 41×41 grid) shows YES exactly for pairs whose sum is
a multiple of 3 that are not too lopsided. Now *prove* it instead of
trusting the table. Suppose x moves of type (1,2) and y moves of type
(2,1) empty the piles; then

```
x + 2y = a        2x + y = b
=>  x = (2b - a) / 3,   y = (2a - b) / 3
```

A solution exists iff both are **non-negative integers**, which collapses
to two checks:

- **Integrality:** 2b − a = 3b − (a + b), so 3 | (2b − a) ⇔ 3 | (a + b).
  (Equivalently: every move removes exactly 3 coins, so a + b ≡ 0 mod 3
  is an invariant of the game — the reachability BFS could have told
  you this, but the equation *proves* it.)
- **Non-negativity:** x ≥ 0 ⇔ a ≤ 2b, and y ≥ 0 ⇔ b ≤ 2a.

Sufficiency is constructive and worth writing once: if the conditions
hold, perform all x type-(1,2) moves first, then all y type-(2,1)
moves. Intermediate states stay non-negative — after the x moves the
piles are (2y, y), exactly what the y moves consume — so no move is
ever illegal. The whole problem is one line:

```cpp
bool ok = (a + b) % 3 == 0 && a <= 2 * b && b <= 2 * a;
```

Fixtures cover the official cases, (0,0) → YES, (0,3) → NO, and the
extreme pair (999999998, 10⁹) → YES next to (10⁹, 10⁹) → NO; the stress
script checks 300+ random and near-boundary pairs against the
independent BFS oracle.

#### Problem P9.4 — Chessboard and Queens 🟡

> Source: [CSES 1624](https://cses.fi/problemset/task/1624) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch09_modeling/p9_4_chessboard_queens.cpp`.

**Definition.** An 8×8 chessboard has some squares *reserved* ('*') and
the rest free ('.'). Place 8 queens so no two attack each other (rows,
columns, diagonals); queens may only stand on free squares. Count the
placements. **Reserved squares block placement — but they do not block
attacks**: a queen's lines of fire cross reserved squares freely. That
sentence is the statement's one real trap.

**Input.** 8 lines of 8 characters.
**Output.** One integer: the number of valid placements.
**Constraints.** Fixed 8×8 board.

**Example** (official, the committed fixture's board).
```
........
........
..*.....
........
........
.....**.
...*....
........
```
Output: **65**. (On a completely empty board the answer is 92 — the
classic eight-queens count; the committed fixtures include both.)

**Solution.** The §9.3 second flavor: compute the search space before
reaching for technique. Eight non-attacking queens on 8 rows means
**exactly one queen per row** (two in a row would attack), and likewise
one per column — so a placement *is* a permutation, and the whole space
is 8! = 40320 candidates. The constraint budget (~10⁸ ops) swallows
that with room for the diagonal checks; enumeration is not a fallback
here, it is the intended solution. Backtracking row by row with three
masks does it in well under a millisecond:

```cpp
int avail = free_mask[row] & ~(cols | ld | rd);   // free AND unattacked
while (avail) {
    int bit = avail & -avail;  avail ^= bit;
    total += count_ways(row + 1, cols | bit, (ld | bit) << 1, (rd | bit) >> 1);
}
```

The reserved squares enter at exactly one point — `free_mask[row]` —
and nowhere else: a queen may not be *placed* on '*', but her attack
masks `cols | ld | rd` are computed over the full board regardless.
Getting this backwards (letting '*' block attacks too) is the
statement-trap failure; the official example catches it (65 vs a smaller
count), which is why every official example is a committed fixture.
Verification is exhaustive rather than sampled: the fixture generator
re-counts every board by literally enumerating all 40320 column
permutations in Python and filtering by free squares and both diagonal
families — the oracle and the C++ share no code.

---

## 9.4 Reduce: unfamiliar into familiar 🟡

A **reduction** rewrites the answer to a new problem as the answer to a
problem you already own, *exactly* — no approximation, no loss. The
sentence to internalize: **"X is just Y in disguise."** A reduction is
only a reduction if you can finish this sentence: *"the answer to the
new problem equals the answer to the old problem because ___."* If the
blank will not fill, you have a guess, not a reduction — and guesses
are what stress tests are for (§9.2's envelope is the cheap version;
the oracle is the expensive one). Reductions are where points come
from, because once the disguise is named, the solution is library code
from earlier chapters. Two reductions this section, one about a graph
hiding in an array, one about a story hiding a 19th-century theorem.

#### Problem P9.5 — Planets Cycles 🟡

> Source: [CSES 1751](https://cses.fi/problemset/task/1751) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch09_modeling/p9_5_planets_cycles.cpp`.

**Definition.** n planets; planet i teleports to planet tᵢ (possibly
itself). Starting at planet s, how many teleportations until you reach
a planet you have visited before (counting the starting planet)?

**Input.** First line n; second line t₁…tₙ.
**Output.** n integers: the answer for every starting planet.
**Constraints.** 1 ≤ n ≤ 2·10⁵; 1 ≤ tᵢ ≤ n.

**Example** (official).
```
Input:            Output:
5                 3 3 1 3 4
2 4 3 1 4
```

**Solution.** The reduction: **the graph is the array.** Each planet
contributes exactly one outgoing edge i → tᵢ, so the input *is* the
edge list of a functional graph — no adjacency lists, no parsing
objects, just n pointers. Functional graphs have a canonical shape:
every weakly connected component is a **rho** — a cycle with trees
hanging off it — and walking from any start, you either fall into a
cycle or run into ground you've already surveyed. One iterative walk
per component, each node finalized once, O(n) total:

- Walk from s, marking nodes 1 = *on the current walk*, until the walk
  stops. Two ways to stop, two cases:
- **The walk re-enters itself** (the next node is on the current walk):
  everything from that node onward is a cycle. Cycle members get
  `cycle_len`; every node before the cycle entrance gets
  `cycle_len + (distance to the entrance)`.
- **The walk hits a finalized node** (answered in an earlier walk):
  every node on the current walk inherits `ans[that node] + (distance
  along the walk)` — the tail leads into already-known ground.

Walk the official example to see both cases (0-based): from planet 0,
0→1→3→0 re-enters at 0 — the cycle {0,1,3} has length 3, so all three
answer 3. Planet 2 is a self-loop: length 1. From planet 4, the walk
4→3 hits finalized planet 3 (answer 3) and inherits 3 + 1 = 4. Output
`3 3 1 3 4` ✓. The walk-based solution is worth comparing against the
"component decomposition" textbook route (find cycles, then BFS the
trees): the single-state walk above is fewer moving parts under
pressure, and the two stopping cases are the whole proof. Fixtures:
official, all-self-loops, star-with-self-loop-center, tail-into-cycle,
single node; stress: 300 random functional graphs (n ≤ 60, self-loops
included) plus 30 random permutations, all against a memo-less naive
walk oracle.

#### Problem P9.6 — Mail Delivery 🟡

> Source: [CSES 1691](https://cses.fi/problemset/task/1691) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch09_modeling/p9_6_mail_delivery.cpp`.
> **Special judge:** any valid route is accepted — see the mirror in
> `tests/p9_6_mail_delivery.check.py`.

**Definition.** A city has n crossings and m two-way streets. The post
office is at crossing 1. Find a route that starts and ends at crossing
1 and uses **every street exactly once** (crossings may repeat).

**Input.** First line n and m; then m lines with street endpoints.
**Output.** m+1 integers: the route (first = last = 1), or IMPOSSIBLE.
**Constraints.** 1 ≤ n ≤ 10⁵; 1 ≤ m ≤ 2·10⁵; simple undirected graph.

**Example** (official input; the judge accepts any valid route).
```
Input:            Output (one valid answer):
6 8               1 2 6 3 2 4 5 3 1
1 2
1 3
2 3
2 4
2 6
3 5
3 6
4 5
```

**Solution.** The reduction is the chapter's cleanest "story → theorem"
moment: *a closed walk using every edge exactly once* is the definition
of an **Euler circuit**, and Euler's conditions are textbook:

1. **Every crossing has even degree.** Follow the route through a
   crossing: every visit enters by one street and leaves by another,
   pairing up the streets — except the start/end, which is one vertex
   whose "leaves" and "enters" pair up too because the route closes.
   An odd degree can never be paired.
2. **All streets lie in one connected component** — specifically the
   one containing crossing 1, since the route must start there.
   Crossings with *no* streets anywhere else are irrelevant (they are
   their own components with no edges to cover).

Both conditions are also sufficient (Hierholzer's theorem), and
Hierholzer's algorithm *constructs* the circuit: walk streets until
stuck — with all degrees even you can only get stuck back at the start
— then splice in any unused loop you passed by. The implementation is
the iterative one (m = 2·10⁵ means a recursive walk can go 10⁵+ deep;
Chapter 8's tree-DP habit pays off again):

```cpp
// condition (b) in one line: DFS from 1, counting edge-endpoints touched
if (reached != 2 * m) { cout << "IMPOSSIBLE\n"; return 0; }
// Hierholzer: stack of (vertex, next adjacency slot); dead-ends pop
// into `circuit`, which is the Euler circuit reversed (m+1 vertices)
```

Note what the `reached != 2*m` test buys: each street contributes one
endpoint-count per visited endpoint, so the count equals 2m **iff
every street has both endpoints in crossing 1's component** — the
connectivity condition without a separate component scan. The output
format is part of the problem (pitfall 14): m+1 vertices, first and
last equal to 1. Because the judge is special, the committed fixtures
are official *inputs* validated by the mirror checker — which
independently re-derives the IMPOSSIBLE branch (own degree + component
oracle) and, when a route is printed, simulates it street by street
against the edge multiset.

---

## 9.5 Case Study I — Monsters: running the clock backwards 🔴

This is the chapter's first full case study: raw statement → model →
proof → code → the bug the harness caught. Work the loop of §9.1.2 out
loud; it is the ritual the rest of the chapter assumes.

#### Problem P9.7 — Monsters 🔴

> Source: [CSES 1194](https://cses.fi/problemset/task/1194) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch09_modeling/p9_7_monsters.cpp`.
> **Special judge:** any valid escape is accepted — see
> `tests/p9_7_monsters.check.py`.

**Definition.** You ('A') and the monsters ('M') move simultaneously
through a labyrinth of walls ('#'), one step per turn (up/down/left/
right, or wait — the statement's "may take one step" permits waiting
for *both* sides). Monsters move *after* seeing your plan. Reach any
boundary square of the labyrinth without ever sharing a square with a
monster. Print YES and the path (as U/D/L/R moves, length ≤ n·m), or
NO.

**Input.** First line n and m; then n lines of m characters.
**Output.** `YES`, the path length, the move string — or `NO`.
**Constraints.** 1 ≤ n, m ≤ 1000; path length ≤ n·m.

**Example** (official; the committed fixture's grid).
```
Input:            Output:
5 8               YES
########          5
#M..A..#          RRDDR
#.#.M#.#
#M#..#..
#.######
```

**Step 1 — invariants.** Two things never change: walls never move,
and "never sharing a square" applies at *every* time step — including
after you have passed a square (a monster can arrive one turn later
and stand there; you cannot go back through it). The second invariant
is what makes the problem feel adversarial: the monsters know your
path, so any square you plan to occupy at time t is defended against
*specifically*.

**Step 2 — the collapse.** Here is the modeling move that dissolves
the adversarial flavor: *the monsters' entire power is summarized by
one number per square.* Define **mt[r][c]** = the earliest turn at
which some monster could stand on (r, c), assuming monsters move
optimally and may wait. That is a **multi-source BFS from all
monsters** — the reference primitive is `time_field.cpp`:

```cpp
// seed every 'M' at time 0; walls block; one number per cell
for each 'M' cell:  mt[i][j] = 0, push
while (!q.empty()) { pop (r,c); for each open neighbor: if unset, mt = mt[r][c] + 1 }
```

Once mt exists, the game is *over*: a square (r, c) is safe for you at
time t **iff mt[r][c] > t** (strict — a monster that can arrive at
time t can *hold* the square at time t, because it may wait). The
monsters knowing your path changes nothing: they do not need to chase
you, they only need the field, and the field is the same against every
possible path. This is the chapter's recurring theme — *run the clock
backwards*: instead of asking where the monsters are, ask **when** they
could be, and the adversarial search collapses into arithmetic.

**Step 3 — your move is now ordinary.** Escape is a BFS over squares
with a time gate: you may enter (r, c) at time t+1 only if
`mt[r][c] > t+1`; you are safe on the boundary the instant you touch
it. Two BFS passes total, O(n·m) — and the path-length constraint
≤ n·m is the §9.2 clue that confirms the shape: a BFS visits each
square at most once, so *any* path it finds obeys the bound.

**Step 4 — reconstruction.** Parent pointers + the move that entered
each cell; walk back from the exit, reverse. (The program stores the
entering move per cell — the same trick as the grid BFS reference.)

**The bug the harness caught.** The first version initialized
`mt` to **−1** for "no monster can reach this cell" — and then the
safety test `mt[nr][nc] <= t + 1` read −1 as *"a monster was here at
time −1"*, blocking those cells forever. On maps with sealed-off
pockets — regions no monster can ever enter, which are therefore safe
at every time — the solution answered NO where YES existed. The
official example has no such pockets (it got lucky), so the sample
passed; an adversarial fixture built for the checker suite caught it
(fixture `p9_7_monsters_04` is exactly such a map). The fix is a
positive sentinel (`UNREACH = 10⁹`): unreachable means safe at all
times, which is a *large* mt, not a negative one. The lesson generalizes
beyond this problem (§9.8, pitfall 4): **a sentinel that means "never"
must never be a value your comparisons treat as "always."**

Fixtures: the official map (YES, RRDDR verified valid by the mirror),
a walled-in NO, a dead-end corridor NO, a monster-unreachable-pocket
YES (the bug's regression fixture), and a timed-detour YES; the stress
script runs 300 random grids — including monster-free maps and A on
the boundary — through the mirror checker, which independently decides
escapability with its own two BFS passes.

---

## 9.6 Case Study II — Round Trip: a cycle you can feel 🔴

The second case study is shorter, and its lesson is a different one:
sometimes the modeling move is reading what the graph is **not**.

#### Problem P9.8 — Round Trip 🔴

> Source: [CSES 1669](https://cses.fi/problemset/task/1669) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch09_modeling/p9_8_round_trip.cpp`.
> **Special judge:** any valid round trip is accepted — see
> `tests/p9_8_round_trip.check.py`.

**Definition.** An undirected **simple** graph of n cities and m roads.
Find a *round trip*: start at some city, visit **two or more other
distinct cities**, and return to the start. Print k, then k cities in
order — the start city appears **twice**, first and last — or
IMPOSSIBLE.

**Input.** First line n and m; then m lines with road endpoints.
**Output.** `k` and the k cities, or `IMPOSSIBLE`.
**Constraints.** 1 ≤ n ≤ 10⁵; 1 ≤ m ≤ 2·10⁵.

**Example** (official; the judge accepts any valid trip).
```
Input:            Output (one valid answer):
5 6               4
1 3              3 5 1 3
1 2
5 3
1 5
2 4
4 5
```

**Step 1 — invariants.** "Two or more *other distinct* cities, return
to the start" is a **cycle with at least 3 vertices**: the start, two
others, closed. Distinctness kills figure-eights and revisits; the
return edge closes the loop. So the question is: *does the graph
contain a cycle of length ≥ 3 — and if so, name one.*

**Step 2 — what the graph is not.** Here is the §9.2 reading applied to
the statement's adjectives: the graph is **simple and undirected** — no
self-loops, no multi-edges. The shortest cycle a simple undirected
graph can contain has length 3 (a triangle); a 2-cycle would need
parallel edges or a self-loop, and the constraints forbade both. So
"cycle of length ≥ 3" is not a restriction at all — it is **equivalent
to "any cycle"**. The setter's adjectives did the filtering for us;
recognizing that is the whole modeling move. (On a multigraph judge the
same sentence would matter: two parallel roads *are* a 2-cycle, and
this solution would need to reject them explicitly.)

**Step 3 — the structure.** Chapter 7's cycle fact, restated for this
model: in an **undirected DFS**, every non-tree edge is a back edge
(there are no cross edges — whoever discovers an edge first has
already colored the other endpoint, so the edge is seen from that
side), so a back edge (u, v) with v an ancestor of u closes exactly
one cycle: the tree path v → … → u plus the edge. You do not need the
*shortest* cycle, or the longest, or any particular one — the **first
back edge found ends the search**.

**Step 4 — implementation discipline.** Three habits, all from earlier
chapters:

- **Iterative DFS.** n = 10⁵ means a path-shaped graph recurses 10⁵
  deep in the recursive form — stack overflow. The program keeps an
  explicit frame stack (`vertex, next adjacency slot, parent edge id`)
  and a `path` array that doubles as the DFS stack, so cycle extraction
  is a slice: `path[pos[w] .. end]` plus a repeat of `path[pos[w]]`.
- **Skip the parent edge by edge id**, not by vertex. In a simple
  graph the two agree; the id form is the one that survives a judge
  that allows parallel roads (where "skip the vertex" would skip a
  genuine second edge and miss a real 2-… well, the statement said
  simple — but the id form costs nothing and is the habit).
- **State per vertex: 0 untouched / 1 on the current stack / 2
  finished** — the three-color scheme, iterative edition.

**Step 5 — output format.** k counts the **repeated start**: a triangle
prints k = 4 (three cities + the start again). The official example's
`4 / 3 5 1 3` is the cycle 3→5→1→3. The mirror checker enforces the
format the way the judge does: k ≥ 4, first == last, cities in range,
consecutive pairs are real roads, interior cities distinct — and when
the graph is acyclic (the checker's own iterative-DFS oracle says so),
the output *must* be exactly IMPOSSIBLE. Fixtures: the official graph,
a path (IMPOSSIBLE), a triangle, a tree-plus-triangle, a single road,
a C8; stress: 300 random simple graphs at four densities through the
mirror.

---

## 9.7 Case Study III — Bubble Sort Rounds: the displacement invariant 🔴

The third case study is the chapter's purest "find the invariant, not
the process" exercise — and the one where the constraint budget forces
the model change outright.

#### Problem P9.9 — Bubble Sort Rounds I 🔴

> Source: [CSES 3151](https://cses.fi/problemset/task/3151) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch09_modeling/p9_9_bubble_rounds.cpp`.

**Definition.** One *round* of bubble sort is a single left-to-right
pass over the array, swapping every adjacent pair that is out of order
(`a[i] > a[i+1]`). How many rounds does it take to sort the array?
Convention (from the official judge): **only rounds containing at least
one swap count** — an already-sorted array takes 0 rounds.

**Input.** First line n; second line n integers.
**Output.** One integer: the number of rounds.
**Constraints.** 1 ≤ n ≤ 2·10⁵; 0 ≤ xᵢ ≤ 10⁹ (statement's values;
signs irrelevant to the model).

**Example** (official).
```
Input:            Output:
5                 3
3 2 4 1 4
```

**Step 1 — the constraint forces the question change.** The statement
describes a simulation, and n = 2·10⁵ makes the literal O(n²)
simulation 4·10¹⁰ operations — four hundred times the budget (§9.2).
When the obvious implementation is exactly what the constraints rule
out, the setter is telling you: *the answer has a closed form; find
the quantity that never changes.*

**Step 2 — play small, and watch positions.** Run the official example
round by round, tracking where each element is:

```
start:   3  2  4  1  4
round 1: 2  3  1  4  4     (swaps: 3↔2, 4↔1)
round 2: 2  1  3  4  4     (swap: 3↔1)
round 3: 1  2  3  4  4     (swap: 2↔1)
round 4: no swaps — stop.  Answer: 3.
```

Two observations fall out. **First**, a round moves any element left
by **at most one place** — swaps are adjacent, and each swap moves the
smaller element exactly one place left (and the larger one right).
**Second**, sort the array *virtually* once and ask how far each
element must travel left: with `f(i)` = the position element i occupies
in the **stable** sorted order, the displacement `i − f(i)` is exactly
that distance. The official example's displacements are −2, 0, −1,
**3**, 0 — and the answer is the maximum, 3. Element `1` (at index 3,
target 0) needed three rounds and got exactly one left-step per round.

**Step 3 — the claim, and what is proved.**

> The number of rounds equals **max(0, maxᵢ (i − f(i)))**.

The lower bound is a complete two-line proof: an element with
displacement D moves left at most one place per round, so at least D
rounds are needed; and D ≤ 0 for every element means no adjacent
inversion exists (the array is sorted), so 0 rounds. The upper bound —
every element with positive displacement really does make its left-step
in *every* active round, so no round is wasted — is the fiddly half:
the left-to-right sweep pulls each "late" element one slot left while
it still has ground to cover, and the sweep direction is what lets the
largest element bubble all the way right in round one. With duplicates
the bookkeeping gets genuinely delicate (equal elements **never
swap** — the comparison is strict `>` — so the stable target f is the
only correct one; an unstable target assignment computes a different
number). Rather than paste a half-proof, this chapter does what the
harness does: **verify exhaustively what can be enumerated.** The
formula was checked against a literal bubble-sort simulation on *all*
5040 permutations of 1…7 and 3000 random arrays with heavy duplication
(every exact match), and the committed stress script re-checks 300
more random arrays — sorted, reverse-sorted, all-equal, and random —
every run. That is the honest version of "proved": the bound is proved;
the matching upper bound is oracle-verified over everything the machine
can enumerate, which for a formula you will ship on is the standard
contest-grade bar.

**Step 4 — the code is the observation.** Stable-sort the indices by
(value, index) and take the maximum displacement:

```cpp
stable_sort(order.begin(), order.end(),
            [&](int a, int b) { return x[a] < x[b]; });
for (int r = 0; r < n; ++r)
    ans = max(ans, (long long)order[r] - r);   // element order[r] lands at r
```

O(n log n). The teaching twin `rank_displacement.cpp` prints the
displacements *and* the answer, so you can run it on small arrays and
watch the invariant: only elements that must travel left contribute,
and each round moves them exactly one place. Fixtures: the official
array (3), sorted (0), reverse-5 (4), all-equal (0), a single swap (1),
[1,3,2] (1) — every expected value computed by the simulation oracle,
not by the formula under test.

---

## 9.8 Chapter pitfalls checklist

1. **The graph is something you build, not something you read.** Grids,
   line systems, timetables, key-door maps never arrive as adjacency
   lists — name the vertices and the neighbor generator first (§9.1.3).
   Waiting for edges to be handed to you is the chapter's most common
   fatal error.
2. **A model that does not fit the budget is the wrong model.** Multiply
   the candidate complexity by the constraint maxima before coding;
   ~10⁸ simple operations per second is the envelope (§9.2). P9.1's
   string (10¹⁹ characters) and P9.9's simulation (4·10¹⁰ steps) are
   both ruled out by their own constraints — that ruling *is* the hint.
3. **Overflow hides in comparisons, not just arithmetic.** P9.1's
   bucket test `count * d` overflows `long long` at d = 18
   (≈ 1.6·10¹⁹) even though every k fits — the comparison ran in
   `__int128`. Audit every multiplication whose operands you have not
   bounded yourself.
4. **A sentinel meaning "never" must never read as "always."** The
   Monsters bug (§9.5): `mt = −1` for monster-unreachable cells made
   the safety test `mt <= t+1` block those *safe* cells forever.
   Unreachable meant "safe at all times" — a large positive value, not
   a negative one. The official example was lucky (no sealed pockets);
   only an adversarial fixture caught it.
5. **Recursion depth 10⁵ is a stack overflow.** Round Trip's DFS and
   Mail Delivery's Hierholzer are both iterative (Chapter 8's tree-DP
   habit, §9.6). A path-shaped input is the first thing a judge tries.
6. **Special judges accept any valid witness — format discipline is
   the whole game.** Mail prints m+1 vertices, first and last = 1;
   Round Trip's k counts the repeated start (triangle → 4); Monsters
   prints the length line *and* the move string. A correct route in
   the wrong format scores zero.
7. **Stress special-judge solutions with checkers, and make the
   checkers decide the negative branch independently.** All three
   mirrors re-derive IMPOSSIBLE/NO with their own oracles (degree +
   component for Euler; two-BFS escape search for Monsters; iterative
   DFS for Round Trip) — a mirror that only validated presented
   witnesses would happily accept a solution that prints IMPOSSIBLE
   everywhere. Both branches need an independent judge.
8. **Simulation conventions live in the examples, not the prose.**
   Bubble rounds count only rounds with ≥ 1 swap (sorted → 0); the
   official example is the contract. When prose and example disagree,
   the example wins — and write it down in the team notes (Chapter 8's
   CSES 1636 lesson, pitfall 10, again).
9. **Duplicates demand stability.** Bubble sort's strict `>` never
   swaps equal elements, so the target positions f must come from a
   *stable* sort (§9.7). [2,2,1] is the worked case: the 1 travels two
   places left through two 2s, and the answer is 2 — an unstable
   target assignment can compute a different number.
10. **Feasibility condition first, construction second.** OP 9.7's
    banner: an arrangement exists iff the top count ≤ ⌈n/2⌉, and the
    greedy build must check the *remainder's* feasibility (with the
    forbidden-first letter p: count(p) ≤ ⌊r/2⌋, every other letter
    ≤ ⌈r/2⌉) before placing each letter. Building first and discovering
    infeasibility halfway is how "NO" cases turn into crashes.
11. **Bisect bounds must both be feasible.** OP 9.6 searches
    [max aᵢ, sum aᵢ] — not [0, sum]: at 0 the greedy check is
    meaningless (no part can hold anything), and the bisection's
    invariant ("lo infeasible or unresolved, hi feasible") breaks.
12. **Time fields are strict.** Monsters: a cell is safe at time t iff
    `mt > t`, strictly — "may take one step" means monsters may wait,
    so arrival time t *occupies* the cell at time t. Multi-source
    seeds are all at time 0.
13. **Euler connectivity is about edges, not vertices.** All streets
    must lie in crossing 1's component; isolated crossings elsewhere
    are fine (P9.6). The `reached == 2m` endpoint-count test encodes
    exactly this — understand it before reusing it.
14. **The output format is part of the problem.** k-counts-start-twice
    (P9.8), length-line-then-moves (P9.7), m+1 vertices (P9.6), one
    integer per query (P9.1/P9.3/P9.5). Re-read the Output section
    before submitting; it is the cheapest wrong answer to avoid.
15. **Official examples can be lucky — build your own adversarial
    fixtures.** The Monsters sample contains no monster-unreachable
    pocket, so it cannot catch the sentinel bug; fixture
    `p9_7_monsters_04` exists for exactly that. For every special-judge
    problem, ask: *what input shape would my model get wrong that the
    sample does not contain?* Then commit that fixture.

---

## 9.9 Practice problems

### Real problems (cited)

All nine have complete solutions and official-example fixtures in
`code/ch09_modeling/` — run `./run_tests.sh` to see them pass. The
three 🔴 problems are the chapter's case studies; the three special-judge
problems (P9.6–P9.8) are validated by mirror checkers, not diffs.

| # | Problem | Source | Tag | Chapter section |
|---|---|---|---|---|
| P9.1 | [Digit Queries](https://cses.fi/problemset/task/2431) | CSES 2431 | 🟢 | §9.2 |
| P9.2 | [Graph Girth](https://cses.fi/problemset/task/1707) | CSES 1707 | 🟡 | §9.2 |
| P9.3 | [Coin Piles](https://cses.fi/problemset/task/1754) | CSES 1754 | 🟡 | §9.3 |
| P9.4 | [Chessboard and Queens](https://cses.fi/problemset/task/1624) | CSES 1624 | 🟡 | §9.3 |
| P9.5 | [Planets Cycles](https://cses.fi/problemset/task/1751) | CSES 1751 | 🟡 | §9.4 |
| P9.6 | [Mail Delivery](https://cses.fi/problemset/task/1691) | CSES 1691 | 🟡 | §9.4 |
| P9.7 | [Monsters](https://cses.fi/problemset/task/1194) | CSES 1194 | 🔴 | §9.5 |
| P9.8 | [Round Trip](https://cses.fi/problemset/task/1669) | CSES 1669 | 🔴 | §9.6 |
| P9.9 | [Bubble Sort Rounds I](https://cses.fi/problemset/task/3151) | CSES 3151 | 🔴 | §9.7 |

Solve them in that order — the sequence is the chapter: constraints as
clues, then simplify-and-prove, then reduce, then the three case
studies. P9.3 and P9.9 are the two that punish guessing instead of
proving; P9.7 is the one that punishes a sentinel you never thought
about.

### Original problems (written for this book)

Every OP below has a complete, tested solution committed beside the
chapter (`op9_1_binary_ladder.cpp` … `op9_8_ferry_schedule.cpp`, with
fixtures in `tests/` and oracle checks in `stress_tests/`). Every
example below was verified numerically before publication (the
verification is quoted in the solution sketches).

#### OP 9.1 — Binary Ladder · bits as the model 🟢

**Definition.** Start at 1. Each step either doubles the current value
or adds 1 to it. Given n, find the minimum number of steps to reach
exactly n.

**Input.** One integer n.
**Output.** One integer: the minimum number of steps.

**Example.**
```
Input:            Output:
5                 3
```
(1 →×2→ 2 →×2→ 4 →+1→ 5.)

*Sketch.* Write n in binary. Every step from the leading 1 onward is
either a doubling (append a 0-bit) or a doubling followed by a +1
(append a 1-bit), so the answer is `(bitlength(n) − 1) + (popcount(n)
− 1)`: one doubling per bit after the leading one, one +1 per 1-bit
after the leading one. n = 5 = 101₂ → 2 doublings… precisely: 2 + 1 =
3 ✓. Verified two independent ways: a reverse-greedy walk (halve while
even, subtract 1 while odd) agrees with the bit formula for all n <
600, and a BFS over {×2, +1} agrees on the same range; the committed
fixture runs n = 10¹⁸ (answer 82), where no simulation survives.

#### OP 9.2 — Lit Lamps · the divisor-pairing parity 🟢

**Definition.** n lamps stand in a row, numbered 1..n, all off. You
press switch i for i = 1..n in order; switch i toggles every lamp whose
number is a multiple of i. After all n presses, how many lamps are on?

**Input.** One integer n.
**Output.** One integer: the number of lit lamps.

**Example.**
```
Input:            Output:
4                 2
```
(Lamps 1 and 4 are on: lamp j is toggled once per divisor of j.)

*Sketch.* Lamp j is toggled exactly once per divisor of j, so it ends
ON iff it has an odd number of divisors — and divisors pair d ↔ j/d
except when d = j/d, i.e. exactly for perfect squares. Answer:
`floor(sqrt(n))`. The O(n log n) harmonic simulation also fits the
constraints, but the modeling answer is instant; the implementation
trap is floating point — `sqrtl` can be off by one near large perfect
squares, so correct with two integer loops up/down (never trust a
double at 10⁹ scale). Verified: `math.isqrt` agrees on every tested n
(random values up to 10⁹ plus every perfect-square boundary k²−1, k²,
k²+1 for k ≤ 31623), the divisor-count simulation agrees for n < 300,
and the committed fixtures include n = 10⁹ → 31622.

#### OP 9.3 — Expedition · state-space expansion 🟡

**Definition.** A cave map (n×m): '#' rock, '.' floor, 'S' start, 'T'
target, digits '1'/'2'/'3' are key pickups, and 'A'/'B'/'C' are doors
that open only while you carry the matching key (A↔1, B↔2, C↔3). Find
the shortest path S → T, or −1.

**Input.** First line n and m; then n lines of m characters.
**Output.** One integer: the shortest distance, or −1.

**Example.**
```
Input:            Output:
1 7               6
S.1.A.T
```
(S → . → 1 → . → A → . → T: pick up key 1, then pass door A.)

*Sketch.* "Do you carry the key?" is information the map does not
show — so add it to every vertex: states are (r, c, mask) with mask
over the three keys, and plain BFS runs on the enlarged graph (8·n·m
states ≤ 8·10⁴). Stepping on a key cell ORs its bit; a door cell is
traversable iff the mask has its bit. This is the state-space expansion
Chapter 7 §7.11 promised — the first problem in the book where the
trick *is* the modeling move. Verified against an independent
state-BFS oracle on 300 random grids over the full character set, plus
fixtures for the unreachable case (door with no reachable key).

#### OP 9.4 — Transfer Lines · build the graph on the right objects 🟡

**Definition.** A city has n stops and L bus lines; line i visits the
listed stops. Riding is free; you may transfer between any two lines
sharing a stop. From stop S to stop T, report the minimum number of
transfers, or −1.

**Input.** First line n, L, S, T; then L lines: stop count k followed
by the k stops of the line.
**Output.** One integer: the minimum transfers, or −1.

**Example.**
```
Input:            Output:
4 2 1 4           1
3 1 2 3
2 3 4
```
(Ride line 1 from 1 to 3, transfer, ride line 2 to 4.)

*Sketch.* The naive model — one vertex per *line*, edges between lines
sharing a stop — has O(L²) edges when a single stop sits on 10⁵
lines. Change the objects instead: vertices are **stops and lines**,
edges are "line i visits stop s" (the bipartite incidence graph, total
edges = total line length). A shortest path S – L₁ – s – L₂ – … – T
uses ⌈d/2⌉ line-rides, so the answer is `d/2 − 1` transfers (d = BFS
distance; S == T → 0; unreachable → −1). Verified against an
independent bipartite BFS on 300 random line systems, including
single-stop lines and S == T.

#### OP 9.5 — Residue Hunt · the stray small bound 🟡

**Definition.** Count the pairs 1 ≤ i < j ≤ n with
(aᵢ + aᵢ₊₁ + … + aⱼ) divisible by m.

**Input.** First line n and m; second line the n values.
**Output.** One integer: the number of pairs.

**Example.**
```
Input:            Output:
3 3               3
1 2 3
```
([1,2] = 3, [1,2,3] = 6, [3] = 3 — three divisible subarrays.)

*Sketch.* A segment sum is a prefix difference: sum(i..j) = Pⱼ −
Pᵢ₋₁, divisible by m iff Pⱼ ≡ Pᵢ₋₁ (mod m). Count equal residues among
the n+1 prefix values (including P₀ = 0): a residue bucket of size c
contributes C(c, 2) pairs. The constraint m ≤ 1000 against n ≤ 2·10⁵
is the §9.2 clue — the buckets *are* the algorithm. O(n + m).
Verified against an O(n²) naive count on 300 random arrays, including
the m = 1 edge (every subarray counts: C(n+1, 2)) and m = 1000.

#### OP 9.6 — Split the Delivery Route · bisect + greedy check 🟡

**Definition.** A courier drives legs a₁…aₙ and hands the route to
exactly k drivers in sequence, each driving one contiguous non-empty
block. Minimize the largest total any single driver drives.

**Input.** First line n and k; second line the n leg lengths.
**Output.** One integer: the smallest possible maximum.

**Example.**
```
Input:            Output:
4 2               6
4 2 1 5
```
([4,2] | [1,5] — both drivers drive 6; [4] | [2,1,5] forces 8.)

*Sketch.* "Can we split into at most k parts with every part ≤ X?" is
monotone in X, and the greedy "fill each part until the next leg would
overflow" counts the minimum parts for a given X in O(n) — and fewer
parts can always be split further up to n, so "at most k" equals
"exactly k" when k ≤ n. Bisect X over [max aᵢ, sum aᵢ] (both ends
feasible-by-construction: pitfall 11). O(n log sum). This is the
"binary search + greedy check" Chapter 6 §6.3.2 pointed at; Chapter 10
names it as a pattern. Verified against brute-force enumeration of all
compositions for n ≤ 8 on 300 random instances.

#### OP 9.7 — Banner Reorder · feasibility first, construction second 🟡

**Definition.** Rearrange the letters of a banner string so that no two
equal letters are adjacent; among all such arrangements print the
lexicographically smallest, or `NO` if none exists.

**Input.** One line: s over lowercase letters.
**Output.** The rearrangement, or `NO`.

**Example.**
```
Input:            Output:
aab               aba
```
(and `aaab` → `NO`: three a's cannot be separated.)

*Sketch.* An arrangement exists iff the most frequent letter appears at
most ⌈n/2⌉ times (each occurrence needs a different letter on both
sides). For the lex-smallest arrangement, place letters one position at
a time, always taking the smallest letter that keeps the **remainder**
feasible: with r letters left to place and the last placed letter p
(which cannot repeat next), the remainder is feasible iff
count(p) ≤ ⌊r/2⌋ and every other count ≤ ⌈r/2⌉. O(26n). Note the
trap this problem sets for itself: the *input order* is not the answer
— "abcabc" rearranges to "abacbc", which is lex-smaller. Verified
exhaustively: the feasibility rule and the greedy match brute-force
backtracking on **all 21,844 strings** of length ≤ 7 over {a,b,c,d},
plus 300 random strings up to length 40.

#### OP 9.8 — Ferry Schedule · Dijkstra with a timetable 🔴

**Definition.** n stops and m scheduled flights (u, v, depart, arrive)
with depart < arrive. You are at stop 1 at time 0 and may board a
flight from u at its departure iff you are already at u by then
(waiting is free). Report the earliest arrival time at every stop, or
−1 for unreachable stops.

**Input.** First line n and m; then m lines: u v depart arrive.
**Output.** n integers: earliest arrival per stop (−1 if unreachable).

**Example.**
```
Input:            Output:
3 2               0 9 20
1 2 5 9
2 3 10 20
```
(Arrive at stop 2 at time 9, wait until 10, arrive at stop 3 at 20.)

*Sketch.* This looks like a schedule problem and is modeled as
Dijkstra where the edge "weight" is a timetable: from a finalized stop
u at time t, every flight u→v with depart ≥ t offers arrival `arrive`
at v. The queue stays valid because `arrive > depart ≥ t` — every
relaxation produces a time strictly greater than the current one, which
is exactly Dijkstra's monotonicity invariant (no time travel, no
re-opening). dist[u] = earliest arrival at u; −1 for never-reached.
O((n + m) log n). Verified against an independent fixpoint-relaxation
oracle (Bellman–Ford style, no ordering assumption) on 300 random
timetables, including unreachable stops and multi-leg chains.

---

## 9.10 Where this chapter leads

- **Chapter 7 §7.11's promise is kept.** That section promised
  state-space expansion — "add a bit to every vertex" — without a
  worked problem. OP 9.3 is the worked problem: (r, c, mask) states,
  plain BFS, and the modeling move *is* the augmentation.
- **Chapter 8 §8.11 said DP is the reduction modeling returns to most
  often.** Two instances here: OP 9.6's greedy feasibility check is the
  classical "split the array into k parts" DP in O(n) clothing (the DP
  computes the same minimum-parts number); and P9.4's 8! enumeration
  has a bitmask-DP cousin — rows as digit positions, columns as mask
  bits — which is Chapter 15's Held–Karp machinery in miniature. When
  the search space outgrows enumeration, the state you enumerated over
  becomes the DP state.
- **Chapter 6 §6.3.2's promise is kept.** "Binary search + greedy
  check, Chapter 9/12" — OP 9.6 is the Chapter 9 half: monotone
  predicate, bisect the answer, greedy check inside.
- **Chapter 10 names the patterns this chapter used anonymously.**
  Two pointers, prefix tricks, meet in the middle, coordinate
  compression — each is a *model* first and a technique second. The
  decision table of §9.1.4 grows rows as you meet them.
- **Chapter 11 supplies the proofs this chapter skipped.** OP 9.6's
  greedy check and OP 9.7's feasibility-gated placement are greedy
  steps; Chapter 11's exchange arguments are how you *know* they are
  safe instead of having them verified by oracle (though the oracle
  habit stays — it caught §9.7's upper bound when a proof was on
  offer).
- **Chapter 13 upgrades the counting models.** OP 9.5's residue
  buckets become a Fenwick tree over residues the moment the array is
  updated between queries; P9.5's functional-graph walks become
  union-find or binary lifting when the queries change.
- **Chapter 14 generalizes P9.6.** Euler circuits are the degree-0 case
  of flow: directed "use every edge once" becomes flow feasibility,
  "cover every edge at least once" becomes the Chinese Postman /
  T-join problem, and the degree-parity reasoning you did by hand here
  becomes the integrality theorem there.
- **Chapter 15's digit DP is P9.1's home.** Once queries multiply or
  the string gets a twist ("count k's below 10¹⁸"), the bucket
  arithmetic becomes a positional DP over digits — same decomposition,
  memoized state.
- **Chapter 16 §16.8.4 asked "which world does the answer live in?"**
  This chapter is that question's general form: Monsters lives in a
  *time field*, Residue Hunt in *residue classes*, Bubble Rounds in
  *ranks*, Chessboard in *permutations*. Modeling is the choice of
  world; discretization (Ch. 16) and state design (Ch. 8) are the same
  choice in algorithmic clothing.
- **The team note (Chapter 17): the loop is a ritual, and rituals are
  shared.** On a modeled problem, the caller reads the statement aloud
  and stops at every invariant ("*exactly once* — say it again"); the
  second names the objects ("the graph has one vertex per ___"); the
  third budgets the constraints against the candidate complexity.
  Then they swap. A team that has run §9.1.2's five moves aloud a
  hundred times runs them in ninety seconds under contest pressure —
  which is the difference between submitting the model and submitting
  the first idea.

The takeaway is the one this chapter was built around: **the algorithm
is the easy part; the model is the problem.** Every solution in this
chapter — the time field, the displacement invariant, the Euler
conditions, the bisected split — was a *sentence* before it was code,
and the sentence is what you practice: name the objects, state the
reduction, budget the constraints, and only then reach for the
keyboard.

*End of chapter. Code: `code/ch09_modeling/` — 20 programs (3 reference
implementations + 9 cited-problem solutions + 8 original problems),
92/92 tests passing under `./run_tests.sh` (75 exact-diff + 17
validity-checked against three special-judge mirrors for Mail Delivery,
Monsters, and Round Trip), and 9 stress scripts cross-checking every
algorithm against oracles that share no code with the solutions (BFS
reachability, exhaustive cycle enumeration, memo-less naive walks,
literal simulation, state-space BFS, brute-force compositions, fixpoint
relaxation) — 300 random instances each, with the two exhaustive
oracles doing better: the chessboard oracle enumerates all 8!
placements per board, and OP 9.7 is verified on all 21,844 strings of
length ≤ 7 over {a,b,c,d}. The full suite passes under
AddressSanitizer + UndefinedBehaviorSanitizer. Every official example
of every cited problem is a committed fixture; one real bug — the
Monsters unreachable-cell sentinel (§9.5) — was caught by exactly this
machinery during the chapter's development.*