# Chapter 7 · Graph Algorithms

> **Goal.** By the end of this chapter you will look at a problem that says
> *"cities and roads," "friends and rivals," "prerequisites," "shortest route,"*
> or *"connect everything as cheaply as possible"* and immediately know which
> graph algorithm fits — and implement it from memory. You will also have seen
> the two disguises graphs love most: **grids are graphs**, and **state spaces
> are graphs**.

Chapter 6 dealt with arrays and trees. A graph is the general case that
swallows both: a tree is just a connected graph with no cycles, and a grid is
a graph whose vertices happen to be cells. Half of competitive programming is
recognizing the disguise; the other half is knowing which of a dozen
fifty-line algorithms to pull out once you have.

Everything here answers the same three questions you learned in Chapters 1
and 3:

1. **What is being asked?** Connectivity? An ordering? A shortest route? A
   cheapest cover? A coloring?
2. **What is the shape?** Directed or undirected? Weighted or not? A grid?
   Is n ≤ 500 or n ≤ 10⁵? Cycles allowed?
3. **What is the budget?** With n, m ≤ 2·10⁵ you have room for O(n log n)
   and O(n + m) — not for O(n²). Constraint-reading (Chapter 3) decides
   between Dijkstra and Floyd–Warshall before you write a line of code.

**Code for this chapter** lives in `code/ch07_graph_algorithms/`. Every program
is a complete, tested solution you can compile and run:

```bash
cd code/ch07_graph_algorithms
./run_tests.sh        # compiles all 21 programs, runs 41 tests
```

The harness has two modes. Problems with a **unique answer** (room counts,
distance vectors, MST totals) are tested by exact diff against the official
example. Problems whose judge accepts **any correct answer** ("you can print
any valid solution") are tested with a small Python validity checker —
`tests/<name>.check.py` — that re-derives the answer with an independent
oracle and validates your output the way the official special judge would.
Six stress tests in `stress_tests/` then cross-check the algorithms against
each other and against brute force on 300 random graphs each (Dijkstra vs
Bellman–Ford vs Floyd–Warshall; Kruskal vs Prim; 2-coloring vs exhaustive
search; topological order vs an oracle; negative-cycle detection vs a
Bellman–Ford oracle; DFS components vs Chapter 6's union–find).

Difficulty tags: 🟢 easy · 🟡 medium · 🔴 hard.

**Every practice problem is inlined in this chapter.** Each "Problem P7.x"
block contains the full definition (paraphrased, with source attribution and
the original link so you can submit) and its solution, with the tested
reference program named beside it. You never need to leave the chapter to
read a problem or check an idea — and every solution is verified against the
judge's official example, not just eyeballed.

---

## 7.1 The decision table

| The question | Shape | Weights | Tool | Complexity | Section |
|---|---|---|---|---|---|
| Components; "same group?" | undirected | — | **DSU** (Ch. 6 §6.4) | O((n+m)·α(n)) | §7.4 |
| Fewest moves / fewest hops | any, unit cost | uniform | **BFS** | O(n + m) | §7.3 |
| Flood fill; count regions | grid | uniform | **BFS/DFS over cells** | O(n·m) | §7.4 |
| Split into two sides, "no conflict inside a side" | undirected | — | **2-coloring (bipartite check)** | O(n + m) | §7.5 |
| Does a directed cycle exist? | directed | — | **3-color DFS** | O(n + m) | §7.5 |
| An order respecting prerequisites | DAG | — | **topological sort (Kahn)** | O(n + m) | §7.6 |
| Longest/shortest path in a DAG | DAG | any | **DP in topological order** | O(n + m) | §7.6 |
| Shortest path from one source | directed or undirected | ≥ 0 | **Dijkstra** | O((n + m) log n) | §7.7.1 |
| Shortest path, some weights negative | directed | any | **Bellman–Ford** | O(n · m) | §7.7.2 |
| Any negative cycle in the graph | directed | any | **Bellman–Ford, virtual source** | O(n · m) | §7.5, §7.7.2 |
| All-pairs shortest paths | n ≤ ~500 | any, no negative cycles | **Floyd–Warshall** | O(n³) | §7.7.3 |
| Connect everything, minimum total cost | undirected | any | **MST: Kruskal / Prim** | O(m log m) | §7.8 |

Memorize the shape of this table, not the code — each row's section below
derives the code from one invariant. Note the two "budget" rows: n ≤ 500 is
the signal for anything cubic; n ≤ 10⁵ is the signal for n log n or better.

---

## 7.2 Representing graphs 🟢

**Core idea.** A graph is a set of vertices and a set of edges. The only
question is how to store the edges so the traversals of §7.3–§7.8 can find
them fast. Three representations cover every contest use:

### 7.2.1 Adjacency lists — the default

```cpp
int n, m;  cin >> n >> m;
vector<vector<int>> adj(n + 1);          // 1-based vertices
for (int i = 0; i < m; i++) {
    int u, v;  cin >> u >> v;
    adj[u].push_back(v);                 // directed graph: one line
    adj[v].push_back(u);                 // UNDIRECTED graph: add both!
}
```

Memory O(n + m), and iterating "all neighbors of u" costs exactly
O(deg(u)) — so a full traversal of the graph costs O(n + m). This is the
representation for BFS, DFS, Dijkstra, and Prim. It is what every reference
program in this chapter uses.

Two rules that prevent half of this chapter's bugs:

- **Undirected means both directions.** Store each edge twice. Forgetting
  `adj[v].push_back(u)` compiles, passes trivial tests where every edge
  happens to point the right way, and fails silently on the real test data.
- **Vertices are 1-based here** (`n + 1` slots, index 0 unused). Pick 1-based
  or 0-based once and never mix — the same discipline as Chapter 6.

### 7.2.2 Adjacency matrices — only for small n

```cpp
vector<vector<ll>> w(n + 1, vector<ll>(n + 1, INF));   // w[u][v] = edge weight
```

Memory O(n²) and an O(1) "is there an edge u→v, and how heavy is it?" check —
but iterating neighbors costs O(n) even for degree-2 vertices. Use a matrix
only when n is small enough that O(n²) memory is comfortable (n ≤ ~500 →
2 MB) or when an algorithm demands it (Floyd–Warshall, §7.7.3). At n = 10⁵
a matrix is 10¹⁰ cells — hopeless.

### 7.2.3 Edge lists — what the relaxation algorithms eat

```cpp
struct Edge { int a, b; ll w; };
vector<Edge> edges(m);
```

Bellman–Ford (§7.7.2) and Kruskal (§7.8) do not traverse an adjacency
structure at all: they scan the edge list directly (Kruskal after sorting).
Converting a list to adjacency lists is O(n + m) and always available — you
never need to choose "one representation to rule them all."

### 7.2.4 Loops, multi-edges, and what tolerates them

Contest statements often allow **self-loops** (a → a) and **multi-edges**
(several edges between the same pair). Most algorithms here tolerate both
for free: Dijkstra's relaxation keeps the cheapest, BFS/DFS ignore loops,
Kruskal's DSU rejects the second copy of a cycle-forming edge. Two places
need explicit care: Floyd–Warshall's input step (`d[a][b] = min(d[a][b], w)`
instead of assignment) and negative weights — a negative self-loop *is* a
negative cycle, which Bellman–Ford must report.

### 7.2.5 Grids are graphs

A grid of cells is a graph whose vertices are the cells and whose edges join
4-adjacent (or 8-adjacent) cells. You never materialize the adjacency lists:
the neighbors of `(r, c)` are computed on the fly.

```cpp
const int dr[] = {-1, 1, 0, 0};      // U  D  L  R
const int dc[] = {0, 0, -1, 1};
for (int d = 0; d < 4; d++) {
    int nr = r + dr[d], nc = c + dc[d];
    if (nr < 0 || nr >= n || nc < 0 || nc >= m) continue;   // off the board
    if (g[nr][nc] == '#') continue;                          // a wall
    // ... (nr, nc) is a neighbor of (r, c)
}
```

This pattern powers P7.2 (Counting Rooms), P7.4 (Labyrinth), and a thousand
"escape the maze" problems. The visited/dist array is `vector<vector<int>>`
sized n × m. A 1000 × 1000 grid is 10⁶ vertices — fine for BFS, fatal for
recursive DFS (§7.4) and for O(n²) matrices.

**Rule of thumb.** Build an adjacency list unless the algorithm demands a
matrix (Floyd–Warshall, dense-graph Prim) or consumes a raw edge list
(Bellman–Ford, Kruskal). Converting between representations is O(n + m), so
carrying two of them is always an option — choose per algorithm, not per
problem.

---

## 7.3 Breadth-first search: unweighted shortest paths 🟢

**Core idea.** BFS explores a graph in **rings**: it dequeues every vertex at
distance d before any vertex at distance d+1. The first time BFS reaches a
vertex, it arrived along a shortest path — so *marking on arrival* is both
the termination guarantee (each vertex enqueues once) and the correctness
proof (the recorded distance can never later be improved).

```cpp
vector<int> dist(n + 1, -1);            // -1 = not reached yet
queue<int> dq;
dist[1] = 0;
dq.push(1);
while (!dq.empty()) {
    int u = dq.front(); dq.pop();
    for (int v : adj[u])
        if (dist[v] == -1) {            // first arrival = shortest
            dist[v] = dist[u] + 1;
            dq.push(v);
        }
}
```

The full program is `bfs_distances.cpp` (distances from vertex 1 in an
undirected graph). Note what BFS does **not** do: it counts *hops*, and it
assumes every edge costs exactly 1. The moment edges have varying weights,
"hops" and "cost" diverge and you need Dijkstra (§7.7.1) — BFS on a weighted
graph is the single most common wrong-answer in this chapter's territory.

**Trace.** Graph with edges 1–2, 1–3, 2–4, 3–4, 4–5:

```
queue: [1]                 dist: 1:0
pop 1  -> push 2, 3        dist: 1:0  2:1  3:1
pop 2  -> push 4           dist: 1:0  2:1  3:1  4:2
pop 3  -> 4 already marked
pop 4  -> push 5           dist: 1:0  2:1  3:1  4:2  5:3
pop 5
output: 0 1 1 2 3
```

Each vertex was dequeued exactly once; the queue never held two copies;
distances came out in ring order 0, 1, 1, 2, 3.

**Reconstructing the path, not just the distance.** Record for each vertex
the vertex it was first reached *from*:

```cpp
vector<int> par(n + 1, 0);
// ... inside the BFS loop, on first arrival:
par[v] = u;
// ... afterwards, walk the chain backwards from the target:
vector<int> route;
for (int v = n; v != 0; v = par[v])    // par[1] stays 0 => the loop stops
    route.push_back(v);
reverse(route.begin(), route.end());
```

This "parent pointer + backward walk" is the single most reused idiom in
graph path reconstruction — P7.3, P7.6, and P7.8 all use it verbatim.

Complexity: O(n + m) time (each vertex enqueues once, each edge is scanned
twice in an undirected graph), O(n + m) memory.

### 7.3.1 Multi-source BFS: "distance to the nearest of many" 🟢

Push **every source** at distance 0 before the loop starts, and the same
BFS answers "how far is the *nearest* source?":

```cpp
queue<int> dq;
for (int s : sources) {
    dist[s] = 0;
    dq.push(s);
}
// ... the usual BFS loop, unchanged
```

The ring invariant survives: the queue still dequeues in non-decreasing
distance order, so every vertex's first arrival is still via a shortest
route — now measured to the *closest* source instead of to vertex 1. Cost:
still O(n + m); the whole trick is one line of initialization.

Contest use: "nearest exit / nearest fire / nearest enemy" families, and
CSES *Monsters* (1194), where BFS runs simultaneously from all monsters and
from all exits and the two arrival times are compared to decide which cells
a runner can reach first. Whenever a statement says "the closest X among
many," reach for multi-source BFS before anything else.

#### Problem P7.3 — Message Route 🟢

> Source: [CSES 1667](https://cses.fi/problemset/task/1667) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch07_graph_algorithms/p7_3_message_route.cpp`.

**Definition.** A network has n computers and m connections (each between two
different computers, at most one connection per pair). Find the route from
computer 1 to computer n using the **fewest computers**, and print the route.

**Input.** First line: n and m. Then m lines, each `a b`: a connection
between computers a and b.
**Output.** If reachable: k — the minimum number of computers on the route —
then the route itself, space-separated. If not: `IMPOSSIBLE`.
**Constraints.** 2 ≤ n ≤ 10⁵; 1 ≤ m ≤ 2·10⁵.

**Example** (official).
```
Input:            Output:
5 5               3
1 2               1 4 5
1 3
1 4
2 3
5 4
```

**Solution.** Every connection costs one hop, so "fewest computers" is plain
BFS (§7.3) from computer 1. Two details:

1. **The off-by-one that defines this problem.** The route 1 → 4 → 5 uses
   2 connections but contains **3 computers**. The answer is
   `dist[n] + 1`, not `dist[n]`. Read the statement's unit ("computers",
   not "connections") before coding.
2. **The judge accepts any valid route.** The official example's route
   `1 4 5` is one optimum; `1 2 3 4 5`-style alternatives with the same
   length also pass. Our deterministic BFS happens to reproduce the official
   output exactly, but the fixture is graded by a validity checker
   (`tests/p7_3_message_route.check.py`) that re-runs an independent BFS and
   verifies k, the endpoints, and every consecutive pair — so the test proves
   the property the judge actually checks.

The second fixture (`_b`: 4 computers, edges 1–2 and 3–4) exercises the
`IMPOSSIBLE` branch. Complexity O(n + m).

#### Problem P7.4 — Labyrinth 🟡

> Source: [CSES 1193](https://cses.fi/problemset/task/1193) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch07_graph_algorithms/p7_4_labyrinth.cpp`.

**Definition.** An n × m grid of `.` (floor), `#` (wall), one `A` (start),
one `B` (end). You may walk up/down/left/right through floor cells. Find a
**shortest** path from A to B: print its length and the move string, or say
it is impossible.

**Input.** First line: n and m. Then n lines of m characters.
**Output.** `YES`, the path length, then a string over `U D L R` — or `NO`.
**Constraints.** 1 ≤ n, m ≤ 1000 (up to 10⁶ cells).

**Example** (official).
```
Input:            Output:
5 8               YES
########          9
#.A#...#          LDDRRRRRU
#.##.#B#
#......#
########
```

**Solution.** This is §7.3 on a grid (§7.2.5): vertices are floor cells,
edges are the four neighbor steps, every edge costs 1. Store not a parent
vertex but the **move character used to enter** each cell:

```cpp
const int dr[] = {-1, 1, 0, 0};       // U D L R
const int dc[] = {0, 0, -1, 1};
const char mc[] = {'U', 'D', 'L', 'R'};
vector<vector<int>> dist(n, vector<int>(m, -1));
vector<vector<char>> mv(n, vector<char>(m, 0));   // move used to ENTER
// in the BFS loop, on first arrival at (nr, nc):
dist[nr][nc] = dist[r][c] + 1;
mv[nr][nc] = mc[d];
```

Then walk the chain backwards from B and reverse. **The trap is the
inversion:** `mv[v]` says how you *entered* v, so the predecessor lies on the
*opposite* side — `mv[v] == 'R'` means the predecessor is to the **left**
(`c--`). Our first draft applied the characters in the forward direction;
the walk then strolled off the right edge of the grid and segfaulted.
AddressSanitizer (`-fsanitize=address`) found it in one run — and that is
the lesson: **always run grid path-reconstruction code under a sanitizer
before trusting it**, because out-of-bounds reads on `vector<vector<>>` are
silent UB in a release build, not crashes.

Two more notes:

- **Any shortest path is accepted.** In this particular example the 9-move
  path is unique (A's only exit is left; the only corridor runs down column
  1, along row 3, and up column 6 — check it by hand on the grid), so our
  output equals the official `LDDRRRRRU` exactly. In general labyrinths have
  many optima; the fixture is graded by `tests/p7_4_labyrinth.check.py`,
  which simulates your move string from A and verifies it stays in the
  corridors, ends at B, and has the BFS-optimal length.
- **No recursion.** A 10⁶-cell corridor is a path graph; recursive DFS would
  need 10⁶ stack frames (§7.4). BFS with an explicit queue has no such
  limit.

Complexity O(n · m).---

## 7.4 Depth-first search and connected components 🟢

**Core idea.** DFS dives as far as possible along one route before
backtracking. For **undirected** graphs its canonical job is *component
census*: sweep all vertices; every unvisited vertex starts a new component;
a recursive dive marks exactly that component.

```cpp
vector<vector<int>> adj;
vector<char> vis;

int dfs(int s) {                       // returns the component's size
    vis[s] = 1;
    int size = 1;
    for (int v : adj[s])
        if (!vis[v])
            size += dfs(v);
    return size;
}

// main:
vis.assign(n + 1, 0);
int components = 0, largest = 0;
for (int i = 1; i <= n; i++)
    if (!vis[i]) {
        components++;
        largest = max(largest, dfs(i));
    }
```

(`dfs_components.cpp` — it prints `<components> <largest>`, the same question
and the same output format as Chapter 6's `dsu.cpp`. Two different tools,
one answer: `stress_tests/stress_graphs.py` cross-checks them on 300 random
graphs.)

**The recursion-depth trap.** A component can be *deep*: a path graph on
10⁵ vertices makes the recursion 10⁵ frames deep, and the default stack
(typically 8 MB) overflows — the judge reports a runtime error, not a wrong
answer, which makes it maddening to debug. Rules of thumb:

- Grids with up to 10⁶ cells (§7.2.5): **use BFS** or an explicit stack.
  Same components, zero recursion (P7.2 does exactly this).
- Explicit-graph DFS on n ≤ 10⁴–10⁵: recursion is usually fine, but if the
  statement allows a "snake" graph, switch to an explicit `vector<int>` used
  as a stack.

DFS also answers the *directed* cycle question with a third color — that is
§7.5.

#### Problem P7.2 — Counting Rooms 🟢

> Source: [CSES 1192](https://cses.fi/problemset/task/1192) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch07_graph_algorithms/p7_2_counting_rooms.cpp`.

**Definition.** An n × m building map of `.` (floor) and `#` (wall). You can
walk left/right/up/down through floor cells. Count the rooms (maximal
4-connected floor regions).

**Input.** First line: n and m. Then n lines of m characters.
**Output.** One integer: the number of rooms.
**Constraints.** 1 ≤ n, m ≤ 1000.

**Example** (official).
```
Input:            Output:
5 8               3
########
#..#...#
####.#.#
#..#...#
########
```

**Solution.** Rooms are exactly the connected components of the floor cells
under 4-adjacency — the grid *is* a graph (§7.2.5). Sweep the grid; every
unvisited `.` starts a new room; flood-fill it; count the fills. The
reference program uses a BFS queue, not recursive DFS, for the stack reason
above: 10⁶ floor cells would mean 10⁶ frames.

Two details that the official example punishes:

- **Mark on enqueue, not on dequeue.** Marking at dequeue time lets a cell
  enter the queue multiple times (once per neighbor that reaches it first) —
  still correct for a count, but 4× the queue traffic and a classic source
  of "works on my grid" bugs when you later extend the problem.
- **Read rows into references.** `for (auto &row : g) cin >> row;` — the
  non-reference version reads into copies and silently does nothing.

Unique answer, so the fixture is an exact diff: `3`. Complexity O(n · m).

#### Problem P7.1 — Building Roads 🟢

> Source: [CSES 1666](https://cses.fi/problemset/task/1666) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch07_graph_algorithms/p7_1_building_roads.cpp`.

**Definition.** n cities, m existing roads. Build new roads so every city is
reachable from every other, using the **minimum number** of new roads; print
how many and which ones.

**Input.** First line: n and m. Then m lines `a b`: an existing road.
**Output.** k, then k lines `u v` describing the new roads.
**Constraints.** 1 ≤ n ≤ 10⁵; 1 ≤ m ≤ 2·10⁵.

**Example** (official).
```
Input:            Output:
4 2               1
1 2               2 3
3 4
```

**Solution.** No traversal needed — this is Chapter 6's DSU wearing a graph
costume. The answer's *shape* is forced by a two-line argument:

- **Lower bound.** Each new road reduces the number of connected components
  by at most 1 (a road either joins two components or lies inside one). So
  connecting c components needs at least c − 1 roads.
- **Construction.** c − 1 roads always suffice: pick one representative city
  per component and chain the representatives together.

So k = (number of components) − 1, found with `find(i) == i` sweeps, and the
chain is `rep[0]–rep[1]–…–rep[c−1]`. The official example has components
{1,2} and {3,4}: the official answer prints `2 3`; ours prints `1 3` —
equally valid, because the judge accepts **any** connecting set. The fixture
is graded by `tests/p7_1_building_roads.check.py`, which recomputes the
component count, checks k = c − 1, validates the endpoints, and verifies the
printed roads really do connect the graph.

This problem is the bridge the chapter is built on: DSU counted components
in Chapter 6; the *same* DSU, fed sorted weighted edges, becomes Kruskal's
algorithm in §7.8.

---

## 7.5 Cycles and bipartiteness 🟡

Three questions that look different are one question — *walk the graph and
watch what colors you leave behind*.

### 7.5.1 Undirected cycles: the forest test

An undirected graph has no cycles iff it is a **forest** (each component is
a tree: a connected component with n vertices has exactly n − 1 edges).
During a DFS, an edge to an *already visited* vertex that is not the current
vertex's parent closes a cycle. Two caveats:

- In **simple** graphs (no multi-edges) "skip the parent" is enough. If the
  input may contain a second copy of the same edge, that duplicate *is* a
  2-cycle — count it.
- A connected component with n vertices and **more than n − 1 edges** must
  contain a cycle (pigeonhole on trees) — sometimes the fastest possible
  answer, no traversal at all.

### 7.5.2 Directed cycles: 3-color DFS

For a **directed** graph, "visited" is not enough — you must distinguish
*on the current path* from *finished*. The standard tool colors vertices
three ways (`directed_cycle.cpp`):

```
0 = white  (unvisited)
1 = gray   (ON the current DFS stack — an ancestor of the current vertex)
2 = black  (fully explored; its whole subtree proven cycle-free)
```

During `dfs(u)`: color u gray; for each edge u → v, if v is **gray** you
found a back edge to an ancestor — a directed cycle. If v is black, that
region was already proven acyclic. When u's whole subtree is done, color u
black. A negative-weight twist of this question (find an actual *negative*
cycle) is P7.9 below.

```
3 -> 1 -> 2 -> 4 -> 1        (cycle 1 -> 2 -> 4 -> 1)
dfs(3): 3 gray; 1 gray; 2 gray; edge 4->1 finds 1 GRAY => cycle
```

### 7.5.3 Bipartite graphs: 2-color BFS

A graph is **bipartite** iff its vertices split into two sides with every
edge crossing sides — equivalently, iff it has **no odd cycle**. The check
(`bipartite_check.cpp`) is BFS 2-coloring:

```cpp
vector<int> color(n + 1, 0);
bool ok = true;
for (int s = 1; s <= n && ok; s++) {
    if (color[s]) continue;
    color[s] = 1;
    queue<int> dq;  dq.push(s);
    while (!dq.empty() && ok) {
        int u = dq.front(); dq.pop();
        for (int v : adj[u]) {
            if (!color[v]) {
                color[v] = 3 - color[u];     // flip sides
                dq.push(v);
            } else if (color[v] == color[u]) {
                ok = false;                  // edge inside one side => odd cycle
                break;
            }
        }
    }
}
```

**Why it is correct.** Every edge must flip the color. Walk an odd cycle
v₁ → v₂ → … → v₂ₖ₊₁ → v₁: the colors alternate, so v₁ and v₂ₖ₊₁ get
different colors from the alternation — but the closing edge demands they be
*equal* (an edge joins opposite sides, and both endpoints are forced into
opposite sides by the path). Contradiction: an odd cycle makes 2-coloring
impossible. An even cycle is consistent, which is why *odd* is the magic
number.

Run the coloring on **every uncolored vertex** — the graph may be
disconnected, and each component can be colored independently.

#### Problem P7.5 — Building Teams 🟡

> Source: [CSES 1668](https://cses.fi/problemset/task/1668) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch07_graph_algorithms/p7_5_building_teams.cpp`.

**Definition.** n pupils, m friendships (undirected, between different
pupils, at most one per pair). Split the pupils into two teams so that **no
two friends are on the same team**; sizes are free.

**Input.** First line: n and m. Then m lines `a b`: a and b are friends.
**Output.** n numbers (team 1 or 2 per pupil, in pupil order) — or
`IMPOSSIBLE`.
**Constraints.** 1 ≤ n ≤ 10⁵; 1 ≤ m ≤ 2·10⁵.

**Example** (official).
```
Input:            Output:
5 3               1 2 2 1 2
1 2
1 3
4 5
```

**Solution.** "No two friends together" is literally 2-coloring (§7.5.3):
vertices are pupils, edges are friendships, colors are teams. A valid split
exists iff the friendship graph is bipartite iff it has no odd cycle;
`IMPOSSIBLE` is printed exactly then. Isolated pupils (pupil 4's partner is
only 5; a pupil with no friends at all) can join either team — the BFS
convention "scan vertices 1..n, uncolored root gets color 1" assigns them
team 1, which reproduces the official `1 2 2 1 2` exactly.

The judge accepts **any** valid split (swapping both teams is also valid),
so the fixture is graded by `tests/p7_5_building_teams.check.py`: an
independent BFS decides bipartiteness, and a printed split is checked
friend-by-friend. The `_b` fixture (triangle 1–2, 2–3, 3–1) exercises the
`IMPOSSIBLE` branch. Complexity O(n + m).

*Contest note:* this problem family is often phrased as "enemies graph" or
"two-party assignment" — recognize the phrase *conflicts must be separated*
and reach for 2-coloring before anything fancier. Matching-based solutions
(Chapter 14) are for when conflicts come in *quantities* or sides must be
balanced; plain bipartiteness is linear.

#### Problem P7.9 — Cycle Finding 🔴 (chapter challenge)

> Source: [CSES 1197](https://cses.fi/problemset/task/1197) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch07_graph_algorithms/p7_9_cycle_finding.cpp`.

**Definition.** A directed graph, possibly with negative edge weights.
Decide whether it contains a **negative cycle**, and if so print one.

**Input.** First line: n and m. Then m lines `a b c`: edge a → b of length c.
**Output.** `YES` and the cycle's vertices in order (first vertex repeated
at the end) — or `NO`.
**Constraints.** 1 ≤ n ≤ 2500; 1 ≤ m ≤ 5000; −10⁹ ≤ c ≤ 10⁹.

**Example** (official).
```
Input:            Output:
4 5               YES
1 2 1             1 2 4 1
2 4 1
3 1 1
4 1 -3
4 3 -2
```

**Solution.** Two ideas beyond vanilla Bellman–Ford (§7.7.2):

**1. A virtual source.** The question is about the *graph*, not about node 1:
a negative cycle hiding in a component unreachable from node 1 must still be
found. Initialize `dist[*] = 0` for every vertex — equivalently, add a
super-source with 0-weight edges to all vertices. Then Bellman–Ford's
n-th-round relaxation proves *some* walk can be improved forever.

```cpp
vector<ll> dist(n + 1, 0);          // virtual source: everyone starts at 0
vector<int> par(n + 1, 0);
int x = 0;                          // node relaxed during the LAST round
for (int round = 1; round <= n; round++) {
    x = 0;
    for (const Edge &e : edges)
        if (dist[e.a] + e.w < dist[e.b]) {
            dist[e.b] = dist[e.a] + e.w;
            par[e.b] = e.a;
            x = e.b;
        }
    if (x == 0) break;              // converged: no negative cycle
}
```

**2. Extracting the cycle from the parent chain.** If round n still relaxed
an edge into vertex x, the chain `x ← par[x] ← par[par[x]] ← …` must contain
a cycle: a chain with no repeated vertex is a simple path, and simple paths
can only be improved finitely many times — endless improvement means the
"paths" are spiraling through a loop. Walk the chain until a vertex
**repeats**; the segment between the two occurrences is the cycle. The
chain follows edges *backwards*, so reverse the segment.

```cpp
vector<int> path;  path.push_back(x);
int v = x;
while (true) {
    v = par[v];
    if (find(path.begin(), path.end(), v) != path.end()) break;
    path.push_back(v);
}
int start = find(path.begin(), path.end(), v) - path.begin();
vector<int> cyc(path.begin() + start, path.end());
reverse(cyc.begin(), cyc.end());    // par-chain runs backwards
```

**3. Deterministic output.** The judge accepts any negative cycle, but a
fixed output is easier to test: rotate the cycle so its smallest-numbered
vertex comes first (`rotate` + `min_element`). On the official example the
program prints `1 2 4 1` — the official expected output, exactly — and the
fixture is an exact diff. (Cycle 1→2→4→1 weighs 1 + 1 − 3 = −1 < 0; the
decoy edge 4→3 with weight −2 leads nowhere negative.)

Complexity O(n · m) = 2500 · 5000 = 1.25·10⁷ relaxations — comfortably
inside a 1-second limit. The cycle-extraction walk is O(n) membership tests
per step at n ≤ 2500, negligible. `stress_tests/stress_cycle_finding.py`
cross-checks YES/NO against a Python Bellman–Ford oracle on 300 random tiny
graphs (self-loops and duplicate edges included) and verifies every printed
cycle edge-by-edge and weight-by-weight.

---

## 7.6 Topological sort: ordering a DAG 🟡

**Core idea.** A **directed acyclic graph** (DAG) admits a *topological
order*: a sequence of all vertices in which every edge a → b puts a before
b. That order exists **iff** the graph is acyclic — and it is the
precondition for "DP over a graph": process vertices in topological order
and every vertex's value is final when you process it.

**Kahn's algorithm** (what `topological_sort.cpp` implements):

1. Compute each vertex's in-degree (number of incoming edges).
2. Queue every vertex with in-degree 0 ("no unfinished prerequisite").
3. Pop a vertex, output it, and decrement its successors' in-degrees; each
   time a successor hits 0, queue it.
4. If fewer than n vertices come out, the leftovers form (or hang on) a
   directed cycle — **no valid order exists**.

```cpp
queue<int> dq;
for (int i = 1; i <= n; i++)
    if (indeg[i] == 0) dq.push(i);
vector<int> order;
while (!dq.empty()) {
    int u = dq.front(); dq.pop();
    order.push_back(u);
    for (int v : adj[u])
        if (--indeg[v] == 0)          // this prerequisite was the last one
            dq.push(v);
}
if ((int)order.size() < n) cout << "IMPOSSIBLE\n";
```

The DFS alternative (reverse post-order of a DFS) also works and is what
Chapter 14's Tarjan/Kosaraju SCC algorithms build on; Kahn is easier to get
right and doubles as a cycle detector, so it is the book default.

**Why the order is the whole game.** Once you have an order where every
edge points forward, any "accumulate along edges" quantity — longest path,
number of paths, min-cost to reach — becomes a one-pass DP with no
topological bookkeeping left. P7.6 is exactly that.

#### Problem P7.6 — Longest Flight Route 🟡

> Source: [CSES 1680](https://cses.fi/problemset/task/1680) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch07_graph_algorithms/p7_6_longest_flight_route.cpp`.

**Definition.** n cities, m **one-way** flights, guaranteed acyclic. Find
the route from city 1 to city n visiting the **maximum number of cities**,
and print the route.

**Input.** First line: n and m. Then m lines `a b`: a one-way flight a → b.
**Output.** The maximum number of cities, then the route — or `IMPOSSIBLE`
if n is unreachable from 1.
**Constraints.** 2 ≤ n ≤ 10⁵; 1 ≤ m ≤ 2·10⁵.

**Example** (official).
```
Input:            Output:
5 5               4
1 2               1 3 4 5
2 5
1 3
3 4
4 5
```

**Solution.** Three moves, each a tool from earlier sections:

1. **Kahn** produces a topological order (§7.6). The graph is promised
   acyclic, so all n vertices come out.
2. **Longest-path DP in that order:** `len[v] = max cities on a 1 → v
   route`, relaxing `len[v] = len[u] + 1` over edges u → v — but only from
   *reached* cities (`len[u] > 0`; an unreached city propagates nothing).
   The invariant that makes this linear: in topological order, `len[u]` is
   already final when u is processed, because every route into u runs through
   vertices that come earlier.
3. **Parent walk** (`par[v] = u` on every improvement) reconstructs the
   route — the §7.3 idiom again. `len[n] == 0` means unreachable →
   `IMPOSSIBLE` (fixture `_b`: city 4 isolated).

```
1 → 3 → 4 → 5   (4 cities; the alternative 1 → 2 → 5 has only 3)
```

**The DAG promise is the entire problem.** On a graph *with* cycles, the
longest *simple* path is NP-hard (it contains Hamiltonian path as a special
case) — no polynomial algorithm is known, and none exists in this book. If
a statement says "longest path" and does *not* promise acyclicity, stop and
re-read: usually the real question is longest *walk* (→ negative-cycle
detection, §7.7.2) or the graph really is a DAG in disguise.

The judge accepts any longest route; `tests/p7_6_longest_flight_route.check.py`
recomputes the DAG longest-path length with an independent Kahn+DP oracle and
verifies the printed route edge-by-edge. Our deterministic Kahn order
happens to reproduce the official `1 3 4 5` exactly. Complexity O(n + m).

### 7.6.1 The same order counts paths 🟢

Longest is not the only quantity topological order unlocks. Counting paths
from a source s to every vertex is the same loop with `max` replaced by `+`:

```cpp
vector<ll> paths(n + 1, 0);
paths[s] = 1;                          // the trivial route "s"
for (int u : order)
    for (int v : adj[u])
        paths[v] += paths[u];          // every way into u extends to v
```

The invariant is verbatim P7.6's: when u is processed, `paths[u]` is final,
because every route into u runs through earlier vertices. Two warnings:

- **Counts explode.** A DAG on 10⁵ vertices can have exponentially many
  paths between two vertices. Use `long long` only when the problem bounds
  the count; otherwise accumulate modulo (Chapter 4's modular arithmetic —
  CSES says "modulo 10⁹ + 7" exactly when it means this).
- **Only for DAGs.** On a cyclic graph the "order" does not exist and the
  count is infinite — the acyclicity promise is doing the work again.

CSES *Game Routes* (1681) is this DP in contest clothing. On **weighted**
graphs the same counters ride along with Dijkstra instead of a topological
order — CSES *Investigation* (1202) counts shortest paths and tracks the
minimum and maximum sums on them, all in one relaxation pass.---

## 7.7 Shortest paths 🟡

Three algorithms, chosen by two questions — *how many sources?* and *what do
the weights look like?*

|  | One source | All pairs |
|---|---|---|
| Weights ≥ 0 | **Dijkstra** §7.7.1 | n × Dijkstra, or Floyd–Warshall |
| Some weights negative | **Bellman–Ford** §7.7.2 | **Floyd–Warshall** §7.7.3 |
| Negative cycle? | Bellman–Ford detects | Floyd–Warshall: diagonal goes negative |

The budget rule from §7.1 decides the right column: n ≤ 500 admits O(n³)
(1.25·10⁸ operations — fine); n ≤ 10⁵ admits only O((n + m) log n).

### 7.7.1 Dijkstra 🟡

**Core idea.** Grow a cloud of settled vertices from the source, always
popping the *cheapest frontier* vertex. The invariant that makes it work:

> When a vertex is **popped** from the min-heap, its distance is **final** —
> because every alternative route to it would leave the source through edges
> of weight ≥ 0, so no later discovery can beat the popped value.

That "weight ≥ 0" clause is the entire algorithm's precondition — and the
entire reason negative weights kill it (below).

```cpp
const ll INF = LLONG_MAX / 4;      // big, but d + w never overflows
vector<ll> dist(n + 1, INF);
priority_queue<pair<ll, int>, vector<pair<ll, int>>, greater<>> pq;
dist[1] = 0;
pq.push({0, 1});
while (!pq.empty()) {
    auto [d, u] = pq.top(); pq.pop();
    if (d > dist[u]) continue;     // STALE entry: a better pop already ran
    for (auto [v, w] : adj[u])
        if (d + w < dist[v]) {
            dist[v] = d + w;
            pq.push({dist[v], v});
        }
}
```

(`dijkstra.cpp`.) Four details worth internalizing:

- **`greater<>` makes it a min-heap.** `priority_queue` is a max-heap by
  default; Dijkstra needs the opposite end.
- **Stale entries are normal.** When you improve `dist[v]` you push a new
  pair but cannot delete the old one — heaps have no "find and remove". The
  guard `if (d > dist[u]) continue` skips outdated pops. (You may also see
  `!=`; `>` is the safer habit.)
- **`INF = LLONG_MAX / 4`, not `LLONG_MAX`.** The relaxation computes
  `d + w`; with a true `LLONG_MAX` sentinel that sum overflows into negative
  territory and "improves" everything.
- **Complexity O((n + m) log n):** each vertex is popped at most once per
  heap entry, and there are O(m) entries.

**Why the invariant holds (proof sketch).** Two facts pin the popped value
to the true shortest distance d*(u). First, `dist[v]` always holds the
length of some *actual* walk from the source, so `dist[v] ≥ d*(v)` — no
estimate can be too small. Second, walk a true shortest path to u and watch
the heap: the source is popped with the correct 0; when a path vertex x is
popped with `dist[x] = d*(x)` (induction hypothesis), x relaxes its path
successor y to `dist[x] + w ≤ d*(y)` — and by the first fact nothing smaller
is possible, so y enters the queue with exactly d*(y). Because weights are
non-negative, prefix distances along the path never decrease
(d*(x) ≤ d*(y) ≤ … ≤ d*(u)), and the heap pops in non-decreasing order — so
u cannot be popped before its true value d*(u) is sitting in the queue.
Popped value = d*(u). ∎ The single place non-negativity is used: it keeps
the path's distances ordered, which is exactly what the heap's pop order
needs.

**Why negative weights break the invariant.** Consider 1 → A (2), 1 → B (5),
B → A (−4). The true distance to A is 5 − 4 = 1, but A is popped with 2
*before* B is ever reached. A "visited/settled" implementation finalizes A
at 2 and ignores B's later improvement — wrong answer. The lazy version in
the code above would actually recover here (it re-expands A when the better
entry pops), but that is an accident of label-correcting behavior: the
pop-order invariant is gone, the O((n + m) log n) bound is gone, and with a
negative *cycle* it can loop forever. Rule: **negative weights →
Bellman–Ford.**

**Trace** on the official P7.7 example (edges 1→2 (6), 1→3 (2), 3→2 (3),
1→3 (4)):

```
pop (0,1):  dist[2]=6 push (6,2);  dist[3]=2 push (2,3);  1→3 (4): 4 > 2, refused
pop (2,3):  relax 3→2: 2+3=5 < 6  -> dist[2]=5, push (5,2)
pop (5,2):  no outgoing edges
pop (6,2):  STALE (6 > dist[2]=5) -> skipped
output: 0 5 2
```

Note the duplicate edge 1→3 (weights 2 and 4): relaxation keeps the minimum
for free — multi-edges need no special code in Dijkstra.

#### Problem P7.7 — Shortest Routes I 🟡

> Source: [CSES 1671](https://cses.fi/problemset/task/1671) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch07_graph_algorithms/p7_7_shortest_routes_i.cpp`.

**Definition.** n cities, m **one-way** flights with positive lengths.
Compute the shortest route length from city 1 to every city.

**Input.** First line: n and m. Then m lines `a b c`: a flight a → b of
length c.
**Output.** n space-separated integers: distances from city 1 to cities
1..n.
**Constraints.** 1 ≤ n ≤ 10⁵; 1 ≤ m ≤ 2·10⁵; 1 ≤ c ≤ 10⁹; every city is
reachable from city 1.

**Example** (official).
```
Input:            Output:
3 4               0 5 2
1 2 6
1 3 2
3 2 3
1 3 4
```

**Solution.** Directed, positive weights, single source, everything
reachable — the decision table's first row: Dijkstra (§7.7.1), verbatim.
The only decisions are types and traps:

- **`long long`:** 10⁵ edges × 10⁹ = 10¹⁴ — the same overflow lesson as
  P6.1.
- **The duplicate-edge trap is in the official example itself:** there are
  two flights 1 → 3, of length 2 and 4. The relaxation `min` keeps 2; no
  special handling, but a solution that *overwrites* (`dist[b] = d + w`
  without the `<` test... or an adjacency structure that keeps only the last
  edge) fails right here.
- Reachability is guaranteed by the statement, so no `-1` branch is needed —
  but printing `dist[i] == INF ? -1 : dist[i]` costs nothing and survives a
  statement revision.

Unique answer → exact-diff fixture. Complexity O((n + m) log n).

### 7.7.2 Bellman–Ford 🟡

**Core idea.** Relax *every edge*, repeatedly. After round r,
`dist[v]` ≤ the cost of the cheapest walk from the source to v using **at
most r edges**. A *simple* shortest path never repeats a vertex, so it uses
at most n − 1 edges — **n − 1 rounds settle every distance**. And if round
n *still* changes something, some walk can be improved forever: a negative
cycle reachable from the source.

```cpp
const ll INF = LLONG_MAX / 4;
vector<ll> dist(n + 1, INF);
dist[1] = 0;
bool neg_cycle = false;
for (int round = 1; round <= n; round++) {
    bool changed = false;
    for (const Edge &e : edges) {
        if (dist[e.a] == INF) continue;        // unreachable: cannot relax
        if (dist[e.a] + e.w < dist[e.b]) {
            dist[e.b] = dist[e.a] + e.w;
            changed = true;
        }
    }
    if (!changed) break;                       // converged early
    if (round == n) neg_cycle = true;          // n-th round still moving
}
```

(`bellman_ford.cpp`.) The two guards are the whole craft:

- **Skip INF sources.** An unreachable vertex has no walks to improve;
  without the guard, `INF + w` with negative w can "relax" into garbage.
- **The n-th round is the detector**, not a bug. Rounds 1..n−1 compute;
  round n diagnoses.

**The virtual-source variant** (P7.9): start with `dist[*] = 0` for every
vertex — a super-source connected to all vertices by 0-weight edges — and
the same machinery finds negative cycles *anywhere* in the graph, not just
in the source's component.

**Trace** on the official P7.9 example (virtual source; the cycle 1→2→4→1
weighs −1):

```
start:    dist = ( 0,  0,  0,  0)
round 1:  dist = (-3,  0, -2,  0)     // 4→1 (-3) and 4→3 (-2) fire
round 2:  dist = (-4, -2, -3, -1)     // everything dropped by ~1
round 3:  dist = (-5, -3, -4, -2)     // ... the -1 cycle keeps paying
...                           forever => negative cycle proven
```

Complexity O(n · m). That is 2500 × 5000 = 1.25·10⁷ for P7.9 — fine — but
at n, m = 10⁵ it is 10¹⁰, hopeless. **Use Dijkstra whenever weights are
non-negative**; Bellman–Ford is for negative weights and negative-cycle
hunting.

### 7.7.3 Floyd–Warshall 🟡

**Core idea.** All-pairs shortest paths by progressive relaxation over
intermediate vertices.
Let `d[i][j]` be the best i → j cost using only vertices `{1..k}` as
intermediate stops. Adding stop k:

```
d[i][j] = min(d[i][j],  d[i][k] + d[k][j])
```

```cpp
for (int k = 1; k <= n; k++)          // k OUTERMOST — see below
    for (int i = 1; i <= n; i++)
        for (int j = 1; j <= n; j++)
            if (d[i][k] < INF && d[k][j] < INF)
                d[i][j] = min(d[i][j], d[i][k] + d[k][j]);
```

(`floyd_warshall.cpp`.) **k must be the outermost loop.** The recurrence
reads `d[i][k]` and `d[k][j]` as "optimal with intermediates ≤ k−1 *plus*
k"; with k inner, those entries are half-updated with respect to the current
k and the closure silently computes the wrong thing. This is the most
memorized one-line bug in graph algorithms — put k first and never think
about it again.

Properties:

- **Negative edges are fine** (the recurrence is just min-plus algebra).
  **Negative cycles are not:** `d[i][i]` would go negative and keep
  improving; if negative cycles are possible, check `d[i][i] < 0` afterwards
  (or use Bellman–Ford, §7.7.2).
- **Initialization:** diagonal 0; every edge sets `d[a][b] = min(d[a][b], w)`
  — the `min` matters for multi-edges (keep the cheapest), and for
  undirected inputs you must feed **both directions**.
- **Cost:** O(n³) time, O(n²) memory. n ≤ 500 → 1.25·10⁸ simple operations,
  comfortably fast in C++. n = 5·10³ → 1.25·10¹¹: no.

**Trace** on the official P7.10 example (undirected roads 1–2 (5), 1–3 (9),
2–3 (3), fed in both directions):

```
init:   d[1][2]=d[2][1]=5   d[1][3]=d[3][1]=9   d[2][3]=d[3][2]=3
k=1:    no improvement (via 1: 5+9=14 > 3)
k=2:    d[1][3] = min(9, d[1][2]+d[2][3]) = min(9, 8) = 8   <- the fix
k=3:    d[1][2] = min(5, 8+3) = 5
final:  d[1][3] = 8 — the direct road (9) loses to 1→2→3 (8)
```

#### Problem P7.10 — Shortest Routes II 🟡

> Source: [CSES 1672](https://cses.fi/problemset/task/1672) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch07_graph_algorithms/p7_10_shortest_routes_ii.cpp`.

**Definition.** n cities, m **two-way** roads with positive lengths, q
queries `a b`: shortest route length between a and b (or −1 if unreachable).

**Input.** First line: n, m, q. Then m lines `a b c` (roads), then q lines
`a b` (queries).
**Output.** One answer per query.
**Constraints.** 1 ≤ n ≤ **500**; 1 ≤ m ≤ n²; 1 ≤ q ≤ 10⁵; 1 ≤ c ≤ 10⁹.

**Example** (official).
```
Input:            Output:
4 3 5             5
1 2 5             5
1 3 9             8
2 3 3             -1
1 2               3
2 1
1 3
1 4
3 2
```

**Solution.** Read the constraint shape: **n ≤ 500 with q up to 10⁵ queries**
is the all-pairs signal — precompute the full distance matrix once with
Floyd–Warshall (§7.7.3), then every query is one array lookup. O(n³ + q).

Details:

- Roads are **undirected**: initialize *both* `d[a][b]` and `d[b][a]` (with
  `min`, for parallel edges).
- **`long long`:** 500 × 10⁹ = 5·10¹¹.
- The official example contains the unreachable pair (1, 4) → `-1`: city 4
  has no road at all. The `INF` sentinel must survive the triple loop —
  hence the `d[i][k] < INF && d[k][j] < INF` guard.
- The trace above shows exactly why query (1,3) answers 8, not 9: the direct
  road loses to the two-hop route through city 2.

(A valid alternative: run Dijkstra per *distinct* query source and cache its
row — better when q is small or the graph is very sparse. The constraint
shape is what tells you which to build first.)

Unique answer → exact-diff fixture covering all five official queries
(including the `-1`). Complexity O(n³ + q).

### 7.7.4 Printing the path itself

Most shortest-path problems ask for distances; a few (P7.8 below) ask for
the **route**. The recipe is the §7.3 parent-pointer idiom: record
`par[v]` = the vertex through which `dist[v]` was *last improved*, walk
backwards from the target, reverse.

One correctness footnote: with **positive** weights the par-chain strictly
decreases (`dist[par[v]] = d < d + w = dist[v]`), so the walk always
terminates at the source. With 0-weight edges the chain can in principle
cycle — every cited problem here has weights ≥ 1, but it is worth knowing
why the idiom is safe.

#### Problem P7.8 — Dijkstra? (Codeforces 20C) 🔴 (chapter challenge)

> Source: [Codeforces 20C](https://codeforces.com/problemset/problem/20/C)
> (★1900) — paraphrased. Submit at the link above. Tested program:
> `code/ch07_graph_algorithms/p7_8_dijkstra_path.cpp`.

**Definition.** A weighted **undirected** graph (vertices 1..n). Find the
shortest path from vertex 1 to vertex n and print it — or `-1` if none.
The graph **may contain loops and multi-edges**, and m may be 0.

**Input.** First line: n and m (0 ≤ m ≤ 10⁵). Then m lines `a b w`: an edge
between a and b of length w (1 ≤ w ≤ 10⁶).
**Output.** `-1`, or the vertices of a shortest 1 → n path, space-separated.
**Constraints.** 2 ≤ n ≤ 10⁵.

**Example** (official).
```
Input:            Output:
5 6               1 4 3 5
1 2 2
2 5 5
2 3 4
1 4 1
4 3 3
3 5 1
```

**Solution.** Dijkstra (§7.7.1) with three twists, each a trap the statement
plants on purpose:

1. **Undirected:** store both directions. (The §7.2 rule.)
2. **No reachability guarantee:** if `dist[n]` stays `INF`, print `-1`.
   (With m = 0 this is the only possible output.)
3. **The answer is a path, not distances:** keep `par[v]` on every
   improvement and walk it back (§7.7.4).

Why the official example's answer is unique — enumerate every 1 → 5 route:

```
1 - 2 - 5        = 2 + 5 = 7
1 - 2 - 3 - 5    = 2 + 4 + 1 = 7
1 - 4 - 3 - 5    = 1 + 3 + 1 = 5   <- the unique optimum
```

So even though the judge accepts *any* shortest path, this fixture can be an
exact diff — and it is, because our deterministic Dijkstra prints
`1 4 3 5`. The `_b` fixture (self-loops 1→1 and 2→2 plus a multi-edge) and
the `_c` fixture (disconnected → `-1`) cover the statement's edge clauses;
`tests/p7_8_dijkstra_path.check.py` validates any output against an
independent Dijkstra oracle (path endpoints, edge existence — cheapest weight
per pair for multi-edges — and exact optimal cost).

Types: 10⁵ edges × 10⁶ = 10¹¹ → `long long`. Complexity O((n + m) log n).

**Why it is rated ★1900** despite being "just Dijkstra": the difficulty is
the trap density — undirected storage, the `-1` case, loops, multi-edges,
and path reconstruction all at once, inside a memory limit (64 MB) that
rules out storing per-edge heap entries carelessly. In contest terms this is
a *implementation-discipline* problem, and P7.8 is the chapter's discipline
exam.

---

## 7.8 Minimum spanning trees 🟡

**Definition.** A **spanning tree** of a connected undirected graph is a set
of n − 1 edges connecting all vertices (equivalently: connected, acyclic,
maximal). A **minimum spanning tree (MST)** is the spanning tree of minimum
total edge weight. The graph must be connected — otherwise the answer is
`IMPOSSIBLE`.

**MST is not the shortest-path tree.** Different objectives, different
trees: with edges r–a (5), r–b (3), a–b (4), b–c (1), the MST is
{r–b, a–b, b–c} totaling **8**, while the shortest-path tree from r is
{r–b, r–a, b–c} totaling **9** (cheapest route to a is the direct edge 5;
cheapest *connecting structure* uses a–b instead). Never answer an MST
question with Dijkstra or vice versa.

### 7.8.1 Kruskal: sort, then DSU

**Core idea.** Process edges in increasing weight; add an edge iff it joins
two *different* components (the DSU test of Chapter 6 §6.4). Stop at n − 1
edges.

```cpp
sort(edges.begin(), edges.end());       // tuple (weight, a, b) sorts by weight
DSU dsu(n);
ll total = 0;
int used = 0;
for (auto [w, a, b] : edges)
    if (dsu.unite(a, b)) {              // joins two components
        total += w;
        if (++used == n - 1) break;
    }
if (used < n - 1) cout << "IMPOSSIBLE\n";
```

(`kruskal.cpp`.) **Why it is correct — the cut property:** for any partition
of the vertices, the cheapest edge crossing the partition belongs to *some*
MST. Kruskal always adds the cheapest edge between two components — an
admissible cut — so no added edge can ever be excluded from an MST. Edges
rejected by the DSU are exactly the cycle-forming ones: adding them would
create a cycle, and in a cycle the most expensive edge is never needed (cut
it out, connectivity survives).

Complexity O(m log m) — the sort dominates; DSU work is near-linear.
Self-loops and multi-edges are handled for free (a loop joins a component
to itself; the second copy of a multi-edge fails the DSU test).

**Trace** on the official P7.11 example — sorted edges:

```
(2-4, 2)  unite {2,4}          total 2
(1-2, 3)  unite {1,2,4}        total 5
(5-4, 4)  unite {1,2,4,5}      total 9
(2-3, 5)  unite {1,2,3,4,5}    total 14   <- used = 4 = n-1, STOP
(5-1, 7)  never examined
(3-4, 8)  never examined
```

### 7.8.2 Prim: grow one tree from a root

**Core idea.** Mirror image of Kruskal: keep ONE growing tree; repeatedly
add the cheapest edge leaving it. A min-heap of "cheapest known connection
to the tree" per vertex:

```cpp
vector<ll> best(n + 1, INF);      // cheapest edge connecting v to the tree
vector<char> used(n + 1, 0);
priority_queue<pair<ll, int>, vector<pair<ll, int>>, greater<>> pq;
best[1] = 0;
pq.push({0, 1});
while (!pq.empty()) {
    auto [w, u] = pq.top(); pq.pop();
    if (used[u]) continue;        // stale entry
    used[u] = 1;
    total += best[u];             // w == best[u] on the first pop of u
    grown++;
    for (auto [v, vw] : adj[u])
        if (!used[v] && vw < best[v]) {
            best[v] = vw;
            pq.push({vw, v});
        }
}
if (grown < n) cout << "IMPOSSIBLE\n";
```

(`prim.cpp`.) The structure is Dijkstra's with one change: the key is
"cheapest edge to the tree" instead of "total distance from the source" —
which is exactly why Prim tolerates any weights (it never compares paths,
only single edges) while Dijkstra does not.

Complexity O(m log n) with a heap. On **dense** graphs (m ~ n²) replace the
heap with an O(n²) scan of the adjacency matrix for the next-cheapest
vertex — the classic dense-MST form.

**Which to use?** Sparse graphs (the usual contest case): either — Kruskal
if edges arrive sorted or you want the component structure along the way,
Prim if you prefer one growing tree. Dense: Prim with the O(n²) scan.
`stress_tests/stress_mst.py` cross-checks the two reference programs on 300
random graphs (connected and disconnected) — identical totals every time.

#### Problem P7.11 — Road Reparation 🟡

> Source: [CSES 1675](https://cses.fi/problemset/task/1675) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch07_graph_algorithms/p7_11_road_reparation.cpp`.

**Definition.** n cities, m broken roads with repair costs. Repair some roads
so that there is a route between any two cities, with **minimum total cost**.

**Input.** First line: n and m. Then m lines `a b c`: a two-way road between
a and b, repair cost c.
**Output.** The minimum total cost — or `IMPOSSIBLE` if no choice of roads
can connect all cities.
**Constraints.** 1 ≤ n ≤ 10⁵; 1 ≤ m ≤ 2·10⁵; 1 ≤ c ≤ 10⁹.

**Example** (official).
```
Input:            Output:
5 6               14
1 2 3
2 3 5
2 4 2
3 4 8
5 1 7
5 4 4
```

**Solution.** "Repair some roads, connect everything, minimum total cost"
is the MST recognition phrase in plain clothes (§7.8): candidate roads are
the edge set, Kruskal (§7.8.1) is the algorithm. The trace above is the
official example: repair 2–4 (2), 1–2 (3), 5–4 (4), 2–3 (5) → **14**, and
the remaining two roads are unnecessary (either would close a cycle).

The two traps:

- **`IMPOSSIBLE` when disconnected:** if fewer than n − 1 roads were usable
  (`used < n - 1` after the scan), print `IMPOSSIBLE` — fixture `_b` (4
  cities, 1 road).
- **`long long`:** (n − 1) × max cost = 10⁵ × 10⁹ = 10¹⁴ — the same
  overflow as P6.1, wearing a helmet.

Unique answer → exact-diff fixtures. Complexity O(m log m).---

## 7.9 Chapter pitfalls checklist

Before submitting any graph solution, run this list:

1. **Directed vs undirected.** Undirected = store *both* directions. A
   missing `adj[v].push_back(u)` compiles and fails silently on real tests.
2. **Vertex base.** 1-based everywhere in this chapter (`n + 1` slots).
   Never mix with 0-based grid indices without thinking — grids are 0-based
   *by nature* (§7.2.5), vertex sets are 1-based *by convention*.
3. **BFS marks on enqueue.** Marking on dequeue lets cells/vertices enter
   the queue multiple times (P7.2).
4. **No recursion on 10⁵+ node graphs.** A path graph overflows the default
   stack. Grids and long chains → BFS or an explicit stack (§7.4).
5. **Path reconstruction inverts the move.** `mv[v]` says how you *entered*
   v; the predecessor is on the opposite side. Run grid path code under
   `-fsanitize=address` before trusting it (P7.4).
6. **Dijkstra: never with negative weights**, and always guard stale pops
   with `if (d > dist[u]) continue`. Negative weights → Bellman–Ford.
7. **Overflow.** Distances and MST totals reach n × max w = 10¹⁴ →
   `long long`; `INF = LLONG_MAX / 4`, never `LLONG_MAX` (the `INF + w`
   trap).
8. **Floyd–Warshall: k is the outermost loop.** Inner k silently computes
   the wrong closure (§7.7.3).
9. **Bellman–Ford: n − 1 rounds compute, the n-th diagnoses;** skip
   `INF` sources when relaxing (§7.7.2).
10. **Multi-edges:** keep the minimum — relaxation does it for free in
    Dijkstra; Floyd–Warshall's *input* step needs an explicit `min`;
    Kruskal's DSU rejects the duplicate for free.
11. **Self-loops** are harmless to Dijkstra/MST/BFS; a *negative* self-loop
    is a negative cycle Bellman–Ford must report.
12. **Disconnected ⇒ say so.** MST/Kruskal: `used < n − 1` → `IMPOSSIBLE`.
    Shortest paths: `INF` → `-1` when the statement allows unreachable
    targets (P7.8, P7.10).
13. **"Any valid solution" means write a checker.** Labyrinth, Message
    Route, Building Teams, Building Roads, Longest Flight Route, 20C, and
    Cycle Finding all accept multiple correct outputs — exact-diff testing
    against one official example proves almost nothing. This book's harness
    does it with `tests/<name>.check.py` + stress tests; do the same in
    contests by re-deriving the answer with a second method.
14. **Bipartite = 2 colors, directed cycle = 3 colors.** Different
    questions, different tools; and 2-coloring must run on *every*
    component (§7.5).
15. **Topological sort: fewer than n vertices out ⇒ cycle.** The failure
    *is* the detection (§7.6).
16. **MST ≠ shortest-path tree.** Different objectives; never answer one
    with the other's algorithm (§7.8).

---

## 7.10 Practice problems

### Real problems (cited)

Solve in this order. Every problem is **fully inlined earlier in this
chapter** — statement, constraints, official example, and a tested solution
appear in the section that teaches its algorithm (block P7.x). Each block
carries the source link for submitting; all links were verified at time of
writing.

| # | Problem | Source | Trains | Solution in this chapter | Level |
|---|---------|--------|--------|--------------------------|-------|
| 1 | Building Roads | CSES 1666 | §7.4 DSU components; k = c − 1 | P7.1 — §7.4 | 🟢 |
| 2 | Counting Rooms | CSES 1192 | §7.2.5 grid-as-graph; flood fill | P7.2 — §7.4 | 🟢 |
| 3 | Message Route | CSES 1667 | §7.3 BFS + parent pointers | P7.3 — §7.3 | 🟢 |
| 4 | Labyrinth | CSES 1193 | §7.3 grid BFS; move reconstruction | P7.4 — §7.3 | 🟡 |
| 5 | Building Teams | CSES 1668 | §7.5 bipartite 2-coloring | P7.5 — §7.5 | 🟡 |
| 6 | Longest Flight Route | CSES 1680 | §7.6 topological-order DP | P7.6 — §7.6 | 🟡 |
| 7 | Shortest Routes I | CSES 1671 | §7.7.1 Dijkstra; multi-edges | P7.7 — §7.7.1 | 🟡 |
| 8 | Dijkstra? | CF 20C | §7.7 Dijkstra + path reconstruction | P7.8 — §7.7.4 | 🔴 |
| 9 | Cycle Finding | CSES 1197 | §7.7.2 Bellman–Ford; cycle extraction | P7.9 — §7.5 | 🔴 |
| 10 | Shortest Routes II | CSES 1672 | §7.7.3 Floyd–Warshall; query shape | P7.10 — §7.7.3 | 🟡 |
| 11 | Road Reparation | CSES 1675 | §7.8 MST/Kruskal; IMPOSSIBLE | P7.11 — §7.8 | 🟡 |

The tested solutions live in `code/ch07_graph_algorithms/p7_*.cpp` (11
programs, 19 test fixtures — every official example of every cited problem
is a passing test, graded by exact diff or by a validity checker that
mirrors the official special judge).

Related CSES problems in the same family, for when the above feel easy
(verified links, not solved in this chapter): **Round Trip** (1669),
**Monsters** (1194 — BFS from multiple sources), **Flight Discount** (1195
— Dijkstra with a state bit), **Round Trip II** (1678), **Course Schedule**
(1679 — the topological-sort example used in §7.6), **Game Routes** (1681
— topological DP), **Investigation** (1202), **High Score** (1673 —
Bellman–Ford with n−1 rounds), **Planets Cycles** (1751), **Giant Pizza**
(1684 — implication graph + 2-coloring).

### Original problems (written for this book)

Eight problems, one per graph skill, with the statement format you'll meet
in real contests. Hints are one line each; solution sketches follow the set.

---

#### OP 7.1 — Grid Escape · grid BFS 🟢

A rescue drone must fly from its start square `S` to a target square `T` on
an n × m map of `.` (open air) and `#` (buildings). The drone moves between
4-adjacent open squares. Report the minimum number of moves, or −1 if the
target is unreachable.

**Input.** `n m`, then n lines of m characters containing exactly one `S`
and one `T`.
**Output.** One integer: the minimum number of moves, or `-1`.
**Constraints.** 1 ≤ n, m ≤ 1000.

**Example.**
```
Input:            Output:
3 3               4
S..
##.
..T
```
*Route: right, right, down, down — 4 moves. The wall row blocks the direct
descent, forcing the detour through the top row to the open right column.*

**Hint.** P7.4 minus the move string: BFS from S over open cells, print
`dist[T]`. O(n · m).

---

#### OP 7.2 — Archipelago · connected components 🟢

An archipelago has n islands and m bridges (two-way) between them. Count
how many separate island groups exist, and the size of the largest group.

**Input.** `n m`, then m lines `a b`: a bridge between islands a and b.
**Output.** Two integers: the number of groups, then the largest group's
size.
**Constraints.** 1 ≤ n ≤ 10⁵; 0 ≤ m ≤ 2·10⁵.

**Example.**
```
Input:            Output:
5 3               2 3
1 2
2 3
4 5
```
*{1,2,3} and {4,5}: two groups, largest size 3.*

**Hint.** This is `dfs_components.cpp` verbatim — or Chapter 6's DSU
(`stress_graphs.py` proves they agree). O(n + m) or O((n + m)·α(n)).

---

#### OP 7.3 — Build Order · topological sort 🟡

A project has n tasks and m precedence rules "a must finish before b".
Print any valid completion order — or `IMPOSSIBLE` if the rules are
circular.

**Input.** `n m`, then m lines `a b`.
**Output.** A permutation of 1..n respecting every rule, or `IMPOSSIBLE`.
**Constraints.** 1 ≤ n ≤ 10⁵; 0 ≤ m ≤ 2·10⁵. (Any valid order accepted.)

**Example.**
```
Input:            Output:
4 3               1 2 3 4
1 2
2 3
3 4
```
*A forced chain: the order is unique. Add edge 4 1 and the answer becomes
`IMPOSSIBLE`.*

**Hint.** Kahn's algorithm (§7.6); if fewer than n vertices are emitted,
the leftovers prove a cycle. O(n + m).

---

#### OP 7.4 — Rival Dorms · bipartite check 🟡

A school houses n students in two dorms. m rivalry pairs must never share
a dorm. Assign every student to dorm 1 or 2, or report `IMPOSSIBLE`.

**Input.** `n m`, then m lines `a b`: a and b are rivals.
**Output.** n dorm numbers (1 or 2 per student, in student order), or
`IMPOSSIBLE`. (Any valid assignment accepted.)
**Constraints.** 1 ≤ n ≤ 10⁵; 0 ≤ m ≤ 2·10⁵.

**Example.**
```
Input:            Output:
4 3               1 2 1 2
1 2
2 3
3 4
```
*A path is 2-colorable: alternate along it. A triangle (add edge 1 3) makes
it `IMPOSSIBLE` — odd cycle.*

**Hint.** 2-coloring BFS per component (§7.5.3); an edge inside one color
class ⇒ `IMPOSSIBLE`. O(n + m).

---

#### OP 7.5 — Delivery Route · Dijkstra 🟡

A courier network has n depots and m one-way roads with travel times.
Compute the fastest delivery time from depot 1 to depot n, or −1 if no
route exists.

**Input.** `n m`, then m lines `a b t`: a one-way road a → b taking t.
**Output.** One integer: the shortest travel time, or `-1`.
**Constraints.** 1 ≤ n ≤ 10⁵; 0 ≤ m ≤ 2·10⁵; 1 ≤ t ≤ 10⁹.

**Example.**
```
Input:            Output:
4 4               4
1 2 1
2 4 3
1 3 5
3 4 1
```
*1→2→4 costs 1 + 3 = 4; the other route 1→3→4 costs 6.*

**Hint.** Dijkstra (§7.7.1) with the `-1` branch of P7.8 (this one has no
reachability guarantee). `long long`. O((n + m) log n).

---

#### OP 7.6 — Corrupted Tolls · Bellman–Ford 🟡

Some tolls on a one-way road network were corrupted into *rebates*
(negative travel times). Decide whether a vehicle starting at depot 1 can
be trapped in an infinite rebate loop — i.e., whether a negative cycle
reachable from depot 1 exists.

**Input.** `n m`, then m lines `a b t`: road a → b with time t (t may be
negative).
**Output.** `YES` if a negative cycle is reachable from depot 1, else `NO`.
**Constraints.** 1 ≤ n ≤ 2500; 0 ≤ m ≤ 5000; −10⁹ ≤ t ≤ 10⁹.

**Example.**
```
Input:            Output:
3 3               YES
1 2 1
2 3 1
3 1 -5
```
*Loop 1→2→3→1 weighs 1 + 1 − 5 = −3.*

**Hint.** Bellman–Ford from vertex 1 with the INF-source guard (§7.7.2);
the n-th round that still relaxes ⇒ `YES`. O(n · m). (For "anywhere in the
graph", use P7.9's virtual source.)

---

#### OP 7.7 — Village Cables · MST 🟢

n villages must be linked by fiber. m candidate cable runs are known, each
with a digging cost. Link every village (direct or via other villages) at
minimum total cost, or report `IMPOSSIBLE`.

**Input.** `n m`, then m lines `a b c`: a candidate run between a and b
costing c.
**Output.** One integer: the minimum total cost, or `IMPOSSIBLE`.
**Constraints.** 1 ≤ n ≤ 10⁵; 0 ≤ m ≤ 2·10⁵; 1 ≤ c ≤ 10⁹.

**Example.**
```
Input:            Output:
4 4               6
1 2 2
2 3 1
3 4 3
1 4 10
```
*Take 2–3 (1), 1–2 (2), 3–4 (3) = 6; the expensive direct run 1–4 is
never needed.*

**Hint.** Verbatim P7.11 / §7.8: Kruskal + DSU, `IMPOSSIBLE` when fewer
than n − 1 runs are usable. `long long`. O(m log m).

---

#### OP 7.8 — Knight's Errand · implicit-graph BFS 🔴

On an n × m chessboard, a knight stands on square A and must reach square
B. A knight move is one of the eight (±1, ±2) / (±2, ±1) jumps; jumps may
pass over nothing (the board is empty) and must stay on the board. Report
the minimum number of moves, or −1 if B is unreachable.

**Input.** `n m`, then two lines: `r1 c1` (A) and `r2 c2` (B), all 1-based.
**Output.** One integer: the minimum number of knight moves, or `-1`.
**Constraints.** 1 ≤ n, m ≤ 1000.

**Example.**
```
Input:            Output:
4 4               2
1 1
4 4
```
*(1,1) → (2,3) → (4,4): two jumps.*

**Hint.** The graph is *not in the input* — you build it: squares are
vertices (§7.2.5 generalized), the eight knight offsets are the edges. BFS
from A over `(r, c)` pairs with a `dist[1001][1001]` array; print `dist[B]`
or −1. O(8 · n · m). This is the chapter's modeling exam: Chapter 9's
first lesson — *the graph is something you construct, not something you
read*.

---

### Solution sketches

- **OP 7.1.** BFS from S over open cells; answer `dist[T]` (or −1). This is
  P7.4 with the move string stripped. O(n · m).
- **OP 7.2.** `dfs_components.cpp` verbatim, or DSU: count `find(i) == i`
  roots and component sizes. O(n + m).
- **OP 7.3.** Kahn (§7.6): in-degree-0 queue; `order.size() < n` ⇒
  `IMPOSSIBLE`. O(n + m).
- **OP 7.4.** 2-coloring BFS per component (§7.5.3); same-color edge ⇒
  `IMPOSSIBLE`. O(n + m).
- **OP 7.5.** Dijkstra (§7.7.1) from 1; `-1` when `dist[n] == INF`;
  `long long` distances. O((n + m) log n).
- **OP 7.6.** Bellman–Ford from vertex 1 with the INF guard; a round-n
  relaxation ⇒ `YES`. O(n · m).
- **OP 7.7.** Kruskal + DSU (§7.8.1); `used < n − 1` ⇒ `IMPOSSIBLE`;
  `long long` total. O(m log m).
- **OP 7.8.** Implicit graph: vertices = squares, edges = the eight knight
  offsets; BFS from A; answer `dist[B]` or −1. O(8 · n · m).

---

## 7.11 Where this chapter leads

- **DSU + Kruskal (§7.4, §7.8)** is the connectivity toolkit's foundation.
  Chapter 14 deepens connectivity itself: strongly connected components
  (Tarjan, Kosaraju — the same DFS-coloring reflex as §7.5.2), bridges and
  articulation points, and then max-flow (Dinic), where "connect" becomes
  "route as much as possible".
- **BFS and Dijkstra (§7.3, §7.7.1)** generalize to the state-space graphs
  of Chapter 9's modeling: add a bit (used the discount? took the left
  turn?) to every vertex and the same algorithms run on the enlarged graph
  — CSES *Flight Discount* (1195) is exactly this trick, and Chapter 14
  covers 0-1 BFS and side-constrained shortest paths.
- **Topological sort (§7.6)** is the precondition for DP over graphs:
  Chapter 8's DAG-DP (longest paths, path counting, critical paths) is the
  relaxation loop of P7.6 with different accumulated quantities.
- **2-coloring (§7.5)** grows into bipartite *matching* (Hopcroft–Karp,
  Chapter 14) when the question changes from "can we split?" to "how many
  pairs can we pair off?" — CSES *Giant Pizza* (1684) is the 2-coloring
  half of that family.
- **Bellman–Ford (§7.7.2)** is the gateway to difference constraints and
  to the negative-cycle machinery used by every "can this system of
  inequalities be satisfied?" problem.
- **The decision table (§7.1)** is again the real takeaway. Algorithms are
  memorized in an afternoon; knowing *which* one a statement is asking for
  — and when the graph is something you must *build* rather than read (OP
  7.8) — is the contest skill.

*End of chapter. Code: `code/ch07_graph_algorithms/` — 21 programs (10
reference implementations + 11 cited-problem solutions), 41/41 tests passing
under `./run_tests.sh` (29 exact-diff fixtures + 12 validity-checked with
special-judge mirrors), and 6 stress tests × 300 random graphs cross-checking
the algorithms against each other and against brute force. Every official
example of every cited problem is a committed test fixture.*