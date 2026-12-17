# Appendix C · The Formula & Identity Reference

> The one sentence to memorize: **every formula here is a one-liner you
> should be able to derive, not just recall — a formula you cannot
> re-derive is a formula you will misapply at minute 200.**

This appendix is the book's standing reference for the formulas the
technical chapters use: number theory (Ch. 4), combinatorics (Ch. 4),
and geometry (Ch. 16). Each entry is a one-liner with the chapter that
derives it and the problem it solves. The discipline the whole book
holds — *nothing is pasted unverified* — applies here too: every
identity below is checked by `appendices/verify_formulas.py`, which
recomputes each one with exact integer arithmetic (**63 checks, all
passing**). The appendix condenses; the script proves.

## C.1 Number theory (Ch. 4)

| Identity | One-liner | Chapter |
|----------|-----------|---------|
| Modular exponentiation | aᵉ mod m in O(log e): square-and-multiply over b's bits | Ch. 4 §4.5, App. A |
| Fermat's little theorem | aᵖ⁻¹ ≡ 1 (mod p), p prime, gcd(a, p) = 1 | Ch. 4 §4.5 |
| Inverse via Fermat | a⁻¹ ≡ aᵖ⁻² (mod p), p prime only | Ch. 4 §4.5 |
| Inverse via extended Euclid | a⁻¹ mod m exists iff gcd(a, m) = 1 | Ch. 4 §4.5 |
| Euler's theorem | a^φ(m) ≡ 1 (mod m), gcd(a, m) = 1 | Ch. 4 §4.5 |
| Euler's totient | φ(n) = n · ∏ₚ (1 − 1/p) over n's distinct primes | Ch. 4 §4.5 |
| Euclidean gcd | gcd(a, b) = gcd(b, a mod b), base case gcd(a, 0) = a | Ch. 4 §4.3 |
| Bézout | gcd(a, m) = 1 → ∃ x, y with a·x + m·y = 1 | Ch. 4 §4.5 |
| Linear congruence | a·x ≡ b (mod m) solvable iff gcd(a, m) \| b | Ch. 4 OP 4.2 |
| Legendre's formula | exponent of p in n! = Σᵢ ⌊n/pⁱ⌋ | Ch. 4 OP 4.7 |
| Divisor count | d(n) = ∏ (eᵢ + 1) from n = ∏ pᵢᵉⁱ | Ch. 4 §4.4 |
| Divisor sum | σ(n) = ∏ (pᵢᵉⁱ⁺¹ − 1)/(pᵢ − 1) | Ch. 4 §4.4 |
| CRT (sketch) | x ≡ aᵢ (mod mᵢ), mᵢ pairwise coprime → unique mod ∏ mᵢ | Ch. 4 §4.5 |
| Safe product mod m | (a·b) mod m for m up to ~9·10¹⁸ via `__int128` | Ch. 4 §4.5.1 |

The two identities the chapter leans on hardest: **Fermat's inverse**
(a⁻¹ = aᵖ⁻² mod p) is the route when the modulus is the famous prime
10⁹+7 and you have factorials to invert; **extended Euclid** is the
route when m is arbitrary. Ch. 4 §4.5.1 pins both for the same input —
inv 3 mod 10⁹+7 = 333333336 by either route — and the agreement is
itself a check. The **linear congruence** rule (solvable iff
gcd(a, m) \| b) is the gate every "solve a·x ≡ b" problem opens with.

## C.2 Combinatorics (Ch. 4)

| Identity | One-liner | Chapter |
|----------|-----------|---------|
| Binomial coefficient | C(n, k) = n! / (k! · (n − k)!) | Ch. 4 §4.6 |
| Binomial via factorial table | C(n, k) = fact[n] · invfact[k] · invfact[n−k], O(1) | Ch. 4 §4.6 |
| Pascal's rule | C(n, k) = C(n−1, k−1) + C(n−1, k) | Ch. 4 §4.6 |
| Row sum | Σₖ C(n, k) = 2ⁿ | Ch. 4 §4.6 |
| Symmetry | C(n, k) = C(n, n − k) | Ch. 4 §4.6 |
| Catalan number | Cₙ = C(2n, n) / (n + 1) — bracket sequences, balanced trees | Ch. 4 §4.7.2 |
| Stars and bars | n identical balls into k distinct boxes = C(n + k − 1, k − 1) | Ch. 4 §4.6 |
| Permutations | P(n, k) = n! / (n − k)!; n! = n · (n − 1)! | Ch. 4 §4.6 |
| Inclusion–exclusion (two sets) | \|A ∪ B\| = \|A\| + \|B\| − \|A ∩ B\| | Ch. 4 §4.7 |
| Inclusion–exclusion (general) | \|∪Aᵢ\| = Σ\|Aᵢ\| − Σ\|Aᵢ∩Aⱼ\| + ⋯ | Ch. 4 §4.7 |

The O(1) **binomial via factorial table** (fact · invfact · invfact) is
the workhorse: precompute factorials and inverse factorials to a maximum
n, then every C(n, k) is three table lookups. Ch. 4 §4.6 pins C(5, 3) =
10, C(9, 5) = 126, and C(100, 50) mod 10⁹+7 = 538992043. The
**inclusion–exclusion** family is the "at least one / none of" toolkit
(Ch. 4 §4.7): count the complement ("none of") and subtract, or alternate
adds and subtracts over intersections.

## C.3 Geometry (Ch. 16)

| Identity | One-liner | Chapter |
|----------|-----------|---------|
| Dot product | ⟨a, b⟩ = ax·bx + ay·by (perpendicular iff 0) | Ch. 16 §16.2 |
| Cross product | a × b = ax·by − ay·bx (signed area ×2) | Ch. 16 §16.2 |
| Orientation (CCW test) | cross(o, a, b) > 0 left, < 0 right, = 0 collinear | Ch. 16 §16.3.1 |
| Squared distance | \|AB\|² = (bx − ax)² + (by − ay)² — keep it integer | Ch. 16 §16.2 |
| Shoelace formula | area = ½·\|Σ (xᵢ·yᵢ₊₁ − xᵢ₊₁·yᵢ)\|, O(n) | Ch. 16 §16.4.1 |
| Pick's theorem | A = I + B/2 − 1 for lattice polygons (I interior, B boundary) | Ch. 16 §16.4.2 |
| Centroid | mean of the vertices | Ch. 16 §16.4.4 |
| Point in polygon | ray casting, boundary tested first | Ch. 16 §16.4.3 |
| Convex hull | Andrew's monotone chain, O(n log n) | Ch. 16 §16.5.1 |

The **cross product is the workhorse** (Ch. 16 §16.2): it is twice the
signed area of the parallelogram, its sign is the orientation predicate
(left / right / collinear), and it is exact in integers — which is why
Ch. 16's precision discipline (§16.2.1) keeps geometry in integer cross
products and casts to `double` only at the end. The **squared distance**
row is the same discipline: compare \|AB\|², never \|AB\|, until the final
answer. The **shoelace** and **Pick's theorem** rows are the polygon
area pair: shoelace gives the area in O(n); Pick relates area to lattice
point counts (A = I + B/2 − 1).

## C.4 The identities are tested

The book's discipline — Ch. 2 §2.7's "the template is code, and it gets
tested" — applies to a formula reference too.
`appendices/verify_formulas.py` recomputes every identity above with
exact integer arithmetic (Python's big ints, `math`, `fractions`), so
the appendix cannot carry a formula that does not hold. The script
checks, among others:

- **Fermat** aᵖ⁻¹ ≡ 1 for several bases mod 10⁹+7; **Euler** a^φ(9) ≡ 1
  mod 9 and φ(12) = 4;
- **inverses**: Fermat's inv 3 mod p = 333333336 (and it really
  inverts), extended-Euclid inv 6 mod 35 = 6, and the refusal
  gcd(2, 4) ≠ 1;
- **Euclid / Bézout / linear congruence** on the book's worked values,
  including the unsolvable 2x ≡ 1 (mod 4);
- **Legendre** exp₂(10!) = 8, cross-checked against 10!'s true
  factorization; **divisor count / sum** d(12) = 6, σ(12) = 28,
  cross-checked against brute enumeration;
- **modpow** against Python's `pow` on the corners (2¹⁰ mod 1000, 0⁰,
  3⁰, negative base, 123¹²³ mod p);
- **binomials** C(5,3), C(9,5), C(100,50) mod p, Pascal's rule and row
  sums exhaustively for n ≤ 15, **Catalan** C₀…C₄ = 1,1,2,5,14,
  **stars and bars** cross-checked by brute force, **inclusion–exclusion**
  against set enumeration;
- **geometry**: cross-product signs, the orientation predicate, dot
  product, squared distance, shoelace (unit square = 1, the 3-4-5
  triangle = 6), Pick's theorem on both, the centroid, point-in-box, and
  Andrew's monotone chain recovering the unit square's four corners.

Run it with `python3 appendices/verify_formulas.py`; it prints **63 OK
checks** and aborts on the first mismatch. The script is the appendix's
harness in the same sense a chapter's `run_tests.sh` is its chapter's:
the reference is only as good as the recomputation behind it.

## C.5 Pitfalls checklist

1. **Recalling a formula you cannot re-derive.** Every entry above has
   a chapter that derives it; a one-liner without its derivation is a
   misapplication waiting to happen (the chapter's whole argument).
2. **Fermat's inverse with a composite modulus.** aᵖ⁻² needs p prime;
   for arbitrary m use extended Euclid (Ch. 4 §4.5).
3. **A bare product mod a large modulus.** (a·b) mod m overflows `ll`
   once m exceeds ~3·10⁹; use `__int128` (Ch. 4 §4.5.1, App. A's
   `modpow`).
4. **Dividing in modular arithmetic.** There is no division mod m —
   multiply by the inverse (Ch. 4 §4.5); a "÷" in a modular solution is
   a bug unless it is an inverse.
5. **Legendre / divisor formulas off by the exponent convention.**
   Legendre sums ⌊n/pⁱ⌋ over *all* i with pⁱ ≤ n; stopping at p¹ loses
   the higher powers (Ch. 4 OP 4.7).
6. **Floating-point geometry where integers suffice.** Compare squared
   distances and integer cross products; cast to `double` only at the
   final answer (Ch. 16 §16.2.1's precision discipline).
7. **A formula applied outside its domain.** Pick's theorem needs a
   *lattice* polygon; CRT needs *pairwise coprime* moduli; stars and
   bars needs *identical* balls into *distinct* boxes. The domain is
   part of the formula.

## C.6 Colophon

*End of appendix. This is a reference sheet, not a code artifact — but
it is a tested one: `appendices/verify_formulas.py` recomputes every
identity in C.1–C.3 with exact integer arithmetic and reports **63 checks
passing** (it aborts on the first mismatch, so a passing run is proof
every listed formula holds as stated). Verification notes, honestly
recorded: every identity is carried from the chapter that derives it (Ch.
4 for number theory and combinatorics, Ch. 16 for geometry) and the
work values quoted in C.2 and C.4 (C(100,50) mod 10⁹+7 = 538992043,
Catalan C₀…C₄, d(12) = 6, σ(12) = 28, Legendre exp₂(10!) = 8, inv 3 mod
p = 333333336) are the same values the chapters' fixtures pin. The
appendix condenses the book's formulas; the script is the proof they are
not pasted on faith.*