# Outline — Competitive Programming: A Team's Handbook

**Format.** ICPC team prep (teams of 3, one machine, 5-hour contests). Language: C++20.
**Scope.** Comprehensive handbook: concepts + problem-solving technique + contest strategy.

**Difficulty tags used throughout:** 🟢 easy · 🟡 medium · 🔴 hard

Each chapter below lists: **Goal** (what the reader walks away able to do),
**Topics** (the substance), and **Signature exercises** (a few representative problems).

---

## Part I — Foundations

### Chapter 1 · The Landscape of Competitive Programming
**Goal:** Understand what a contest actually is and how a team should approach one.
**Topics:**
- What competitive programming is; how it differs from software engineering
- The ICPC format: teams of 3, one machine, ~5 hours, 10–20 problems, regionals → world finals
- Other circuits for context (Codeforces rounds, AtCoder, IOI) and why ICPC is unique
- The contest mindset: **modeling** problems, not just coding
- Anatomy of a problem: statement, constraints, examples, judging (test cases, WA/TLE/RE/AC)
- A tour of a solved contest problem, start to finish (the "what are we building toward" chapter-opener)

### Chapter 2 · C++ for Competitive Programming
**Goal:** Write fast, correct, compact C++ under contest conditions.
**Topics:**
- Why C++ wins: STL power, speed, expressiveness; a brief "why not Python/Java here"
- Compiling & running: `g++ -std=c++20 -O2`, common flags, avoiding accidental TLE/MLE
- The essential STL: `vector`, `string`, `array`, `tuple`, `deque`, `set`/`map`,
  `unordered_set`/`unordered_map`, `priority_queue`, `bitset`
- Fast I/O; the `cin`/`scanf` sync trap; reading until EOF
- Overflow discipline: when to reach for `long long`, `__int128`; integer-division traps
- Undefined behavior that bites: out-of-bounds, signed overflow, uninitialized memory
- Building **your** personal template/library (and why a pre-built one is a team superpower)
- Local debugging: reading from stdin, `assert`, small hand-made test harnesses

### Chapter 3 · Complexity & Constraints
**Goal:** Estimate whether an algorithm will fit a problem's limits — the core filtering skill.
**Topics:**
- Big-O in practice; the working rule of thumb (~10⁸ simple ops/second)
- **Deriving the intended complexity from constraints** (the single most useful contest habit)
- Time limits & memory limits; how they encode the intended solution
- Matching `n log n` / `n √n` / `n²` to constraint sizes; when something "fits"
- Using complexity as a decision tool *during* a contest (commit vs. abandon)
- Practical benchmarks and how limits differ across judges

---

## Part II — Core Algorithms & Data Structures

### Chapter 4 · Mathematics for Competitive Programming
**Goal:** Handle the number-theory and combinatorics toolkit that shows up constantly.
**Topics:**
- Primes: sieves (linear/simple), prime factorization, divisor counting 🟢
- gcd/lcm, Euclid, extended Euclid 🟢
- Modular arithmetic: addition/mult inverses, Fermat's little theorem, modular exponentiation 🟡
- Combinatorics: nCr, Pascal's triangle, inclusion–exclusion, Catalan numbers 🟡
- Matrix exponentiation (for linear recurrences) 🟡
- Probability & expected value basics; linearity of expectation 🟡

### Chapter 5 · Sorting, Searching & Binary Search
**Goal:** Master the search techniques that unlock a huge fraction of problems.
**Topics:**
- Custom comparators, stable vs. unstable sort, sorting by key 🟢
- `lower_bound` / `upper_bound` and friends 🟢
- **Binary search on the answer** (monotonic predicate) — the workhorse 🟡
- Binary search on reals (precision loops) 🟡
- Ternary search (unimodal functions) 🟡
- Recognizing when binary search applies (the "is this monotonic?" reflex)

### Chapter 6 · Data Structures
**Goal:** Build and use the fundamental containers and range structures.
**Topics:**
- Prefix sums & 2D prefix sums; difference arrays (range updates) 🟢
- Stack, queue, deque; **monotonic stack/queue** (sliding-window max/min) 🟡
- Union-Find / DSU with path compression + union by rank 🟡
- Hashing pitfalls; `unordered_map` vs `map` 🟢
- Fenwick tree / Binary Indexed Tree (point update, range query) 🟡
- Sparse table (range min/max, O(1) query) 🟡
- *Preview:* segment trees (full treatment in Ch. 13)

### Chapter 7 · Graph Algorithms
**Goal:** Represent graphs and solve connectivity/path/coverage problems.
**Topics:**
- Graph representation: adjacency list vs. matrix, edge lists 🟢
- BFS & DFS; connected components; cycle detection 🟢
- Topological sort (DAG scheduling) 🟡
- Shortest paths: Dijkstra, Bellman–Ford (negative edges), Floyd–Warshall 🟡
- Minimum spanning trees: Kruskal, Prim; union-find for MST 🟡
- Bipartite check / 2-coloring; grid-as-graph patterns 🟡

### Chapter 8 · Dynamic Programming
**Goal:** Identify DP problems and derive states and transitions reliably.
**Topics:**
- The DP mindset: state → transition → order → base cases 🟡
- 1D DP: climbing stairs, house robber, coin change, LIS 🟡
- Knapsack (0/1, bounded, unbounded) — the canonical family 🟡
- 2D DP: LCS, edit distance, grid/robot paths 🟡
- Interval DP (stone merging, bubble-on-a-line) 🔴
- Tree DP; DP on subsets / bitmask DP 🔴
- Reading a problem and *proving* to yourself a DP state is sufficient

---

## Part III — Problem-Solving Technique

### Chapter 9 · The Art of Modeling
**Goal:** Translate a word problem into a known algorithmic abstraction.
**Topics:**
- From story to structure: identifying the hidden problem type
- Reduction: turning an unfamiliar problem into a familiar one
- Simplifying: solve a smaller/cleaner version first, then generalize
- Handling "large" or vague constraints as clues
- Worked case studies: 3 problems modeled from statement to solution 🔴

### Chapter 10 · Common Problem-Solving Patterns
**Goal:** Recognize and apply recurring solution patterns on sight.
**Topics:**
- Two pointers; sliding window 🟡
- Prefix/suffix tricks; cumulative techniques 🟡
- Greedy patterns and when they're valid 🟡
- Divide & conquer; **meet in the middle** 🔴
- Bit manipulation tricks (XOR games, subsets enumeration, bit DP seeds) 🟡
- Coordinate compression; offline processing 🟡

### Chapter 11 · Greedy Algorithms & Proofs
**Goal:** Design greedy solutions *and* justify them.
**Topics:**
- The exchange argument; why some problems resist greedy 🟡
- Interval scheduling, job/task scheduling, activity selection 🟡
- Proof techniques that matter: induction, contradiction, exchange 🟡
- Counterexample-driven thinking (how to break your own greedy)

### Chapter 12 · String Algorithms
**Goal:** Process and match strings efficiently.
**Topics:**
- String hashing (rolling hash, polynomial hashing) and collision safety 🟡
- KMP & the Z-function (prefix function) 🔴
- Tries for prefix queries; compressed tries (radix trees) 🟡
- *Advanced:* Aho–Corasick (multiple-pattern matching) 🔴

---

## Part IV — Advanced Topics

### Chapter 13 · Advanced Data Structures
**Goal:** Handle dynamic range queries and updates at scale.
**Topics:**
- Segment trees: point update, range query; iterative & recursive forms 🟡
- Lazy propagation (range update, range query) 🔴
- Square-root decomposition (a simpler, often-sufficient alternative) 🟡
- Heavy–light decomposition (path queries on trees) 🔴
- *Optional:* persistent structures, merge-sort trees

### Chapter 14 · Advanced Graph Algorithms
**Goal:** Solve flow, connectivity, and hard-path problems.
**Topics:**
- Strongly connected components: Tarjan & Kosaraju 🔴
- Bridges, articulation points, biconnected components 🔴
- Lowest common ancestor (binary lifting) 🟡
- Max-flow: Edmonds–Karp → **Dinic's algorithm** 🔴
- Min-cut; bipartite matching (Hopcroft–Karp intro) 🔴
- Shortest path with side constraints; 0-1 BFS; k-th path ideas

### Chapter 15 · Advanced Techniques
**Goal:** Add the specialized tools that win hard problems.
**Topics:**
- Digit DP 🔴
- Divide & conquer over segments (CDQ / CDQ-like) 🔴
- Combinatorial game theory: Nim, Sprague–Grundy, Grundy numbers 🔴
- Probability/expectation DP; DP over permutations 🔴
- Numerical methods: ternary search on functions, real-number precision 🔴
- Meeting-point strategy: knowing *when* a hard topic is actually needed

### Chapter 16 · Computational Geometry
**Goal:** Handle the geometry toolkit ICPC loves — and keep floating-point error under control.
**Topics:**
- Precision discipline: integer-first thinking, epsilon strategy, when to switch to exact arithmetic 🔴
- Fundamentals: dot & cross products, distances, point-on-segment and point-in-polygon tests 🟢🟡
- Line and segment intersection (proper & improper), parametric forms 🟡
- Polygon area (shoelace), centroid, convexity tests 🟡
- Convex hull: Andrew's monotone chain; hull diameter & width via rotating calipers 🔴
- Circle geometry: line–circle intersection, tangent lines, arc lengths 🟡
- Sweeping & angular sorting: closest-pair-style reasoning 🟡
- Hybrid grid/geometry problems; choosing the right primitive under contest pressure 🔴

---

## Part V — Contest Strategy & Teamwork

### Chapter 17 · ICPC Team Dynamics
**Goal:** Operate as a unit, not three individuals.
**Topics:**
- Roles: primary keyboarder, algorithm lead, verifier/researcher (and how they rotate)
- Communication under pressure; naming conventions, shared notes
- One-machine vs. multi-machine strategies; parallel exploration
- Managing conflict, momentum, and morale across 5 hours
- Team drills that build instincts (pair programming, blind keyboarding)

### Chapter 18 · Contest Strategy & Time Management
**Goal:** Spend 5 hours where they earn the most points.
**Topics:**
- The opening scan: reading every problem, ranking by difficulty/payoff
- Difficulty estimation and the "two-minute smell test"
- The **stuck protocol**: when to pivot, who pivots, and how to park a problem
- Time budgeting across the contest; pacing and checkpoints
- Debugging efficiently: binary-search debugging, minimal reproducers, reading test data

### Chapter 19 · Implementation Under Pressure
**Goal:** Ship correct code fast, without last-minute disasters.
**Topics:**
- Writing robust code quickly: defensive habits, named constants, edge-case lists
- Assertions and self-checks during the contest
- Systematic testing: samples first, then hand-built edge cases (empty, 1, max, overflow)
- The common killers: WA from overflow, TLE from I/O, RE from bounds — and how to avoid each
- Final-submission discipline; the "don't break a working AC" rule

---

## Part VI — Practice & Training

### Chapter 20 · Building a Practice Habit
**Goal:** Turn practice into durable skill.
**Topics:**
- Choosing problems by rating band (don't grind problems you can't grow from)
- The practice loop: attempt → struggle → editorial → **reimplement from scratch**
- Spaced repetition of techniques; keeping a personal notebook/journal
- Upsolving discipline and why it beats random grinding
- Rating progression: what each band means and how to move up

### Chapter 21 · Mock Contests & Training Plans
**Goal:** Simulate real contests and train systematically.
**Topics:**
- Running effective mock contests (format, rules, judging, post-mortems)
- Weekly/monthly training plans for a team
- Reviewing a contest: what went wrong, what to study next
- A progression path from beginner → regional → world finals

### Chapter 22 · Resources & Going Beyond
**Goal:** Keep learning after the book.
**Topics:**
- Problem archives: Codeforces, AtCoder, USACO, past ICPC regionals/world finals
- Canonical references (CP-Algorithms, the official guide, editorial culture)
- Communities, discord/server culture, and staying current on new techniques
- Building a sustainable long-term routine

---

## Appendices

- **A · C++ Contest Template** — a ready-to-paste starter (`code/template.cpp`) with
  fast I/O, common typedefs, and the team's shared library.
- **B · Complexity Cheat Sheet** — constraint size → viable algorithm, one table.
- **C · Formula & Identity Reference** — number theory, combinatorics, geometry one-liners.
- **D · Glossary** — contest jargon, defined once, used everywhere.
- **E · Selected Problems with Full Solutions** — a curated set, each mapped to its chapter.

---

## Decisions (settled during drafting)

1. **Sample chapter** — ✅ drafted end-to-end as **Ch. 6 Data Structures** to
   calibrate tone/depth (`chapters/ch06_data_structures.md` + `code/ch06_data_structures/`).
2. **Problem sourcing** — ✅ mix of real cited problems (CSES / Codeforces /
   LeetCode / AtCoder, links verified, statements paraphrased) **and** original
   problems written for the book (OP x.y series), with one-line hints inline and
   solution sketches at the end.
3. **Geometry** — ✅ **a full chapter: Ch. 16 Computational Geometry** (not folded
   into Advanced Techniques). Chapters after it were renumbered accordingly:
   the book now has 22 chapters. Ch. 6's cross-references (to Chs. 13–15) are unaffected.
4. **Code harness** — ✅ per-chapter folders under `code/` with a `run_tests.sh`
   that compiles every `.cpp` (`-std=c++20 -O2 -Wall -Wextra`) and diffs against
   `tests/*.in|.out` fixtures; plus `stress_tests/` (random-instance cross-checks
   against brute-force oracles) for solutions whose logic is subtle.