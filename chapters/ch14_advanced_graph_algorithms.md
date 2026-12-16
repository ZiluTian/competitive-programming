# Chapter 14 · Advanced Graph Algorithms

> **Goal.** Solve flow, connectivity, and hard-path problems. By the
> end of this chapter you will be able to: partition any digraph into
> its strongly connected components and use the component DAG; reduce
> 2-CNF satisfiability to that same computation; find every bridge and
> articulation point in one DFS; answer lowest-common-ancestor queries
> by binary lifting or Euler tour + sparse table; run Dijkstra over an
> *augmented state space* ("use the coupon at most once", "count / min
> / max among all shortest routes"); compute maximum flow and extract
> the minimum cut; turn vertex-disjoint-path problems into flow by node
> splitting; match with augmenting paths (Kuhn) and Hopcroft–Karp; and
> construct Euler circuits. The thesis of the chapter: **most "hard"
> graph problems are ordinary graph problems wearing a modeling
> costume — once the right object is named (components, states, flows,
> augmenting paths), the algorithm underneath is standard.**

Chapter 7 built the foundation this chapter stands on: adjacency lists,
BFS and DFS, Dijkstra and Bellman–Ford, topological sort, the bipartite
check, and the tree of a minimum spanning forest. Everything here is a
consequence of those tools plus one new habit: **name the object before
you write the loop.** "Can every city reach every other city?" is not a
search problem, it is the *strong connectivity* question — and strong
connectivity has a canonical decomposition whose computation is two
DFS passes (§14.1). "Pick toppings so every wish is honored" is not a
search problem either, it is *2-SAT*, and 2-SAT is SCC on an implication
graph (§14.2). "Close as many streets as possible" is not a search
problem, it is *min cut*, and min cut is max flow (§14.7). Chapter 9
taught that constraints are clues; this chapter is where that lesson
does the most work, because every problem here is a constraint that
lives in the graph's structure rather than in its weights.

Two earlier chapters hand over machinery directly. Chapter 13 §13.7
built the Euler tour for range queries on trees; §14.4 reuses the same
tour to answer LCA queries in O(1) after an O(n log n) build. Chapter
13 §13.8.2 used an LCA as a subroutine of heavy–light decomposition;
§14.4 builds the LCA machinery from scratch — twice, by two methods
whose trade (online vs offline) is the section's point. And Chapter 7
§7.5.2's 3-color DFS detected *that* a directed cycle exists; §14.1
asks the finer question — *which vertices lie on common cycles* — and
answers it.

**Code for this chapter** lives in `code/ch14_advanced_graph_algorithms/`.
Every program is a complete, tested solution you can compile and run:

```bash
cd code/ch14_advanced_graph_algorithms
./run_tests.sh        # compiles all 20 programs, runs 212 checks
```

The harness is the same runner the previous chapters use — the
`run_tests.sh` is byte-identical to Chapter 13's — now covering 20
programs: three reference components (`ref_scc`, `ref_dinic`,
`ref_lifting`), the ten cited solutions, and the seven OPs — with 106
fixtures run twice (plain `-O2` and ASan+UBSan, 212 checks total):
**every official example of every cited problem is committed**, plus
hand-built edge cases and seeded random instances whose expected outputs
come from oracle implementations that share no code with the C++
solutions (iterative Kosaraju against the solutions' Tarjan-flavored
code, Bellman–Ford against Dijkstra, Edmonds–Karp against Dinic, Kuhn
against Hopcroft–Karp, brute-force edge/vertex removal against the
low-link DFS, exhaustive 2<sup>m</sup> search against the 2-SAT
solver).

Five of the ten cited problems are *special-judge* problems — the CSES
judge accepts ANY valid answer (any kingdom labeling, any witness pair,
any topping choice, any maximum matching, any minimum cut) — and the
Euler-circuit OP makes six committed checkers in all. Those programs
ship with a committed checker (`tests/<name>.check.py`) that re-derives the
verdict independently: a labeling is accepted only if it partitions the
planets exactly into the SCCs; a matching only if it is a real matching
of maximum size; a cut only if it is a real cut of minimum size. The
checker mechanism (runner pipes stdout to
`python3 tests/<name>.check.py <input> -`; exit 0 = valid) is the one
Chapter 12 §12.7.2 introduced for the longest-palindrome special
judge; here it carries a third of the chapter's programs (6 of 17).

The harness earned its keep during development, and the stories belong
in §14.10 as pitfall material, but the headline ones: the reference
SCC component cross-checked Kosaraju against Tarjan by comparing their
raw component *numbers* — and the two algorithms number components in
different orders, so the "cross-check" screamed INTERNAL ERROR on
perfectly correct input until it compared *partitions* instead; the
k-routes solution first "recorded but did not expand" arrivals at the
sink, silently missing every route that passes through city n and comes
back — legal, because walks may revisit; and the police-chase solution
printed street *indices* where the judge wanted street *endpoints*.
Wrong output format is still a wrong answer. **The discipline — an
independent oracle, a checker that re-derives the verdict, or a
hand-computed example — catches wrong implementations and wrong ideas
alike.**

---

## 14.1 Strongly connected components 🔴

### 14.1.1 What strong connectivity is

In a directed graph, say that u and v are **mutually reachable** when
there is a route u → … → v and a route v → … → u (a route may be a
single edge; the empty route makes every vertex mutually reachable with
itself). Mutual reachability is reflexive, symmetric, and transitive —
an equivalence relation — so it partitions the vertices into
**strongly connected components (SCCs)**: maximal vertex sets where
every member reaches every other. Chapter 7 §7.4 computed connected
components of an *undirected* graph with one flood per unvisited
vertex; the directed case is strictly harder because "reachable" is no
longer symmetric, and a flood from u tells you nothing about who
reaches u.

Two facts make SCCs the right abstraction:

- **The condensation is a DAG.** Contract each SCC to a single node;
  the remaining edges (cross-edges) form an acyclic graph — a cycle of
  components would merge them into one SCC. Every "dependency"
  structure in a cyclic system has this shape: cycles inside, a DAG
  between. (The fact earns its keep twice more in this chapter: §14.2
  reads assignments off the condensation's topological order, and
  §14.1.6 counts its edges.)
- **Deciding strong connectivity is cheap; decomposing is not.** "Is
  the whole graph ONE SCC?" needs no component machinery at all:
  everything reachable from vertex 1, plus everything that reaches 1
  (a DFS from 1 on the reverse graph), both full ⇒ strongly connected
  (§14.1.5). The full decomposition is §14.1.2–§14.1.3. Knowing which
  question you are asked is the whole game.

### 14.1.2 Kosaraju: two passes, one invariant

Kosaraju's algorithm is the easiest SCC computation to *reason about*,
so this book builds on it first. It runs DFS twice:

1. **Pass 1** on G: run DFS from every unvisited vertex, appending each
   vertex to a list when it *finishes* (all its descendants have been
   explored). This is the finish order.
2. **Pass 2** on the **reverse graph** G<sup>R</sup> (every edge
   flipped), processing vertices in **reverse finish order**: each DFS
   tree started from an unvisited vertex is exactly one SCC.

Why it works is one lemma and one corollary:

> **Finish-order lemma.** If the condensation has an edge A → B, then
> B finishes entirely before A's last vertex finishes.
> *Proof.* When pass 1 explores the edge A → B, B is either already
> finished or gets explored inside A's exploration; either way every
> vertex of B finishes before the exploring vertex of A finishes. ∎

> **Corollary (Kosaraju).** A pass-2 DFS tree is exactly one SCC.
> *Proof.* Take the component S whose last-finished vertex comes
> earliest among not-yet-labeled components. An escape from S in G<sup>R</sup>
> would be an edge S → X in G<sup>R</sup>, i.e. an edge X → S in the
> condensation of G, so by the lemma X's last vertex finishes *after*
> S's — meaning X was already labeled by an earlier pass-2 tree, and
> the DFS sees it visited. Induction on G<sup>R</sup>-reachability:
> every reachable component was labeled earlier, so the tree stays
> inside S; strong connectivity of S fills it in. ∎

The corollary also hands us a free bonus used in §14.2: pass 2's
discovery order is a **topological order of the condensation** (edge
A → B forces A's component to be discovered first — that is the lemma
read backwards).

Both passes are DFS, and Chapter 7 §7.4 wrote them recursively — fine
for trees of depth a few hundred, fatal here: a 10<sup>5</sup>-vertex
chain graph is 10<sup>5</sup> DFS frames deep and overflows the default
stack. Every DFS in this chapter is therefore **iterative**: an explicit
stack of vertices plus a per-vertex edge iterator `it[v]` (the index of
the next unexplored neighbor). The pattern appears in Chapter 13
§13.7's iterative Euler tour and is the same trick — replace the call
stack with data you control.

### 14.1.3 Tarjan: one pass, and the reference component

Tarjan's algorithm finds the same partition in ONE DFS, maintaining two
numbers per vertex: `idx[v]`, the discovery time, and `low[v]`, the
earliest discovery time reachable from v's subtree using at most one
back/cross edge. Vertices sit on an explicit stack while they are "on
the current DFS path"; when `low[v] == idx[v]`, v tops an SCC: pop v
and everything above it off the stack — they form exactly one component.
Children fold into parents with `low[parent] = min(low[parent],
low[v])` exactly as §14.3.1 will for bridges.

`ref_scc` — the chapter's reference component at
`code/ch14_advanced_graph_algorithms/ref_scc.cpp` — implements BOTH
algorithms, iteratively, and cross-checks them on every run: same
partition, whatever the input. One detail cost a debugging session
(§14.10, pitfall 1): the two algorithms *number* components in
different orders, so the cross-check must compare the partitions
(relabel each numbering by order of first appearance — the canonical
form), not the raw numbers. The canonical labeling is also what the
component outputs, which makes its fixtures exact-diffable:

```
Input:  5 6            Output:  2
        1 2                   1 1 1 2 2
        2 3
        3 1
        3 4
        4 5
        5 4
```

(components {1,2,3} and {4,5}; relabeled by smallest member.) Both
algorithms are O(n + m) time and memory. Reach for Kosaraju when you
want the simplest correct thing or the condensation's topological
order; reach for Tarjan when you want one pass — or, as in §14.3.1,
when the low-link machinery extends naturally to bridges.

### 14.1.4 Problem P14.1 — Planets and Kingdoms 🟡 (the SCC problem itself)

> Source: [CSES 1683](https://cses.fi/problemset/task/1683) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch14_advanced_graph_algorithms/p14_1_planets_kingdoms.cpp`.

**Definition.** n planets are linked by m one-way teleporters. Two
planets share a kingdom EXACTLY when each can reach the other through
teleporters — and "sharing a kingdom" is transitive, so the kingdoms
are the equivalence classes of mutual reachability: the SCCs. Report
the number of kingdoms and a kingdom label per planet.

**Input.** Line 1: n and m. Then m lines `a b` (teleporter a → b).
**Output.** Line 1: the number of kingdoms k. Line 2: n labels, one per
planet, in any consistent numbering (special judge: any labeling whose
partition equals the SCC partition is accepted).
**Constraints.** 1 ≤ n, m ≤ 10<sup>5</sup>.

**Example** (official).
```
Input:            Output:
5 6               2
1 2               1 1 1 2 2
2 3
3 1
3 4
4 5
5 4
```
(planets 1–3 mutually reach each other: 1→2→3→1; planets 4–5 form the
second kingdom: 4→5→4; no teleporter links the two groups.)

**Solution.** This is §14.1 verbatim: Kosaraju, iterative on both
passes (n = 10<sup>5</sup> admits the chain graph of §14.1.2), then
print the component count and labels. The program is p14_1 above —
two explicit-stack DFS loops and a label printout. Because the judge
accepts any consistent labeling, the harness cannot diff the output:
`tests/p14_1_planets_kingdoms.check.py` re-derives the SCC partition
with an independent iterative-Kosaraju oracle and accepts the answer
only if the labels partition the planets into exactly those components
— and no label number may go unused, since an unused number would
inflate the reported kingdom count.

**Pitfall.** The transitivity is the problem: pairwise "a reaches b"
checks are O(n²) and still wrong — two planets can each reach a third
without reaching each other. The equivalence-class view (one component
per kingdom) is what makes it linear. And the checker's "all k labels
used" clause is not pedantry: printing k = 5 with only 4 distinct
labels used would pass a naive partition check while lying about the
answer.

### 14.1.5 Problem P14.2 — Flight Routes Check 🟡 (the cheap decision)

> Source: [CSES 1682](https://cses.fi/problemset/task/1682) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch14_advanced_graph_algorithms/p14_2_flight_routes_check.cpp`.

**Definition.** n cities, m one-way flights. Decide whether every city
can reach every other city (the graph is one SCC). If not, exhibit a
witness pair (a, b) with NO route from a to b.

**Input.** Line 1: n and m. Then m lines `a b` (flight a → b).
**Output.** `YES`, or `NO` followed by a line `a b` with cities such
that a cannot reach b (special judge: any valid witness pair).
**Constraints.** 1 ≤ n, m ≤ 10<sup>5</sup>.

**Example** (official).
```
Input:            Output:
4 5               NO
1 2               4 2
2 3
3 1
1 4
3 4
```
(cities 1–3 form a cycle and 4 hangs off it: 4 has no flight out, so
4 cannot reach 2. The official output shows `4 2`; any pair (a, b)
with no a → b route is equally valid — e.g. `1 4` is NOT valid here
since 1→4 exists, but `4 1` is.)

**Solution.** The SCC *decomposition* is overkill for a yes/no question
plus one witness — §14.1.1's cheap decision, run as two DFS floods from
city 1: everything 1 reaches (on G), and everything that reaches 1 (a
DFS from 1 on the reverse graph). Both full ⇒ `YES`. If the first flood
misses w, the pair `1 w` is a witness; if only the second misses w,
`w 1` is. Two O(n + m) floods, no components, no low-links. (The
committed solution prints exactly this; the harness checker accepts any
witness whose directed non-reachability it re-verifies with its own
BFS, and rejects a `YES` on anything but a truly strongly connected
graph.)

**Pitfall.** The witness direction is the whole problem: "a cannot
reach b" is asymmetric, and a checker that tests the wrong direction
accepts wrong answers. Note also what this solution does NOT do: it
never builds the condensation, because the question doesn't need it —
the reduction runs both ways in this chapter (strong structure answers
weak questions; weak questions get weak solutions).

### 14.1.6 OP 14.1 — SCC sizes and the condensation 🟢

> Original problem for this book. Tested program:
> `code/ch14_advanced_graph_algorithms/op14_1_scc_sizes.cpp`.

**Definition.** A directed network. Report (a) the number of SCCs and
(b) the number of edges that CONNECT DIFFERENT SCCs — the condensation's
edge count, multi-edges counted individually. The first statistic every
"how interconnected is this network?" report asks for.

**Input.** Line 1: n and m. Then m lines `a b` (directed edge a → b).
**Output.** One line: `k E` — k SCCs, E edges between different SCCs.
A zero count prints just `0`.

**Example.** (committed fixture, oracle-verified)
```
Input:            Output:
3 2               3 2
1 2
2 3
```
(a chain: three singleton SCCs, both edges are cross-edges.)

**Solution.** Kosaraju (§14.1.2) to label the components, then ONE pass
over the stored edge list counting `comp[a] != comp[b]`. O(n + m);
the edge list must be kept (m pairs, not just the adjacency lists)
because the count is over INPUT edges, and parallel edges count
individually — a condensed multi-edge is still a multi-edge. The
harness oracle relabels with its own Kosaraju and recounts; the
generated fixtures include m = 0 and dense self-loop-heavy graphs.

**Pitfall.** Counting edges *within* components as cross-edges (the
`comp[a] != comp[b]` test must be strict) — and remember that an SCC
of size 1 contributes itself: a graph with no edges has n SCCs and 0
cross-edges, a case the generator exercises explicitly.

## 14.2 2-SAT: when clauses become edges 🔴

### 14.2.1 Problem P14.3 — Giant Pizza 🔴 (2-SAT via SCC)

> Source: [CSES 1684](https://cses.fi/problemset/task/1684) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch14_advanced_graph_algorithms/p14_3_giant_pizza.cpp`.

**Definition.** m toppings, each either on the pizza (`+`) or off
(`-`). n family members each state a wish: "*either* topping x is on
*or* topping y is off" — a clause of two literals, each literal being
`+ x` or `- x`. Find any assignment satisfying every wish, or report
IMPOSSIBLE. (Read the clause as the DISJUNCTION it is: "at least one of
the two wishes-bears holds". A common misreading — "exactly one" —
turns a 2-SAT problem into something else entirely and fails the
official example below.)

**Input.** Line 1: n and m. Then n lines, each `s1 x1 s2 x2` where each
`s` is `+` or `-` and each `x` is in 1 … m.
**Output.** m symbols `+`/`-` (space-separated) — any valid choice — or
the single word `IMPOSSIBLE` (special judge: any satisfying assignment).
**Constraints.** 1 ≤ n, m ≤ 10<sup>5</sup>.

**Example** (official).
```
Input:            Output:
3 5               - + + + -
+ 1 + 2
- 1 + 3
+ 4 - 2
```
(wishes: 1-on or 2-on; 1-off or 3-on; 4-on or 2-off. The official
output `- + + + -` satisfies all three: 2-on honors wish 1; 1-off
honors wish 2; 4-on honors wish 3. Any assignment satisfying every
wish is accepted.)

**Solution — the reduction.** This is 2-CNF satisfiability, the
canonical SCC application. Build the **implication graph**: two nodes
per topping — `F(x)` ("x off") and `T(x)` ("x on") — 2m nodes total.
A clause `(l1 OR l2)` becomes exactly two implication edges:

```
¬l1 → l2        (if l1 is false, l2 must be true)
¬l2 → l1        (and vice versa)
```

Negation is a node flip: `¬T(x) = F(x)`, `¬F(x) = T(x)` — in the code,
`literal ^ 1` with `T(x) = 2x−1`, `F(x) = 2x−2`. Each clause is now
pure graph structure: satisfying the formula means choosing one node
per variable pair so that every implication edge points from a chosen
node to a chosen node.

**The two theorems that make it linear:**

1. *Satisfiability:* the formula is UNSATISFIABLE iff some variable's
   two literals share an SCC (`T(x)` and `F(x)` mutually reachable —
   the assignment would force x both on and off).
2. *Extraction:* when satisfiable, run Kosaraju; the condensation is a
   DAG (§14.1.1), and its topological order — pass 2's discovery order
   (§14.1.2's corollary) — reads off the assignment:

   ```
   x = true   iff   comp[T(x)] comes LATER than comp[F(x)]
   ```

   *Why the rule satisfies every clause* (the derivation p14_3's header
   promises): suppose the rule falsifies clause `(l1 OR l2)` — both
   literals false. "Literal l false" means `comp[l] < comp[¬l]`
   (different SCCs, so strict). The implication edges give
   `comp[¬l1] ≤ comp[l2]` and `comp[¬l2] ≤ comp[l1]` (topological
   order). Chain them:

   ```
   comp[¬l1] ≤ comp[l2] < comp[¬l2] ≤ comp[l1] < comp[¬l1]
   ```

   a cycle in component order — contradiction. So no clause is
   falsified. ∎

The code is Kosaraju on 2m nodes (iterative, both passes — 2·10<sup>5</sup>
nodes admits chains), the SCC test, then the comparison printout. O(n
+ m).

**Harness.** Special judge, so `tests/p14_3_giant_pizza.check.py`
re-derives validity from the INPUT: every printed symbol must satisfy
every wish (a direct O(n·m) scan), and an `IMPOSSIBLE` answer must be
*proven* — for small instances the checker brute-forces all 2<sup>m</sup>
assignments exhaustively (the generated fixtures keep m ≤ 8 for this
reason), confirming nothing works; for large ones it re-runs the SCC
decision. The official example is committed; the five generated
fixtures include a hand-made contradiction (`+ 1 + 1` and `- 1 - 1`
together) whose only correct answer is IMPOSSIBLE.

**Pitfall.** The clause is an OR, not an XOR — misread it as
"exactly one wish-bearer" and the official example's own output fails
your solver. Second: the implication edges go from the NEGATED literal
to the other; writing `l1 → ¬l2` (the contrapositive direction, equally
true) is fine, but writing `l1 → l2` is not an implication at all.
Third: the extraction rule's direction (`comp[T] > comp[F]`, not
`<`) — getting it backwards produces an assignment that violates
every clause whose literals are "backwards"-oriented; the checker
catches it on the first generated fixture.

## 14.3 Bridges and articulation points 🔴

### 14.3.1 OP 14.2 — Single-DFS failure points 🔴

> Original problem for this book. Tested program:
> `code/ch14_advanced_graph_algorithms/op14_2_bridges_aps.cpp`.

**Definition.** An undirected network (multi-edges allowed). Report
(a) every **bridge** — an edge whose removal disconnects its component
— and (b) every **articulation point** — a vertex whose removal
disconnects its component. Bridges are the network's single points of
failure at the link level; articulation points at the node level.

**Input.** Line 1: n and m. Then m lines `a b` (undirected edge,
1-based indexed).
**Output.** Line 1: `B` followed by the B bridge indices (sorted).
Line 2: `A` followed by the A articulation vertices (sorted). A zero
count prints just `0`.

**Example.** (committed fixture, oracle-verified)
```
Input:            Output:
4 3               3 1 2 3
1 2               2 2 3
2 3
3 4
```
(a path: every edge is a bridge; the two middle vertices are
articulation points.)

**Solution.** One iterative DFS with discovery times and low-links —
the same `tin`/`low` bookkeeping as Tarjan's SCC pass (§14.1.3), read
through two conditions:

```
edge (p → v) is a bridge      iff  low[v] >  tin[p]
non-root p is an articulation iff  some child v has low[v] >= tin[p]
root s is an articulation     iff  s has >= 2 DFS-tree children
```

Read them together: `low[v] > tin[p]` means v's subtree can reach
NOTHING at or above p, so the p–v edge is the only way down — a
bridge. `low[v] >= tin[p]` means v's subtree reaches p or above but no
higher, so removing p separates v's subtree from the rest — an
articulation (and the root needs the separate ≥ 2-children test
because the root has no parent to "reach above"). The low-link fold
`low[p] = min(low[p], low[v])` on child completion is exactly Tarjan's
fold. O(n + m); the harness oracle is brute force — remove each edge /
each vertex, recount components — which is O(m·(n + m)) and therefore
only usable on small fixtures, but it shares no logic with the DFS.

**Pitfall.** The parent-edge skip must be **by edge index, never by
parent vertex**: with a parallel edge p–v, "skip the edge to my parent"
by vertex would skip BOTH copies, misreading the second copy as
nothing — and on a 2-vertex multigraph that turns a non-bridge into a
"bridge". The code stores `(neighbor, edge-id)` pairs and skips only
`eid == par_eid[v]`. This is a classic trap rather than a bug this
chapter shipped — the generated fixtures (loops and parallel edges
included) exist precisely to keep it honest. Second classic: the root
articulation test — a root with one child is NOT an articulation, and
the `low[v] >= tin[root]` condition would wrongly flag it.

## 14.4 Lowest common ancestor 🟡

The question: in a rooted tree, given u and v, who is the deepest
vertex that is an ancestor of both? Chapter 13 §13.8.2 used an LCA
inside heavy–light decomposition; here the machinery is built for its
own sake — twice, by the two canonical methods, whose trade is the
section's point.

### 14.4.1 Reference component: ref_lifting (binary lifting)

`code/ch14_advanced_graph_algorithms/ref_lifting.cpp` builds the
**binary-lifting table**: `up[j][v]` = the vertex 2<sup>j</sup> steps
above v (0 = "above the root", a sentinel that maps to itself). Build:
one BFS from the root fills parent/depth (iteratively — §14.1.2's
rule), then the table by the same recurrence as any tree:

```
up[0][v] = par[v]
up[j][v] = up[j-1][ up[j-1][v] ]
```

n log n entries, O(n log n) build. Queries, all O(log n) and fully
ONLINE:

- **k-th ancestor:** decompose k in binary, jump `up[j]` for each set
  bit. (k ≥ n ⇒ above the root ⇒ 0.)
- **LCA:** lift the deeper endpoint up by the depth difference; if the
  endpoints coincide, done; otherwise, from the largest j down, jump
  both endpoints up together WHILE their ancestors differ — the
  largest jump that keeps them below the LCA — and answer `par[a]`.

Input: n, q; n−1 tree edges; then q queries `1 a b` (LCA) or `2 v k`
(k-th ancestor). Committed example (path 1–2–…–7):

```
Input:            Output:
7 4               4
1 2               2
2 3               2
3 4               0
4 5
5 6
6 7
1 4 6
1 6 2
2 5 3
2 7 10
```

(LCA(4, 6) = 4 and LCA(6, 2) = 2 on the path; the 3rd ancestor of 5 is
2; the 10th ancestor of 7 does not exist — depth 6 < 10 — and the
sentinel answers 0.) The fixtures include the ancestor-beyond-root case
which the binary decomposition handles without a special case — the
sentinel does it.

**The contrast that defines the section:** binary lifting needs to know
nothing about future queries — it is online, O(log n) each. The next
subsection's method is offline but O(1) per query. Neither is "better";
the question "are the queries known up front?" decides.

### 14.4.2 Problem P14.4 — Planets Queries I 🟡 (lifting beyond trees)

> Source: [CSES 1750](https://cses.fi/problemset/task/1750) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch14_advanced_graph_algorithms/p14_4_planets_queries.cpp`.

**Definition.** n planets, each with exactly ONE teleporter (a
**functional graph**: every vertex has out-degree 1). q queries: from
planet x, where do you stand after exactly k teleporter jumps?

**Input.** Line 1: n and q. Line 2: t₁ … tₙ (teleporter destinations).
Then q lines `x k`.
**Output.** the planet reached, one per query.
**Constraints.** 1 ≤ n, q ≤ 2·10<sup>5</sup>; 1 ≤ t_i ≤ n; 0 ≤ k ≤ 10<sup>9</sup>.

**Example** (official).
```
Input:            Output:
4 3               1
2 1 1 4           2
1 2               4
3 4
4 1
```
(t = [2, 1, 1, 4]: planet 1 ↔ planet 2 orbit each other, planet 3
feeds into 1, planet 4 is a self-loop. After 2 jumps from 1: 1→2→1,
back at 1. After 4 jumps from 3: 3→1→2→1→2, landing on 2. From 4:
4→4 forever, so 1 jump still answers 4.)

**Solution.** The structure is a collection of in-trees hanging off
cycles: every walk eventually enters a cycle and orbits it. Binary
lifting handles the whole thing with NO cycle detection at all —
`up[j][v]` = the planet 2<sup>j</sup> jumps ahead, built by the same
recurrence as §14.4.1 ("the tree" here is a functional graph, but the
recurrence only needs *the next vertex*, which every vertex has). k ≤
10<sup>9</sup> < 2<sup>30</sup>, so 30 levels: O((n + q) log n) total,
the q = 2·10<sup>5</sup> worst case running in well under a second
(measured: ~0.28 s at the max shape — one long cycle, k = 10<sup>9</sup>
queries). The committed oracle answers each query by a cycle-detecting
walk (stop at the first repeated vertex, reduce k modulo the cycle
length) — a different algorithm entirely, which is why the fixtures
mean something.

**Pitfall.** k = 0 must answer x (the empty walk) — the generator
exercises it. And the lifting table is over the FUNCTIONAL graph, not
a tree: `up[j][v]` has no "parent" meaning, and queries can revisit
vertices arbitrarily — do not "optimize" by detecting the cycle
manually and mixing the two schemes; the uniform lifting code handles
tails, cycles, and self-loops without branching.

### 14.4.3 OP 14.3 — LCA by Euler tour + sparse table 🟡

> Original problem for this book. Tested program:
> `code/ch14_advanced_graph_algorithms/op14_3_lca_euler_rmq.cpp`.

**Definition.** A tree with q LCA queries, all given up front. For
each query `a b`, output the lowest common ancestor.

**Input.** Line 1: n and q. Then n−1 lines `a b` (tree edges). Then q
lines `a b`.
**Output.** the LCA per query, one per line.

**Example.** (committed fixture, oracle-verified)
```
Input:            Output:
7 6               1
1 2               2
2 3               3
3 4               4
4 5               5
5 6               6
6 7               1
2 1
3 2
4 3
5 4
6 5
7 6
```
(the tree is the path 1–2–…–7; LCA(i, j) = min(i, j) on a path.)

**Solution — the offline contrast to §14.4.1.** Flatten the tree into
its **Euler tour**: the DFS walk of 2n − 1 vertices that records v once
per entry plus once after every returned child (Chapter 13 §13.7 built
exactly this tour for subtree ranges). The tour has the property that

> **LCA(a, b) is the SHALLOWEST vertex between first[a] and first[b].**

(While the walk is between the two first-occurrences it is standing
somewhere on the a–b path, and the shallowest such position is their
meeting point.) So LCA becomes a **range-minimum query on tour
depths** — answered by Chapter 6's sparse table in O(1) after an O(n
log n) build. Queries must be known up front (offline): binary lifting
pays O(log n) per query and needs nothing pre-known; this pays O(1)
and needs the whole query set at build time. Same answers, opposite
trade. The sparse table here stores *positions* in the tour and
compares by `depth[euler[pos]]` — the vertex-tracking form, not a
depth array with holes.

**Pitfall.** The Euler tour records a vertex once per ENTRY plus once
per RETURN from each child — a tour that records only entries is a
preorder, and the shallowest-vertex-between-firsts property FAILS on a
preorder. The counterexample is the star, not the path: root 1 with
children 2 and 3. The preorder is [1, 2, 3]; first[2] = 1, first[3] =
2; the shallowest vertex between positions 1 and 2 is 2 itself — but
LCA(2, 3) = 1, and vertex 1 sits at position 0, outside the window the
query opens. (On a *path* a preorder happens to work — the shallowest
vertex between two first-occurrences is the shallower endpoint, which
IS the LCA — so path-shaped fixtures, including the one committed
above, cannot catch the mistake. This is the trap-in-the-trap shape of
Chapter 13 §13.11's pitfall 8: the tests you generate are shallow, the
judge's are not.) The fix is the full tour — entries AND returns — the
same tour Chapter 13 §13.7 already knew.

## 14.5 Shortest paths with side constraints 🔴

Chapter 7 §7.7 ran Dijkstra on distances alone. Real problems hang a
*constraint* off the distance: "at most one discount", "count the
shortest routes", "fewest flights among the cheapest". The chapter's
tool for all of them is the same: **put the constraint into the state.**
A state is a (vertex, extra-flags) pair; Dijkstra runs on the state
graph exactly as it runs on the vertex graph, because the flags change
only along edges and never spoil the "settled in nondecreasing order"
invariant.

### 14.5.1 Problem P14.5 — Flight Discount 🟡 (the state graph)

> Source: [CSES 1195](https://cses.fi/problemset/task/1195) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch14_advanced_graph_algorithms/p14_5_flight_discount.cpp`.

**Definition.** n cities, m one-way flights with prices. You may use
ONE discount coupon: it halves the price of a single flight (rounded
down). Find the cheapest total price from city 1 to city n.

**Input.** Line 1: n and m. Then m lines `a b c` (flight a → b, price
c).
**Output.** the cheapest price from 1 to n.
**Constraints.** 1 ≤ n ≤ 10<sup>5</sup>; 1 ≤ m ≤ 2·10<sup>5</sup>;
1 ≤ c ≤ 10<sup>9</sup>.

**Example** (official).
```
Input:            Output:
3 4               2
1 2 3
2 3 1
1 3 7
2 1 5
```
(the direct 1→3 costs 7; 1→2→3 costs 3 + 1 = 4 — or with the coupon on
the second flight, 3 + ⌊1/2⌋ = 3; or with the coupon on the first,
⌊3/2⌋ + 1 = 2. The official answer is 2.)

**Solution.** State-augmented Dijkstra — the coupon turns the graph
into a two-layer product. State `(v, used)` = "at city v, coupon used
/ not used". Ordinary flights move within a layer at cost c; the
couponed flight drops from the no-coupon layer to the coupon layer at
cost ⌊c/2⌋. One extra boolean dimension, and a ONE-TIME GLOBAL CHOICE
becomes a LOCAL EDGE — the general recipe for "at most one X" problems.
Dijkstra runs on 2n states; the answer is `dist[n][1]` — using the
coupon is never worse, because any route that skips it can take its
coupon on the first flight (⌊c/2⌋ ≤ c), so the coupon layer's distance
is already ≤ the no-coupon layer's. (The committed program prints
`dist[n][1]` for exactly this reason; the oracle computes
`min(dist[n][0], dist[n][1])` by Bellman–Ford over the same 2-layer
graph, so the two agree by construction — and the fixtures include
graphs where the coupon is genuinely useless, e.g. all prices 1.)

**Pitfall.** Prices up to 10<sup>9</sup> and n up to 10<sup>5</sup>
mean route sums up to ~10<sup>14</sup>: `int` overflows silently, the
whole chapter's Dijkstras use `long long`. Second: the coupon edge
must be ⌊c/2⌋ — INTEGER division — not c/2.0; the official example's
answer 2 comes from ⌊1/2⌋ = 0 on the last flight, and a float division
would answer 2.5 and fail.

### 14.5.2 Problem P14.6 — Investigation 🟡 (aggregates on the DAG)

> Source: [CSES 1202](https://cses.fi/problemset/task/1202) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch14_advanced_graph_algorithms/p14_6_investigation.cpp`.

**Definition.** n cities, m one-way flights with costs ≥ 1. Report
four numbers for the journey 1 → n: the shortest total cost, the NUMBER
of distinct shortest routes (mod 10<sup>9</sup>+7), the MINIMUM number
of flights among shortest routes, and the MAXIMUM number.

**Input.** Line 1: n and m. Then m lines `a b c`.
**Output.** `dist count minFlights maxFlights`, one line.
**Constraints.** 1 ≤ n ≤ 10<sup>5</sup>; 1 ≤ m ≤ 2·10<sup>5</sup>;
1 ≤ c ≤ 10<sup>9</sup>.

**Example** (official).
```
Input:            Output:
4 5               5 2 1 2
1 4 5
1 2 4
2 4 5
1 3 2
3 4 3
```
(the cheapest cost is 5, attained by exactly two routes: the direct
flight 1→4 (1 flight) and 1→3→4 (2 flights). The third candidate
1→2→4 costs 4 + 5 = 9 and is not shortest. Hence min flights 1, max
flights 2.)

**Solution.** Dijkstra with three side-aggregates riding along the
distance: count (mod 1e9+7), min-edge-count, max-edge-count. The trick
that makes the aggregates LEGAL: every edge costs at least 1, so any
route with a cycle is strictly longer — every shortest route is SIMPLE,
and each vertex's aggregates only ever receive contributions from
vertices of strictly smaller distance (settled earlier by the heap).
Order-of-relaxation therefore cannot corrupt count/min/max: they are
commutative and associative, and every contributor arrives before the
vertex is popped. On a strict improvement (`nd < dist[u]`) the
aggregates are REPLACED (`cnt[u] = cnt[v]`, edges ±1); on an equal
distance they ACCUMULATE (`cnt[u] += cnt[v]`, min/max extended). No
re-push is needed on accumulation: `dist[u]` is already final-ordered.
O((n + m) log n). The harness oracle is Bellman–Ford followed by a
shortest-path-DAG DP sorted by distance — a different algorithm again.

**Pitfall.** The min/max updates must NOT trigger a re-push, and the
count must NOT be double-counted when a vertex is popped twice from
the heap (the stale-pop guard `if (d != dist[v]) continue;` handles
that — without it, equal-cost re-relaxations inflate the count). And
"count" counts ROUTES as edge sequences: every distinct sequence of
edges totaling dist[n] contributes one (mod 10<sup>9</sup>+7) — the
official example's 2 is exactly the two distinct 1→n edge sequences of
cost 5.

### 14.5.3 OP 14.4 — Toll grid: 0-1 BFS 🟢

> Original problem for this book. Tested program:
> `code/ch14_advanced_graph_algorithms/op14_4_grid_01.cpp`.

**Definition.** An n × m grid; each cell is `.` (blocked), `0` or `1`
(a toll). The cost of a route is the sum of the tolls of all cells
ENTERED, the starting cell INCLUDED. Find the minimum cost from the
top-left to the bottom-right cell, or −1 if no route exists.

**Input.** Line 1: n and m. Then n lines of m characters from {`.`,
`0`, `1`}.
**Output.** the minimum cost, or −1.

**Example.** (committed fixture, oracle-verified)
```
Input:            Output:
3 3               1
010
011
001
```
(the bottom-right corner itself charges toll 1 and every route must
enter it; the route down the left column and across the bottom row —
tolls 0+0+0, then 0+1 — achieves that lower bound of 1, so the answer
is 1.)

**Solution.** Dijkstra with a **deque instead of a heap**. Edge weights
are only 0 or 1, so the "settled in nondecreasing distance" invariant
Dijkstra needs is maintained by pushing 0-weight moves to the FRONT of
the deque and 1-weight moves to the BACK: the deque stays sorted by
distance, and every cell is settled once. O(nm), no heap, no log
factor — the cheapest correct shortest-path code there is. (The
generalizations — weights in {0 … K−1} via K buckets, Dial's algorithm
family — and §14.5.1's state doubling are the two standard escapes
when weights grow past 0/1.) The harness oracle is a heapq Dijkstra on
the same grid — same algorithm family but an independent implementation,
which is what the fixtures need; the generated grids include blocked
cells, unreachable targets (−1), and toll-0 mazes.

**Pitfall.** The starting cell's toll COUNTS (the definition says
"entered, starting cell INCLUDED" — initialize `dist[0] = w[0]`, not
0), and a blocked start means −1 before any search. Second: reach not
for plain BFS. A queue that treats every move as equal-weight minimizes
HOP COUNT, not toll sum — on the committed grid above, a hop-count BFS
answers 4 (the monotone staircase) where the toll-optimal route answers
1. And a note on the deque orientation itself, because it is subtler
than it looks: the committed implementation is label-correcting (it
re-pushes on every improvement and carries no "settled" set), so even
a backwards deque eventually prints correct distances — what the
orientation buys is the O(nm) bound: 0-moves in front and 1-moves
behind keep the deque sorted by distance so each cell is popped once
at its final distance. Break the orientation and you keep correctness
and lose the linear guarantee — and any variant that marks cells
settled on first pop makes the orientation a correctness requirement,
not an optimization. The generated fixtures include blocked cells,
unreachable targets, and toll-0 mazes; the oracle's exact distances
pin all of them.

## 14.6 The k-th route: when "shortest" is not enough 🟡

### 14.6.1 Problem P14.7 — Flight Routes 🔴 (k shortest walks)

> Source: [CSES 1196](https://cses.fi/problemset/task/1196) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch14_advanced_graph_algorithms/p14_7_flight_routes.cpp`.

**Definition.** n cities, m one-way flights with prices, and k ≤ 10.
Report the prices of the k CHEAPEST ROUTES from 1 to n — where a route
is a WALK: cities and flights may repeat. (Distinct routes with equal
price count individually.)

**Input.** Line 1: n, m, k. Then m lines `a b c`.
**Output.** the k cheapest route prices, sorted, one line.
**Constraints.** 1 ≤ n ≤ 10<sup>5</sup>; 1 ≤ m ≤ 2·10<sup>5</sup>;
1 ≤ k ≤ 10; 1 ≤ c ≤ 10<sup>9</sup>.

**Example** (official).
```
Input:            Output:
4 6 3             4 4 7
1 2 1
1 3 3
2 3 2
2 4 6
3 2 8
3 4 1
```
(the three cheapest: 1→3→4 = 3 + 1 = 4; 1→2→3→4 = 1 + 2 + 1 = 4;
1→2→4 = 1 + 6 = 7. Note the tie at 4: equal-price routes count
individually, so the output repeats 4.)

**Solution.** The k-shortest-WALKS problem, solved by running
Dijkstra's heap and expanding each vertex **at most k times instead of
once**: every pop of the heap is one walk arrival at a vertex; the
first k pops of city n are the k cheapest routes, in heap order (then
sorted — the committed program sorts for safety). Why the bound is
safe: if the k-th cheapest route's prefix to some intermediate vertex
v were NOT among the k best walks to v, those k better walks, extended
by the same suffix, would already produce k routes at least as cheap —
so the k best arrivals at every vertex suffice. Cost: O(k·m log(k·m))
— at the max shape (n = 10<sup>5</sup>, m = 2·10<sup>5</sup>, k = 10)
measured ~0.24 s.

**Pitfall — this chapter's actual development bug.** The first draft
"recorded" arrivals at city n but did not EXPAND them (`if (v == n) {
found.push_back(d); continue; }`) — reasoning that the sink is the
end of a route. But walks may REVISIT: a route may pass through n,
take an outgoing flight, and come back, and such a route can be among
the k cheapest (think of a cheap 2-cycle at n: 1→n→1→n→… ). The
stress oracle — which enumerates walks the naive way, best-first over
actual walks with no vertex pruning — caught the divergence on its
first through-n case (`2 2 3 / 1 2 1 / 2 1 1`: a 2-cycle on two
vertices, asking for the three cheapest walks 1→2). The three cheapest
are 1, 3, 5 — 1→2, then 1→2→1→2, then 1→2→1→2→1→2. The record-only
variant finds only the direct arrival, and then its print loop indexes
past the end of its own answer vector: on this toolchain it printed
`1 0 0` — undefined behavior wearing the costume of an answer. (It
still PASSES the official fixture, where no optimal walk revisits the
sink — fixtures are the cases you thought of.) The fix is one line: n
is expanded like any other vertex. **The oracle's independence is what
caught it: an oracle that shared the solution's pruning would have
shared the bug.**

## 14.7 Maximum flow and minimum cut 🔴

Flow is the chapter's big gun: a single algorithm (augmenting paths)
that answers "how much can get from source to sink", and — by the
max-flow min-cut theorem — "what is the cheapest set of edges/vertices
to remove". Chapter 7 never needed it because Chapter 7's graphs had
no capacities. The modeling lesson of the section is the one Chapter 9
keeps repeating: **the flow network is not the input graph — it is a
construction from the input graph**, and the construction (two arcs per
undirected street; a node split per vertex) is the problem.

### 14.7.1 Reference component: ref_dinic

`code/ch14_advanced_graph_algorithms/ref_dinic.cpp` is the canonical
Dinic max-flow, and the chapter's workhorse — P14.8 and OP 14.5 embed
the same struct verbatim. The algorithm in one paragraph: BFS builds
the **level graph** (residual distances from the source); a DFS with
per-vertex edge iterators (`iter[v]`, the current-arc optimization)
pushes a **blocking flow** through it; repeat until the sink is
unreachable in the level graph. O(V²E) worst case, and in practice far
better; unit-capacity and small-graph instances sit deep inside its
comfort zone.

The residual structure is the part worth memorizing: every
`add_edge(a, b, c)` stores the forward edge `{b, c, rev}` and a
reverse edge `{a, 0, rev}` whose `rev` index points back — pushing
flow f along the forward edge subtracts f from it and ADDS f to the
reverse, which is exactly "undoing" flow when a later augmenting path
wants it. Parallel edges stack (each gets its own pair); self-loops are
harmless (they never carry net flow); capacities up to 10<sup>9</sup>
with up to 1000 edges need `long long` flow accumulation (§14.5.1's
overflow rule again). Input: n, m; m lines `a b c` (directed edge,
capacity c); source 1, sink n; output the max flow value.

The harness oracle for every flow program in this chapter is
**Edmonds–Karp on a capacity matrix** — BFS augmenting paths on an
N×N matrix, no residual structure, no level graph, a genuinely
different algorithm. Same answers on every fixture and every stress
instance, which is what makes the fixtures meaningful.

### 14.7.2 Problem P14.8 — Download Speed 🔴 (max-flow in the wild)

> Source: [CSES 1694](https://cses.fi/problemset/task/1694) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch14_advanced_graph_algorithms/p14_8_download_speed.cpp`.

**Definition.** n computers, m directed connections each with a
capacity (download speed). Computer 1 wants to send data to computer
n. What is the maximum total rate achievable?

**Input.** Line 1: n and m. Then m lines `a b c` (connection a → b,
capacity c).
**Output.** the maximum download speed.
**Constraints.** 1 ≤ n ≤ 500; 1 ≤ m ≤ 1000; 1 ≤ c ≤ 10<sup>9</sup>.

**Example** (official).
```
Input:            Output:
4 5               6
1 2 3
2 4 2
1 3 4
3 4 5
4 1 3
```
(the two independent channels 1→2→4 and 1→3→4 carry min(3, 2) = 2 and
min(4, 5) = 4; the edge 4→1 is a return path and carries no useful
flow. Total 6.)

**Solution.** ref_dinic verbatim — the chapter's claim is that THIS is
all the problem needs: source 1, sink n, capacities as given, Dinic's
max flow. No modeling at all; the problem IS a flow network. The
harness oracle is Edmonds–Karp on the capacity matrix (parallel edges
sum in the matrix form — a modeling difference that the fixtures
exercise: generated instances include parallel and loop edges).

**Pitfall.** Directions matter: `4 1 3` in the example is NOT a
channel toward the sink, and a solver that reads edges as undirected
answers 9 instead of 6. The official example is exactly designed to
punish that misread.

### 14.7.3 Problem P14.9 — Police Chase 🔴 (min cut, and output format)

> Source: [CSES 1695](https://cses.fi/problemset/task/1695) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch14_advanced_graph_algorithms/p14_9_police_chase.cpp`.

**Definition.** n intersections, m two-way streets. The police want to
block traffic between headquarters (1) and the airport (n) by closing
as few streets as possible — but the closure must actually SEVER
every route. Report the minimum number of streets to close, and the
streets themselves.

**Input.** Line 1: n and m. Then m lines `a b` (a two-way street).
**Output.** k, then k lines each `a b` — the ENDPOINTS of the k
closed streets (special judge: any minimum cut, any order).
**Constraints.** 1 ≤ n ≤ 500; 1 ≤ m ≤ 1000.

**Example** (official).
```
Input:            Output:
4 5               2
1 2               3 4
1 3               1 4
2 3
3 4
1 4
```
(two disjoint routes reach the airport — 1→3→4 and 1→4 — so at least
two streets must close; closing 3–4 and 1–4 achieves exactly that,
and the output prints the two streets' ENDPOINTS.)

**Solution.** Minimum EDGE cut = max flow (§14.7.4), with the one
modeling trick undirected graphs need: **each two-way street becomes
TWO directed unit arcs**, a → b and b → a, each with its own residual
pair. (One arc per street would forbid flow in the b → a direction
entirely.) Max flow = the minimum number of streets whose removal
separates 1 from n. The CUT ITSELF falls out of the residual graph:
after max flow, BFS from the source over edges with residual capacity
marks the source side S; every street with one endpoint in S and one
outside is a crossing edge — and each is saturated, so the cut has
exactly max-flow many streets.

**Harness and the actual bug.** Special judge:
`tests/p14_9_police_chase.check.py` verifies (a) every printed pair is
an INPUT street (not an arc, not an index), (b) no street is printed
twice, (c) removing the printed streets actually disconnects 1 from n
(its own BFS), and (d) the count equals an independent Edmonds–Karp
max flow. The committed solution first printed street INDICES where
the judge wants ENDPOINT pairs — a wrong-output-format bug caught by
the checker reading the problem statement literally (the checker
resolves each printed pair against the input's street list; indices
fail that lookup instantly). **The checker's independence extends to
the output format: it validates what the PROBLEM asks for, not what
the solution produces.**

**Pitfall.** Beyond the format: k = 0 must print just `0` and nothing
else (happens when 1 and n are already disconnected — the source side
S is the component of 1 and no street crosses). And the two-arcs
modeling must not share residual pairs between the two directions:
`add_edge(a, b, 1)` and `add_edge(b, a, 1)` are two INDEPENDENT unit
arcs; modeling the street as one arc of capacity 1 with a shared
reverse would cap total throughput at 1 in one direction only.

### 14.7.4 The theorem that ties them together

**Max-flow min-cut.** In any network, the maximum flow value equals
the minimum total capacity of an edge set whose removal disconnects
source from sink. (One direction is intuition: no cut can carry more
than its capacity, so flow ≤ every cut; the other direction is the
algorithm's termination certificate: when no augmenting path remains,
the residual-reachable set S is a cut, every edge across it is
saturated, every edge back into S carries nothing, and the flow value
equals the cut's capacity.) Two consequences this chapter uses:

- **P14.9** reads the min cut off the max-flow computation itself —
  no second algorithm.
- **OP 14.5** turns a VERTEX question into an edge question by node
  splitting, so the same computation answers it — and Menger's
  theorem (vertex form) falls out as the min vertex cut.

### 14.7.5 OP 14.5 — Vertex-disjoint paths via node splitting 🔴

> Original problem for this book. Tested program:
> `code/ch14_advanced_graph_algorithms/op14_5_vertex_disjoint.cpp`.

**Definition.** A simple directed graph (at most one edge per ordered
pair, no self-loops). Paths are **internally vertex-disjoint** when
they share NO vertex except possibly the endpoints. Report the maximum
number of internally vertex-disjoint paths from 1 to n. (Menger's
theorem, vertex form: this equals the minimum number of intermediate
vertices whose removal disconnects 1 from n.)

**Input.** Line 1: n and m. Then m lines `a b` (directed edge).
**Output.** one integer — the maximum number of vertex-disjoint paths.

**Example.** (committed fixture, oracle-verified)
```
Input:            Output:
4 4               2
1 2
1 3
2 4
3 4
```
(the diamond: 1→2→4 and 1→3→4 share no intermediate vertex — answer 2.)

**Solution.** **Node splitting.** Every vertex v becomes two nodes,
`v_in = v` and `v_out = v + n`, joined by a unit edge; every graph
edge a → b becomes `a_out → b_in` with capacity 1. Source = 1_out,
sink = n_in, so 1 and n are never "removable" but every INTERMEDIATE
vertex carries exactly one unit of capacity — one path per unit of
flow, by construction. Max flow (Dinic, §14.7.1) is the answer;
Menger's minimum vertex cut is the residual side of the same
computation. The harness oracle builds the same split graph but runs
Edmonds–Karp on it — the construction is shared knowledge (it IS the
problem), the algorithm is not.

**Pitfall.** The endpoints get NO in→out edge (source is 1_out, sink
is n_in): splitting them would make "flow through 1" cost a unit and
answer one less than the truth on every instance. And the split's
capacity is on the VERTEX edge (v_in → v_out), never on the graph
edges — putting capacity 1 on graph edges instead would answer the
EDGE-disjoint question (edge Menger), a different problem with
different answers on the diamond… in fact on the diamond both answers
are 2; they diverge on a graph with two parallel routes through one
vertex, which the fixtures include.

## 14.8 Bipartite matching 🔴

### 14.8.1 Problem P14.10 — School Dance 🟡 (Kuhn's augmenting paths)

> Source: [CSES 1696](https://cses.fi/problemset/task/1696) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch14_advanced_graph_algorithms/p14_10_school_dance.cpp`.

**Definition.** n boys, m girls, k willing pairs (a boy may appear in
several pairs). Pair as many boys with girls as possible, each boy
with at most one girl and each girl with at most one boy — a MAXIMUM
bipartite MATCHING. Report the size and the pairs themselves.

**Input.** Line 1: n, m, k. Then k lines `a b` (boy a willing to dance
with girl b).
**Output.** r, then r lines `boy girl` (special judge: any maximum
matching).
**Constraints.** 1 ≤ n, m ≤ 500; 1 ≤ k ≤ 1000.

**Example** (official).
```
Input:            Output:
3 2 4             2
1 1               1 2
1 2               3 1
2 1
3 1
```
(boy 1 likes girls 1 and 2; boys 2 and 3 like girl 1 only. With only
two girls, no matching can exceed size 2, and size 2 is attainable:
boy 1–girl 2 with boy 3–girl 1 — the official output `1 2 / 3 1`
prints exactly that. Any maximum matching is accepted.)

**Solution.** Kuhn's algorithm: process boys one by one; each tries to
find an **augmenting path** — a route from the boy to a FREE girl that
flips the pairing along the way (the recursively-augmenting `augment`
function: try each willing girl; if she is taken, ask her current boy
to re-augment around her). **Berge's lemma** is the optimality
certificate: a matching is maximum IF AND ONLY IF no augmenting path
exists — so "no augmenting path from anyone left" IS the proof of
maximality, not a heuristic stopping rule. n, m ≤ 500 and k ≤ 1000
put this deep inside O(V·E); Hopcroft–Karp (§14.8.2) is the
scalability answer, not needed here. The harness oracle is
Hopcroft–Karp — the OTHER algorithm — checking size and validity
(independent oracle, opposite algorithm).

**Pitfall.** The `used[]` marks are per-AUGMENTATION (reset for every
boy), not global — a global mark would skip girls that later boys
could still use and undercount. And the recursion depth is the
augmenting-path length: at n = 500 it is trivially safe, but the same
code at n = 10<sup>5</sup> (a legal shape for CSES's larger matching
problems) would want the iterative form or Hopcroft–Karp's bounded
phases.

### 14.8.2 OP 14.6 — Hopcroft–Karp: the size, fast 🔴

> Original problem for this book. Tested program:
> `code/ch14_advanced_graph_algorithms/op14_6_hopcroft_karp.cpp`.

**Definition.** A bipartite graph: n boys, m girls, k willing pairs
(parallel pairs allowed). Report the maximum matching SIZE only — the
contrast with P14.10, which must also EXHIBIT the matching; this OP
isolates the algorithm.

**Input.** Line 1: n, m, k. Then k lines `a b`.
**Output.** one integer — the maximum matching size.

**Example.** (committed fixture, oracle-verified)
```
Input:            Output:
3 2 3             2
1 1
1 2
2 2
```
(boy 1 likes both girls, boy 2 likes girl 2: matching size 2 —
boy 1–girl 1, boy 2–girl 2.)

**Solution.** Hopcroft–Karp: each PHASE has two halves. A **BFS** from
every FREE boy layers the boys by shortest augmenting-path length; a
**DFS** phase (with per-boy edge iterators, so no edge is rescanned
within a phase) finds a maximal set of VERTEX-DISJOINT SHORTEST
augmenting paths and augments all of them at once. The shortest
augmenting length is nondecreasing across phases, so there are
O(√V) phases, each O(E): **O(E√V) total** — the bound Kuhn's algorithm
cannot promise (Kuhn is O(V·E): one augmentation per boy, each
augmenting path search O(E)). n, m ≤ 2000, k ≤ 10<sup>5</sup> sit
comfortably inside; the harness oracle is Kuhn (the other algorithm
again — the two cross-check each other from both ends, and every
fixture and stress instance must agree).

**Pitfall.** The phase structure is the algorithm: a DFS that ignores
the layering (`dist[b2] == dist[b] + 1`) degenerates to Kuhn with
extra bookkeeping, and a DFS that forgets the per-phase `iter[]`
rescans edges and loses the O(E) phase bound. The `dist[b] = INF`
pruning on exhaustion is what keeps the DFS linear per phase. Parallel
pairs are harmless (they are just repeated edges); the generator
includes them.

## 14.9 Euler circuits 🟡

### 14.9.1 OP 14.7 — The directed Euler circuit 🟡

> Original problem for this book. Tested program:
> `code/ch14_advanced_graph_algorithms/op14_7_euler_circuit.cpp`.

**Definition.** A directed graph with m ≥ 1 edges. An **Euler CIRCUIT**
is a closed walk using every edge exactly once. If one exists, print
YES followed by the circuit as m lines of edge indices (1-based, in
traversal order, starting from any edge); otherwise print NO.

**Input.** Line 1: n and m. Then m lines `a b` (directed edge).
**Output.** `YES` + m lines of edge indices, or `NO` (special judge:
any valid circuit order).

**Example.** (committed fixtures, oracle-verified)
```
Input:            Output:
4 5               YES
1 2               1
2 3               4
3 1               5
2 4               2
4 2               3
```
(the triangle 1→2→3→1 plus the 2-cycle 2→4→2. One circuit: start with
edge 1 (1→2), edge 4 (2→4), edge 5 (4→2), edge 2 (2→3), edge 3 (3→1)
— back home, every edge once. The committed oracle verifies the
chaining itself: head of edge i = tail of edge i+1, cyclically closed.)

**Solution.** The **directed-Euler theorem**: a circuit exists iff
every vertex has in-degree == out-degree AND the edges form ONE
connected component (connectivity through the underlying undirected
view; balance + connectivity together force strong connectivity of
the edge-carrying part). Both checks are linear: degree scan, then a
BFS over the undirected view counting touched edges. Construction is
**Hierholzer with an explicit stack**: walk edges forward, splicing
sub-circuits back in as dead ends are hit; the finishing order of
vertices, REVERSED, is the circuit. The committed program records the
ENTERING edge of each finished vertex instead — the same reversal one
level over — and reverses that record in place. O(n + m). The
harness checker (`tests/op14_7_euler_circuit.check.py`) verifies the
chaining condition edge-by-edge for YES answers and re-derives the
theorem for NO answers; generated fixtures alternate hand-built closed
walks (always Eulerian by construction) with random digraphs (mostly
not).

**Pitfall — this chapter's actual development bug, twice.** First:
the stack's sentinel. The start vertex finishes LAST, so its sentinel
entry (−1, "no entering edge") is the LAST element pushed; a first
draft reversed the whole record INCLUDING the sentinel. Two failures
at once: the sentinel surfaced in the output as "edge 0" — the program
prints indices + 1, and 0 names no edge — and, the record then holding
m + 1 entries while the print loop prints m, the circuit's final edge
was silently dropped. The fix is the one-line asymmetry: reverse
`rev.begin()` to `rev.end() − 1`, keeping the sentinel out of the
output. Second: the
connectivity check must count EDGES, not vertices — a graph whose
edge-carrying part splits into two balanced components (two disjoint
cycles) has perfect degrees and NO circuit; the checker's NO branch
catches exactly that shape, and the generator produces it.

## 14.10 Chapter pitfalls checklist

The chapter's bugs and traps, in the order they will bite you — the
first four are this chapter's actual development bugs, each caught by
a different layer of the harness: the reference component's own
cross-check, the stress oracle, the output-format checker, and the
committed code's own sentinel comment. (One more bug, on the harness
side rather than yours: the police-chase fixture generator sampled
*m* distinct street pairs from a pool of n(n−1)/2 without bounding
*m*, so on dense instances the sample-until-distinct loop spun
forever. The fix was a combinatorial budget — `min(60, n*(n−1)//2)`
in the fixtures, `min(80, ...)` in the stress script. Generated
instances must respect their own combinatorics.)

1. **Two SCC algorithms number components differently** (§14.1.3,
   ref_scc's actual bug). On `4 5 / 1 2 / 2 1 / 2 3 / 3 4 / 4 3`
   Kosaraju labels {1, 2} as component 1 and {3, 4} as 2; Tarjan pops
   {3, 4} first and labels them 1. Same partition, different raw
   numbers — so a cross-check that compares raw labels screams
   INTERNAL ERROR on perfectly correct input. Compare partitions
   (canonicalized by order of first appearance). Rule: **a cross-check
   must compare the property both algorithms guarantee — the
   partition — not an accident of one implementation's numbering.**
2. **Walks may revisit: expand the sink** (§14.6.1, p14_7's actual
   bug). "The k best arrivals at every vertex suffice" is true only
   if the sink is expanded like every other vertex. On `2 2 3 / 1 2 1
   / 2 1 1` the three cheapest 1→2 walks are 1, 3, 5; the record-only
   variant found one arrival and then read past the end of its own
   answer vector. The official fixture passed it — no optimal walk
   there revisits the sink. Fixtures are the cases you thought of;
   the walk-enumerating oracle is the case you didn't.
3. **Output format is part of correctness** (§14.7.3, p14_9's actual
   bug). The first draft printed street *indices* where the judge
   wanted street *endpoints*; the checker resolves each printed pair
   against the input's street list, so indices failed the lookup
   instantly. Rule: **validate the output against the problem
   statement, not against the solution's convenience** — and make the
   checker re-derive the verdict from the input, never from the
   program's own reasoning.
4. **The sentinel must not be printed** (§14.9.1, op14_7's actual
   bug). Hierholzer's start vertex finishes last, so its sentinel (−1,
   "no entering edge") is the last record entry; reversing the whole
   record put the sentinel at the front of the output — where it
   surfaced as "edge 0" (the program prints indices + 1) and, with the
   record one entry too long for the print loop, dropped the circuit's
   final edge. Reverse `begin()` to `end() − 1`. Sentinel bookkeeping
   is invisible until it prints.
5. **Skip the parent edge by edge index, never by parent vertex**
   (§14.3.1, classic trap). With a parallel edge p–v, "skip the edge
   to my parent" by *vertex* skips both copies — and on a 2-vertex
   multigraph that turns a non-bridge into a "bridge". Store
   `(neighbor, edge-id)` pairs and skip only the parent's edge id.
6. **Node splitting: capacity on the vertex edge, endpoints unsplit**
   (§14.7.5, classic trap). The unit goes on v_in → v_out; the graph
   edges carry the routing. Splitting the SOURCE or SINK costs a unit
   and answers one less than the truth; putting capacity on the graph
   edges instead answers the EDGE-disjoint (edge-Menger) question —
   a different problem that agrees with vertex-disjoint on diamonds
   and diverges wherever two routes share a vertex.
7. **Undirected edges are two INDEPENDENT arcs** (§14.7.3, classic
   trap). `add_edge(a, b, 1)` and `add_edge(b, a, 1)`, each with its
   own residual pair. Modeling a street as one arc with a shared
   reverse caps throughput at 1 in one direction only, and the max
   flow comes out short on every graph with a b → a route.
8. **Budget the integers before you write them** (§14.5.1, §14.7.1).
   Prices up to 10⁹ over 10⁵ edges make route sums ≈ 10¹⁴ — outside
   `int`, inside `long long` with a thousand-fold margin. Flow
   accumulation and distance arrays alike. And the coupon is ⌊c/2⌋ —
   integer division; the official Flight Discount answer (2, not 2.5)
   is produced by ⌊1/2⌋ = 0 on the last flight. A float division
   answers 2.5 and fails; the overflow answers silently.
9. **0-1 BFS is Dijkstra, not BFS** (§14.5.3). A plain queue
   minimizes hop count — a different objective that grid shapes often
   make smaller than the toll sum (the committed example grid: 4 hops
   vs toll 1). The deque orientation (0-moves front, 1-moves back) is
   what buys the O(nm) bound: with correct orientation every cell is
   popped once at its final distance. The committed implementation is
   label-correcting, so a backwards deque still prints correct
   answers — but any settled-set variant makes the orientation a
   correctness requirement, and the lost linear guarantee is exactly
   the kind of thing the largest fixture discovers too late.
10. **Kuhn's `used[]` marks are per augmentation** (§14.8.1, classic
    trap). A global mark skips girls that later boys could still use
    and undercounts the matching. And remember what the loop is
    proving: Berge's lemma says a matching is maximum IF AND ONLY IF
    no augmenting path exists — "no augmenting path from anyone left"
    is the certificate of maximality, not a stopping rule you hope is
    one.
11. **Iterative DFS wherever graphs get deep** (§14.1.2). n = 10⁵
    admits the chain graph; recursive DFS over it is 10⁵ frames deep —
    a stack overflow on the judge, not on your machine with small
    fixtures. Every DFS in this chapter traverses with an explicit
    stack plus a per-vertex edge iterator. Note the trap in the trap,
    the same shape as Chapter 13 §13.11's pitfall 8: the stress
    generators make random graphs, which are shallow, so a recursive
    variant would pass every fixture and every stress instance — the
    constraint is the warning, not the test.

---

## 14.11 Practice: drills and extensions

Every drill below is checkable against the harness in
`code/ch14_advanced_graph_algorithms/` — run `./run_tests.sh` first to
see the 212-check baseline you are modifying (106 fixtures, plain +
ASan/UBSan; two stress scripts — cited seed 131313 and OP seed 313131,
100 instances each — covering all 17 answer-producing programs; the
three reference components are fixture-tested and, in ref_scc's case,
cross-checked internally on every run).

### Real problems (cited)

All ten have complete solutions and official-example fixtures in
`code/ch14_advanced_graph_algorithms/` — the sequence below is the
chapter.

| # | Problem | Source | Tag | Chapter section |
|---|---|---|---|---|
| P14.1 | [Planets and Kingdoms](https://cses.fi/problemset/task/1683) | CSES 1683 | 🟡 | §14.1.4 |
| P14.2 | [Flight Routes Check](https://cses.fi/problemset/task/1682) | CSES 1682 | 🟡 | §14.1.5 |
| P14.3 | [Giant Pizza](https://cses.fi/problemset/task/1684) | CSES 1684 | 🔴 | §14.2.1 |
| P14.4 | [Planets Queries I](https://cses.fi/problemset/task/1750) | CSES 1750 | 🟡 | §14.4.2 |
| P14.5 | [Flight Discount](https://cses.fi/problemset/task/1195) | CSES 1195 | 🟡 | §14.5.1 |
| P14.6 | [Investigation](https://cses.fi/problemset/task/1202) | CSES 1202 | 🟡 | §14.5.2 |
| P14.7 | [Flight Routes](https://cses.fi/problemset/task/1196) | CSES 1196 | 🔴 | §14.6.1 |
| P14.8 | [Download Speed](https://cses.fi/problemset/task/1694) | CSES 1694 | 🔴 | §14.7.2 |
| P14.9 | [Police Chase](https://cses.fi/problemset/task/1695) | CSES 1695 | 🔴 | §14.7.3 |
| P14.10 | [School Dance](https://cses.fi/problemset/task/1696) | CSES 1696 | 🟡 | §14.8.1 |

### Original problems (written for this book)

The seven OPs are fully implemented, fixture-tested, and stress-tested
in the harness — each one below already has its answer committed next
to it:

| # | Problem | Tag | Chapter section |
|---|---|---|---|
| OP 14.1 | SCC sizes + condensation edge count | 🟢 | §14.1.6 |
| OP 14.2 | Bridges + articulation points, one DFS | 🔴 | §14.3.1 |
| OP 14.3 | LCA by Euler tour + sparse table (offline) | 🟡 | §14.4.3 |
| OP 14.4 | Toll grid: 0-1 BFS | 🟢 | §14.5.3 |
| OP 14.5 | Vertex-disjoint paths via node splitting | 🔴 | §14.7.5 |
| OP 14.6 | Hopcroft–Karp maximum matching size | 🔴 | §14.8.2 |
| OP 14.7 | Directed Euler circuit (Hierholzer) | 🟡 | §14.9.1 |

### Drills

1. **Reproduce the numbering collapse.** Add a debug print of the raw
   `compK` / `compT` arrays to `ref_scc.cpp` just before the
   canonicalize comparison, then feed it `4 5 / 1 2 / 2 1 / 2 3 / 3 4
   / 4 3`. Predict before running: Kosaraju prints `1 1 2 2`, Tarjan
   prints `2 2 1 1` — the same partition, numbered in opposite
   orders. Now replace the canonicalize comparison with a raw-array
   comparison: the internal cross-check cries INTERNAL ERROR on
   perfectly correct input. Restore the canonicalization; watch it go
   quiet. Lesson: a cross-check must compare what BOTH algorithms
   guarantee, not what one of them happens to produce.
2. **Reproduce the sink-expansion bug.** `p14_7_flight_routes.cpp`
   passes its official fixture; insert the record-only bug —
   `if (v == n) { found.push_back(d); continue; }` in place of the
   record-and-expand — and the official fixture STILL passes (`4 4
   7`). Then feed `2 2 3 / 1 2 1 / 2 1 1`: the committed program
   prints `1 3 5`; the record-only variant prints `1 0 0` on this
   toolchain — undefined behavior reading past its own answer vector,
   wearing the costume of an answer. Restore the line; observe `1 3
   5`. Lesson: the official example contains no optimal walk through
   the sink, so it cannot test the pruning choice — only the
   hand-built through-n instance (and the walk-enumerating oracle)
   can.
3. **Hand-compute the Police Chase cut.** On the official example (n
   = 4; streets 1–2, 1–3, 2–3, 3–4, 1–4): (a) find a max flow by
   hand — two unit paths, 1→2→3→4 and 1→4, value 2; (b) run the
   residual BFS from vertex 1 over arcs with leftover capacity — the
   source side comes out S = {1, 2, 3}; (c) the streets crossing the
   cut are 3–4 and 1–4, exactly the committed answer; (d) verify
   minimality by hand: no single street disconnects (the graph is
   2-edge-connected), and of the C(5, 2) = 10 street pairs, only
   {3–4, 1–4} separates 1 from 4 — the minimum cut is UNIQUE here,
   which is why the official output is diffable at all. Then run
   `tests/p14_9_police_chase.check.py` on the committed fixture and
   on a hand-shuffled valid cut to see the checker accept any
   ordering.
4. **The plain-BFS trap.** Modify `op14_4_grid_01.cpp` to count HOPS
   instead of tolls: `dist[0] = 0`, every move costs 1, plain queue
   BFS. On the committed grid (`010 / 011 / 001`) predict 4 before
   running — the monotone staircase, two rights and two downs, no
   blocked cells — then observe 4, against the committed toll answer
   of 1. Restore. Lesson: 0-1 BFS is Dijkstra specialized to weights
   {0, 1}, not "BFS with a deque"; the toll sum is the objective, and
   hop count is a different objective the grid shape often makes
   smaller.
5. **Extend OP 14.2 to biconnected components.** The outline names
   blocks; the DFS already has everything. Keep a stack of edge
   indices, push each tree edge when traversed; when a child v
   finishes with `low[v] >= tin[u]`, pop the edge stack down to and
   including the edge (u, v) — the popped set is one block. Verify by
   hand first: the committed path fixture (1–2–3–4) yields three
   single-edge blocks — every bridge is a block that is a single
   edge — and the triangle 1–2–3 with a tail 3–4–5 yields blocks {1–2,
   2–3, 3–1}, {3–4}, {4–5}, with articulation points 3 and 4 and
   bridges 3–4 and 4–5. Then compare your program against those
   hand values on both graphs.
6. **Binary lifting vs chain climb** (closing Chapter 13's drill 6).
   `p13_8_counting_paths.cpp` gets its LCA by climbing HLD chains;
   `ref_lifting.cpp` builds the jump table instead. Build the same
   branching tree and query set, run both, and compare the two climb
   loops side by side. Notice what each pays: the chain climb reuses
   the HLD you already built and needs no new machinery; the jump
   table is O(n log n) of its own build but needs NO decomposition at
   all — and it answers k-th-ancestor queries, which chain climbing
   does not. That is the online/offline, reuse/standalone trade §14.4
   opened with, now in your own hands.

**What to solve next.** The most valuable drill in this chapter is
still in-house: re-solve the four 🔴 problems (P14.3, P14.7, P14.8,
P14.9 — 2-SAT extraction, k-walks, Dinic, and min-cut extraction)
from scratch, against the committed fixtures, without reading the
solutions — then modify one program per drill above and watch the
harness tell you the truth. The CSES problem set names nine sequels
to this chapter's toolkit — every link verified against the live
problem set, each one a different face of the same objects:

| Problem | Source | What it asks for |
|---|---|---|
| [Planets Queries II](https://cses.fi/problemset/task/1160) | CSES 1160 | §14.4.2's functional-graph structure — but distances, so tail-and-cycle arithmetic on top of it |
| [Critical Cities](https://cses.fi/problemset/task/1703) | CSES 1703 | the vertices EVERY 1→n route passes through — dominator analysis, with §14.1's condensation as the starting point |
| [Network Renovation](https://cses.fi/problemset/task/1704) | CSES 1704 | 2-edge-connectivity: §14.3's bridges on a tree, then pair up the leaves of the bridge tree |
| [Forbidden Cities](https://cses.fi/problemset/task/1705) | CSES 1705 | §14.3's components + §14.4's LCA: the block-cut tree answers each "route avoiding c" query |
| [Distinct Routes](https://cses.fi/problemset/task/1711) | CSES 1711 | edge-disjoint 1→n routes: §14.7's flow with unit edge capacities, Menger's edge form |
| [Parcel Delivery](https://cses.fi/problemset/task/2121) | CSES 2121 | min-cost flow: §14.7's network with capacities r and a per-parcel price c |
| [Task Assignment](https://cses.fi/problemset/task/2129) | CSES 2129 | min-cost perfect matching — §14.8's matching with prices on the edges |
| [Distinct Routes II](https://cses.fi/problemset/task/2130) | CSES 2130 | min-cost flow over k days: the flow of Distinct Routes, now with a coin on every teleporter |
| [Dynamic Connectivity](https://cses.fi/problemset/task/2133) | CSES 2133 | the chapter stops at static graphs; this is the frontier — segment tree on time, or dynamic connectivity structures |

---

## 14.12 Where this chapter leads

Chapter 13 §13.13 made this chapter six promises, and the loop is
closed: strongly connected components arrived with both canonical
algorithms and the condensation theorem that runs through the whole
chapter (§14.1); bridges and articulation points came as one DFS with
two readings of the low-link condition (§14.3); Dinic's max flow
became the workhorse — embedded verbatim in P14.8 and OP 14.5, with
Edmonds–Karp kept as the independent oracle (§14.7); min cut fell out
of the residual graph itself (§14.7.3–§14.7.4), and with it Menger's
theorem via node splitting (§14.7.5); bipartite matching arrived as
Kuhn's augmenting paths with Berge's certificate and Hopcroft–Karp's
√V bound (§14.8); and "the binary lifting that §13.8's chain climb
only previews" arrived in full — the O(log n) online up-table
(§14.4.1) and the O(1) offline Euler-tour + sparse-table twin
(§14.4.3), the trade between them decided by whether the queries are
known up front.

The chapter's thesis, once more: **most "hard" graph problems are
ordinary graph problems wearing a modeling costume.** Two moves did
most of the work. Put the constraint into the state: the coupon
became a second layer (§14.5.1), the walk-revisit rule became a
per-vertex expansion budget (§14.6.1), the toll grid became a
two-value weight function (§14.5.3) — and once the flag is in the
state, Dijkstra runs unchanged, because the flag never spoils the
settled-order invariant. Build the network instead of reading it: two
arcs per street, a node split per vertex, an implication edge per
clause (§14.2.1) — in every case the flow/SAT computation is standard
and the CONSTRUCTION is the problem. Both moves are Chapter 9's
lesson — constraints are clues — executed on graphs, and both begin
the same way: name the object before you write the loop.

Every section opened with the problem that forced it; every algorithm
was verified against an oracle that shares no code with it — Kosaraju
against Tarjan inside ref_scc, Bellman–Ford against Dijkstra,
Edmonds–Karp against Dinic, Kuhn against Hopcroft–Karp, brute-force
edge/vertex removal against the low-link DFS, exhaustive 2<sup>m</sup>
search against the 2-SAT solver, walk enumeration against the
k-best pruning — and every bug the harness caught is committed above
as pitfall material. The verification stories are the curriculum, as
they were in Chapter 13, because the next failure you meet will not
be in a fixture you thought to write.

**Chapter 15 (Advanced Techniques) takes the two moves of this
chapter into new dimensions.** Digit DP puts the prefix already read
into the DP state — §14.5's flag-in-the-state generalized from one
boolean to a number being assembled digit by digit. Expectation DP
puts the conditioning into the state, and Sprague–Grundy turns whole
combinatorial games into numbers you XOR together. Numerical methods
return to Chapter 5's binary search and give it real-number
arguments, and the meeting-point strategy — knowing WHEN a hard topic
is actually needed — is this chapter's own habit generalized: the
strong-connectivity DECISION (§14.1.5) needed no components at all,
because the cheap question got the cheap answer. Chapter 13's merge
table mapped what an array can answer; this chapter mapped what a
graph can; the next map is what a STATE SPACE can — and the skill
that reads every map is the same: name the object first.
