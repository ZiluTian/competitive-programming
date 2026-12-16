# Chapter 15 · Advanced Techniques

> **Goal.** Add the specialized tools that win hard problems. By the
> end of this chapter you will be able to: reduce ANY two-player
> impartial game to numbers you XOR together (Sprague–Grundy), decide
> normal-play games — Nim, staircase games, subtraction games, Wythoff's
> game — without simulating a single move; count numbers with digit
> conditions up to 10<sup>18</sup> via digit DP; compute expectations
> with linearity, tail sums, and independence instead of enumerating
> outcomes; count permutations by inversions with a sliding-window DP;
> solve 3D partial-order counting with CDQ divide and conquer; binary
> search on the REALS to six decimals with a disciplined epsilon
> strategy; and — the chapter's own meta-skill — know WHEN a hard topic
> is actually needed, because the cheap question gets the cheap answer.
> The thesis of the chapter: **every tool here is the same idea wearing
> a costume — put the right object into a state (a Grundy number, a
> digit prefix, an expectation, a rank, an interval), and the hard part
> collapses into a standard computation.**

Chapter 14 §14.12 made this chapter five promises, and all five are
kept. "Digit DP puts the prefix already read into the DP state —
§14.5's flag-in-the-state generalized from one boolean to a number
being assembled digit by digit": that is §15.3, and it is exactly the
same move that turned "use the coupon at most once" into a two-layer
graph. "Expectation DP puts the conditioning into the state": §15.4 and
§15.5, where the surprise is how OFTEN the state turns out to be
unnecessary — linearity of expectation and the tail-sum formula delete
whole DP tables. "Sprague–Grundy turns whole combinatorial games into
numbers you XOR together": §15.1–§15.2, the largest section of the
chapter, because games are where the "name the object" habit pays the
highest rent. "Numerical methods return to Chapter 5's binary search
and give it real-number arguments": §15.7, where the epsilon strategy
matters more than the search. And "the meeting-point strategy — knowing
WHEN a hard topic is actually needed — is this chapter's own habit
generalized": §15.8, prose-only, because a strategy you cannot say out
loud is not a strategy.

Two earlier chapters hand over machinery directly. Chapter 6's Fenwick
tree (§6.5) and Chapter 10 §10.7's coordinate compression are the
engine of §15.6's CDQ cross-count — the same Fenwick tree, now fed by a
divide-and-conquer sweep instead of a point-update stream. Chapter 5's
binary search on integers returns in §15.7, this time on the reals, and
the "predicates are monotone" thinking is identical. Chapter 8's DP
habits (state, transition, order) are what every section below reuses
— digit DP, expectation DP, the Mahonian row DP, the walk DPs; nothing
here needs a NEW DP discipline, only new states.

**Code for this chapter** lives in `code/ch15_advanced_techniques/`.
Every program is a complete, tested solution you can compile and run:

```bash
cd code/ch15_advanced_techniques
./run_tests.sh        # compiles all 19 programs, runs 222 checks
```

The harness is the same runner the previous chapters use — the
`run_tests.sh` is byte-identical to Chapter 14's — now covering 19
programs: two reference components (`ref_sg`, `ref_numerical`), the ten
cited solutions, and the seven OPs — with 111 fixtures run twice (plain
`-O2` and ASan+UBSan, 222 checks total): **every official example of
every cited problem is committed**, plus hand-built edge cases and
seeded random instances whose expected outputs come from oracle
implementations that share no code with the C++ solutions. The oracle
families are chosen per problem type, because "independent" has to mean
a DIFFERENT ALGORITHM, not a different spelling of the same one:

- **Games** (§15.1–§15.2): the oracle is a brute-force game-tree search
  over actual moves — win/lose recursion, no Grundy values, no
  theorems. The closed-form rules in the chapter (XOR, mod 4, even
  stairs, all-even) are what the search CONFIRMS, never what generates
  the fixtures. Wythoff gets a second, fully independent witness: the
  Beatty-sequence description of the cold positions, checked position
  by position.
- **Probability and expectation** (§15.4–§15.5): the oracle is exact
  rational arithmetic (`fractions.Fraction`) — integer count DPs for
  the dice sum, a big-integer 12<sup>k</sup>-scaled walk DP for the
  robots, Gauss elimination on the coin-run linear system — so the
  programs' floating point is CHECKED, not mirrored. Where
  enumeration is affordable (k<sup>n</sup> ≤ 500 for the candy lottery,
  all arrays with n ≤ 3 for the inversion probability), the brute force
  and the formula must agree exactly.
- **Counting** (§15.3, §15.5, §15.6): naive enumeration — loop over
  the range for the digit DPs, `itertools.permutations` for the
  Mahonian rows, O(n<sup>2</sup>) pairwise dominance for the CDQ
  counter — plus, for the fence-paint OP, an exact-rational candidate
  enumeration (`Fraction` over the n possible "planks below t"
  segments) that the binary search is then compared against.

No chapter in this book needed a special-judge checker more than this
one did NOT: all 19 programs produce deterministic output (exact
strings, exact integers, or six-decimal reals pinned by exact-rational
oracles), so the runner's checker mode stays unused — unlike Chapter
14, where six committed checkers carried a third of the programs.

The harness earned its keep during development, four times over, and
the stories belong in §15.9 as pitfall material — but the headline
ones, in the order the harness caught them: the reference SG component
cleared its mex-mark array with `for (int v : seen) v = 0;`, which
iterates COPIES, so the array was never cleared — the marks accumulated
and the {1,2,3} row froze at `0 1 2 3 4 5 5 5 5 5 5 5 5` instead of
x mod 4; the numerical reference's ternary-search-for-max applied the
minimization branches to a maximization problem and converged to the
RIGHT endpoint (x = 10, f ≈ 0.000454) instead of the peak (x = 1,
f = 1/e); the CDQ solution kept its z-compression ranks in a side array
indexed by POSITION, and the merge-sort that reorders points left the
ranks behind — the fixture suite caught it on a random instance; and
the Wythoff solution shared ONE global mark array across every mex
call, never clearing it, so marks leaked between states — the stress
oracle caught it on `(14, 23)`, a Wythoff cold position the program
confidently called a first-player win. Three of the four were caught by
fixtures; the fourth was caught by the stress suite — which is the
whole reason the stress suite exists, and the cold fixture now pins the
very position that caught it. **Wrong ideas and wrong implementations
are both caught by an independent oracle; only SEEDS catch what you did
not think to test.**

---

## 15.1 Sprague–Grundy: games as numbers 🔴

### 15.1.1 What an impartial game is

A **combinatorial game** in this chapter's sense is a position plus a
rule: from the position, the player to move has a fixed set of moves,
each producing a new position. Four properties make the whole theory
below apply:

1. **Two players, alternating moves.** No randomness, no hidden
   information — if your problem has dice or private cards, this
   chapter's tools do not apply (and you should be relieved).
2. **Finite play.** Every move sequence ends; there are no infinite
   games and therefore no draws. (Formally: no cycles in the move
   graph under the players' combined choices — every position has a
   well-defined win/lose value by induction on position size.)
3. **Normal play.** The player who makes the LAST move wins. (Misère
   play — last move LOSES — is a different theory with a different
   endgame; every problem in this chapter, and every CSES game problem
   we cite, is normal play. If a contest problem says "the player who
   takes the last object loses", stop — that is misère play, and the
   rules below do not apply as-is: even in Nim the misère rule differs
   from the XOR rule exactly when every heap has size ≤ 1.)
4. **Impartial.** Both players have the SAME moves available from any
   position — the move set depends on the position, never on whose
   turn it is. Chess and Go fail this; Nim, Wythoff, and subtraction
   games pass it.

For such a game, call a position a **losing position** (P-position,
"previous player wins") if the player TO MOVE loses under optimal play,
and a **winning position** (N-position) otherwise. The terminal
position — no legal moves — is losing by definition: the player to move
cannot move, and under normal play that means they lose. Everything
else follows from one recursion:

> A position is WINNING iff SOME move leads to a losing position.
> A position is LOSING iff EVERY move leads to a winning position.

That recursion is the game tree, and for small positions you can simply
run it — that is exactly what this chapter's game oracles do
(`tests/oracles.py`'s `brute_win`: memoized win/lose search over
successor lists, no cleverness whatsoever). The cleverness we need is
for positions too big to enumerate: the Sprague–Grundy theory replaces
each position by a single NUMBER that composes.

### 15.1.2 Grundy values and the mex

The **Grundy value** (Sprague–Grundy number) of a position is defined
by the same recursion, but with `mex` — the minimum excludant, the
smallest nonnegative integer NOT in the set — in place of "some/all":

> g(position) = mex{ g(successor) : successor reachable in one move }

with g(terminal) = 0. Two facts make the number useful:

- **g(position) = 0 iff the position is losing.** (Proof by induction:
  the terminal has g = 0 and is losing; if some successor has g = 0,
  move there and hand the opponent a losing position — winning; if all
  successors have g ≠ 0, every move hands the opponent a winning
  position — losing.)
- **Grundy values compose over disjoint sums.** This is the theorem
  that turns games into arithmetic, and it is the reason a whole forest
  of Nim-heaps is decided by one XOR.

A single-position game's Grundy value is computed by the mex recursion
directly. The reference component demonstrates the machinery on three
games whose answers are known independently, so the fixture pins the
machinery itself, not a guess:

### 15.1.3 Reference component: ref_sg 🟡

`code/ch15_advanced_techniques/ref_sg.cpp` is a two-function engine —
a subtraction-game engine `g[i] = mex{ g[i−p] : p in moves, p ≤ i }`
and a Wythoff engine `g(a, b) = mex{ ... }` over two piles — and the
demo prints their values for games with closed-form answers:

```
subtraction {1,2,3}: 0 1 2 3 0 1 2 3 0 1 2 3 0        (= x mod 4)
subtraction {1,3,4}: 0 1 0 1 2 3 2 0 1 0 1 2 3 2 0 1 0 1 2 3 2
wythoff:
0 1 2 3 4 5 6 7 8 9 10
1 2 0 4 5 3 7 8 6 10 11
2 0 1 5 3 4 8 6 7 11 9
3 4 5 6 2 0 1 9 10 12 8
4 5 3 2 7 6 9 0 1 8 13
5 3 4 0 6 8 10 1 2 7 12
6 7 8 1 9 10 3 4 5 13 0
7 8 6 9 0 1 4 5 3 14 15
8 6 7 10 1 2 5 3 4 15 16
9 10 11 12 8 7 13 14 15 16 17
10 11 9 8 13 12 0 15 16 17 14
```

Every value is COMPUTED by the mex recursion, never looked up. Read
the first row: with moves {1, 2, 3} the Grundy sequence is exactly
x mod 4 — that periodicity is what P15.2 exploits, and it is why the
"mod 4" rule must be DERIVED (as OP 15.1 does), never memorized blind.
The {1, 3, 4} row is the Stick Game's move set (P15.4); note it is NOT
periodic — some subtraction games have no small period, and the DP is
the only honest answer. In the Wythoff table, read the ZEROS: the ones
visible inside the 11×11 table sit at (0, 0), (1, 2), (3, 5), (4, 7),
(6, 10) — and the pattern continues past the table's edge: (8, 13),
(9, 15), (11, 18), (12, 20), (14, 23), ... — the Wythoff pairs, which
number theory describes with the golden ratio (floor(m·φ), floor(m·φ)
+ m). The DP rediscovers them without ever mentioning φ; the stress
suite (§15.2.5) checks both descriptions agree — brute-force win/lose
for the verdicts, the Beatty formula for the zero set — two independent
witnesses for one table, the kind of cross-check §15.1.1's brute force
gets for free and the engine gets here.

The engine's own development bug is pitfall §15.9.4: the subtraction
loop cleared its mark array with a by-value range-for, the array was
never cleared, and the first row froze at `0 1 2 3 4 5 5 5 ...` where
the truth is x mod 4 — the fixture diff screamed immediately.

### 15.1.4 The sum rule: XOR is the whole story

The theorem that makes Grundy numbers worth computing:

> **Sum rule (Sprague–Grundy).** Consider a game played as a disjoint
> sum of independent components (several piles; several boards), where
> a move acts on exactly ONE component. The Grundy value of the sum is
> the XOR of the components' Grundy values. The position is losing iff
> that XOR is 0 — the first player wins iff the XOR is nonzero.

Why XOR deserves to be the combinator (proof sketch — the full proof
is Ferguson's or Siegel's; the two properties below are what a contest
proof needs):

Write G(position) = g<sub>1</sub> ⊕ ... ⊕ g<sub>k</sub>, the XOR of
the component Grundy values. The sum rule follows from two
properties, proved from ONE fact about mex: **if mex(S) = v then every
integer in 0..v−1 lies in S, and v does not.** (The first half says
every smaller Grundy value is realized by some successor; the second
says the parent's own value is realized by NO successor.)

- **If G = 0, every move leads to G ≠ 0.** A move changes exactly one
  component, and by the second half of the mex fact it changes that
  component's Grundy value (no successor shares the parent's value).
  One operand of the XOR changed ⇒ G becomes nonzero.
- **If G ≠ 0, some move leads to G = 0.** Let b be the highest set bit
  of G; some component has b set in its value g<sub>i</sub> (else
  bit b of G would be 0). Set v = g<sub>i</sub> ⊕ G: flipping bit b
  from 1 to 0 gives v < g<sub>i</sub>. By the FIRST half of the mex
  fact, the component has a successor of Grundy value exactly v.
  Moving there changes G to G ⊕ g<sub>i</sub> ⊕ v = 0.

So the player facing G = 0 can only hand the opponent G ≠ 0, and the
player facing G ≠ 0 can always hand back G = 0; since position totals
strictly decrease, the terminal position (G = 0, no moves) is reached
by the player who never faced G ≠ 0 — the second player.

**Nim is the corollary, not the theorem.** A single Nim heap of size x
has moves to every heap size y < x, so g(x) = mex{0, 1, ..., x−1} = x
by induction (g(0) = 0; the mex of everything below x is x). Nim's
XOR rule — Bouton's theorem, 1901 — is the sum rule with component
values equal to heap sizes, and the "successor of value v < g<sub>i</sub>"
above becomes the concrete "reduce the heap to v". You never need to
"apply Bouton"; you need the sum rule plus the observation that a heap
IS its own Grundy value.

### 15.1.5 Problem P15.1 — Nim Game I 🟢 (the theorem, verbatim)

> Source: [CSES 1730](https://cses.fi/problemset/task/1730) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch15_advanced_techniques/p15_1_nim_i.cpp`.

**Definition.** n heaps of sticks. Players alternate; a move removes
ANY positive number of sticks from ONE heap. The player who removes
the last stick WINS. Decide the winner under optimal play.

**Input.** Line 1: t. Then t tests, each: line with n, line with the
n heap sizes. **Output.** `first` or `second` per test.
**Constraints.** 1 ≤ t ≤ 2·10<sup>5</sup>; sum of n over tests ≤
2·10<sup>5</sup>; heap sizes ≤ 10<sup>9</sup>.

**Example** (official).
```
Input:            Output:
3                 first
4                 first
5 7 2 5           second
2
4 1
3
3 5 6
```
(Test 1: 5 ⊕ 7 ⊕ 2 ⊕ 5 = (5 ⊕ 5) ⊕ 7 ⊕ 2 = 7 ⊕ 2 = 5 ≠ 0 → first.
Test 2: 4 ⊕ 1 = 5 ≠ 0 → first. Test 3: 3 ⊕ 5 ⊕ 6 = 3 ⊕ 3 = 0 →
second.)

**Solution.** §15.1.4 verbatim: XOR the heap sizes; nonzero → first,
zero → second. The committed program is twelve lines — read input,
XOR, print. O(n) per test, no game tree, no Grundy table: the closed
form IS the algorithm. The heap sizes fit in `long long` trivially and
the XOR is over `long long`; with sizes up to 10<sup>9</sup> an `int`
XOR would also work, but the habit of typing the widest sane integer
costs nothing here.

**Pitfall.** The trap in this problem is over-thinking, not
under-thinking: contestants who "remember" Nim sometimes try to
simulate, or build SG tables for games that are already solved. The
second trap is real but elsewhere — see P15.2 and §15.2: the moment
the move set changes, the heap is no longer its own Grundy value, and
the XOR rule needs the CORRECT component values. The rule generalizes;
the values must be earned.

### 15.1.6 Problem P15.2 — Nim Game II 🟡 (the rule generalizes)

> Source: [CSES 1098](https://cses.fi/problemset/task/1098) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch15_advanced_techniques/p15_2_nim_ii.cpp`.

**Definition.** n heaps; a move removes 1, 2, or 3 sticks from ONE
heap (not any number — a bounded subtraction game). The player who
removes the last stick WINS.

**Input.** Same shape as P15.1: t tests, each n heap sizes.
**Output.** `first` / `second` per test.
**Constraints.** 1 ≤ t ≤ 2·10<sup>5</sup>; sum of n ≤ 2·10<sup>5</sup>;
heap sizes ≤ 10<sup>9</sup>.

**Example** (official).
```
Input:            Output:
3                 first
4                 first
5 7 2 5           first
2                 second
4 1
3
4 4 4
```

**Solution.** The move set {1, 2, 3} changes the single-heap Grundy
values: g(x) = mex{g(x−1), g(x−2), g(x−3)} with g(0) = 0, which ref_sg
computed in §15.1.3: 0, 1, 2, 3, 0, 1, 2, 3, ... — g(x) = x mod 4.
The sum rule still applies unchanged (a move still touches exactly one
heap), so first wins iff the XOR of the (x<sub>i</sub> mod 4) is
nonzero. Committed program: XOR `v % 4` per heap. O(n).

Worked example, test 1: 5 mod 4 = 1, 7 mod 4 = 3, 2 mod 4 = 2, 5 mod 4
= 1; 1 ⊕ 3 ⊕ 2 ⊕ 1 = (1 ⊕ 1) ⊕ 3 ⊕ 2 = 3 ⊕ 2 = 1 ≠ 0 → first ✓. Test
3: three heaps of 4 → 0 ⊕ 0 ⊕ 0 = 0 → second ✓.

**Pitfall.** Do not memorize "mod 4" — DERIVE it, in your head or with
OP 15.1's program: compute g for a handful of values, spot the period,
and (the part that matters) know WHY a period exists here: the mex of
three consecutive predecessors cycles once the window of reachable
values stabilizes. Some subtraction games have NO small period (the
{1, 3, 4} row in §15.1.3 is not periodic), and a "mod something"
reflex applied to those is wrong on the spot. The committed harness
checks the derivation's conclusion at both ends: the official fixtures
above, and the bounded brute-force oracle over every random instance
with heaps ≤ 12 (the game tree is small enough to enumerate, and it
agrees with mod-4-XOR everywhere).

---

## 15.2 Games beyond Nim 🔴

§15.1 solved games that are disjoint sums of Nim-like components. Real
contest games are rarely that clean: the position may not decompose at
all (a staircase is ONE game), the components may not be heaps (a
subtraction game's heap value is a mex recursion, not the size), and
the "obvious" invariant may need a two-line proof you found by brute
force first. This section collects four such games — and the three
moves that solved all of them: **brute force until you see the
pattern, prove the pattern in two lines, then code the pattern** (the
oracle hunt, §15.2.3); **reduce to a subtraction-game DP when the move
set is bounded** (§15.2.2); and **compute Grundy values lazily when
the position space is small but unstructured** (§15.2.5).

### 15.2.1 Problem P15.3 — Stair Game 🔴 (one game, one mirror)

> Source: [CSES 1099](https://cses.fi/problemset/task/1099) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch15_advanced_techniques/p15_3_stair_game.cpp`.

**Definition.** A staircase of n stairs, numbered 1..n; stair k holds
p<sub>k</sub> balls. A move: pick a stair k ≠ 1 with at least one ball
and move ANY positive number of balls from stair k down to stair k−1.
The player who moves last wins; if no move exists (every ball is on
stair 1), the second player wins.

**Input.** Line 1: t. Then t tests, each: line with n, line with the
n ball counts. **Output.** `first` / `second` per test.
**Constraints.** 1 ≤ t ≤ 2·10<sup>5</sup>; sum of n ≤ 2·10<sup>5</sup>;
0 ≤ p<sub>i</sub> ≤ 10<sup>9</sup>.

**Example** (official).
```
Input:            Output:
3                 first
3                 second
0 2 1             first
4
1 1 1 1
2
5 3
```

**Solution.** This is NOT a sum of independent piles — balls flow
between stairs — but it reduces to Nim anyway:

> **The position is losing for the mover iff the XOR of the balls on
> the EVEN-numbered (1-based) stairs is 0.**

Stair 1 is dead (nothing can move it), and the even stairs are the
decisive piles. The proof is a mirror strategy. Pair the stairs as
(1, 2), (3, 4), (5, 6), ...; in each pair the even stair is decisive
and the odd stair below it is a tempo pile. Suppose you face
XOR 0 on the decisive piles; the opponent has exactly two kinds of
moves:

1. **From an even stair 2m down to 2m−1** — a plain Nim move on a
   decisive pile (it removes j balls from one pile, j arbitrary).
   Respond with the standard Nim restoration: the XOR became nonzero;
   its highest bit lives in some decisive pile b, and moving b −
   (b ⊕ XOR) balls from stair b down to stair b−1 restores the XOR —
   always legal, since "any positive number down one stair" is the
   move set.
2. **From an odd stair 2m+1 down to 2m** — this ADDS j balls to a
   decisive pile. Mirror it immediately: push exactly those j balls
   from stair 2m down to stair 2m−1. Decisive piles are restored
   (pile 2m is back to its old value), and the j balls now sit on the
   tempo pile 2m−1, where they can only ever feed the same machinery
   later. The mirror is always legal — stair 2m holds the j balls that
   just arrived.

After every one of your moves the decisive XOR is 0 again. Balls only
move DOWN, so Σ k·balls(k) strictly decreases with every move — the
game is finite. The terminal position (all balls on stair 1) has every
decisive pile empty, hence XOR 0 — consistent with "the player facing
XOR 0 is the one who eventually cannot move". First wins iff the XOR
of the even stairs is nonzero. O(n) per test: read, XOR the even
positions, print.

**The indexing trap — a discovery story.** The classical statement of
this game numbers the stairs 0..n with stair 0 dead, and its rule is
"XOR the ODD-indexed stairs". CSES numbers them 1..n with stair 1
dead, so the decisive stairs are the EVEN 1-based ones. A solver who
imports the memorized rule without re-deriving it XORs the dead stair
1 and skips the decisive stair 2 — and the official example does not
expose it: all three tests give the SAME verdict under both rules
(test 1 under the misread: stairs 1,3 → 0⊕1 = 1 ≠ 0, still `first`).
The hand computation that discriminates is the two-stair position
`[0, 1]` (stair 1 empty, stair 2 one ball): the first player moves the
single ball down (`[1, 0]`) — stair 2 is now empty, stair 1 is dead,
no move exists, and it is the OPPONENT's turn. First wins. The
0-based-odd rule read as 1-based-odd says stair 1 holds 0 balls, XOR 0,
"second" — refuted (the committed program prints `first` on `[0, 1]`;
the misread prints `second` — §15.10 drill 4 reproduces both). The
committed brute-force oracle (full game-tree search over the actual
move rule) confirms the even-stair rule on every random instance; the
official example above agrees test by test (`[0,2,1]`: stair 2 holds 2
→ first; `[1,1,1,1]`: stairs 2,4 hold 1⊕1 = 0 → second; `[5,3]`: stair
2 holds 3 → first).

**Pitfall.** Two. (1) The indexing trap above — never carry a rule
across a change of numbering without a discriminating example. (2) The
"stair 1 is dead" reading: p<sub>i</sub> ≥ 0 is allowed, so a test can
be ALL zeros — no move exists, second wins; the committed edge fixture
`0 0` pins exactly this. Note what this problem is NOT: it is not a
sum game, so there is no "component value per stair" to XOR — the
decisive piles emerge from the mirror argument, and the odd stairs
genuinely matter to the game's duration even though they never enter
the deciding XOR.

### 15.2.2 Problem P15.4 — Stick Game 🟡 (the subtraction-game DP)

> Source: [CSES 1729](https://cses.fi/problemset/task/1729) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch15_advanced_techniques/p15_4_stick_game.cpp`.

**Definition.** One heap of sticks, size up to n. A fixed set P of k
allowed move sizes (1 ∈ P, all distinct, p<sub>i</sub> ≤ n) gives the
legal moves: remove any p ∈ P sticks. The player who removes the last
stick wins. For each heap size 1..n, print `W` (first player wins) or
`L` (second wins).

**Input.** Line 1: n and k. Line 2: the k move sizes. **Output.** One
string of n characters. **Constraints.** 1 ≤ n ≤ 10<sup>6</sup>;
1 ≤ k ≤ 100.

**Example** (official).
```
Input:            Output:
10 3              WLWWWWLWLW
1 3 4
```

**Solution.** The move set is fixed and bounded, so this is a
subtraction game: one heap, Grundy values by the mex recursion of
§15.1.2 — g[i] = mex{ g[i−p] : p ∈ P, p ≤ i }, g[0] = 0 (terminal),
and heap i is a win iff g[i] ≠ 0. The committed program computes g
forward for i = 1..n with a STAMP ARRAY for the mex scan: since g[i]
is the mex of at most k values, g[i] ≤ k, so `seen[k+2]` suffices and
the scan is O(k) per i. Total O(n·k) = 10<sup>8</sup> cheap operations
at the maximum — the committed program runs it in ~0.05 s; the stamp
array keeps the inner loop to one compare-and-store plus one scan.

Walkthrough of the official example (move set {1, 3, 4}, the same
values ref_sg printed in §15.1.3): g(1..10) = 1 0 1 2 3 2 0 1 0 1, so
the verdicts are W L W W W W L W L W — `WLWWWWLWLW` ✓. (g(7) = 0:
its moves reach g(6) = 2, g(4) = 2, g(3) = 1 — none is 0, and 0 is
missing, so mex = 0: heap 7 is a losing position. Spot-check by hand:
the three options from heap 7 leave 6, 4, or 3 sticks, with Grundy
values 2, 2, 1 — none zero, so every move hands the opponent a win.
Heap 2 tells the same story one level down: its only legal move (3 and
4 exceed the heap) leaves heap 1, whose value is 1 ≠ 0.)

**Pitfall.** The stamp array's size bound is a theorem, not a guess:
g[i] ≤ k because g[i] is the mex of ≤ k values. Getting this wrong
(e.g., allocating k+1 and letting the mex scan walk off the end) is an
out-of-bounds read the sanitizer pass exists to catch. The second trap
is the recursion-vs-iteration distinction from §15.9.4: this program's
stamp trick is safe BECAUSE it is iterative; the Wythoff OP (§15.2.5)
tried the same trick recursively and the stress oracle caught it.

### 15.2.3 Problem P15.5 — Another Game 🟢 (the oracle hunt)

> Source: [CSES 2208](https://cses.fi/problemset/task/2208) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch15_advanced_techniques/p15_5_another_game.cpp`.

**Definition.** n heaps of coins. A move: select SOME nonempty subset
of the nonempty heaps and remove ONE coin from each selected heap.
The player who removes the last coin wins.

**Input.** Line 1: t. Then t tests, each: line with n, line with the
heap sizes. **Output.** `first` / `second` per test.
**Constraints.** 1 ≤ t ≤ 2·10<sup>5</sup>; sum of n ≤ 2·10<sup>5</sup>;
heap sizes ≤ 10<sup>9</sup>.

**Example** (official).
```
Input:            Output:
3                 first
3                 second
1 2 3             first
2
2 2
4
5 5 4 5
```

**Solution — and this is the discovery story the section opened
with.** The move set ("one coin from any nonempty subset") is not a
sum of independent components and not a subtraction game; nothing in
§15.1 applies verbatim. The oracle-driven hunt:

1. **Brute force.** Enumerate small positions (≤ 4 heaps, ≤ 8 coins
   each — the game tree is tiny) with the win/lose recursion. Tabulate
   winners.
2. **Pattern.** Scan the table for structure. The first candidate that
   survives every row: *the first player wins iff at least one heap is
   ODD.* (XOR was the first hypothesis and dies on the spot: (1, 1)
   has XOR 0, yet the first player removes one coin from BOTH heaps
   and wins immediately — (1,1) → (0,0), opponent has no move.
   Parity, not XOR.)
3. **Prove.** Two lines, both directions:
   - From an ALL-EVEN position, every move removes one coin from at
     least one heap, so the result has at least one odd heap. You
     can never move all-even → all-even.
   - From a position with at least one ODD heap, remove one coin from
     EVERY odd heap (a legal nonempty subset) — the result is
     all-even.
   The terminal position (all heaps empty) is all-even. Induction on
   total coins: all-even = losing for the mover, some-odd = winning.
   **First wins iff any heap is odd.** O(n) per test: scan for an odd
   value, print.

The committed program is the pattern, and the committed fixtures are
the hunt: the official example above, plus seeded random instances
whose expected outputs come from the brute-force game search — the
SAME search that found the pattern, now guarding it.

**Pitfall.** The proof obligation is the pattern, not the code. "Any
odd heap" is a two-line induction; without it you are memorizing a
conjecture that the test suite happens to cover. And the hunt's
negative result is as valuable as the positive one: XOR was the first
hypothesis and (1, 1) killed it — write down the position that kills
your first guess, because it is the fixture the judge will never send
you and your memory will not keep.

### 15.2.4 OP 15.1 — Grundy numbers of a subtraction game 🟢

> Original problem for this book. Tested program:
> `code/ch15_advanced_techniques/op15_1_grundy_sequence.cpp`.

**Definition.** The Stick Game's recursion, but printing the VALUES:
given a heap bound n (1 ≤ n ≤ 10<sup>5</sup>), k move sizes
(1 ≤ k ≤ 100, distinct, p<sub>i</sub> ≤ n — note: 1 is NOT forced to
be in P here, unlike P15.4; the game is still finite because moves
only decrease the heap), output the full Sprague–Grundy sequence
g(1), g(2), ..., g(n), space-separated.

**Input.** Line 1: n and k. Line 2: the k move sizes. **Output.** One
line: the n Grundy values, space-separated.

**Example.** (committed fixture, oracle-verified)
```
Input:            Output:
10 3              1 0 1 2 3 2 0 1 0 1
1 3 4
```

**Solution.** The same forward mex DP as P15.4 — g[i] = mex{ g[i−p] :
p ∈ P, p ≤ i } — printing each g[i] instead of its zero-test. The
values bound still holds without 1 ∈ P: g[i] is the mex of at most k
successor values, so g[i] ≤ k and the stamp array is k+2. The oracle
(`tests/oracles.py: stick_g`) is a top-down memoized recursion — the
same recursion read in the other direction, which is why it shares no
bugs with the forward loop. This OP is the derivation machine for the
"mod 4" style rules: run it on {1,2,3}, watch the period 4 appear; run
it on {1,3,4}, watch NO period appear; then you know when P15.2's
shortcut is licensed and when it is not.

**Pitfall.** Without 1 ∈ P the small values shift: a heap of size 1
has NO legal moves at all, so g(1) = mex{} = 0 and the position is
LOSING for the mover — the recursion handles the empty successor set
automatically; only intuition stumbles. The committed fixture `3 1 / 1`
(moves = {1}) pins the with-1 case; the stress suite's random move
sets (which may omit 1) pin the other.

### 15.2.5 OP 15.6 — Wythoff's game: who wins? 🔴

> Original problem for this book. Tested program:
> `code/ch15_advanced_techniques/op15_6_wythoff.cpp`.

**Definition.** Two piles of coins. A move removes ANY positive number
of coins from ONE pile, or the SAME positive number from BOTH. The
player who takes the last coin wins; a player facing (0, 0) loses.
t ≤ 10<sup>4</sup> queries, each two pile sizes a, b (0 ≤ a, b ≤ 300).
Print `first` / `second` per query.

**Example.** (committed fixture, oracle-verified)
```
Input:            Output:
4                 second
0 0               second
1 2               second
3 5               first
0 1
```

**Solution.** The position space is small (301 × 301) and unstructured
— no decomposition, no closed form you are allowed to assume — so
compute the Grundy values LAZILY by the mex recursion and share one
memo table across all queries:

- g(a, b) = mex{ g(a−j, b) : 1 ≤ j ≤ a } ∪ { g(a, b−j) : 1 ≤ j ≤ b }
  ∪ { g(a−j, b−j) : 1 ≤ j ≤ min(a, b) }, with the convention a ≤ b
  (the game is symmetric — normalize before every lookup).
- First wins iff g(a, b) ≠ 0.

The recursion strictly decreases a + b, so memoized top-down evaluation
terminates; each state scans O(a + b + min(a, b)) ≤ 900 successors;
at most 45,451 distinct states exist under the symmetry, and the
committed program answers the maximum 10<sup>4</sup>-query input in
~0.02 s. What the DP rediscovers without being told: the ZERO
positions are (0, 0), (1, 2), (3, 5), (4, 7), (6, 10), (8, 13),
(9, 15), (11, 18), (12, 20), (14, 23), ... — the Wythoff pairs, whose
closed form is the Beatty sequence pair (floor(m·φ), floor(m·φ) + m)
with φ the golden ratio (Wythoff, 1907). The oracle suite checks BOTH
descriptions against each other: brute-force win/lose search for the
verdicts, and the Beatty formula for the zero set — two independent
witnesses for one table.

**Pitfall.** The committed program's first version shared ONE global
mark array across every mex call, never clearing it between states.
Marks leaked: every state that can move to (0, 0) marks seen[0], and
such states are everywhere in the tree — so once the first of them ran,
every later scan skipped that phantom 0 and reported mex ≥ 1. Cold
positions became first-player wins: the stress oracle caught it on
(14, 23), reporting `first` for a Wythoff cold position. (A leaked mark
can only ADD seen values, so the corruption flips cold positions to
winners and never the reverse.) The fix is a fresh local seen-vector
per state (the iterative ref_sg engine in §15.1.3 has always done
this). The lesson is structural, not Wythoff-specific: **a mark array
is safe exactly when nothing you call can mutate it between a state's
marks and its scan — iterative scans, yes; recursion, no.** §15.9.4.
The committed cold fixture now pins (14, 23) — and (14, 24), (25, 40)
beside it — so the fixture suite guards the position that caught the
bug, too.

---

## 15.3 Digit DP: counting numbers 🔴

### 15.3.1 The skeleton: tight, free, started

"Count the integers in [a, b] with digit property D, where b reaches
10<sup>18</sup>" cannot be answered by looping — the range is a
quadrillion numbers wide. But the PROPERTY is local (adjacent digits,
a modulus, a sum), so the numbers can be built DIGIT BY DIGIT, left to
right, with a DP whose state remembers only what the property needs.
The standard skeleton, used by both digit-DP programs in this chapter:

> **f(x) = the count of valid numbers in [0, x]** (with f(x) = 0 for
> x < 0), and the range answer is **f(b) − f(a − 1)** — the prefix
> difference turns every [a, b] query into one-sided counts.

To build a number ≤ x, scan x's digits left to right keeping:

- **pos** — the current digit position;
- the property's own state — the last digit placed (adjacency
  problems), the running value mod m (divisibility problems), the
  running sum... whatever D needs;
- **tight** — whether the prefix built so far EQUALS x's prefix. If
  yes, the next digit is capped at x[pos]; if no, every digit 0..9 is
  free and the rest of the number can be ANY completion;
- **started** — whether a nonzero digit has been placed yet. In a
  fixed-width scan of x, the number 12 appears as "0012": the leading
  zeros are PADDING, not digits, and must not feed the property (or be
  counted as numbers themselves).

Memoize on the state EXCEPT tight: the tight path is a single chain
(one state per position — the prefix of x itself), while the free path
branches into every completion and is where the exponential blowup
lives. Free states are few: pos × (property state) × started — 19 ×
11 × 2 for an adjacency problem on 10<sup>18</sup>-range numbers.
That is the whole technique: **the digit condition enters the state;
the range bound enters as a tight/free flag; the query becomes two
prefix counts.** Chapter 14 §14.5's "flag in the state" is the same
move — the coupon was a boolean in the state, the tight flag is a
boolean in the state, the last digit is a value in the state.

### 15.3.2 Problem P15.6 — Counting Numbers 🔴 (the adjacency classic)

> Source: [CSES 2220](https://cses.fi/problemset/task/2220) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch15_advanced_techniques/p15_6_counting_numbers.cpp`.

**Definition.** Count the integers in [a, b] with NO two ADJACENT
EQUAL DIGITS (123 valid, 122 not).

**Input.** One line: a and b. **Output.** The count.
**Constraints.** 0 ≤ a ≤ b ≤ 10<sup>18</sup>.

**Example** (official).
```
Input:            Output:
123 321           171
```

**Solution.** The skeleton of §15.3.1 with state (pos, last digit,
tight, started): a digit equal to `last` kills the branch (once
started); padding zeros pass through without starting the number.
f(321) − f(122) = 171 — the committed program, verified against the
official fixture, against naive range enumeration on every random
fixture (ranges up to 30,000), and on every stress instance (b ≤
10<sup>4</sup> — the oracle loops; the DP counts a quadrillion).

The hand-check that pins the semantics: **[0, 99] contains 91 valid
numbers** — the ten single digits 0..9 (each vacuously valid: one
digit, no adjacent pair) plus the 9·9 = 81 two-digit numbers whose
second digit differs from the first. The committed fixture asserts
exactly this. It forces the TWO conventions the statement leaves
open:

1. **0 counts.** A single digit has no adjacent pair — vacuously true.
   (The standard treatment of this problem counts 0; the committed
   program's f counts it via the "never started, completed = valid"
   path. If a judge disagreed, the fix is one line: skip x = 0 in f.)
2. **Leading zeros are padding, not digits.** "0012" must not be read
   as the three-digit number 12 with a leading-zero adjacency problem;
   12 itself is the two-digit number "12", valid. Hence the started
   flag.

**Pitfall.** The started flag is where digit DPs bleed: forget it and
every padded zero counts as a digit (and every number gets counted
once per padding width — or zero times, depending on the property).
The tight flag is where the OFF-BY-ONE bleeds: the memo must be keyed
to exclude tight states (the tight path is one chain — memoizing it is
harmless but the committed code skips it), and f(a−1) at a = 0 must
return 0, not walk into a −1-digit number. Both traps are covered by
committed edge fixtures (`0 0` → 1, `0 10` → 11, `100 100` → 0 — 100
has adjacent 0s, so the single-number range counts nothing).

### 15.3.3 OP 15.3 — Digit DP with a modulus state: multiples of 11 🟡

> Original problem for this book. Tested program:
> `code/ch15_advanced_techniques/op15_3_div11.cpp`.

**Definition.** Count the integers in [a, b] divisible by 11,
0 ≤ a ≤ b ≤ 10<sup>18</sup>. Convention: 0 IS counted (0 = 11 · 0 —
plain arithmetic, unlike P15.6's vacuous-truth convention; the
committed fixture pins it).

**Input.** One line: a and b. **Output.** The count.

**Example.** (committed fixture, oracle-verified)
```
Input:            Output:
0 11              2
```
(0 and 11 — the two multiples of 11 in [0, 11].)

**Solution.** The same skeleton, with the property state replaced by
the value MOD 11: building the number left to right, the running
modulus updates by mod' = (mod · 10 + d) mod 11 — the schoolbook
horner rule, digit by digit. At the end of the scan, count completions
with mod == 0. One refinement over P15.6: **no started flag is needed
here.** Leading zeros are padding that contributes 0 to the modulus —
exactly as they contribute nothing to the value — so the padding path
and the real-digit path can share one recursion; the flag P15.6 needs
exists only because "last digit" is a property of the WRITTEN form,
while "mod 11" is a property of the VALUE. Memoize on (pos, mod) for
the free path: 19 × 11 states. Answer = f(b) − f(a−1); the committed
program handles 10<sup>18</sup> in microseconds (the timing run:
indistinguishable from zero).

**Pitfall.** The modulus update is (mod · 10 + d) mod 11, NOT
(mod + d) mod 11 or (mod · 10) mod 11 — the positional weight 10 is
the whole point of scanning left to right. And the range endpoints:
[f(b) − f(a−1)] with f(−1) = 0; at a = 0 the answer includes 0 per the
convention above, and the oracle (naive range enumeration) confirms
both endpoints on every random fixture. The second committed fixture
(`0 110` → 11: the multiples 0, 11, ..., 110) pins the endpoint
inclusion at a two-digit scale.

---

## 15.4 Probability and expectation 🟡

### 15.4.1 Three ways to not enumerate

Every problem in this section asks for the EXPECTED value of a random
quantity — and every one of them is solvable without enumerating the
sample space, which for the dice problem alone is 6<sup>100</sup> ≈
10<sup>77</sup> outcomes. Three tools do all the work, and the
art is recognizing which one the problem is wearing:

1. **Linearity of expectation.** For ANY random variables X<sub>1</sub>,
   ..., X<sub>m</sub> — dependent, independent, anything —
   E[X<sub>1</sub> + ... + X<sub>m</sub>] = E[X<sub>1</sub>] + ... +
   E[X<sub>m</sub>]. The power move is to write the quantity as a sum
   of indicators ("this pair is an inversion", "this square ends up
   empty", "this child holds the maximum") and expect each piece
   separately. NO independence assumption is needed — that is the
   part people get wrong in both directions (§15.5.1's pitfall).
2. **The tail-sum formula.** For a nonnegative integer-valued random
   variable M: E[M] = Σ<sub>v≥1</sub> P(M ≥ v). When the CDF of M is
   a clean product (like "all n children below v"), the tail sum
   collapses to a one-line series — §15.4.3's entire solution.
3. **Independence across components.** When the randomness factors
   (each robot walks its own path), probabilities of JOINT events are
   products: P(no robot lands on t) = Π<sub>s</sub> P(robot s avoids
   t) — §15.4.4's entire solution.

Underneath all three sits the same discipline as the rest of the
book: **define the random variable, find a decomposition the problem
already has, and never compute a probability you can cancel.** The
committed programs are doubles; the committed ORACLES are exact
rationals — every floating-point answer in this section is checked
against exact arithmetic, never against itself.

### 15.4.2 Problem P15.7 — Dice Probability 🟢 (the sum DP)

> Source: [CSES 1725](https://cses.fi/problemset/task/1725) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch15_advanced_techniques/p15_7_dice_probability.cpp`.

**Definition.** Throw a fair six-sided dice n times. What is the
probability that the SUM of the outcomes lies in [a, b]? Print rounded
to six decimal places.

**Input.** One line: n, a, b. **Output.** The probability, six
decimals. **Constraints.** 1 ≤ n ≤ 100; 1 ≤ a ≤ b ≤ 6n.

**Example** (official).
```
Input:            Output:
2 9 10            0.194444
```

**Solution.** No decomposition needed — a plain sum-DP over
probabilities: p[s] = probability the running sum is s; each throw
shifts every outcome by 1..6 with probability 1/6. Answer = Σ p[s]
for s ∈ [a, b]. O(n · 6n). The committed program stores PROBABILITIES
(double in [0, 1]), not counts — the hand-check of the official
example: two dice, sum in [9, 10]. Sum 9: (3,6), (4,5), (5,4), (6,3) —
4 ways. Sum 10: (4,6), (5,5), (6,4) — 3 ways. Total 7 of 36 outcomes =
0.194444... ✓ (the exact-rational oracle in `tests/oracles.py` computes
7/36 as integer counts over 6<sup>2</sup> and rounds the exact value to
six decimals; the fixture pins the string).

**Pitfall.** The obvious "count the ways" DP overflows: the counts
reach 6<sup>100</sup> ≈ 10<sup>77</sup>, far beyond int64 (≈ 9.2 ·
10<sup>18</sup>) — a count DP needs big integers or modular
arithmetic, while the probability DP never leaves [0, 1]. When the
answer is a probability and the judge wants decimals, store the
probability. (If you ever need the count exactly — a "print the number
of outcomes mod 10<sup>9</sup>+7" variant — switch to a count DP with
a modulus and NEVER to double factorials.)

### 15.4.3 Problem P15.8 — Candy Lottery 🟡 (the tail sum)

> Source: [CSES 1727](https://cses.fi/problemset/task/1727) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch15_advanced_techniques/p15_8_candy_lottery.cpp`.

**Definition.** n children each independently receive a uniform random
integer in [1, k]. What is the EXPECTED MAXIMUM? Six decimals.

**Input.** One line: n and k. **Output.** The expectation.
**Constraints.** 1 ≤ n, k ≤ 100.

**Example** (official).
```
Input:            Output:
2 3               2.444444
```

**Solution.** Tool 2, the tail-sum formula. Let M be the maximum. For
v ≥ 1, P(M < v) = ((v−1)/k)<sup>n</sup> — all n children drew below v,
independently — so:

> E[M] = Σ<sub>v=1</sub><sup>k</sup> P(M ≥ v)
>      = Σ<sub>v=1</sub><sup>k</sup> (1 − ((v−1)/k)<sup>n</sup>)
>      = k − Σ<sub>j=0</sub><sup>k−1</sup> (j/k)<sup>n</sup>.

O(k) pow calls; the committed program is three lines of arithmetic.
Hand-check of the official example: n = 2, k = 3 gives
3 − (0<sup>2</sup> + (1/3)<sup>2</sup> + (2/3)<sup>2</sup>) = 3 −
(0 + 1/9 + 4/9) = 3 − 5/9 = 22/9 = 2.444444... ✓. The committed edge
fixtures pin the degenerate ends: n = 5, k = 1 → 1.000000 (one value,
maximum always 1), and n = 1, k = 5 → 3.000000 (a single uniform draw
has mean (1+5)/2).

**Pitfall.** The index shift in P(M ≥ v) = 1 − ((v−1)/k)<sup>n</sup>:
"below v" means ≤ v−1, so the j in the sum runs 0..k−1, NOT 1..k —
off-by-one here shifts the answer by exactly 1: the official 22/9
becomes 13/9, and the fixtures catch it instantly. The second
tool-check: the committed stress suite ALSO computes the expectation by
brute-force enumeration of all k<sup>n</sup> outcomes whenever
k<sup>n</sup> ≤ 500, and the exact rational and the formula must agree
— two derivations, one answer.

### 15.4.4 Problem P15.10 — Moving Robots 🔴 (independence as a product)

> Source: [CSES 1726](https://cses.fi/problemset/task/1726) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch15_advanced_techniques/p15_10_moving_robots.cpp`.

**Definition.** An 8×8 chessboard with one robot on EVERY square. Each
robot independently makes k steps; each step moves to one of the
orthogonally adjacent squares that stay on the board, chosen uniformly
among them (corners have degree 2, edges 3, interior 4; no staying
put). Compute the EXPECTED NUMBER OF EMPTY SQUARES after k steps. Six
decimals.

**Input.** One line: k. **Output.** The expectation.
**Constraints.** 1 ≤ k ≤ 100.

**Example** (official).
```
Input:            Output:
10                23.120740
```

**Solution.** Tools 1 and 3 together. Linearity over the 64 target
squares: E[empty] = Σ<sub>t</sub> P(square t empty). And INDEPENDENCE
across robots (each walks its own path): square t is empty iff EVERY
robot misses it, so

> P(t empty) = Π<sub>s</sub> (1 − p<sub>s</sub>(t)),

where p<sub>s</sub>(t) = the probability a single random walk started
at s lands on t after exactly k steps — a k-step distribution DP on
the 64-square graph (transition 1/deg(v), degrees in {2, 3, 4}).
Total work: 64 walks × k steps × 64 squares × ≤ 4 transitions ≈ 1.6 ·
10<sup>6</sup> operations at k = 100. The committed program runs the
official k = 10 in microseconds and k = 100 in ~0.00 s.

The oracle for this program is the most exacting in the chapter:
`tests/oracles.py: robots_exact` redoes the same decomposition in
EXACT INTEGER arithmetic — every probability is an integer multiple of
1/12<sup>k</sup> (degrees 2, 3, 4 all divide 12), so the walk
distributions are integer vectors, and the complement product is a
big-integer computation. The program's doubles are checked against
that, to 10<sup>−6</sup>, on k = 1..25 plus k = 40, 60, 100.

**Pitfall.** The product is the whole problem: summing P(robot s hits
t) instead of multiplying the complements answers a different question
(expected NUMBER OF HITS, which can exceed 1 per square) and the two
agree only in the linearized limit of tiny probabilities. Second: the
walk DP's parity — after k steps a robot sits on a square of the
opposite board-color iff k is odd, so half the distribution is exactly
zero; the committed code's `if (d[v] == 0.0) continue` skip is a safe
optimization here (all transitions add positive mass — nothing ever
cancels back to zero), but exact-zero float comparisons are a habit
to keep honest. Third: 1 − p<sub>s</sub>(t) is computed per (s, t)
PAIR — 4096 products of 64 factors each; the factors are ≥ 0 and the
products stay in [0, 1], so there is no underflow at k = 100 in
practice, and the exact oracle confirms the double result at every
tested k.

### 15.4.5 OP 15.5 — Expected flips until k consecutive heads 🟡

> Original problem for this book. Tested program:
> `code/ch15_advanced_techniques/op15_5_coin_runs.cpp`.

**Definition.** A fair coin is flipped repeatedly. Output the EXPECTED
NUMBER OF FLIPS until k heads appear in a row, as an integer (the
answer always is one). 1 ≤ k ≤ 60.

**Example.** (committed fixture, oracle-verified)
```
Input:            Output:
3                 14
```

**Solution.** Expectation DP over the run-length state — with the one
trick the self-reference forces. Let E[j] be the expected remaining
flips when the current head-run has length j (0 ≤ j < k), and E[k] = 0
(done). One flip, then heads extends the run and tails resets it:

> E[j] = 1 + ½·E[j+1] + ½·E[0].

Note E[0] on BOTH sides — the system is not a simple forward
recursion. The affine-coefficient trick resolves it in one backward
pass: write E[j] = c<sub>j</sub> + d<sub>j</sub>·E[0] with
c<sub>k</sub> = d<sub>k</sub> = 0, giving c<sub>j</sub> = 1 +
½c<sub>j+1</sub> and d<sub>j</sub> = ½(1 + d<sub>j+1</sub>); back at
j = 0, E[0] = c<sub>0</sub> / (1 − d<sub>0</sub>). Scaling by powers
of two keeps everything in exact integers (the committed program's
C<sub>j</sub>, D<sub>j</sub> are int64 for k ≤ 60 — 2<sup>61</sup>
fits), and the final division is EXACT: the answer is the integer
2<sup>k+1</sup> − 2 (k = 1 → 2, k = 2 → 6, k = 3 → 14, k = 20 →
2097150). The committed program derives it from the recurrence; the
CLOSED FORM IS THE ORACLE, never coded in the solution —
`tests/oracles.py` checks the program against 2<sup>k+1</sup> − 2 AND
against an independent exact-Fraction Gauss elimination of the linear
system above (the two oracles agree with each other for every k ≤ 25 —
the fixtures pin exactly that range — and the stress suite runs the
Gauss version on random k up to 30).

**Pitfall.** The self-reference is the problem: a naive "iterate E[0]
until it converges" fixed-point loop is correct in the limit and wrong
at six decimals in practice (the convergence rate is 1 − 2<sup>−k</sup>
— glacial at k = 60). Solve the system exactly, or derive the closed
form; do not average your way there. And the integer scaling must be
chosen BEFORE the loop: C<sub>j</sub> = 2<sup>k−j</sup> + C<sub>j+1</sub>
keeps every intermediate an integer ≤ 2<sup>k+1</sup> — the same
"budget the integers" discipline as Chapter 14 §14.5.1, now in
expectation clothing.

---

## 15.5 Expectation and counting over arrangements 🟡

The two programs of this section attack the SAME object — the
inversion count of an arrangement — from two directions: P15.9 asks
for its EXPECTATION when each position is drawn uniformly from its own
range, and OP 15.4 asks for the EXACT COUNT of arrangements with a
given inversion number when the arrangement is a uniform random
permutation. Between them they cover the two habits every
arrangement-counting problem needs: decompose the statistic into
pairs (linearity), and build the arrangement one element at a time
(the insertion DP).

### 15.5.1 Problem P15.9 — Inversion Probability 🟡 (linearity, no independence)

> Source: [CSES 1728](https://cses.fi/problemset/task/1728) —
> paraphrased. Submit at the link above. Tested program:
> `code/ch15_advanced_techniques/p15_9_inversion_probability.cpp`.

**Definition.** Each x<sub>i</sub> is chosen independently and
uniformly from [1, r<sub>i</sub>]. An INVERSION is a pair of positions
a < b with x<sub>a</sub> > x<sub>b</sub>. What is the EXPECTED NUMBER
of inversions? Six decimals.

**Input.** Line 1: n. Line 2: the n values r<sub>i</sub>.
**Output.** The expectation. **Constraints.** 1 ≤ n ≤ 100;
1 ≤ r<sub>i</sub> ≤ 100.

**Example** (official).
```
Input:            Output:
3                 1.057143
5 2 7
```

**Solution.** Tool 1, linearity, over the C(n, 2) position pairs:
E[inversions] = Σ<sub>a<b</sub> P(x<sub>a</sub> > x<sub>b</sub>), and
each pair probability is a two-range count:

> P(x<sub>a</sub> > x<sub>b</sub>) = #{(u, v) : u ≤ r<sub>a</sub>, v ≤
> r<sub>b</sub>, u > v} / (r<sub>a</sub> · r<sub>b</sub>) =
> Σ<sub>u=1</sub><sup>r_a</sup> min(u−1, r<sub>b</sub>) / (r<sub>a</sub>
> · r<sub>b</sub>).

O(n<sup>2</sup> · max r) ≤ 10<sup>6</sup>. The hand-check of the
official example, pair by pair: r = (5, 2, 7). Pair (1,2): u > v with
u ≤ 5, v ≤ 2 gives 0+1+2+2+2 = 7 ways out of 10 → 7/10. Pair (1,3):
Σ min(u−1, 7) for u = 1..5 = 0+1+2+3+4 = 10 out of 35 → 2/7. Pair
(2,3): Σ min(u−1, 7) for u = 1..2 = 0+1 = 1 out of 14 → 1/14. Total
7/10 + 2/7 + 1/14 = 49/70 + 20/70 + 5/70 = 74/70 = 37/35 =
1.057142857... → 1.057143 ✓.

**Pitfall.** The misconception that kills this problem: "linearity of
expectation requires independence." It does NOT — linearity holds for
EVERY random variables, dependent or not (that is §15.4.1 tool 1, and
the pairs here are very much dependent: x<sub>a</sub> appears in n−1
pairs). What independence buys is only the PRODUCT step of §15.4.4 —
a different tool for a different move. The second trap is the
definition itself: an inversion is a pair of POSITIONS a < b with
x<sub>a</sub> > x<sub>b</sub> — the comparison is on VALUES, the order
on positions. Counting value-pairs instead of position-pairs answers
a different (and here, wrong) question. The committed harness
brute-forces every instance with n ≤ 3 by enumerating ALL arrays
(itertools.product over the ranges) and counting inversions the dumb
way, and checks the linearity formula with exact Fractions on every
instance — the definition verified against itself, the formula
verified against the definition.

### 15.5.2 OP 15.4 — Permutations by inversion count 🟡 (the insertion DP)

> Original problem for this book. Tested program:
> `code/ch15_advanced_techniques/op15_4_mahonian.cpp`.

**Definition.** Count the permutations of 1..n with EXACTLY k
inversions, modulo 10<sup>9</sup>+7. 1 ≤ n ≤ 500,
0 ≤ k ≤ n(n−1)/2. (These counts are the MAHONIAN numbers — the
coefficients of the q-factorial [n]<sub>q</sub>! = ∏<sub>i=1</sub><sup>
n</sup> (1 + q + ... + q<sup>i−1</sup>), which sums to n! at q = 1.)

**Input.** One line: n and k. **Output.** The count mod 10<sup>9</sup>+7.

**Example.** (committed fixture, oracle-verified)
```
Input:            Output:
4 2               5
```

**Solution.** Tool 2 of this section's intro: build the permutation
one element at a time, inserting the CURRENT MAXIMUM. If dp<sub>i−1</sub>[j]
counts permutations of {1..i−1} with j inversions, then inserting i
into such a permutation places it after 0, 1, ..., i−1 elements —
each placement adds exactly that many NEW inversions (the new maximum
inverts with everything before it):

> dp<sub>i</sub>[j] = dp<sub>i−1</sub>[j] + dp<sub>i−1</sub>[j−1] + ...
> + dp<sub>i−1</sub>[j−i+1],

a sliding window of width i over the previous row. The committed
program keeps one window sum (add dp[j], subtract dp[j−i]), so the
whole DP is O(n · K) with K = n(n−1)/2 ≤ 124,750 — one modular
add/subtract per cell, ~2·10<sup>7</sup> operations at n = 500, run
in ~0.05 s. Rows for small n (the n = 4 row's k = 2 entry is pinned by
the demo fixture above; every random Mahonian fixture — n ≤ 7 — is
brute-force verified entry by entry):

```
n=3:  1 2 2 1     (sum 6 = 3!)
n=4:  1 3 5 6 5 3 1   (sum 24 = 4!)
```

The row-sum identity Σ<sub>k</sub> dp[n][k] = n! is the structural
check the oracle gives for free: `tests/oracles.py: mahonian_brute`
enumerates all n! permutations for n ≤ 8 and counts inversions the
O(n<sup>2</sup>) way — every fixture value is a verified permutation
count, and the sums above are the permutation totals.

**Pitfall.** The window width is the number of places the new maximum
can land in (i at the committed program's step i — it adds 0..i−1
inversions) — off by one and the rows stop summing to n! (the n = 4
row would sum to something else than 24, and the k = 2 entry would
change). Second: k can exceed
n(n−1)/2 (the maximum inversions, the reverse permutation) — the
committed program guards that case with an explicit 0; the statement
bounds k, but the guard is part of the contract and the stress suite
probes it (k = max+1 must print 0). Third: the modulus — counts reach
~10<sup>148</sup> at n = 500 without it; every add/subtract reduces,
and the negative-window case (`if (nd[j] < 0) nd[j] += MOD`) is where
unsigned underflow would otherwise hide.

---

## 15.6 CDQ: divide, conquer, and count 🔴

### 15.6.1 The shape: count the cross pairs

Some counting problems are not about one array element at a time but
about RELATIONS between elements — and the relation only exists across
a divide. The canonical instance is 3D dominance: given points in
space, count the pairs where one point is ≥ the other in every
coordinate. Brute force is O(n²) — at n = 2·10⁵ that is 4·10¹⁰
pairs, an order of magnitude past any contest limit — for an answer
that fits in a `long long`. The
technique that closes the gap is **CDQ divide & conquer** (offline
divide & conquer), and its shape is the merge sort's shape with one
extra job:

> **Divide. Solve both halves. Then count the pairs that SPAN the two
> halves — and only those.**

Why "only those" is enough: every pair of elements is separated by
exactly one recursion level (the level where the two elements first
land in different halves), so a cross-count at every level counts
every pair exactly once. The art is in the cross-count — and the first
move is almost always to **sort by one coordinate**, which turns the
3D relation into a 2D one on a sequence:

- Sort the points by x. With all x distinct (as this problem
  guarantees), "i before j in the sorted order" IS "x_i < x_j" — the
  x-coordinate of the relation is now free, for the price of one sort.
- What remains is 2D: count pairs i before j with y_i ≤ y_j and
  z_i ≤ z_j.
- Divide the sorted sequence in half. Recurse on both halves — and
  keep each half **sorted by y** on the way out (the merge-sort
  invariant). Now a cross pair (i left, j right) is found by a
  two-pointer sweep over y: add every left-half point with
  y_i ≤ y_j into a Fenwick tree indexed by z-rank, and query the tree
  for "how many added points have z ≤ z_j". Each query is O(log n),
  each point is added once per level — O(n log² n) total.

The Fenwick tree is Chapter 6 §6.5's, unchanged; what is new is that
it is fed by a divide-and-conquer sweep instead of a point-update
stream, and — the implementation crux — that it must be **clean at
every recursion level**: the cross-count undoes exactly the adds it
made (the committed program keeps an `added` list of z-ranks and
subtracts them after the sweep). A leaked add double-counts the pair
at every ancestor level.

### 15.6.2 OP 15.2 — CDQ 3D dominance counting 🔴

> Original problem for this book. Tested program:
> `code/ch15_advanced_techniques/op15_2_cdq_3d.cpp`.

**Definition.** n points in 3D, ALL X COORDINATES DISTINCT. Count the
unordered pairs {i, j} such that one point dominates the other in all
three coordinates (x_i ≤ x_j and y_i ≤ y_j and z_i ≤ z_j, or the
reverse). With distinct x, a pair is counted iff the point with the
smaller x has y and z ≤ the other's.

**Input.** Line 1: n. Then n lines "x y z". **Output.** The number of
dominated pairs. **Constraints.** 1 ≤ n ≤ 2·10⁵; 1 ≤ x, y, z ≤
10⁹; all x distinct.

**Example.** (committed fixture, oracle-verified)
```
Input:            Output:
3                 2
1 1 1
2 2 2
3 1 3
```
Hand-check, pair by pair: {(1,1,1), (2,2,2)} — 1≤2, 1≤2, 1≤2 ✓
dominates. {(1,1,1), (3,1,3)} — y: 1≤1 ✓, z: 1≤3 ✓, dominates.
{(2,2,2), (3,1,3)} — y: 2 > 1 ✗. Two pairs ✓.

**Solution.** §15.6.1 verbatim, in three moves:

1. **Sort by x** (the problem guarantees distinct x, so the order is
   total), and **compress z** — sort + unique + `lower_bound` gives
   each point a 1-based z-RANK (Chapter 10 §10.7's move): the
   coordinates reach 10⁹, a Fenwick tree cannot be indexed by them
   directly, ranks can.
2. **Divide and recurse** on the x-sorted order; each half comes out
   sorted by y.
3. **Cross-count** with the two-pointer sweep into a Fenwick tree over
   z-ranks, undoing the adds afterwards; merge the halves through a
   scratch buffer.

O(n log² n); the committed program answers n = 2·10⁵ in ~0.13 s (the
timing run), against 4·10¹⁰ operations for the pairwise brute force —
the ratio between "a contest second" and "a coffee".

Two implementation details are load-bearing, and both are this
program's actual development history:

- **The z-rank travels with the point.** It is a FIELD of the point
  struct (`int zr`), not a side array indexed by position. The first
  version kept the ranks in a position-indexed side array; the
  merge-sort that reorders points left the ranks behind in the old
  slots, and the cross-count read stale z-ranks — the fixture suite
  caught it on a random instance. Derived data that must follow a
  reorder travels with the element, or is recomputed after.
- **The merge goes through a scratch buffer, then copies back.** The
  committed code's own comment: "an in-place index permutation would
  alias" — permuting through an index array while reading from the
  same array is the classic merge aliasing trap; the two-array merge
  (fill `scratch`, copy back) is the honest version.

The oracle is `tests/oracles.py: cdq_brute` — O(n²) pairwise
dominance, sharing no code with the sweep; random fixtures (n ≤ 40)
and the stress suite (seed 353535) check the sweep against it.

**Pitfall.** The cross-count's inequality is ≤, not <: only x is
guaranteed distinct — y and z can tie, and a tied pair still
dominates. The BIT must be clean per level (undo every add — the
`added` list is not optional cleanup, it is part of the algorithm).
And the recursion must leave BOTH halves y-sorted before the sweep
runs: the two-pointer is only correct under the merge-sort invariant.
Break the invariant (merge by z instead of y, say) and the cross-count
reads the sweep out of order — the four random fixtures g0..g3 all
report mismatches while the 3-point demo survives by luck (§15.10
drill 6), which is the cheapest way to learn what the invariant is for.

> The same "divide, solve both halves, count cross" shape powers the
> CDQ-style DP optimizations: there the cross term is a DP transition
> instead of a count, and the Fenwick tree feeds a min/max instead of
> a tally. The skeleton above is the skeleton of both.

---

## 15.7 Numerical methods: search on the reals 🟡

### 15.7.1 Reference component: ref_numerical

Binary search is Chapter 5's tool — "the predicate is monotone, so the
answer is somewhere in the interval" — and §15.7's OP runs it on the
reals. But the reals bring two new disciplines, and the chapter's
reference component exists to pin them before any problem uses them.
`code/ch15_advanced_techniques/ref_numerical.cpp` demonstrates three
shapes, each with a closed-form answer, and prints the FOUND POINT and
the VALUE (both pinned by the fixture):

```
root 4.569780
min 2.000000 3.000000
max 1.000000 0.367879
```

- **root** — a strictly increasing f: x³ + x = 100 on [0, 100], found
  by plain bisection (f(mid) < 0 → lo = mid, else hi = mid). The exact
  root is 4.569780...; the fixture's expected output is computed
  independently by Newton's method (`tests/oracles.py:
  ref_num_expected`).
- **min** — a strictly convex f: x² − 4x + 7 on [0, 10], found by
  ternary search; the minimum is 3 at x = 2 exactly.
- **max** — a strictly unimodal f: x·e^(−x) on [0, 10], found by
  ternary search; the maximum is 1/e ≈ 0.367879 at x = 1 exactly.

The three disciplines the component exists to teach:

1. **Fixed iteration counts, not epsilon-tuned loops.** Every loop in
   the component runs exactly 200 iterations — the interval halves
   (or third-shrinks) 200 times, which drives any initial interval far
   below double precision at any scale. `while (hi - lo > eps)` is the
   tempting alternative and the wrong one: it makes the iteration count
   a function of the interval's SCALE, and on a plateau it can spin
   forever. The count is a constant you chose once; the precision is
   a theorem (2⁻²⁰⁰ of the initial interval).
2. **Ternary search needs STRICT unimodality.** A flat stretch breaks
   it: m1 and m2 compare equal, and the interval shrinks toward the
   wrong end. The component's functions are strictly convex / strictly
   unimodal on their intervals BY CONSTRUCTION — when your problem's
   function has plateaus, ternary search is the wrong tool and you need
   the structure behind the plateau instead.
3. **The branch direction IS the objective.** For the minimum,
   `f(m1) < f(m2)` sends the peak-side away (`hi = m2`); for the
   maximum it inverts (`f(m1) > f(m2)` → `hi = m2` — "the peak cannot
   be right of m2"). The component's first version swapped these
   branches — minimization logic on a maximization problem — and
   converged to the RIGHT endpoint (x = 10, f ≈ 0.000454) instead of
   the peak (x = 1, f = 1/e). The fixture caught it instantly, which
   is why the fixture pins the point AND the value: either alone could
   look plausible. (§15.9.2.)

### 15.7.2 OP 15.7 — Binary search on the reals: paint the fence 🟡

> Original problem for this book. Tested program:
> `code/ch15_advanced_techniques/op15_7_fence_paint.cpp`.

**Definition.** n planks with integer heights h_i stand in a row. You
have k units of paint (integer units); one unit raises any plank by
exactly 1, and the paint may be split so that the FINAL heights are
real numbers — the only budget is the TOTAL added, at most k. Maximize
the MINIMUM final height. Print it rounded to six decimal places.

**Input.** Line 1: n and k. Line 2: the n heights. **Output.** The
maximum achievable minimum height, six decimals. **Constraints.**
1 ≤ n ≤ 2·10⁵; 0 ≤ k ≤ 10⁹; 1 ≤ h_i ≤ 10⁹.

**Example.** (committed fixture, oracle-verified)
```
Input:            Output:
4 5               3.666667
1 2 3 10
```
Hand-check: raise the three short planks to 11/3 — the cost is
(11/3 − 1) + (11/3 − 2) + (11/3 − 3) = 11 − 6 = 5 = k exactly, and
11/3 = 3.666666... → 3.666667 ✓. The fourth plank (10) is already
above; the exact optimum is the rational 11/3, which the oracle
confirms (§15.7.2's oracle below).

**Solution.** The answer is a REAL number, so the search runs on the
reals. The predicate is the paint bill:

> cost(t) = Σ<sub>i</sub> max(0, t − h_i) — the units needed to raise
> every plank to height t.

cost is monotone non-decreasing in t (every term is), so feasibility
"cost(t) ≤ k" is a prefix of the real line: feasible up to some t*,
infeasible above. That is Chapter 5's predicate monotonicity, unchanged
— what changes is the domain. Bisect [0, max_h + k] for 100 iterations
(the interval shrinks by 2¹⁰⁰, far below the 1e-6 output precision —
the same fixed-count discipline as §15.7.1); the answer is `lo`, the
FEASIBLE side, printed with `%.6f`. O(n · 100) ≈ 2·10⁷ long-double
adds at the maximum; the committed program runs n = 2·10⁵ in ~0.02 s.

Two arithmetic decisions, both documented in the program:

- **The interval bound.** For any t > max_h + k, the tallest plank
  alone forces cost(t) ≥ t − max_h > k — infeasible. So t* ≤ max_h +
  k: a two-line proof, scale-safe (the bound is ≤ 2·10⁹), and it needs
  no insight into the instance.
- **The accumulator is `long double`.** The cost sum reaches
  n · 2·10⁹ = 4·10¹⁴ — beyond int32 by five orders of magnitude, and
  in `double` the per-add rounding at that scale carries ~0.04
  absolute error on the cost, enough to flip a near-tie predicate at
  the 6th decimal; `long double` carries ~1e-5. (The program's header
  budgets these numbers before the loop is written — Chapter 14
  §14.5.1's discipline, now in reals.)

**The oracle is exact, and that is the point.** The optimum is a
rational with denominator ≤ n: on the segment where exactly j planks
lie below t, cost(t) = j·t − P_j (P_j = the sum of the j smallest
heights), so t* = (k + P_j)/j for the UNIQUE j whose segment contains
t*. `tests/oracles.py: fence_exact` enumerates those n candidates with
`Fraction`s, asserts exactly one is in its segment, and returns it —
the stress suite compares the binary search against it to 1e-6 on
random instances (n ≤ 8 there; the search does not care about n).

**Why binary search when an exact rational exists?** Because the
predicate formulation is the GENERAL tool: it needs no structural
insight about the answer, only monotonicity of the bill — and it runs
at n = 2·10⁵ in 0.02 s. The exact rational is the witness; the search
is the answer. (§15.8 turns this into a habit; Chapter 16 flips it:
when the INPUTS are integers, prefer exact arithmetic all the way down
— the which-world decision is a Chapter 15/16 joint.)

**Pitfall.** Print `lo`, not `hi` and not `mid` of the last step —
`lo` is the side PROVEN feasible, and at six decimals the feasible
side is the one that cannot round up past the answer. Never tune an
epsilon (`while (hi - lo > 1e-9)`): the fixed 100-iteration count is
scale-independent and plateau-proof; an epsilon loop is tuned to the
interval you happened to test. And keep the cost sum out of `int` /
`double` territory as above — 4·10¹⁴ is the kind of number that
compiles cleanly and lies quietly.

---

## 15.8 The meeting-point strategy: knowing WHEN a hard topic is needed

Every section of this chapter was opened by a problem that forced it —
and every section could ALSO have been opened by a problem that did not
need it. The digit DP solves a quadrillion-wide range; it also solves
`0 11` in two candidates. The Sprague–Grundy engine decides Wythoff's
game by mex recursion; it also decides Nim by one XOR. The strategy
that keeps the hard tools from becoming the reflex is the chapter's own
meta-skill, promised by Chapter 14 §14.12 and generalized there from
its own habit: **know WHEN a hard topic is actually needed.** Chapter
14's closing names the pattern in one sentence — "the
strong-connectivity DECISION (§14.1.5) needed no components at all,
because the cheap question got the cheap answer" — and this chapter
lived the same sentence ten times over.

The decision ladder, assembled from this chapter's own problems:

1. **Read the constraints as the tool selector — they are the problem
   telling you which mistakes are fatal.** A range of 10<sup>18</sup>
   numbers cannot be looped: the digit DP is not an optimization, it
   is the only honest answer (§15.3). n = 2·10⁵ dominance pairs cannot
   be enumerated: 4·10¹⁰ is a coffee, not a solution (§15.6). But n ≤
   40 CAN be brute-forced — and then the brute force is not a lesser
   solution, it is the ORACLE (§15.6.2): the same constraints that
   would forbid the search at scale are what license it as the witness.
   The selector runs both ways.
2. **Try the cheap invariant first, and let it die in public.** XOR
   decided Nim (§15.1.5) in one line. Parity decided Another Game
   (§15.2.3) in one scan — after XOR had its head handed to it on
   `(1, 1)`, which is exactly what cheap invariants are for: they are
   fast to try AND fast to kill. The hunt's order matters: the
   cheap guess is not beneath the hard tool; it is the filter that
   tells you whether you need the tool at all.
3. **A memorized rule earns its license by derivation.** "Nim II is
   mod 4" is true because g(x) = x mod 4 for the move set {1, 2, 3} —
   and the {1, 3, 4} row in §15.1.3 has NO small period, so the mod
   reflex applied blind is wrong on the spot. Run OP 15.1 on both move
   sets and watch the period appear (or not); the derivation is the
   license, and the license is what lets you use the cheap answer with
   a straight face.
4. **When the cheap invariant dies, hunt with brute force, then prove
   before coding.** The meeting point of the hunt is a specific,
   checkable moment: the candidate rule and the brute-force table agree
   on EVERY small instance. That agreement is the signal to stop
   hunting and start the two-line proof — and the proof is part of the
   hunt, not a formality after it. "Any odd heap" without its
   induction is a conjecture the fixtures happen to cover (§15.2.3's
   pitfall); the pattern WITH the proof is what you may code.
5. **Small unstructured spaces get the lazy tool, not the closed
   form.** Wythoff's game on 301 × 301 positions needs no number
   theory: memoized mex recursion, ~0.02 s (§15.2.5). The Beatty
   description of the zero positions is the ORACLE's job — two
   witnesses, one table — not the solution's. Reach for the closed form
   when the space is too big to memoize; otherwise the lazy computation
   IS the smart computation.
6. **Exact arithmetic and tolerance arithmetic are different worlds;
   the problem picks the world.** Paint the fence has an exact rational
   answer with denominator ≤ n — and the binary search is still the
   right solution, because the monotone-bill predicate is the general
   tool and the exact rational is the witness (§15.7.2). Geometry is
   the mirror image: when the inputs are integers, Chapter 16's rule is
   to never see a float at all. Knowing which world a problem lives in
   is the first decision, before any algorithm — and it is the decision
   Chapter 15/16 share (§15.11).

The meeting point is also a TEAM decision, which is why this book keeps
returning to it: someone must be the one who says "I have the pattern —
now prove it", someone must own the oracle that witnesses the proof,
and someone must refuse to let the team code a conjecture. Chapter 16
§16.11 made that call explicit for geometry (the writer plus the
edge-case-list builder); Chapter 17 makes it the whole chapter. The
strategy above is the individual half of that skill; the team half is
who gets to declare the meeting point reached.

---

## 15.9 Chapter pitfalls checklist

The chapter's bugs and traps, in the order they will bite you — the
first four are this chapter's actual development bugs, each caught by
a different layer of the harness: the first three by fixtures (one of
them on the first random instance the suite ran), the fourth by the
stress suite ALONE — the one bug no fixture had thought to write, which
is the whole reason the stress suite exists. Items 5–13 are classic
traps, flagged as such and anchored to the section where the chapter
defuses them.

1. **The clear that clears nothing** (§15.1.3, ref_sg's actual bug).
   The subtraction loop reset its mex-mark array with
   `for (int v : seen) v = 0;` — a range-for over a vector iterates
   COPIES, so the array was never cleared. Marks accumulated every
   value ever seen; the {1,2,3} row froze at `0 1 2 3 4 5 5 5 5 5 5 5
   5` instead of x mod 4. The fixture diff screamed on the first row.
   Lesson: `for (int v : seen)` assigns to a copy; use `std::fill`,
   `seen.assign(...)`, or `for (int& v : seen)` — and when a "reset"
   is silent, verify the reset.
2. **The branch direction IS the objective** (§15.7.1, ref_numerical's
   actual bug). The ternary-search-for-max applied the minimization
   branches (`f1 > f2` → `lo = m1`) and converged to the RIGHT
   endpoint — x = 10, f ≈ 0.000454 — instead of the peak x = 1,
   f = 1/e ≈ 0.367879. The fixture caught it because the fixture pins
   the point AND the value. Lesson: write numerical searches against
   functions whose optimum is interior and closed-form, print both
   point and value, and remember that swapping two branches turns a
   max into a min with no compiler warning.
3. **Side arrays left behind by the reorder** (§15.6.2, op15_2's
   actual bug). The z-compression ranks lived in a side array indexed
   by POSITION; the merge-sort that reorders points left the ranks
   behind in the old slots, and the cross-count read stale ranks. The
   fixture suite caught it on a random instance. The fix is
   structural: the rank is a FIELD of the point struct — derived data
   that must follow a reorder travels with the element, or is
   recomputed after. Same family: the merge goes through a scratch
   buffer because "an in-place index permutation would alias".
4. **The mark array that never forgets** (§15.2.5, op15_6's actual
   bug). One global mark array shared by every `grundy()` call, never
   cleared between states: marks leaked. Every state that can move to
   (0, 0) marks `seen[0]`, and such states are everywhere in the tree —
   so once the first ran, every later scan skipped that phantom 0 and
   `(14, 23)`, a Wythoff cold position, was reported as a first-player
   win. Only the stress suite caught it; the committed cold fixture
   now pins the position. The rule is structural: **a mark array is
   safe exactly when nothing you call can mutate it between a state's
   marks and its scan** — iterative scans (p15_4, op15_1) yes;
   recursion over a shared array (op15_6's first version) no.
5. **Numbering conventions carry rules across silently** (§15.2.1).
   The staircase game's classical statement numbers stairs 0..n with
   stair 0 dead ("XOR the ODD-indexed stairs"); CSES numbers them 1..n
   with stair 1 dead (the decisive stairs are the EVEN 1-based ones).
   Importing the memorized rule without re-deriving it XORs the dead
   stair. The discriminating example is `[0, 1]` — two stairs, one
   ball: first wins by force, and the two rules disagree on the spot.
   Never carry a rule across a change of numbering without a position
   that discriminates.
6. **The started flag, the tight memo, and f(−1)** (§15.3.2). Digit
   DPs bleed in three places: padding zeros counted as digits (the
   started flag exists to prevent exactly this); the tight path
   memoized as if it were a free state (it is one chain — the committed
   code skips it); and f(a−1) at a = 0 walking into a −1-digit number
   (f(−1) = 0 by definition). The committed edge fixtures (`0 0` → 1,
   `0 10` → 11, `100 100` → 0) pin all three.
7. **The memorized rule without the derivation license** (§15.1.6).
   "Nim II is mod 4" is a theorem about the move set {1, 2, 3}, not a
   property of Nim: the {1, 3, 4} row has no small period, and a "mod
   something" reflex applied there is wrong on the spot. Derive the
   values (OP 15.1 is the derivation machine), find the period, and
   know WHY it exists — then the cheap rule is licensed.
8. **The pattern without the proof** (§15.2.3). "First wins iff any
   heap is odd" is a two-line induction; without it you are
   memorizing a conjecture the fixtures happen to cover. And write
   down the position that kills your FIRST guess — `(1, 1)` vs XOR —
   because it is the fixture the judge will never send you and your
   memory will not keep.
9. **Linearity does not require independence; the product does**
   (§15.4.1, §15.5.1). The misconception kills Inversion Probability
   from both directions: students who think linearity needs
   independence under-use it (the pairs are dependent and it still
   works), and students who conflate the two over-use it — summing
   per-robot hit probabilities instead of multiplying complements
   answers the expected NUMBER OF HITS, a different question that
   agrees only in the tiny-probability limit (§15.4.4). Two tools, two
   licenses: indicators for linearity, independence for products.
10. **The tail-sum index shift** (§15.4.3). P(M ≥ v) = 1 − ((v−1)/k)<sup>
    n</sup> — "below v" means ≤ v−1, so the sum's index runs 0..k−1,
    NOT 1..k. The off-by-one shifts the answer by exactly 1: the
    official 22/9 becomes 13/9, and the fixture diff reports it. When
    a formula's boundary terms are the whole derivation, pin the
    boundary with a degenerate fixture (the committed `5 1` → 1.000000
    and `1 5` → 3.000000 do exactly that).
11. **The window width is the insertion span** (§15.5.2). The Mahonian
    row DP slides a window of width i over the previous row at step i
    (the new maximum adds 0..i−1 inversions). Off by one and the rows
    stop summing to n! — the n = 4 row would sum to something else
    than 24. The row-sum identity is the free structural check: make
    the oracle assert it, and the window bug cannot hide.
12. **Real-number search discipline** (§15.7). Fixed iteration counts,
    not epsilon-tuned loops (the count is scale-independent; `while
    (hi - lo > eps)` is tuned to the interval you happened to test and
    can spin on plateaus). Ternary search needs STRICT unimodality —
    a flat stretch shrinks the interval toward the wrong end. Budget
    the accumulator before the loop: a cost sum reaching 4·10¹⁴ wants
    `long double`, and `double`'s ~0.04 absolute error at that scale
    can flip a near-tie predicate. Print the FEASIBLE side (`lo`), the
    side proven to satisfy the predicate.
13. **Counting conventions: state them, then pin them** (§15.3.2,
    §15.3.3). Does 0 count? For Counting Numbers it counts by vacuous
    truth (one digit, no adjacent pair); for multiples of 11 it
    counts by arithmetic (0 = 11·0). Both statements leave it open;
    the committed fixtures pin both conventions, and the prose says so
    — because a judge that disagrees is a one-line fix ONLY IF you
    knew which line. An unpinned convention is an undocumented API.

---

## 15.10 Practice: drills and extensions

Every drill below is checkable against the harness in
`code/ch15_advanced_techniques/` — run `./run_tests.sh` first to see
the 224-check baseline you are modifying (112 fixtures, plain +
ASan/UBSan; two stress scripts — cited seed 151515 and OP seed 353535,
100 instances each — covering all 17 answer-producing programs; the
two reference components are fixture-tested against expected outputs
computed independently in `tests/oracles.py` (`ref_sg_expected`,
`ref_num_expected`)).

### Real problems (cited)

All ten have complete solutions and official-example fixtures in
`code/ch15_advanced_techniques/` — the sequence below is the chapter.

| # | Problem | Source | Tag | Chapter section |
|---|---|---|---|---|
| P15.1 | [Nim Game I](https://cses.fi/problemset/task/1730) | CSES 1730 | 🟢 | §15.1.5 |
| P15.2 | [Nim Game II](https://cses.fi/problemset/task/1098) | CSES 1098 | 🟡 | §15.1.6 |
| P15.3 | [Stair Game](https://cses.fi/problemset/task/1099) | CSES 1099 | 🔴 | §15.2.1 |
| P15.4 | [Stick Game](https://cses.fi/problemset/task/1729) | CSES 1729 | 🟡 | §15.2.2 |
| P15.5 | [Another Game](https://cses.fi/problemset/task/2208) | CSES 2208 | 🟢 | §15.2.3 |
| P15.6 | [Counting Numbers](https://cses.fi/problemset/task/2220) | CSES 2220 | 🔴 | §15.3.2 |
| P15.7 | [Dice Probability](https://cses.fi/problemset/task/1725) | CSES 1725 | 🟢 | §15.4.2 |
| P15.8 | [Candy Lottery](https://cses.fi/problemset/task/1727) | CSES 1727 | 🟡 | §15.4.3 |
| P15.9 | [Inversion Probability](https://cses.fi/problemset/task/1728) | CSES 1728 | 🟡 | §15.5.1 |
| P15.10 | [Moving Robots](https://cses.fi/problemset/task/1726) | CSES 1726 | 🔴 | §15.4.4 |

### Original problems (written for this book)

The seven OPs are fully implemented, fixture-tested, and stress-tested
in the harness — each one below already has its answer committed next
to it:

| # | Problem | Tag | Chapter section |
|---|---|---|---|
| OP 15.1 | Grundy sequence of a subtraction game | 🟢 | §15.2.4 |
| OP 15.2 | CDQ divide & conquer: 3D dominance counting | 🔴 | §15.6.2 |
| OP 15.3 | Digit DP with a modulus state: multiples of 11 | 🟡 | §15.3.3 |
| OP 15.4 | Permutations by inversion count (Mahonian) | 🟡 | §15.5.2 |
| OP 15.5 | Expected flips until k consecutive heads | 🟡 | §15.4.5 |
| OP 15.6 | Wythoff's game: who wins? | 🔴 | §15.2.5 |
| OP 15.7 | Binary search on the reals: paint the fence | 🟡 | §15.7.2 |

### Drills

1. **Reproduce the clear that clears nothing.** In `ref_sg.cpp`,
   replace the `std::fill` that resets the mex-mark vector with
   `for (int v : seen) v = 0;` — the by-value range-for. Predict
   before running: the {1,2,3} row freezes at `0 1 2 3 4 5 5 5 5 5 5
   5 5` (the marks accumulate, the mex scan runs out of unmarked
   slots and reports the vector's size), and the `ref_sg_demo` fixture
   fails. Restore the fill; watch the row go back to x mod 4. Lesson:
   a range-for over a vector iterates copies — a "reset" written that
   way is a silent no-op, and only a fixture that pins the FIRST row
   catches it.
2. **Reproduce the branch swap.** In `ref_numerical.cpp`, swap the two
   branches of `ternary_max` (`f1 > f2` → `lo = m1`, else `hi = m2`)
   — minimization logic on a maximization problem. Predict: the demo
   prints `max 10.000000 0.000454` (the right endpoint of [0, 10])
   instead of `max 1.000000 0.367879`, and the fixture fails. Restore;
   observe 1/e. Lesson: the branch direction IS the objective, and the
   fixture must pin the point AND the value — either alone could look
   plausible.
3. **Reproduce the mark array that never forgets.** In
   `op15_6_wythoff.cpp`, delete the per-state
   `std::vector<char> seen(a + 2 * b + 2, 0)` and point the three
   `seen[v] = 1` marks and the mex scan at ONE global
   `std::vector<char> g_seen(1024, 0)` declared outside `grundy()` —
   never cleared, marks accumulate across states. Feed it six queries:
   `6`, then `14 23`, `0 1`, `1 2`, `3 5`, `4 7`, `2 3`. The committed
   program prints `second`, `first`, `second`, `second`, `second`,
   `first`; the shared-array version prints `first` for ALL SIX — the
   three cold pairs ((14,23), (3,5), (4,7)) called wins, the winners
   untouched: a leaked mark can only grow the seen set, so the
   corruption flips cold to winning and never back. Restore; observe
   the committed verdicts. Lesson: a mark array is safe exactly when
   nothing you call can mutate it between a state's marks and its scan
   — iterative scans yes (p15_4, op15_1 use the same trick legally),
   recursion over a shared array no.
4. **The numbering trap, in your own hands.** Modify
   `p15_3_stair_game.cpp`'s XOR loop from `i % 2 == 0` to `i % 2 == 1`
   — the 0-based rule misread, XORing the ODD 1-based stairs. Run the
   official example and predict which test flips — then discover NONE
   do: committed and misread both print `first`, `second`, `first`
   (test 1 under the misread: stairs 1,3 → 0⊕1 = 1 ≠ 0, still
   `first`). The official example does not expose the misread — which
   is why §15.2.1 hand-builds the discriminating position. Feed it
   `1` then `2` then `0 1` (n = 2, stair 1 empty, stair 2 one ball):
   the committed program prints `first` (decisive stair 2 holds 1);
   the modified version prints `second` (dead stair 1 holds 0) — and
   the hand-play confirms the committed one: the first player moves
   the single ball down (`[1, 0]`), the opponent faces an empty stair
   2 and a dead stair 1, no move remains. Restore. Lesson: never carry
   a rule across a change of numbering without a position that kills
   the wrong reading — and a passing official example is not proof
   your reading is the right one.
5. **The tail-sum off-by-one.** In `p15_8_candy_lottery.cpp`, change
   the sum's index to run j = 1..k instead of j = 0..k−1. Predict: the
   official example prints `1.444444` (13/9 — the answer shifted by
   exactly 1) instead of `2.444444` (22/9), and the fixture fails.
   Restore. Then check the degenerate fixtures (`5 1` → 1.000000,
   `1 5` → 3.000000) against the broken version: the shift is exactly
   1 at BOTH ends — the off-by-one is a constant, which is why the
   boundary fixtures pin it. Lesson: when the boundary terms are the
   whole derivation, the degenerate fixtures are the derivation's
   audit.
6. **CDQ at scale, and the invariant made visible.** Generate an n =
   2·10⁵ instance (x = a shuffled permutation of 1..n so all x are
   distinct; y, z random in 1..10⁹) and time `op15_2_cdq_3d`: ~0.13 s.
   Then swap the merge to sort by z instead of y — the merge-sort
   invariant breaks — and run `./run_tests.sh`: all four random
   fixtures `op15_2_cdq_3d_g0..g3` report mismatches (95 vs 80, 29 vs
   35, 32 vs 26, 116 vs 95), while the 3-point demo still passes —
   which is exactly why the suite carries random instances beside the
   worked example. Restore; observe the counts return. Lesson: the
   y-sort invariant is not cleanup, it is the algorithm — the
   two-pointer cross-count is only correct under it. And the timing is
   §15.8's lesson in numbers: the O(n²) oracle that witnesses the
   sweep is a fine check at the stress range (n ≤ 60) and useless at
   n = 2·10⁵; the sweep is fast at both — the constraints chose.

**What to solve next.** The most valuable drill in this chapter is
still in-house: re-solve the four 🔴 problems (P15.3 Stair Game, P15.6
Counting Numbers, P15.10 Moving Robots, and OP 15.6 Wythoff) from
scratch, against the committed fixtures, without reading the solutions —
then modify one program per drill above and watch the harness tell you
the truth. The CSES problem set has one more impartial game left in
this chapter's toolkit, verified live against the problem set — and it
is the one game whose Grundy values have NO closed form you are allowed
to assume, which makes it the perfect place to practice §15.8's rule 5
(lazy computation over the lazy formula):

| Problem | Source | What it asks for |
|---|---|---|
| [Grundy's Game](https://cses.fi/problemset/task/2207) | CSES 2207 | a heap of n coins; a move splits ONE heap into two NONEMPTY heaps of DIFFERENT sizes; last move wins. t ≤ 10⁵, n ≤ 10⁶; example: 6 → first, 7 → second, 8 → first. The split rule is not a subtraction game and not a sum of independent components — the Grundy sequence must be computed (sieve-style, to 10⁶) and the answer is a table lookup, exactly the §15.2.5 pattern at scale |

---

## 15.11 Where this chapter leads

- **Chapter 16 is the mirror image — and the joint decision is the
  chapter pair's whole point.** This chapter tamed the reals: search on
  monotone predicates, ternary search on unimodal functions, floating-
  point answers CHECKED against exact rationals but computed in
  tolerance. Chapter 16 teaches the opposite reflex, which is more
  valuable in ICPC: when the inputs are integers, geometry should never
  see a floating-point number at all — every predicate made exact in
  64/128-bit arithmetic (§16.2's integer-first discipline). The
  connection is structural, as Chapter 16 §16.11 names it: rotating
  calipers is the discrete cousin of ternary search — both exploit
  unimodality. Knowing WHICH world a problem lives in — exact integers
  or tolerant reals — is the first decision, and it is a Chapter
  15/16 joint. Paint the fence (§15.7.2) is the microcosm: the exact
  rational exists, the search is the general tool, and the oracle is
  the witness that ties the two worlds together.
- **Chapter 8's state design is this chapter's grammar.** Every
  section here is one move of "put the right object into a state": the
  Grundy number (§15.1), the digit prefix with its tight/started flags
  (§15.3), the run length of the expectation DP (§15.4.5), the
  inversion count of the Mahonian row (§15.5.2), the rank fed to the
  Fenwick tree (§15.6). Nothing in this chapter needed a NEW DP
  discipline — only new states, which is Chapter 8's thesis executed
  on harder objects.
- **The engines were already committed.** CDQ is merge sort plus a
  Fenwick tree — Chapter 6 §6.5's tree, fed by a sweep instead of an
  update stream — plus coordinate compression, Chapter 10 §10.7's move.
  Binary search on the reals is Chapter 5's monotone-predicate
  thinking with a fixed iteration count. The chapter's tools are
  rearrangements of machinery the book already owns; that is the
  thesis in the harness: **every tool here is the same idea wearing a
  costume.**
- **What comes after, for hard contests.** Misère play (the endgame
  theory §15.1.1 excluded — for Nim the rule differs exactly when
  every heap has size ≤ 1, and for subtraction games the whole
  periodicity theory changes); CDQ-style DP optimization (the §15.6
  pointer: the cross term becomes a DP transition); and the game
  frontier itself — Grundy's Game (§15.10's sequel) is one split-rule
  game; the family of "compute the Grundy sequence by sieve, look up
  the answer" problems is a whole contest genre.

The takeaway is the one this book keeps repeating: name the object
before you write the loop — the Grundy number, the digit prefix, the
expectation, the rank, the interval — and the hard part collapses into
a standard computation. And when no hard topic is needed, the cheap
question gets the cheap answer; knowing which situation you are in is
the chapter's own meta-skill, and it is the one that survives every
tool in this book becoming obsolete.

*End of chapter. Code: `code/ch15_advanced_techniques/` — 19 programs
(2 reference components + 10 cited-problem solutions + 7 original
problems), 224/224 tests passing under `./run_tests.sh` (112 fixtures ×
plain `-O2` + ASan/UBSan), and 2 stress scripts × 100 instances
cross-checking every answer-producing program against oracles that
share no code with it — brute-force game-tree search for the games,
exact-rational arithmetic (`Fraction`) for the probabilities, naive
enumeration for the counting, O(n²) pairwise dominance for the CDQ
counter, and exact-Fraction candidate enumeration for the fence. Every
official example of every cited problem is a committed test fixture.*
