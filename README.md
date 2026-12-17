# Competitive Programming — A Team's Handbook (working title)

A comprehensive, C++-first handbook for **ICPC-style team competitive programming**.
It is written to take a team from fundamentals to contest-ready, combining three
threads that most books keep separate:

1. **Concepts** — the algorithms and data structures you must know.
2. **Technique** — how to *think* about and solve contest problems.
3. **Strategy** — how a *team* wins a 5-hour contest.

## Read the book

**[→ Read it online](https://zilutian.github.io/competitive-programming/)** —
the web book, served from [`docs/`](./docs) via GitHub Pages. The canonical
sources are the Markdown chapters in [`chapters/`](./chapters); the web book
is generated from them by [`tools/build_book.py`](./tools/build_book.py) and
committed as a JSON asset. Book text is licensed [CC BY-NC 4.0](./LICENSE),
code under [MIT](./LICENSE).

> Working titles to choose from (or replace):
> - *Competitive Programming: A Team's Handbook*
> - *The ICPC Field Guide*
> - *Contest-Ready: Algorithms, Technique, and Teamwork in C++*

## Who it's for

Teams of three preparing for ICPC regionals and beyond. Assumes basic coding
fluency in C++ (loops, functions, arrays) but no prior contest experience.
Intermediate/advanced readers can skip ahead using the difficulty ratings on each
section.

## Structure at a glance

The book is organized in six parts, moving from foundations to contest mastery:

| Part | Theme | Chapters |
|------|-------|----------|
| I | Foundations | 1–3 |
| II | Core Algorithms & Data Structures | 4–8 |
| III | Problem-Solving Technique | 9–12 |
| IV | Advanced Topics | 13–16 |
| V | Contest Strategy & Teamwork | 17–19 |
| VI | Practice & Training | 20–22 |
| — | Appendices | A–E |

The full table of contents, with per-chapter goals and topic lists, lives in
[`outline.md`](./outline.md).

## Project layout

```
competitive/
├── README.md        ← this file: vision + how we work
├── LICENSE          ← split license: MIT (code) + CC BY-NC 4.0 (book text)
├── outline.md       ← detailed table of contents & chapter plan
├── chapters/        ← one Markdown file per chapter (added as we write)
├── code/            ← runnable C++ samples, one folder per topic
│   └── ...          ← each chapter's code, with a Makefile / test harness
├── tools/           ← build_book.py: chapters/*.md → docs/assets/volume1.json
├── problems/        ← curated problem sets & mock-contest problem lists
└── docs/            ← the web book (GitHub Pages): index.html + assets/
```

## Conventions we'll follow

- **Every chapter** follows the same shape: *Goal → Core idea → Worked examples →
  Reference implementation (C++) → Common pitfalls → Practice problems*.
- **Code is runnable.** Each code sample compiles with `g++ -std=c++20 -O2` and is
  tested against small inputs. Reference templates live in `code/`.
- **C++20** is the baseline (we use `<bits/stdc++.h>`, ranges, `std::span` where
  helpful) but every sample notes C++17 compatibility.
- **Difficulty tags** on topics/problems: 🟢 easy · 🟡 medium · 🔴 hard.
- **Problems** cite a source and rating where applicable (Codeforces/AtCoder/USACO
  style) so readers can find them.

## How we'll work (suggested next steps)

1. ✅ Lock the **outline** (`outline.md`) — react to structure, chapter order, scope.
2. ➡️ Pick a **sample chapter** to draft end-to-end so we can calibrate tone/depth.
   (Chapter 6 *Data Structures* or Chapter 9 *The Art of Modeling* are good tests.)
3. Set up the **code harness** (`code/` Makefile + test runner) alongside writing.
4. Iterate chapter by chapter; assemble the appendices last.

## Status

- [x] Project scaffolded
- [x] Outline v1 (now 22 chapters: geometry promoted to a full chapter, Ch. 16)
- [x] Sample chapter draft — **Ch. 6 Data Structures** (`chapters/ch06_data_structures.md`, ~14,500 words; every cited problem inlined with definition + tested solution)
- [x] Code harness — `code/ch06_data_structures/` (19 programs — 9 reference implementations + 10 problem solutions — **24/24 tests passing** via `./run_tests.sh`; every official example of every cited problem is a fixture)
- [x] **Ch. 7 Graph Algorithms** — complete (`chapters/ch07_graph_algorithms.md`, ~11,500 words; all 11 cited problems inlined with definition + tested solution)
- [x] Code harness — `code/ch07_graph_algorithms/` (21 programs — 10 reference implementations + 11 problem solutions — **41/41 tests passing** via `./run_tests.sh`: 29 exact-diff + 12 validity-checked against special-judge mirrors; 6 stress tests × 300 random graphs cross-check algorithms against each other and brute force)
- [x] **Ch. 16 Computational Geometry** — complete (`chapters/ch16_computational_geometry.md`, ~12,000 words; all 7 cited CSES problems inlined with definition + tested solution; integer-first precision discipline throughout; circle geometry carried by reference implementation + original problems since CSES has none)
- [x] Code harness — `code/ch16_computational_geometry/` (17 programs — 10 reference implementations + 7 problem solutions — **51/51 tests passing** via `./run_tests.sh`: 48 exact-diff + 3 validity-checked against a special-judge mirror for CSES 2195; 6 stress scripts × 300 random instances cross-check every algorithm against oracles sharing no code with the solutions)
- [x] **Ch. 8 Dynamic Programming** — complete (`chapters/ch08_dynamic_programming.md`, ~14,300 words; all 12 cited CSES problems inlined with definition + tested solution; the chapter's thesis is state sufficiency — derive the state, prove it carries enough information, then code; 8 original problems with brute-force-verified examples)
- [x] Code harness — `code/ch08_dynamic_programming/` (22 programs — 10 reference implementations + 12 problem solutions — **86/86 tests passing** via `./run_tests.sh`, all exact-diff; 6 stress scripts × 300 random instances cross-check every algorithm against oracles sharing no code with the solutions — BFS, subset/partition/merge-sequence/game-tree enumeration, top-down recursion; one real bug caught during development: the elevator phantom-ride off-by-one)
- [x] **Ch. 9 The Art of Modeling** — complete (`chapters/ch09_modeling.md`, ~11,200 words; all 9 cited CSES problems inlined with definition + tested solution; the chapter's thesis is *the model is the problem* — name the objects, state the reduction, budget the constraints; three full case studies — Monsters' time field, Round Trip's back-edge cycle, Bubble Sort's displacement invariant; 8 original problems with oracle-verified examples)
- [x] **Web book published** — `docs/` served by GitHub Pages at <https://zilutian.github.io/competitive-programming/>; the thirteen complete chapters render as lessons with sidebar TOC, search, and reading progress; regenerate with `python3 tools/build_book.py` after chapter edits
- [x] Code harness — `code/ch09_modeling/` (20 programs — 3 reference implementations + 9 problem solutions + 8 original-problem solutions — **92/92 tests passing** via `./run_tests.sh`: 75 exact-diff + 17 validity-checked against special-judge mirrors for CSES 1691/1194/1669; 9 stress scripts cross-check every algorithm against oracles sharing no code with the solutions (300 random instances each; chessboard and OP 9.7 verified exhaustively); full suite passes under ASan+UBSan; one real bug caught during development: the Monsters unreachable-cell sentinel)
- [x] **Ch. 10 Common Problem-Solving Patterns** — complete (`chapters/ch10_patterns.md`, ~14,500 words; all 10 cited CSES problems inlined with definition + tested solution; the chapter's thesis is *every pattern is a compressed theorem with a precondition* — recognition loop, decision table, budget arithmetic; two pointers/sliding window, prefix sums, event sweeps, greedy with exchange arguments, meet in the middle, XOR tries + linear basis, subset enumeration, coordinate compression; 13 original problems with oracle-verified examples)
- [x] Code harness — `code/ch10_patterns/` (27 programs — 4 reference implementations + 10 problem solutions + 13 original-problem solutions — **78/78 tests passing** via `./run_tests.sh`, all exact-diff (no special judges in this chapter); 2 stress scripts × 300 random instances cross-check all 23 solutions against oracles sharing no code with them — subset enumeration, permutation matching, endpoint-subset stabbing, event sweeps re-derived from scratch; full suite passes under ASan+UBSan; three development-time errors caught by the fixture pipeline: a wrong Minimum-Arrows expected value, an off-by-one in the brute-force gondola oracle, and a hand-computed Balanced Bits fixture that was 4 when the window oracle said 3)
- [x] **Ch. 11 Greedy Algorithms & Proofs** — complete (`chapters/ch11_greedy_proofs.md`, ~12,200 words; all 8 cited CSES problems inlined with definition + tested solution; the chapter's thesis is *a greedy is a claim, and a proof is what converts the claim into an algorithm you can trust under a hidden test* — the exchange argument formalized, loop invariants with contradiction, induction/"greedy stays ahead", forcing and frame arguments; the scheduling family where the word "deadline" plays three different roles; a counterexample-hunter drill that exhaustively breaks unproven greedy keys; 6 original problems with oracle-verified examples)
- [x] Code harness — `code/ch11_greedy_proofs/` (16 programs — 2 reference components + 8 problem solutions + 6 original-problem solutions — **460/460 tests passing** via `./run_tests.sh`: 458 exact-diff + 2 validity-checked against special-judge mirrors (gas-station start, fractional-knapsack exact rational); 2 stress scripts × 300 random instances cross-check all 14 solutions against oracles sharing no code with them — subset/permutation brute force, reachability DP, round-process simulation, exact-Fraction knapsack fill; full suite passes under ASan+UBSan; three verification-layer errors caught during development: an inverted EDF stress-oracle comparison, a gas-station self-test predicate that fired on total 0, and a fractional-knapsack hand value that recomputation showed was 52/3)
- [x] **Ch. 12 String Algorithms** — complete (`chapters/ch12_string_algorithms.md`, ~9,700 words; all 9 cited CSES problems inlined with definition + tested solution; the chapter's thesis is *strings are where verification meets probability* — every hash ships with a collision-safety ladder, every automaton aggregation with an order-law proof, and the constraint budget picks the tool before any code is written; polynomial hashing, KMP, Z-function, tries, Aho–Corasick, two-cursor rotation, Manacher; 6 original problems with oracle-verified examples)
- [x] Code harness — `code/ch12_string_algorithms/` (19 programs — 4 reference components + 9 problem solutions + 6 original-problem solutions — **224/224 tests passing** via `./run_tests.sh`: 106 exact-diff + 6 validity-checked against a special-judge mirror for CSES 1111 (Manacher), each fixture run twice (plain + ASan/UBSan); 2 stress scripts × 300 random instances cross-check all 15 solutions against oracles sharing no code with them — str.find brute force, set-membership DP, direct-suffix-search complement counting, exact string-reverse palindrome mirror; five solution bugs caught during development (a segment-tree root self-overwrite, an AC root missing-edge default, a 61-bit mulmod overflow, an end-vs-start convention slip, a hash-overflow edge) plus one checker bug — the Manacher mirror crashed on a missing `import os` and rejected a correct program: verify the verifier)
- [x] **Ch. 13 Advanced Data Structures** — complete (`chapters/ch13_advanced_data_structures.md`, ~11,300 words; all 11 cited CSES problems inlined with definition + tested solution; the chapter's thesis is *the question is never "which data structure?" but "what must a structure store to answer this query?"* — a merge table maps every operation to its cheapest structure (inverse → prefix tricks, no inverse → trees, composable updates → lazy tags, value queries → compressed Fenwick, tree queries → Euler tour / HLD, history → persistence, substrings → suffix arrays); segment trees in both forms, lazy propagation with composition laws, sqrt decomposition, merge-sort trees, persistent segment trees, suffix arrays + Kasai LCP; 7 original problems with oracle-verified examples; closes Chapter 12's five promises)
- [x] Code harness — `code/ch13_advanced_data_structures/` (21 programs — 3 reference components + 11 problem solutions + 7 original-problem solutions — **244/244 tests passing** via `./run_tests.sh`, all exact-diff; 122 fixtures run twice (plain + ASan/UBSan); 2 stress scripts × 100 random instances cross-check all 21 solutions against oracles sharing no code with them — brute-force range scans, ancestor walks, deep-copied version lists, substring sets; three real bugs caught during development: a best-subarray merge that collapsed to its right child (−3 instead of −1 on `[-1, -2, -3]`), a sqrt-decomposition rebuild from stale elements under a pending tag (fixtures passed, stress caught it on its first run), and a persistent tree's self-referential `push_back(roots[k-1])` argument that worked by luck and was fixed to a local copy; max-constraint timing verified for every program — slowest 0.55 s at n, q = 2·10⁵ on a shared, loaded machine)
- [x] **Ch. 14 Advanced Graph Algorithms** — complete (`chapters/ch14_advanced_graph_algorithms.md`, ~12,300 words; all 10 cited CSES problems inlined with definition + tested solution; the chapter's thesis is *most "hard" graph problems are ordinary graph problems wearing a modeling costume* — name the object before you write the loop: SCCs and the condensation DAG, 2-SAT as SCC on an implication graph, bridges/articulation points as one low-link DFS read two ways, LCA by binary lifting AND Euler tour + sparse table, state-augmented Dijkstra (the coupon as a second layer, aggregates on the shortest-path DAG, k-walks by k expansions per vertex), 0-1 BFS, Dinic max-flow with the min cut read off the residual graph, node splitting for vertex-disjoint paths (Menger), Kuhn with Berge's certificate and Hopcroft–Karp, Hierholzer Euler circuits; 7 original problems with oracle-verified examples; closes Chapter 13's six promises)
- [x] Code harness — `code/ch14_advanced_graph_algorithms/` (20 programs — 3 reference components + 10 problem solutions + 7 original-problem solutions — **212/212 tests passing** via `./run_tests.sh`: 106 fixtures run twice (plain + ASan/UBSan), 69 exact-diff + 37 validity-checked against special-judge mirrors for CSES 1683/1682/1684/1695/1696 and the Euler-circuit OP; 2 stress scripts × 100 random instances cross-check all 17 answer-producing programs against oracles sharing no code with them — iterative Kosaraju, Bellman–Ford, Edmonds–Karp, Kuhn, brute-force edge/vertex removal, exhaustive 2ᵐ 2-SAT, best-first walk enumeration; four real bugs caught during development: a Kosaraju-vs-Tarjan cross-check comparing raw component numbers instead of partitions, a k-routes solver that recorded-but-did-not-expand arrivals at the sink (walks may revisit — the record-only variant read past its own answer vector, printing `1 0 0` where `1 3 5` was due), a police-chase solver printing street indices where the judge wanted endpoints, and an Euler-circuit reversal that printed its sentinel as "edge 0"; max-constraint timing verified for every program — slowest 0.28 s at n = 2·10⁵)
- [x] **Ch. 15 Advanced Techniques** — complete (`chapters/ch15_advanced_techniques.md`, ~15,800 words; all 10 cited CSES problems inlined with definition + tested solution; the chapter's thesis is *every tool here is the same idea wearing a costume — put the right object into a state (a Grundy number, a digit prefix, an expectation, a rank, an interval) and the hard part collapses into a standard computation* — Sprague–Grundy game values with the mex recursion (Nim I/II, staircase game, subtraction games, Wythoff's game with its Beatty zero positions rediscovered by DP), digit DP with tight/started states (Counting Numbers, multiples of 11 up to 10¹⁸), probability and expectation (linearity of indicators, tail sums, independence — Dice Probability, Candy Lottery, Inversion Probability, Moving Robots), Mahonian row DP with the sliding insertion window, CDQ divide & conquer for 3D dominance, binary search on the reals with fixed iteration counts (Paint the Fence, bisected against an exact-Fraction oracle); 7 original problems with oracle-verified examples; closes Chapter 14's five promises)
- [x] Code harness — `code/ch15_advanced_techniques/` (19 programs — 2 reference components + 10 problem solutions + 7 original-problem solutions — **224/224 tests passing** via `./run_tests.sh`: 112 fixtures run twice (plain + ASan/UBSan), all exact-diff (no special judges in this chapter); 2 stress scripts × 100 random instances cross-check all 17 answer-producing programs against oracles sharing no code with them — brute-force game-tree search for the games, exact-rational Fraction arithmetic for the probabilities, naive enumeration for the counting, O(n²) pairwise dominance for the CDQ counter, exact-Fraction candidate enumeration for the fence; four real bugs caught during development: a by-value range-for that cleared nothing (the subtraction-game row froze at `0 1 2 3 4 5 5 5 5 5 5 5 5` instead of x mod 4), a ternary-search-for-max applying the minimization branches (converged to the right endpoint x = 10, f ≈ 0.000454, instead of the peak 1/e at x = 1), a position-indexed z-rank side array left behind by the merge-sort reorder (caught on the first random instance the suite ran), and a shared global mark array whose leaked marks called Wythoff cold position (14, 23) a first-player win — the last caught by the stress suite alone, which is why the committed cold fixture now pins it; max-constraint timing verified — slowest 0.13 s at n = 2·10⁵ on the CDQ counter)
- [x] **Ch. 4 Mathematics for Competitive Programming** — complete (`chapters/ch04_mathematics.md`, ~16,900 words; all 10 cited CSES problems inlined with definition + tested solution; the chapter's thesis is *every technique here is a way of trading loop length for structure — the constraint tells you which structure the problem has, and once you name it, the loop disappears* — divisor-count vote sieve, divisor-block sums for σ(i) up to 10¹² in O(√n), SPF factorization of 10⁷ queries, modular exponentiation with the Fermat tower (the `+φ` shift analyzed as insurance that provably never fires under the constraints), factorial-table binomials with the one-exponentiation downward inverse walk, inclusion–exclusion over pruned subset lattices (k ≤ 20 at n = 10¹⁸ in 4 ms), companion-matrix recurrences at 10¹⁸ with a three-algorithm Kitamasa trust chain, and expectation by state differences (the exact integer 2ᵏ⁺¹−2, paired with Ch. 15's OP 15.5 derivation); 7 original problems with oracle-verified examples)
- [x] Code harness — `code/ch04_mathematics/` (19 programs — 2 reference components + 10 problem solutions + 7 original-problem solutions — **290/290 tests passing** via `./run_tests.sh`: 145 fixtures run twice (plain + ASan/UBSan), all exact-diff; 2 stress scripts × 100 random instances cross-check all 17 answer-producing programs against oracles sharing no code with them — full divisor enumeration and halving-identity geometric series for the divisor sums, exact big-int products for the parity trick, naive DP and Kitamasa's polynomial powers for the recurrences, exact-rational linear solves for the expectations, direct gcd tests for the coprime counts, grid DP for the path counts, and `math.comb` against the factorial tables; four real bugs caught during development — the prime-multiples term accumulated at every DFS node instead of leaves only (22 instead of 12 on the official example, caught on the spot), a generator assert comparing exact Catalan numbers against modular answers across rings (first divergence at length 38: C₁₉ = 1767263190 overflows 10⁹+7), an oracle route that would hang the suite on 10⁹-scale towers without its digit-count guard, and a parity-trick reduction that passed EVERY committed fixture and was caught by the stress suite's deterministic scale iteration alone (the broken product is an exact negation mod P) — plus a comment audit that corrected five header comments whose claims the code did not back; max-constraint timing verified — slowest 112 ms on the 10⁷ SPF table + 10⁵ queries)
- [x] **Ch. 5 Sorting, Searching & Binary Search** — complete (`chapters/ch05_sorting_searching.md`, ~14,200 words; all 10 cited CSES problems inlined with definition + tested solution; the chapter's thesis is *every technique is a way of asking less* — sorting asks "are these equal?" once per neighbour instead of once per pair, binary search asks "which side?" log n times instead of scanning, and binary search on the answer converts "find the best value" into "find the boundary of a yes/no question that never flips back"; the bounds family with hand-rolled agreement, the half-open loop's two shapes and rounding rule, binary search on the answer with provable range endpoints, structure recognition in rotated arrays, searches inside ordered sets and heaps while they update, and order statistics by Fenwick binary lifting; 7 original problems with oracle-verified examples)
- [x] Code harness — `code/ch05_sorting_searching/` (19 programs — 2 reference components + 10 problem solutions + 7 original-problem solutions — **350/350 tests passing** via `./run_tests.sh`: 175 fixtures run twice (plain + ASan/UBSan), 130 exact-diff + 45 validity-checked against special-judge mirrors for CSES 1640/1641/1642/1164 (any-valid-solution judges); 2 stress scripts × 100 random instances cross-check all 17 answer-producing programs against oracles sharing no code with them — Python bisect for the bounds family's occurrences and counts, O(nᵏ) enumeration validators for the sum-of-k problems, pairwise containment for the nested-ranges counts, an O(n²k) DP for Array Division, from-scratch gap recomputation for Traffic Lights, a max-overlap sweep for Room Allocation, a literal circle-pointer simulation for Josephus II, exhaustive candidate-distance scans for Aggressive Cows, and `math.isqrt` for the ceiling square root; one real bug caught by the stress suite alone — OP 5.7's copied membership test carried an unlicensed exclusive upper bound and answered −1 where 10 was due ([8 9 10 1 2 3 4 5 6 7], x = 7, seed 353535) while every fixture still passed — fixed to `<=` and pinned by two regression fixtures; plus a pre-publication audit that corrected every fixture citation, timing figure, and overflow claim in the prose against the committed tests (the int32-ceiling arithmetic was wrong in four places — pair sums fit int32 by 7%, pair counts do not — and two header comments described code the programs did not contain); max-constraint timing verified — slowest 227 ms on Traffic Lights at x = 10⁹, n = 2·10⁵)

### Decisions locked so far

- **Problem sourcing:** mix of real cited problems (CSES / Codeforces / LeetCode warm-ups,
  links verified) **and** original problems written for the book (OP 6.x series), with
  one-line hints inline and solution sketches at the end.
- **Book example discipline:** every worked example in a chapter is checked against a
  runnable program or test fixture before publication.
- **Geometry:** a full chapter (**Ch. 16 Computational Geometry**), not folded into
  Advanced Techniques. Chapters 17–22 renumbered accordingly.