# Chapter 16 · Computational Geometry

> **Goal.** By the end of this chapter you will look at a problem that says
> *"does this segment cross that one," "how big is this polygon," "which
> points stick out the farthest," "how close do these get,"* or *"how many
> lattice points are inside"* and reach for the exact primitive — signed
> area, orientation test, monotone chain, calipers — with an arithmetic
> plan that cannot overflow and cannot lie. You will leave knowing the one
> discipline that separates a geometryAC from a geometryWA: **make every
> comparison exact whenever the inputs are integers.**

Geometry is the chapter where most teams bleed time — not because the
algorithms are exotic (every tool here fits on one page each), but because
the implementations are *fragile*. One forgotten `__int128`, one epsilon
where a sign decides the answer, one hull printed without its collinear
points, and a solution that was 90% right scores 0. Chapter 15 taught you
to tame real numbers with tolerance; this chapter teaches the opposite
reflex, which is far more valuable in ICPC: **when the input is integers,
geometry should never see a floating-point number at all.**

Everything here is organized around three questions you already know how
to ask (Chapters 1 and 3):

1. **What is being asked?** A side-of-a-line test? An area? A count of
   boundary points? The extreme points? The closest pair?
2. **What are the coordinates?** Integers ≤ 10⁹ in absolute value — the
   ICPC default — means every predicate can be made *exact* in 64-bit or
   128-bit integers. That single fact decides the whole arithmetic plan.
3. **What is n?** n ≤ 3000 permits an O(n²) double loop over every pair
   of segments; n ≤ 2·10⁵ forces sweeps, divide-and-conquer, and hulls.

**Code for this chapter** lives in `code/ch16_computational_geometry/`.
Every program is a complete, tested solution you can compile and run:

```bash
cd code/ch16_computational_geometry
./run_tests.sh        # compiles all 17 programs, runs 51 tests
```

The harness has two modes, exactly as in Chapter 7. Problems with a
**unique answer** (an area, a distance, a LEFT/RIGHT verdict) are tested by
exact diff against expected output derived from the official examples.
CSES 2195 (Convex Hull) accepts the hull points **in any order**, so it is
graded the way its official special judge is: a validity checker,
`tests/p16_6_convex_hull.check.py`, that recomputes the expected boundary
set with an independent Python monotone chain and verifies set equality.
Six stress tests in `stress_tests/` then cross-check every algorithm
against oracles that share no code with the solutions, 300 random instances
each: segment intersection vs a parametric `Fraction` solver; rotating
calipers vs an O(n²) brute force; both closest-pair algorithms vs each
other and vs brute force; the convex-hull set vs a supporting-segment
oracle and the strict hull vs direct polygon verification; Pick's theorem
vs brute-force lattice enumeration (plus a large-coordinate phase that
would overflow `long long` without `__int128`); and point-in-polygon vs a
half-plane oracle on convex polygons and an exact Fraction ray-caster on
star-shaped ones.

Difficulty tags: 🟢 easy · 🟡 medium · 🔴 hard.

**Every practice problem is inlined in this chapter.** Each "Problem P16.x"
block contains the full definition (paraphrased, with source attribution
and the original link so you can submit) and its solution, with the tested
reference program named beside it. You never need to leave the chapter to
read a problem or check an idea — and every solution is verified against
the judge's official example, not just eyeballed.

---

## 16.1 The decision table

| The question | Tool | Complexity | Section |
|---|---|---|---|
| Which side of a line is a point on? | cross product (orientation) | O(1) | §16.2–16.3 |
| Do two segments share a point? | orientation predicate + bounding box | O(1) | §16.3 |
| Where do two lines meet (if they do)? | parametric form / Cramer | O(1) | §16.3 |
| Area of a (simple) polygon? | shoelace formula | O(n) | §16.4 |
| Lattice points inside / on a lattice polygon? | Pick's theorem | O(n log C) | §16.4 |
| Is a query point inside a polygon? | boundary test + ray casting | O(n) per query | §16.4 |
| The extreme points of a point set? | Andrew's monotone chain | O(n log n) | §16.5 |
| Farthest pair (diameter) of a convex polygon? | rotating calipers | O(n) on the hull | §16.5 |
| Closest pair of points? | divide & conquer or sweep line | O(n log n) | §16.6 |
| How does a line meet a circle? | integer discriminant | O(1) | §16.7 |
| Sort points by angle around a pivot? | half-plane + cross-product comparator | O(n log n) | §16.8 |
| Count intersecting segment pairs, n ≤ 3000? | O(n²) orientation double loop | O(n²) | §16.8 |

The table is the chapter. If a statement matches a row, the rest is
implementation details you have seen before or can derive in five minutes.
Two rules sit above everything else:

**Rule 1 — integer inputs, integer arithmetic.** With coordinates up to
10⁹ in absolute value, every predicate this book uses is exactly
computable in `long long` or `__int128`. The moment you reach for `double`
on integer input, you are betting a correctness proof against floating-point
rounding — and geometry problems are *made* of bets that rounding will not
lose at exactly the wrong moment.

**Rule 2 — know your overflow budget before you write a line.** Section
16.2 has the exact numbers. The short version: differences of coordinates
reach 2·10⁹, single products reach 4·10¹⁸ (fits `long long`), and anything
that *sums* or *multiplies two such products* needs `__int128`.

## 16.2 Points, vectors, and the precision discipline 🟢

A point and a vector are the same two integers wearing different hats.
Subtracting two points gives a vector; adding a vector to a point moves it.
Everything in computational geometry is built from two products of that
vector arithmetic:

```cpp
struct P { long long x, y; };

// dot product:  <a, b> = ax*bx + ay*by      (a "projection" measure)
// cross product: a x b = ax*by - ay*bx      (a "signed area x2" measure)
```

The cross product is the workhorse. For vectors **a** and **b**:

- `a × b > 0` ⟺ **b** is *counter-clockwise* from **a** (angle in (0, π));
- `a × b < 0` ⟺ **b** is clockwise from **a**;
- `a × b = 0` ⟺ **a**, **b** are parallel (same or opposite direction).

And the interpretation that powers the whole chapter: for three points,
the cross product of two edge vectors is **twice the signed area of the
triangle** they form:

```
cross(o, a, b) = (a.x − o.x)·(b.y − o.y) − (a.y − o.y)·(b.x − o.x)
```

Positive means `b` lies to the **left** of the directed line `o → a`
(looking from o toward a), negative means to the right, zero means exactly
on the line. That one test — the *orientation predicate* — decides
side-of-line questions, hull convexity, segment intersection, and
point-in-polygon. It is one subtraction-heavy product, it is exact in
`long long` for coordinates up to 10⁹, and you should be able to write it
from memory with zero typos.

### 16.2.1 The overflow budget

Assume the ICPC-default constraints: integer coordinates with
|x|, |y| ≤ 10⁹. Then:

| Quantity | Bound | Fits in |
|---|---|---|
| Coordinate difference `dx = x1 − x2` | 2·10⁹ | `long long` |
| Single product `dx·dy` | 4·10¹⁸ | `long long` (max 9.22·10¹⁸) |
| Orientation predicate (difference of two products) | 8·10¹⁸ | `long long` |
| Squared distance `dx² + dy²` | 8·10¹⁸ | `long long` |
| Shoelace *term* `xi·yj − xj·yi` | 4·10¹⁸ | `long long` |
| Shoelace *partial sums* over n terms | up to n·4·10¹⁸ | **`__int128`** |
| Final `|2A|` of a polygon in the box | ≤ 8·10¹⁸ | `long long` |
| Pick boundary count B = Σ gcd(...) | ≤ n·2·10⁹ = 2·10¹⁴ | `long long` |
| Point-in-polygon numerator `num·dy` | 1.6·10²⁸ | **`__int128`** |
| Circle discriminant `|f|²·|d|²` | 6.4·10³⁷ | **`__int128`** (max 1.7·10³⁸) |

Read that table twice. The pattern: **single products of differences fit;
sums of products and products of products do not.** The shoelace formula
is the classic trap — each term fits `long long`, but a polygon with
10⁵ vertices can accumulate partial sums of 4·10²³ before the terms start
canceling, and the *final* value always fits: a simple polygon lives in
its bounding box, and |2A| ≤ 2 × bounding-box area = 2·(2·10⁹)² = 8·10¹⁸,
safely inside `long long`. The fix is one type: accumulate in `__int128`,
and you can never overflow. `__int128` has no stream operator, so either
print it digit by digit (see `polygon_area.cpp`) or cast to `long long`
*only after* a range argument proves the value fits — never blindly.

### 16.2.2 When (if ever) to use floating point

Epsilon comparisons — `if (fabs(v) < 1e-9)` — are where geometry solutions
go to die. The failure mode is not "answers are slightly off"; it is "the
sign flipped at a degeneracy, so the algorithm took the wrong branch."
A cross product that should be 0 computes to −1e-16, a hull vertex is not
popped, the hull self-intersects, and every later step inherits the lie.

The discipline, in order of preference:

1. **Integer input → integer predicate.** Orientation, on-segment,
   point-in-polygon, Pick, hulls, closest pair, line–circle counts: all of
   these have exact integer formulations, and every one of them appears
   later in this chapter with code.
2. **Real input → doubles, and accept the tolerance the problem gives.**
   If coordinates are real numbers with an answer tolerance of 10⁻⁶, use
   `double` everywhere and never test `== 0`; test `|v| < eps` with an eps
   chosen from the problem's precision, not from habit. Chapter 15's
   numerical-methods tools (ternary search, careful summation) live here.
3. **Never mix the two worlds inside one predicate.** The worst solutions
   compute an integer cross product, cast it to `double`, and compare it
   to `1e-9` — paying floating-point's unreliability while keeping none of
   its flexibility.

A useful contest heuristic: *if a comparison decides which branch the
algorithm takes, make it exact.* Comparisons that only order things for
output (sorting by angle for a report) can be inexact; comparisons that
gate the geometry cannot.

## 16.3 Lines and segments 🟡

### 16.3.1 The orientation predicate

Given a directed line through `p1 → p2` and a test point `p3`, one cross
product decides everything. The reference program `orientation.cpp` is the
whole idea in twelve lines of arithmetic:

```cpp
ll cr = (x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1);
// cr > 0  ->  p3 is LEFT of the line p1->p2
// cr < 0  ->  p3 is RIGHT
// cr == 0 ->  p3 is exactly ON the (infinite) line
```

By the overflow budget (§16.2.1), `|cr| ≤ 8·10¹⁸` fits `long long` — the
test is exact, no epsilon anywhere. Note what the test does *not* tell
you: `cr == 0` means "on the infinite line," not "on the segment."
Segment membership adds a bounding-box check, and only after collinearity
is established:

```cpp
// p is collinear with a-b (cross == 0 already known); inside the box?
bool on_seg(a, b, p) {
    return min(a.x, b.x) <= p.x && p.x <= max(a.x, b.x)
        && min(a.y, b.y) <= p.y && p.y <= max(a.y, b.y);
}
```

Both axes must pass the box test — a point can be inside the x-range and
above the y-range while still being on the line's extension, and a
one-axis box test is a classic wrong answer.

### 16.3.2 Segment intersection: the full case analysis

Do segments `a1a2` and `b1b2` share at least one point? The answer is a
theorem about four orientation tests. Let

```
d1 = cross(a1, a2, b1)    d2 = cross(a1, a2, b2)   // b-endpoints vs line a1->a2
d3 = cross(b1, b2, a1)    d4 = cross(b1, b2, a2)   // a-endpoints vs line b1->b2
```

**Proper crossing.** If `a1, a2` are on strictly opposite sides of line
`b1b2` *and* `b1, b2` are on strictly opposite sides of line `a1a2`, the
segments cross at exactly one interior point: `(d1 > 0 && d2 < 0) ||
(d1 < 0 && d2 > 0)` **and** the same for `(d3, d4)`. Both conditions are
needed — one straddle alone happens for segments whose *lines* cross
outside both segments.

**Everything else is degenerate**: at least one orientation is zero, meaning
some endpoint lies on the other segment's *line*. Then the only question
is whether it lies on the *segment* — the `on_seg` box test. Checking all
four endpoints covers shared endpoints (T-junctions), an endpoint landing
inside the other segment, and collinear overlap (both segments on one
line, sharing a stretch — in that case two of the four tests fire).
The complete predicate, from `segment_intersection.cpp`:

```cpp
bool intersects(a1, a2, b1, b2) {
    ll d1 = cross(a1, a2, b1), d2 = cross(a1, a2, b2);
    ll d3 = cross(b1, b2, a1), d4 = cross(b1, b2, a2);
    if (((d1 > 0 && d2 < 0) || (d1 < 0 && d2 > 0)) &&
        ((d3 > 0 && d4 < 0) || (d3 < 0 && d4 > 0)))
        return true;                                  // proper crossing
    if (d1 == 0 && on_seg(a1, a2, b1)) return true;   // endpoint touches
    if (d2 == 0 && on_seg(a1, a2, b2)) return true;
    if (d3 == 0 && on_seg(b1, b2, a1)) return true;
    if (d4 == 0 && on_seg(b1, b2, a2)) return true;
    return false;
}
```

Every case of the official example of CSES 2190 (below) is a fixture:
parallel disjoint, shared endpoint, two proper crossings, and collinear
overlap. The stress test (`stress_tests/stress_segments.py`) runs 300
batches of random small-integer segments — coordinates in [−6, 6], so
touching, T-junctions, overlaps and collinearity occur constantly —
against a completely different oracle: Cramer's rule in exact `Fraction`
arithmetic (the same algebra as §16.3.3, implemented independently in
the stress script). All 300 batches agree.

**Counting intersections at scale.** For n ≤ 3000 segments, calling this
predicate on all O(n²) pairs is ~4.5·10⁶ tests — instantaneous. The
Bentley–Ottmann sweep reports all k intersections in O((n + k) log n),
which matters only when n is large *and* k is small; at ICPC it is a
last-resort tool (§16.8, OP 16.8).

### 16.3.3 Where two lines meet (when they do)

Lines `a1 + t·(a2 − a1)` and `b1 + s·(b2 − b1)` meet when the 2×2 system
has a solution: with `r = a2 − a1`, `u = b2 − b1`, `w = b1 − a1`, the
determinant `det = r × u` decides — `det ≠ 0` means the lines cross at a
unique point (solve with Cramer; the parameters `t, s` are exact
rationals), `det = 0` means parallel (either disjoint or the same line,
distinguished by `r × w`). Contests rarely ask for the meeting point of
two *segments* as a coordinate — the orientation predicate above answers
"do they meet" far more often — but when a problem asks for the
intersection *point* of lines (or of a line and a circle's chord, §16.7),
this is the machinery, and exact rational arithmetic (`__int128` numerator
over `__int128` denominator, reduced by `gcd`) keeps it clean.

#### Problem P16.1 — Point Location Test 🟢

> Source: [CSES 2189](https://cses.fi/problemset/task/2189) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch16_computational_geometry/p16_1_point_location_test.cpp`.

**Definition.** For each test, you are given a directed line through two
distinct points p1 and p2, and a third point p3. Determine whether p3
lies to the left of the line (looking from p1 toward p2), to the right,
or exactly on it.

**Input.** First line: t ≤ 10⁵ tests. Each test: six integers
`x1 y1 x2 y2 x3 y3`.
**Output.** One line per test: `LEFT`, `RIGHT`, or `TOUCH`.
**Constraints.** |coordinates| ≤ 10⁹; p1 ≠ p2.

**Example** (official).
```
Input:            Output:
3                 LEFT
1 1 5 3 2 3       RIGHT
1 1 5 3 4 1       TOUCH
1 1 5 3 3 2
```

**Solution.** This problem *is* the orientation predicate (§16.3.1) —
one cross product per test, nothing else:

```cpp
ll cr = (x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1);
if (cr > 0) cout << "LEFT\n";
else if (cr < 0) cout << "RIGHT\n";
else cout << "TOUCH\n";
```

Two traps, both in the constraints. **Coordinates are up to 10⁹**, so
`cr` reaches 8·10¹⁸ — fine for `long long`, fatal for `int` (reading
coordinates into `int` overflows before you compute anything; the
official tests are built to punish it). And **p1 ≠ p2 is guaranteed**,
so the line is never degenerate — if it weren't, "left" would be
undefined and the problem would need a special case. O(t) total. The
second fixture (`_b`) feeds negative coordinates and a vertical line to
pin the sign conventions.

#### Problem P16.2 — Line Segment Intersection 🟡

> Source: [CSES 2190](https://cses.fi/problemset/task/2190) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch16_computational_geometry/p16_2_segment_intersection.cpp`.

**Definition.** For each test, two segments are given by their endpoints.
Determine whether they intersect — that is, share at least one point.

**Input.** First line: t ≤ 10⁵ tests. Each test: eight integers
`x1 y1 x2 y2 x3 y3 x4 y4` — segment (x1,y1)–(x2,y2), then segment
(x3,y3)–(x4,y4).
**Output.** One line per test: `YES` or `NO`.
**Constraints.** |coordinates| ≤ 10⁹; both segments non-degenerate.

**Example** (official).
```
Input:            Output:
5                 NO
1 1 5 3 1 2 4 3   YES
1 1 5 3 1 1 4 3   YES
1 1 5 3 2 3 4 1   YES
1 1 5 3 2 4 4 1   YES
1 1 5 3 3 2 7 4
```

**Solution.** The five official cases are the five cases of §16.3.2:
parallel disjoint (NO); a shared endpoint (YES); two proper crossings
(YES); and collinear overlap — the last segments (1,1)–(5,3) and
(3,2)–(7,4) lie on the same line x − 2y + 1 = 0, and their overlap is
the stretch from (3,2) to (5,3), so two endpoint-on-segment tests fire
(YES). The full predicate
is quoted in §16.3.2; the submitted solution is that function inside a
test loop. Note what the predicate deliberately does **not** do: it never
computes an intersection point, never divides, never risks a
division-by-zero on parallel lines. "Do they share a point?" is a
*sign pattern* question, and sign patterns are exact integers. O(t).
The second fixture (`_b`) adds collinear-disjoint (NO), a T-junction
where an endpoint lands strictly inside the other segment (YES), and a
proper crossing (YES) — the three cases a minimal implementation forgets.

---
## 16.4 Polygons: area, boundary, interior 🟡

A **simple polygon** is a closed chain of vertices p1 → p2 → … → pn → p1
where edges only meet at shared endpoints (no self-crossings). Two
orientation facts drive everything below. First, the chain has a
direction: walking the vertices, the interior is consistently on your
left (the chain is **counter-clockwise, CCW**) or consistently on your
right (**clockwise, CW**). Second, the total turning around a simple
polygon is exactly one full revolution — which is why the *signed* area
below is positive for CCW input and negative for CW, and why "same sign
for every turn" tests convexity.

### 16.4.1 The shoelace formula: signed area in O(n)

Split the polygon into triangles from the origin (yes, even if the origin
is outside — the signed pieces cancel correctly): each edge (pi, pi+1)
contributes twice the signed area of the triangle (0, pi, pi+1), which is
exactly the cross product `xi·y(i+1) − x(i+1)·yi`. Summing:

```
2A = Σ over edges  (xi · y(i+1) − x(i+1) · yi)        (indices mod n)
```

`2A > 0` ⟺ the vertices are CCW; `2A < 0` ⟺ CW. The doubled area is
always an integer for integer vertices — that is why CSES asks for `2A`
instead of `A` (Problem P16.3): the answer never needs a decimal point.

The overflow plan is the one from §16.2.1: each term is at most 4·10¹⁸
(fits `long long`), but partial sums over 10⁵ vertices reach 4·10²³ —
**accumulate in `__int128`**. The final |2A| ≤ 8·10¹⁸ fits `long long`,
but `__int128` has no `operator<<`, so `polygon_area.cpp` prints it digit
by digit. The program prints the *signed* value (the orientation is often
useful in itself); the cited problem takes the absolute value.

**Worked example.** Polygon (1,1), (4,2), (3,5), (1,4) — CCW. Terms:
(1·2 − 4·1) = −2; (4·5 − 3·2) = 14; (3·4 − 1·5) = 7; (1·1 − 1·4) = −3.
Sum = 16, so 2A = 16 and A = 8. Reverse the vertex order and the same
formula gives −16: same polygon, opposite orientation. Both orders are
fixtures (`polygon_area.in`, `polygon_area_b.in`), and the triangle
(0,0), (4,0), (0,3) → 12 is the third — a 3-4-5 right triangle whose
area you can check by hand (½·4·3 = 6, doubled = 12).

### 16.4.2 Lattice points and Pick's theorem

A **lattice polygon** has integer vertices. Two natural counts: **B**,
the number of lattice points on the boundary, and **I**, the number
strictly inside. The boundary count is elementary: the segment from
(x1, y1) to (x2, y2) contains exactly `gcd(|x2−x1|, |y2−y1|)` lattice
points *counting one endpoint per edge* — so summing the gcd over all
edges counts every boundary lattice point exactly once:

```
B = Σ over edges  gcd(|dx|, |dy|)
```

(A vertical edge has gcd(|dx|, |dy|) = |dy| — the formula handles it.)
The interior count is Pick's theorem, one of the few *theorems* you must
memorize verbatim in this book:

> **Pick's theorem.** For a simple lattice polygon with area A,
> `A = I + B/2 − 1`, equivalently `I = (2A − B + 2) / 2`.

The division is always exact — a good self-check: if your `2A − B + 2`
is odd, one of the two counts is wrong.

*Why it's true, in one paragraph.* The quantity `I + B/2 − 1` is
**additive under diagonal splits**: if a diagonal with k lattice points
strictly inside it divides the polygon into P1 and P2, then
`2A = 2A1 + 2A2`, `B1 + B2 = B + 2 + 2k` (the diagonal's endpoints are
double-counted, its interior points belong to both boundaries), and
`I = I1 + I2 + k` — substitute and both sides agree. So it suffices to
verify the formula on triangles, and every simple polygon triangulates
into lattice triangles (a diagonal of a lattice polygon always exists
between lattice points — triangulate by vertical lines through the
vertices, or just trust that the induction goes through). For the
lattice right triangle with legs a and b (axis-parallel), B = a + b + g
with g = gcd(a, b), and the interior count works out to
I = ((a−1)(b−1) − (g−1))/2; substitute both into `I + B/2 − 1` and the
terms collapse to ab/2 = A for every a, b.
The full proof is a page of lattice-point counting; the takeaway is the
formula and its exactness check.

Overflow plan: `2A` in `__int128` as usual; B ≤ n·2·10⁹ = 2·10¹⁴ and
I ≤ 4·10¹⁸, both `long long`. That is the entire program
(`pick_theorem.cpp` / `p16_4_polygon_lattice_points.cpp`).

**Worked example** (the official one, CSES 2193). Polygon (1,1), (5,3),
(3,5), (1,4) — like §16.4.1's polygon but with (5,3) in place of (4,2):
the terms are −2 + 16 + 7 − 3 = 18, so 2A = 18. Boundary: gcd(4,2) +
gcd(2,2) + gcd(2,1) + gcd(0,3) = 2 + 2 + 1 + 3 = 8. Interior:
(18 − 8 + 2)/2 = 6. Output `6 8`. The stress test (`stress_pick.py`)
brute-forces this on
300 small convex polygons by enumerating every lattice point of the
bounding box and classifying it by half-plane signs — no formula involved
— and on 300 large star-shaped polygons (n up to 300, coordinates up to
10⁹) where the shoelace partial sums *would* overflow `long long`,
against Python's exact integers.

### 16.4.3 Point in polygon: boundary first, then ray casting

Given a simple polygon and a query point p, classify p as INSIDE,
OUTSIDE, or BOUNDARY. The textbook answer is the **crossing number**:
fire a ray from p in the +x direction and count how many polygon edges it
crosses — odd means inside. The details are where the wrong answers live:

**1. Test the boundary first.** A point on an edge has an ambiguous
crossing number (the ray may graze the edge it lies on). Classify
`cross(edge, p) == 0 && p in the edge's bounding box` as BOUNDARY and
*skip* the ray test for such points. Forgetting this is the single most
common geometryWA in the sport.

**2. Use the half-open vertex rule.** A ray at height p.y can pass
exactly through a vertex. Counting both edges at the vertex adds 2
(parity unchanged — harmless); counting neither loses a crossing
(parity flipped — fatal). The rule that counts every vertex exactly
once: edge (a, b) crosses the ray iff

```cpp
(a.y > p.y) != (b.y > p.y)
```

— exactly one endpoint is *strictly* above the ray height. A vertex at
height p.y is "above" only for the edge leaving it upward, so local
minima/maxima on the ray contribute 0 or 2 (grazing — correct: the ray
touches but does not cross) and ordinary vertices contribute 1.

**3. Compare the crossing x-coordinate exactly.** The edge from a to b
meets y = p.y at `x_int = a.x + dx·(p.y − a.y)/dy`. The test "is the
crossing to the right of p?" becomes, after cross-multiplying (the sign
of dy must be respected — hence the product form):

```cpp
ll dx = b.x - a.x, dy = b.y - a.y;
ll num = dx * (p.y - a.y) - (p.x - a.x) * dy;   // = (x_int - p.x) * dy
if ((__int128)num * dy > 0) crossings++;        // x_int > p.x ?
```

`num` reaches 8·10¹⁸ (fits `long long`); `num·dy` reaches 1.6·10²⁸ —
this is the `__int128` row of the §16.2.1 budget table. No division, no
epsilon, no "almost equal to p.x".

The complete program is `point_in_polygon.cpp` (solution:
`p16_5_point_in_polygon.cpp`). Complexity: O(n) per query, O(n·m)
total — with n, m ≤ 1000 that is 10⁶ operations, the intended solution.
(The stress test verifies it two independent ways: on convex polygons
against a half-plane oracle that uses no ray casting at all, and on
star-shaped simple polygons against a Fraction-based ray-caster with a
different arithmetic path; queries include every lattice point of the
bounding box, so vertices and edge-interior points — the BOUNDARY cases
— are all covered.)

**Worked example** (official, CSES 2192). Polygon (1,1), (4,2), (3,5),
(1,4); queries (2,3), (3,1), (1,3) → `INSIDE`, `OUTSIDE`, `BOUNDARY`.
The third query lies on the edge (1,4)–(1,1) — the boundary test fires
before the ray test. The `_b` fixture queries the two *vertices* (3,5)
and (1,1): both BOUNDARY — a ray caster without the boundary-first rule
returns INSIDE or OUTSIDE for these and fails.

### 16.4.4 Centroid and the convexity test

Two more polygon facts worth carrying, both exact-integer friendly:

**Centroid** (center of mass of the *area*, not the vertex average).
Triangulate from the origin as in the shoelace; the triangle (0, a, b)
has centroid (a + b)/3 weighted by signed area (x_i·y_j − x_j·y_i)/2:

```
Cx = Σ (x_i + x(i+1)) · (x_i·y(i+1) − x(i+1)·y_i)  /  (6A)
Cy = Σ (y_i + y(i+1)) · (x_i·y(i+1) − x(i+1)·y_i)  /  (6A)
```

For lattice polygons the numerator and 6A are integers — compute both in
`__int128`, reduce by `gcd`, and print the exact fraction (or a double
only if the problem allows tolerance). Note the contrast with the
*vertex* average (Σpi/n), which is a different point and wrong for
"center of mass of the region".

**Convexity test.** A polygon is convex ⟺ every consecutive triple turns
the same way: `cross(p_i, p(i+1), p(i+2))` has the same sign (or zero, if
you allow collinear vertices) for all i, cyclically. O(n), exact, and the
same cross product you already have. This is the test to run before
feeding a polygon to the calipers (§16.5.2) — they assume convexity and
are silently wrong without it.

#### Problem P16.3 — Polygon Area 🟢

> Source: [CSES 2191](https://cses.fi/problemset/task/2191) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch16_computational_geometry/p16_3_polygon_area.cpp`.

**Definition.** Given a simple polygon with integer vertices, print its
area **doubled** — the judge asks for 2A so that the answer is always an
integer.

**Input.** First line: n ≤ 1000 vertices. Then n lines `x y`.
**Output.** One integer: 2A.
**Constraints.** |coordinates| ≤ 10⁹; the polygon is simple.

**Example** (official).
```
Input:            Output:
4                 16
1 1
4 2
3 5
1 4
```

**Solution.** The shoelace formula (§16.4.1), accumulated in `__int128`,
then absolute value: the polygon may be given CW or CCW (the official
example is CCW; nothing guarantees it), and 2A is reported positive.
The `_b` fixture is the same polygon with vertices reversed — output
still 16. Why `__int128` even though n ≤ 1000 and the final value fits
`long long`: partial sums of 1000 terms of magnitude up to 4·10¹⁸ reach
4·10²¹, past the `long long` limit — the intermediate overflow happens
*before* the cancellation that would have saved you. O(n).

#### Problem P16.4 — Polygon Lattice Points 🟡

> Source: [CSES 2193](https://cses.fi/problemset/task/2193) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch16_computational_geometry/p16_4_polygon_lattice_points.cpp`.

**Definition.** Given a simple polygon with integer vertices, print the
number of lattice points **strictly inside** it and the number **on its
boundary**.

**Input.** First line: n vertices (n up to 10⁵). Then n lines `x y`.
**Output.** Two integers: `I B`.
**Constraints.** |coordinates| ≤ 10⁹; simple polygon.

**Example** (official).
```
Input:            Output:
4                 6 8
1 1
5 3
3 5
1 4
```

**Solution.** Pick's theorem (§16.4.2): B = Σ gcd(|dx|, |dy|) over
edges; I = (2A − B + 2)/2 with 2A from the shoelace in `__int128`. The
official example hand-computes to 2A = 18, B = 2+2+1+3 = 8, I = 6. Two
details the constraints force: n ≤ 10⁵ means the shoelace *must*
accumulate in `__int128` (P16.3's smaller n already required it), and
the output order is **I first, then B** — reading the statement's order
matters more here than any algorithm. Extra fixtures: the axis-aligned
rectangle (1,1)–(5,4) → `6 14` (B = 4+3+4+3 = 14, I = 3·2 = 6 — Pick
checks out by inspection), and the right triangle (0,0), (2,0), (0,2) →
`0 6` (I = 0, the smallest possible interior). O(n log C) for the gcds.

#### Problem P16.5 — Point in Polygon 🟡

> Source: [CSES 2192](https://cses.fi/problemset/task/2192) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch16_computational_geometry/p16_5_point_in_polygon.cpp`.

**Definition.** Given a simple polygon and m query points, classify each
as INSIDE, OUTSIDE, or on the BOUNDARY.

**Input.** First line: n and m. Then n polygon vertices, then m query
points.
**Output.** m lines: `INSIDE`, `OUTSIDE`, or `BOUNDARY`.
**Constraints.** n, m ≤ 1000; |coordinates| ≤ 10⁹; simple polygon.

**Example** (official).
```
Input:            Output:
4 3               INSIDE
1 1              OUTSIDE
4 2              BOUNDARY
3 5
1 4
2 3
3 1
1 3
```

**Solution.** The full §16.4.3 algorithm: boundary test first (cross == 0
plus bounding box), then the half-open ray cast with the exact
cross-multiplied intercept comparison. n·m = 10⁶ is the intended
complexity — do not over-engineer. The two traps the official example
already contains: the query (1,3) sits exactly on the vertical edge
(1,4)–(1,1) (BOUNDARY, and a ray-first implementation gets this wrong or
crashes its parity), and the vertex rule matters for queries at polygon
corners (the `_b` fixture). O(n·m) time, O(n) extra space.

---
## 16.5 The convex hull 🔴

The **convex hull** of a point set S is the smallest convex set containing
S — imagine stretching a rubber band around all the points. Its vertices
are exactly the points of S that are *extreme*: no point of S lies on the
segment between two others and the point itself. The hull is the
geometry chapter's favorite filter: an algorithm that only cares about
the outside of a point set can throw away everything inside, and the
hull is what "outside" means. Diameter (§16.5.2), width, "is any point
visible from the edge," half-plane queries reduced to hull queries — all
of them get easier on a hull.

### 16.5.1 Andrew's monotone chain

The algorithm ICPC teams should have muscle memory for. Sort the points
by (x, y); build the **lower hull** walking left to right, then the
**upper hull** walking right to left; at each step pop the stack while
the last three points do not make the required turn:

```cpp
// lower hull (and identically the upper hull, walked backwards)
for (int i = 0; i < n; i++) {
    while (k >= 2 && cross(h[k-2], h[k-1], p[i]) <= 0) k--;   // STRICT
    h[k++] = p[i];
}
```

The pop condition is the whole design space, and it is a *decision you
make per problem*:

- **`cross <= 0` (strict hull):** pops collinear points too. The output
  contains exactly the extreme vertices — the minimal set whose convex
  hull equals conv(S). This is `convex_hull.cpp`.
- **`cross < 0` (boundary-preserving):** keeps points that lie *inside*
  hull edges. The output is every point on the hull boundary — what
  CSES 2195 asks for (P16.6 below), and what "print all points on the
  hull" problems mean.

Both variants need the same degenerate-case care. **n ≤ 2:** the hull is
the points themselves (a strict hull of 3 collinear points is 2 points —
the two extremes; the k−1 "drop the repeated last vertex" formula breaks
at n = 1, so special-case it). **All points collinear:** the two chains
contain every point; sort + dedupe the concatenation and you get each
point exactly once. The reference program `convex_hull.cpp` (strict,
CCW output from the lexicographically smallest point) and the cited
solution `p16_6_convex_hull.cpp` (boundary-preserving, any order) handle
both; fixtures cover the official example, a square with an interior
point, and three collinear points. Complexity O(n log n) — the sort
dominates; the chain itself is O(n) amortized.

**Why the pop rule is correct, in one line:** a triple that does not turn
left (strictly) means the middle point is on or inside the segment
joining its neighbors — it can never be an extreme point, and keeping it
would let later points "see through" it. The stack invariant (the partial
chain is always a strictly convex CCW path) is restored after every pop.

#### Problem P16.6 — Convex Hull 🔴

> Source: [CSES 2195](https://cses.fi/problemset/task/2195) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch16_computational_geometry/p16_6_convex_hull.cpp`.

**Definition.** Given n distinct points, print all points that lie on the
convex hull of the set — **including points that lie inside hull edges**
(collinear with a hull edge). The points may be printed in **any order**.

**Input.** First line: n ≤ 2·10⁵. Then n lines `x y`.
**Output.** First line: k — the number of points on the hull. Then k
lines: the points themselves, any order.
**Constraints.** |coordinates| ≤ 10⁹; the hull has positive area (the
input is not all-collinear).

**Example** (official).
```
Input:            Output:
6                 4
2 1               2 1
2 5               2 5
3 3               4 4
4 3               6 3
4 4
6 3
```

**Solution.** Monotone chain with the pop condition relaxed to
`cross < 0` (§16.5.1), then sort + dedupe the result. Trace the official
example step by step. After sorting: (2,1), (2,5), (3,3), (4,3), (4,4),
(6,3). The **lower chain** (pop on right turns) walks left to right:
(2,5) is popped against (3,3) — cross((2,1),(2,5),(3,3)) = −4; (3,3) is
popped against (4,3) — cross((2,1),(3,3),(4,3)) = −2; (4,4) is pushed
(left turn against (4,3)), then popped against (6,3) —
cross((4,3),(4,4),(6,3)) = −2 — and with it (4,3) falls too:
cross((2,1),(4,3),(6,3)) = −4. The chain ends as (2,1), (6,3). The **upper chain** walks back from (4,4): it
pushes (4,4), then (4,3) (left turn), pops (4,3) against (3,3) (right
turn), pushes (3,3), then reaches (2,5) — and here the relaxed rule
earns its keep: cross((6,3),(4,4),(2,5)) = **0**, collinear, so (2,5) is
*kept* where the strict hull would have skipped past it. Pushing (2,1)
last duplicates the first vertex; `resize(k−1)` trims it. Result:
(2,1), (6,3), (4,4), (2,5) → sort + dedupe → **4 points**: (2,1), (2,5),
(4,4), (6,3) — exactly the official set. The star is (4,4): it lies *on*
the edge (2,5)–(6,3), since that edge's direction (4,−2) ∝ (2,−1) and
(4,4) − (2,5) = (2,−1) — collinear, inside the segment. Three
implementation notes:

1. **The judge accepts any order** — but only the right *set*. That makes
   this a special-judge problem: the fixture is graded by
   `tests/p16_6_convex_hull.check.py`, which recomputes the expected set
   with an independent Python monotone chain (strict hull, pop on
   `cross <= 0`) plus every input point lying on a hull edge (exact
   segment test), and verifies count, no duplicates, and set equality —
   the same contract the official judge enforces.
2. **Dedupe after the chains.** The boundary-preserving variant pushes
   collinear points twice (once per chain direction); `sort + unique`
   collapses them. Without it, k is wrong even when the set is right.
3. **The degenerate case cannot appear** (the statement guarantees
   positive hull area) — but the code handles all-collinear input
   correctly anyway, because the stress oracle (§16.5.1's supporting-
   segment characterization) agrees with the program on it.

The stress test (`stress_hull.py`) runs 300 random point sets — including
integer grids and points-on-a-line families that maximize collinearity —
against a **supporting-segment oracle** that uses no hull algorithm at
all: a point is on the hull boundary iff some pair of input points (a, b)
has it on segment ab with all points on one side of line ab. It also
verifies the strict hull program (`convex_hull.cpp`) by direct polygon
verification — subset of input, strictly-left turns, containment of every
input point — which forces the output to be exactly the strict hull.

### 16.5.2 Rotating calipers: diameter and width on a convex polygon

Given a **convex polygon** (n vertices, CCW), the **diameter** is the
maximum distance between two of its vertices (or points — for a convex
polygon the maximum is attained at vertices). The naive answer is O(n²)
over all pairs; n ≤ 2·10⁵ kills that. The linear-time answer is the
**rotating calipers** method, and the concept you need is one definition:

> Two vertices u, v are **antipodal** if there exist two parallel support
> lines — lines with the whole polygon on one side — one through u and
> one through v.

The diameter pair is always antipodal (the two lines perpendicular to
the diameter through its endpoints support the polygon), and for every
edge of the polygon, the vertex **farthest from that edge's line** is an
antipodal candidate. As the edge index k advances around the polygon, the
farthest vertex A(k) also advances — never backwards — so one pointer
sweeps all candidates in O(n) total:

```cpp
for (int k = 0; k < n; k++) {
    int k1 = (k + 1) % n;
    while (tri(k, k1, (j+1) % n) > tri(k, k1, j))     // farther from the
        j = (j + 1) % n;                              // edge's line? advance
    // TIE: the next vertex is EQUALLY far (parallel supporting line) —
    // both are valid antipodes, check both:
    if (tri(k, k1, (j+1) % n) == tri(k, k1, j)) { ... candidates for j+1 ... }
    best = max(best, d2(p[k], p[j]), d2(p[k1], p[j]));
}
```

`tri(a,b,c)` is the cross product — the (signed) distance from c to the
line ab, without dividing by the edge length (the division is a common
factor across a whole edge's candidates and cancels in the comparison).
The candidate pairs are (k, A(k)) and (k+1, A(k)) for every edge k; the
complete antipodal set is covered, so `best` ends as the squared
diameter. **The tie branch is not optional**: rectangles, parallelograms,
and any point-symmetric shape give every edge *two* equally far vertices
(the whole opposite edge), and a calipers implementation that advances on
`>` but checks only one vertex on ties misses diameter pairs on exactly
the shapes setters love. `calipers.cpp` prints the squared diameter (no
sqrt — comparisons stay exact); the stress test
(`stress_calipers.py`) checks it against an O(n²) brute force on 300
random convex polygons drawn from tie-heavy families: axis-aligned
rectangles, points on circles, and symmetric clusters.

**Width** comes from the same sweep: the width of a convex polygon is
the minimum distance between two parallel supporting lines — equivalently,
for each edge, the maximum distance from that edge's line, minimized over
edges:

```
width = min over edges k of  ( max over p of |cross(p[k], p[k+1], p)| ) / |p[k+1] − p[k]|
```

One calipers pass, one division per edge at the very end (or keep
everything in `__int128` cross products and divide once): O(n). This is
OP 16.7 in §16.10. Note the contrast with the diameter: width is a
minimum over *directions*, diameter a maximum over *pairs* — the hexagon
of OP 16.7 has diameter 8 but width 4, and the minimizing direction is
not a vertex-pair direction at all.

**Contest protocol for calipers problems:** the algorithm assumes a
convex polygon in CCW order with no three consecutive collinear vertices.
If the input is an arbitrary point set, hull it first (§16.5.1) — the
O(n log n) sort dominates anyway — and feed the strict hull to the
calipers pass. Feeding raw points to calipers is silently wrong on
non-convex input; there is no assertion that catches it.

## 16.6 Closest pair 🔴

Given n points in the plane, find the minimum Euclidean distance. The
naive answer checks all n²/2 pairs — fine up to n ≈ 10⁴, dead at
n = 2·10⁵ (2·10¹⁰ pairs). Two O(n log n) methods are standard; both
share one rule that does most of the correctness work:

> **Never take the square root.** Work with squared distances
> `dx² + dy²` everywhere — comparisons, the current best, the output.
> CSES 2194 asks for d² precisely so that no solution ever needs a
> floating-point number. (With coordinates ≤ 10⁹, d² ≤ 8·10¹⁸ fits
> `long long` — the §16.2.1 budget again.)

### 16.6.1 Divide and conquer

Sort points by x. Split at the median; recurse on both halves; let
`best = min(best_left, best_right)`. The only pairs not yet checked are
those straddling the split line — and a straddling pair at distance <
√best must have *both* points within x-distance √best of the line (the
**stripe**). Collect the stripe's points, sort them by y, and for each
point compare against subsequent stripe points while `dy² < best`:

```cpp
for (size_t i = 0; i < s.size(); i++)
    for (size_t j = i + 1; j < s.size(); j++) {
        ll dy = s[j].y - s[i].y;
        if (dy * dy >= best) break;    // y-sorted: dy only grows
        best = min(best, d2(s[i], s[j]));
    }
```

The `break` is the whole complexity story, and it needs no magic constant:
the stripe is 2·√best wide in x, and the break caps comparisons at
dy < √best — inside that 2√best × √best window, points of the same half
are pairwise ≥ √best apart (each half's own minimum distance is ≥ √best),
so a packing argument bounds the inner loop by a *constant* — but you do
not need to know the constant. The y-sort plus the `dy² >= best` break
makes the inner loop O(1) amortized per point in practice and provably
linear in the stripe size; total O(n log n) (the initial sort; the
per-level stripe sorts can be merged to O(n log n) cleanly or kept as
`sort` calls for code simplicity — both pass at n = 2·10⁵).
`closest_pair_dc.cpp` is the reference implementation; the recursion
brute-forces ranges of ≤ 3 points, which keeps the base cases trivially
correct.

### 16.6.2 Sweep line with a multiset

The second method sweeps left to right. Keep the points sorted by x;
maintain a multiset of "active" points keyed by (y, x). For each new
point p:

1. **Evict** from the left all points whose x-distance already exceeds
   the current best: `(x − p[l].x)² > best` — they can never beat it.
2. **Query** the active window for points with `|dy| ≤ d`, where
   `d = isqrt(best)`: a candidate must satisfy dy² < best, so the y-range
   `[y − d, y + d]` is a superset of all possible improvers. `lower_bound`
   on (y − d, −∞), walk while `it->first <= y + d`.
3. **Insert** p, update best.

The integer square root deserves the same distrust as every other
floating-point operation: `sqrtl` on a `long double` is accurate enough
to land within one of the true root for values up to 8·10¹⁸, but "within
one" is not "exact" — adjust by hand:

```cpp
ll isqrt(ll v) {
    ll r = (ll)sqrtl((long double)v);
    while (r > 0 && r * r > v) r--;
    while ((r + 1) * (r + 1) <= v) r++;
    return r;
}
```

Each iteration moves r by at most one step from a near-correct seed, so
the loops run zero, one, or two times — exact for every input.
`p16_7_min_euclidean_distance.cpp` is the full sweep. **A bug the stress
test caught, worth repeating as a lesson:** the first version seeded
`best = d²(p[0], p[1])` but never inserted p[0] into the multiset — so
the pair (p[0], p[2]) was unreachable and the sweep answered 52 where
brute force said 41. Seeding a bound is not the same as making its
endpoints candidates. This is exactly why the stress suite exists: the
fixture examples passed; only the random oracle found it.

Which to submit? The divide-and-conquer is easier to write from memory
under pressure and has no data-structure constants; the sweep is faster
in practice at large n and reuses multiset machinery you may already
have. Both are O(n log n); the stress test
(`stress_closest.py`) runs **both** against an O(n²) brute force on 300
random sets — including collinear runs, tight clusters of equal-distance
pairs, and 10⁹-extreme coordinates — and they agree everywhere.

#### Problem P16.7 — Minimum Euclidean Distance 🔴

> Source: [CSES 2194](https://cses.fi/problemset/task/2194) — paraphrased.
> Submit at the link above. Tested program:
> `code/ch16_computational_geometry/p16_7_min_euclidean_distance.cpp`.

**Definition.** Given n distinct points, find the minimum Euclidean
distance between any two of them — printed **squared** (d²), as an exact
integer.

**Input.** First line: n ≤ 2·10⁵. Then n lines `x y`.
**Output.** One integer: the minimum squared distance.
**Constraints.** |coordinates| ≤ 10⁹; all points distinct.

**Example** (official).
```
Input:            Output:
4                 2
2 1
4 4
1 2
6 3
```

**Solution.** The sweep line of §16.6.2 (the divide-and-conquer of
§16.6.1 passes the same fixtures — the stress test proves they are
interchangeable). The official example: the closest pair is (2,1)–(1,2),
d² = 1² + 1² = 2. Three constraints-shaping details: **n = 2·10⁵ rules
out O(n²)** (the statement's n is chosen to force the sweep); **distinct
points** guarantee d² ≥ 1, so `best` is never zero and the eviction test
`dx² > best` is safe (no infinite loops on coincident points — a real
risk in multiset sweeps when duplicates are allowed); **d² ≤ 8·10¹⁸**
fits `long long`, so the answer prints without `__int128` even though
every intermediate uses it. Fixtures: the official example, a two-point
3-4-5 pair (d² = 25), and the extreme pair (−10⁹,−10⁹)–(10⁹,10⁹) →
8·10¹⁸ — the overflow boundary of the whole problem. O(n log n).

---
## 16.7 Circle geometry 🟡

One rule governs the section: **a circle is a center plus r², never r.**
Store the radius squared as an integer, compare squared distances against
it, and take square roots only at the very end — if at all. Every circle
predicate in this section is a comparison of two integers in disguise.
(Circles with real coordinates exist too; then the whole section runs in
doubles with the tolerance discipline of Chapter 15 — but integer-input
circle problems are far more common at ICPC, and they are exact.)

### 16.7.1 Line–circle: the count, exactly

How many points does the line through A, B share with the circle
(C, r²)? Parametrize the line as `A + t·d` with `d = B − A` and `f =
A − C`. Points of the line at distance r from C satisfy

```
|f + t·d|² = r²    →    |d|²·t² + 2⟨f, d⟩·t + (|f|² − r²) = 0,
```

a quadratic in t whose discriminant decides the count. Rather than
expanding it, use the geometric form: the number of solutions is 2, 1,
or 0 according as the distance from C to the line is less than, equal
to, or greater than r. Squaring both sides to stay in integers — and
clearing the division by |d|² that the distance formula would introduce —
gives the comparison the code actually makes:

```
|f × d|²   vs   r² · |d|²          (Lagrange: |f×d|² = |f|²|d|² − ⟨f,d⟩²)
   >            →  0 intersections (the line misses)
   =            →  1  (tangent)
   <            →  2  (the line crosses)
```

**The inequality direction is the trap.** Derive it backwards and "2"
becomes "0" — and the program still compiles, still passes casual
tests, and fails exactly on the tangents and misses the judge planted.
`circle_line.cpp` carries the warning in a comment; fixture `_e` pins it
with a line through (−10⁹, −10⁹)–(10⁹, 10⁹) and a unit-radius circle at
(10⁹, −10⁹): the answer is 0, and an inverted comparison says 2.

Overflow: |f|² and |d|² each reach 8·10¹⁸, so |f|²·|d|² reaches
6.4·10³⁷ — every intermediate is `__int128` (whose limit, ~1.7·10³⁸,
holds with room). The five fixtures cover secant, tangent, miss,
line-through-center, and the 10⁹ extreme.

### 16.7.2 Tangents, powers, and radical axes (the formulas worth knowing)

These appear in hard problems more than in standard ones, but each is two
lines once you've seen it:

- **Tangent length / power of a point.** For a point P outside the circle
  (C, r), the tangent segments from P to the circle all have length
  `√(|PC|² − r²)`. The quantity `pow(P) = |PC|² − r²` is the *power* of
  P — negative inside, zero on, positive outside — and it is an integer
  comparison game: "is P inside?" is `pow(P) < 0`, no square root.
- **Tangency points from an external P.** A tangency point T satisfies
  (T − C) ⊥ (P − T): T lies on the circle *with diameter CP*. So the two
  tangency points are the intersections of two circles — reduce to §16.7.1
  or intersect the two circle equations (subtracting them leaves the
  *radical axis*, a line, and one line–circle pass finishes it).
- **Radical axis of two circles.** The locus of points of equal power is
  a line perpendicular to the center line. It passes through both
  intersection points when the circles cross (that is, the common chord
  *lies on it*), which makes it the standard tool for "find the common
  chord" and for coaxial-system problems.
- **Polar line.** The tangency points from P lie on the line
  `⟨P − C, X − C⟩ = r²` intersected with the circle — the same fact as
  the bullet above, stated as one equation.

### 16.7.3 Two circles: count and chord

For circles (C1, r1²) and (C2, r2²), let d² = |C1C2|². Comparing d²
against the squared sums and differences of the radii decides everything
with integers only:

```
d² > (r1 + r2)²        →  0 points (too far apart)
d² = (r1 + r2)²        →  1  (external tangency)
|r1 − r2|² < d² < (r1 + r2)²  →  2 (proper crossing)
d² = (r1 − r2)²        →  1  (internal tangency; d = 0 with r1 = r2 → identical)
d² < (r1 − r2)²        →  0  (one inside the other)
```

When they do cross, the common chord is perpendicular to C1C2, and its
position along the center line comes from subtracting the two circle
equations (the radical axis of §16.7.2): the chord's midpoint is at
distance `(d² + r1² − r2²) / (2d)` from C1 along the center line — the
division is exact rational arithmetic or a final double, per the problem's
tolerance.

### 16.7.4 Arcs and sectors — where reals are unavoidable

Arc length `r·θ` and sector area `r²·θ/2` (θ in radians) are inherently
real-valued; compute them in doubles with the problem's stated tolerance.
A note on the cited-problem landscape: CSES's geometry section — all
sixteen problems, verified — contains **no circle-geometry problem**. The
cited problems of this chapter are lines, segments, polygons, hulls, and
distances. Circle geometry in this book is therefore carried by the
reference implementation (`circle_line.cpp`), the two original problems
below (OP 16.2, OP 16.6), and the formulas above — the same division of
labor Chapter 7 used for topics CSES omits.

## 16.8 Angular sorting and sweeps 🟡

### 16.8.1 Sorting by angle, exactly

"Sort these points by the angle they make around the origin" (or around
any pivot — a point *at* the pivot has no angle; the reference program's
input excludes it, and a real problem decides explicitly what to do with
it) is the hidden step of a dozen algorithms: the Jarvis march
builds a hull by angularly sorting around a base point; radial sweeps
count "points visible in a cone"; sweep-line events are often ordered by
angle. The tempting tool is `atan2(y, x)` — and it is a trap: floating
point makes equal angles compare unequal, the ±π wrap breaks the order
at the negative x-axis, and a comparator built on it is not a strict weak
ordering, which makes `std::sort`'s behavior undefined (yes, it can
crash). The exact comparator is the half-plane split:

```cpp
// half 0: angle in [0, pi)   (y > 0, or y == 0 and x > 0)
// half 1: angle in [pi, 2pi) (y < 0, or y == 0 and x < 0)
int half(const P& q) { return (q.y < 0 || (q.y == 0 && q.x < 0)) ? 1 : 0; }

sort(p.begin(), p.end(), [&](const P& a, const P& b) {
    if (half(a) != half(b)) return half(a) < half(b);
    ll cr = a.x * b.y - a.y * b.x;       // origin-based cross product
    if (cr != 0) return cr > 0;          // b counter-clockwise from a
    // same ray (cr == 0): closer first — the tie-break makes it a
    // strict weak ordering (a == b must compare false both ways)
    return a.x * a.x + a.y * a.y < b.x * b.x + b.y * b.y;
});
```

Within one half-plane the angular width is under π, so the cross product
alone orders correctly; the half-plane split handles the wrap; the
same-ray distance tie-break keeps the comparator consistent (points on
the same ray are *equal* for angular purposes, and an inconsistent
comparator — returning true for a < b and b < a — is undefined behavior
in `std::sort`). `angular_sort.cpp` is the reference; its fixtures span
all four quadrants, the axes, and same-ray pairs. Complexity O(n log n),
every comparison exact.

### 16.8.2 Sweeps: the closest-pair template, generalized

The sweep of §16.6.2 — sort by x, keep an active window in a balanced
tree, evict what cannot matter, query what can — is a template, not a
trick. Variants worth recognizing: sweep by angle (§16.8.1's order) for
cone-visibility counts; sweep a vertical line across segments to count
active ones at each event (union-of-segments, "how many wires does a
vertical beam cross"); sweep by y for horizontal-band problems. The
recipe is always: **event order → active set keyed by the other
coordinate → eviction rule from the current best/answer bound → query
window.** When a problem says "for each point, the nearest …", ask
whether a sweep or a divide-and-conquer fits before writing O(n²).

### 16.8.3 Counting segment intersections at scale

"How many pairs of these n segments intersect?" with n ≤ 3000 is an
O(n²) problem: 4.5·10⁶ orientation-predicate calls, under a tenth of a
second. This is OP 16.8. The Bentley–Ottmann sweep reports all k
intersections in O((n + k) log n) and matters only when n is large *and*
k is small — a narrow band that ICPC rarely occupies. Read n before
reading the geometry: if n² fits in your time budget, the double loop
*is* the intended solution, and the sweep is a last resort.

### 16.8.4 Grid/geometry hybrids: when to discretize

Some problems are geometry in statement and grid underneath: "count
lattice points covered by these segments," "is any lattice point inside
this polygon?" When every answer is a *count* or a *lattice* object and
coordinates are bounded, discretization — coordinate-compress the
relevant x/y values into an O(n²) grid, or walk the boundary lattice by
lattice (§16.4.2's gcd step) — converts the problem into grid territory
where Chapter 6's tools (prefix sums, DFS on cells) take over. Stay
continuous (this chapter's formulas) when the answer is an area, length,
or a comparison that is not lattice-valued. The hybrid skill is deciding
*which* world the answer lives in — the same constraint-reading reflex as
every earlier chapter.

## 16.9 Chapter pitfalls checklist

1. **Coordinates into `int`.** |coordinate| ≤ 10⁹ overflows `int`
   (limit 2.1·10⁹ — barely, and differences overflow immediately). Read
   every coordinate as `long long` from the first fixture.
2. **`atan2` / doubles for orientation.** A cross product that should be
   0 computes to −1e-16 and the algorithm takes the wrong branch. Integer
   input → integer predicate, always (§16.2.2).
3. **Missing `__int128` where products multiply or sums accumulate.**
   Shoelace partial sums, point-in-polygon's `num·dy`, the circle
   discriminant — each is on the §16.2.1 budget table. Single products of
   differences fit `long long`; nothing built from two such products does.
4. **Printing `__int128`.** No `operator<<` exists. Print digit by digit
   or prove the value fits `long long` and cast — never cast blindly.
5. **Hull pop condition chosen by habit.** `cross <= 0` (strict) vs
   `cross < 0` (keeps collinear boundary points) is a *problem decision*,
   not a style choice. "All points on the hull" means the boundary set.
6. **Hull degenerate cases.** n ≤ 2 (the k−1 trim formula breaks at n =
   1), all-collinear input (both chains contain everything — sort +
   dedupe), duplicate input points (dedupe before chaining).
7. **Hull output contract.** CSES 2195 accepts any order but the exact
   set — a special-judge problem. Test with a validity checker, not a
   diff (§16.5.1, P16.6).
8. **Calipers tie handling.** Rectangles and parallelograms give every
   edge two equally-far vertices; check both on ties or miss diameter
   pairs on exactly the shapes setters love (§16.5.2).
9. **Calipers on non-convex input.** The algorithm assumes convex, CCW,
   no three consecutive collinear vertices. Hull first if the input is
   arbitrary; there is no runtime assertion that catches the violation.
10. **Point-in-polygon without the boundary test first.** A point on an
    edge has an ambiguous crossing number; classify BOUNDARY before any
    ray cast (§16.4.3).
11. **Point-in-polygon vertex parity.** The half-open rule
    `(a.y > p.y) != (b.y > p.y)` counts every vertex exactly once;
    without it, rays through vertices flip the inside/outside parity.
12. **`on_seg` without collinearity.** The bounding-box test is only
    valid *after* `cross == 0`; and the box must pass on **both** axes.
13. **Shoelace sign and scale.** CCW gives positive, CW negative — take
    absolute value when the problem asks for area. And the problem may
    ask for **2A** (CSES does) — read the output unit.
14. **Pick's theorem miscounts.** B = Σ gcd(|dx|, |dy|) over edges —
    not perimeter, not half-perimeter. I = (2A − B + 2)/2 must come out
    an integer: an odd numerator means a wrong 2A or B.
15. **Closest pair: sqrt and seeds.** Compare d², never sqrt. `isqrt`
    must be hand-adjusted (§16.6.2). And seeding `best` from a pair does
    not make that pair's points *candidates* — insert them into the
    active window (the 52-vs-41 stress-test bug).
16. **Circle: r, not r².** Store and compare r²; take the discriminant
    comparison in the direction the derivation says (miss / tangent /
    cross — §16.7.1's warning); `__int128` for the discriminant.
17. **Angular-sort comparator consistency.** Half-plane split, cross
    product inside a half, distance tie-break on the same ray. A
    comparator that is not a strict weak ordering makes `std::sort`
    undefined — including on inputs that never hit the tie.

## 16.10 Practice problems

### Real problems (cited)

All seven have complete solutions and official-example fixtures in
`code/ch16_computational_geometry/` — run `./run_tests.sh` to see them
pass.

| # | Problem | Source | Tag | Chapter section |
|---|---|---|---|---|
| P16.1 | [Point Location Test](https://cses.fi/problemset/task/2189) | CSES 2189 | 🟢 | §16.3 |
| P16.2 | [Line Segment Intersection](https://cses.fi/problemset/task/2190) | CSES 2190 | 🟡 | §16.3 |
| P16.3 | [Polygon Area](https://cses.fi/problemset/task/2191) | CSES 2191 | 🟢 | §16.4 |
| P16.4 | [Polygon Lattice Points](https://cses.fi/problemset/task/2193) | CSES 2193 | 🟡 | §16.4 |
| P16.5 | [Point in Polygon](https://cses.fi/problemset/task/2192) | CSES 2192 | 🟡 | §16.4 |
| P16.6 | [Convex Hull](https://cses.fi/problemset/task/2195) | CSES 2195 | 🔴 | §16.5 |
| P16.7 | [Minimum Euclidean Distance](https://cses.fi/problemset/task/2194) | CSES 2194 | 🔴 | §16.6 |

Solve them in that order — the sequence is the chapter: predicate,
predicate compound, area, counting, containment, hulls, distances. P16.6
and P16.7 are the two that punish sloppy arithmetic; P16.5 is the one
that punishes sloppy edge-case thinking.

### Original problems (written for this book)

#### OP 16.1 — Right-Angle Hunt · triangle classification 🟢

**Definition.** n triangles are given by their three vertices (all
non-degenerate). Classify each by its **largest angle**: `RIGHT` (exactly
90°), `ACUTE` (all < 90°), or `OBTUSE` (one > 90°).

**Input.** First line n ≤ 10⁵; then n lines of six integers (three
vertices, |coordinate| ≤ 10⁹).
**Output.** n lines: `RIGHT`, `ACUTE`, or `OBTUSE`.

**Example.**
```
Input:            Output:
3                 RIGHT
0 0 3 0 0 4      OBTUSE
0 0 4 0 1 1      ACUTE
0 0 4 0 1 2
```

#### OP 16.2 — Lattice Circle · points on a circle 🟡

**Definition.** Count the lattice points (x, y) with x² + y² = R².

**Input.** One integer R ≤ 10⁶.
**Output.** The number of lattice points on the circle.

**Example.**
```
Input:            Output:
5                 12
```
(The 12: (±5, 0), (0, ±5), (±3, ±4), (±4, ±3).)

#### OP 16.3 — Beam Sweep · segments crossing a line 🟢

**Definition.** n segments (integer endpoints, possibly vertical or
horizontal) and a height h. Count the segments that share at least one
point with the horizontal line y = h — including segments that merely
touch it at an endpoint, and segments lying entirely on it.

**Input.** First line n ≤ 2·10⁵ and h; then n lines of four integers
(x1 y1 x2 y2), |coordinate| ≤ 10⁹.
**Output.** One integer: the count.

**Example.**
```
Input:            Output:
3 2               2
0 0 2 4
3 2 5 2
0 5 2 6
```
(Segment 1 crosses y = 2; segment 2 lies on it; segment 3 is above.)

#### OP 16.4 — Collinear Census · maximum collinear points 🟡

**Definition.** n distinct points. Find the maximum number of them that
lie on a single line.

**Input.** First line n ≤ 3000; then n lines `x y`, |coordinate| ≤ 10⁹.
**Output.** One integer: the maximum.

**Example.**
```
Input:            Output:
5                 4
0 0
1 1
2 2
0 3
4 4
```
((0,0), (1,1), (2,2), (4,4) are collinear.)

#### OP 16.5 — Hull Area · doubled hull area 🟡

**Definition.** n distinct points. Print **twice** the area of their
convex hull (0 if the hull is degenerate — all points collinear).

**Input.** First line n ≤ 2·10⁵; then n lines `x y`, |coordinate| ≤ 10⁹.
**Output.** One integer: 2 × hull area.

**Example.**
```
Input:            Output:
6                 16
2 1
2 5
3 3
4 3
4 4
6 3
```
(The strict hull is the triangle (2,1), (6,3), (2,5); 2A = 16. The
collinear point (4,4) lies on an edge and changes nothing.)

#### OP 16.6 — Circle Cut · line–circle counts 🟡

**Definition.** A circle is given by its center (cx, cy) and **r²**. For
each of m lines (given by two distinct integer points), decide how many
points it shares with the circle, and count the lines sharing at least
one point.

**Input.** First line: cx cy r² m (m ≤ 10⁵ lines follow). Then m lines of
four integers (ax ay bx by). |coordinates| ≤ 10⁹; 1 ≤ r² ≤ 10¹⁸.
**Output.** m lines of `0` / `1` / `2` (one per line, in input order),
then one integer: the number of lines with at least one shared point.

**Example.**
```
Input:            Output:
0 0 4 4           2
-5 1 5 1          1
-5 2 5 2          0
-5 3 5 3          2
0 -5 0 5          3
```
(Line y = 1 crosses at distance 1 < 2; y = 2 is tangent at distance
exactly r = 2; y = 3 misses; the vertical line through the center
crosses. Three of the four lines share at least one point.)

#### OP 16.7 — Calipers Width · polygon width 🔴

**Definition.** A convex polygon is given in CCW order (n ≥ 3, no three
consecutive vertices collinear). Print its **width**: the minimum distance
between two parallel supporting lines — with absolute or relative error
≤ 10⁻⁶.

**Input.** First line n ≤ 2·10⁵; then n lines `x y` in CCW order,
|coordinate| ≤ 10⁹.
**Output.** One real: the width.

**Example.**
```
Input:            Output:
3                 2.400000
0 0
4 0
0 3
```
(The 3-4-5 triangle's width is its shortest altitude: 2A / longest side
= 12/5 = 2.4. A 6×2 rectangle has width 2 — its short side; the hexagon
(4,0), (2,2), (−2,2), (−4,0), (−2,−2), (2,−2) has diameter 8 but width
4: the minimizing direction is the horizontal edge pair, not a
vertex-pair direction.)

#### OP 16.8 — Tangled Wires · counting intersecting pairs 🔴

**Definition.** n segments (integer endpoints; they may touch, share
endpoints, or be collinear) are tangled on a board. Count the **pairs**
of segments that share at least one point.

**Input.** First line n ≤ 3000; then n lines of four integers
(x1 y1 x2 y2), |coordinate| ≤ 10⁹; segments non-degenerate.
**Output.** One integer: the number of intersecting pairs.

**Example.**
```
Input:            Output:
3                 2
0 0 4 0
2 -1 2 1
0 0 2 2
```
(Segments 1–2 cross at (2, 0); segments 1–3 share the endpoint (0, 0);
segments 2–3 do not meet: segment 3 reaches x = 2 at y = 2, above
segment 2's top.)

### Solution sketches

- **OP 16.1.** Squared side lengths a², b², c² (exact `long long`, §16.2.1
  budget); compare the largest against the sum of the other two: equal →
  RIGHT, less → ACUTE, greater → OBTUSE. Equivalent: dot products at the
  three vertices. O(n).
- **OP 16.2.** For x = −R…R: test whether R² − x² is a perfect square
  (hand-adjusted `isqrt`, §16.6.2); add 2 for y = ±√(...) when the root
  is nonzero, 1 when zero. O(R) with exact integers; R ≤ 10⁶ is the
  constraint that makes enumeration the intended solution. (Cross-check
  for the curious: R = 25 has 20 points — the sum-of-two-squares
  counting function.)
- **OP 16.3.** One comparison per segment: `min(y1, y2) <= h && h <=
  max(y1, y2)` — the endpoint-touch and lying-on cases are *included* by
  the closed interval, which is exactly what the statement asks. O(n).
- **OP 16.4.** For each anchor point, reduce every direction (dx, dy) by
  gcd and fix the sign convention (dx > 0, or dx == 0 and dy > 0) so
  opposite directions hash together; count the most frequent direction in
  a hash map; answer = max count + 1. O(n² log n) ≈ 9·10⁶ operations for
  n = 3000. n ≤ 2 → answer n.
- **OP 16.5.** Strict monotone chain (§16.5.1) → shoelace over hull
  vertices in `__int128` → absolute value. Fewer than 3 hull vertices →
  0. The collinear-inside-edge points are discarded by the strict hull —
  they lie on edges and contribute no area, so discarding them is safe
  *here* (unlike P16.6, where they are the answer).
- **OP 16.6.** The §16.7.1 predicate per line: `|f × d|²` vs `r²·|d|²`
  in `__int128`; print 0/1/2 and count the non-zeros. O(m).
- **OP 16.7.** One calipers pass (§16.5.2): per edge, the maximum
  distance from its line via cross products (keep `__int128`; divide by
  the edge length once per edge at the end), minimized over edges. Hull
  the input first if convexity is not guaranteed. O(n) on a convex
  polygon.
- **OP 16.8.** The §16.3.2 predicate on all n(n−1)/2 pairs — n ≤ 3000
  means 4.5·10⁶ O(1) tests. Shared endpoints count (the predicate's
  endpoint-on-segment branch fires). O(n²); Bentley–Ottmann only if n
  grows past ~10⁵ *and* intersections are rare (§16.8.3).

## 16.11 Where this chapter leads

- **Geometry is a two-person job — Chapter 17.** The team dynamic that
  wins geometry problems is not three keyboardists hammering one machine; it
  is a split: one writes the hull/calipers/sweep code while the second
  *builds the edge-case list* (degenerate n, collinear runs, points on
  boundaries, the 10⁹ corners) and feeds it back as test cases. The
  precision protocol — who decides integer-vs-float for a problem, and
  who owns the epsilon list — is a team decision made before coding, not
  during a WA hunt. Chapter 17's drills (blind keyboarding of the
  orientation predicate and shoelace from memory, pair-built edge-case
  checklists) exist for exactly this chapter.
- **Chapter 15's numerical methods are the other half.** When the input
  is *real* (coordinates with decimals, answers with tolerances), this
  chapter's integer discipline gives way to Chapter 15's tools: ternary
  search on unimodal functions, careful summation, tolerance-aware
  comparisons. The connection is structural: rotating calipers (§16.5.2)
  is the discrete cousin of ternary search — both exploit unimodality
  (the farthest vertex from a rotating line moves monotonically, just as
  a ternary search narrows monotonically). Knowing *which* world a
  problem lives in — exact integers or tolerant reals — is the first
  geometry decision, and it is a Chapter 15/16 joint.
- **Chapter 6's sorting is the engine.** Monotone chain, angular sort,
  and every sweep in §16.8 begin with a sort; binary search over a hull
  (finding the extreme point in a direction, or the hull vertex nearest
  a query angle) is the natural next step once the hull exists —
  O(log n) queries on a sorted convex structure.
- **Chapter 9's modeling meets geometry in the hybrids (§16.8.4).**
  "Count lattice points covered by segments" is geometry in statement and
  grid in substance; discretization converts it into Chapter 6/9
  territory (prefix sums on a compressed grid, cell DFS). Deciding which
  world the *answer* lives in is the modeling skill.
- **What comes after, for hard contests.** Minkowski sums (the hull of a
  point set translated by another — computed by merging the two hulls'
  edge sequences in angular order), circle problems with tangent chains,
  and Delaunay triangulation round out the ICPC geometry canon. None is
  required for the cited problems; each is an afternoon of study on top
  of this chapter's primitives.

The takeaway is the one this book keeps repeating: the decision table
(§16.1) is the chapter, integer-first arithmetic (§16.2) is the
discipline, and the edge cases — boundary points, collinear runs, ties on
parallel supporting lines, the 10⁹ corners — are where the points
actually live. The hardest geometry bug is the one your epsilon hides;
the easiest geometryAC is the one whose every comparison was exact.

*End of chapter. Code: `code/ch16_computational_geometry/` — 17 programs
(10 reference implementations + 7 cited-problem solutions), 51/51 tests
passing under `./run_tests.sh` (48 exact-diff fixtures + 3
validity-checked against a special-judge mirror for CSES 2195), and 6
stress scripts × 300 random instances cross-checking every algorithm
against oracles that share no code with the solutions (parametric
`Fraction` solvers, half-plane and supporting-segment oracles, brute-force
lattice enumeration, O(n²) brute forces). Every official example of every
cited problem is a committed test fixture.*
