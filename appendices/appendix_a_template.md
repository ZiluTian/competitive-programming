# Appendix A · The C++ Contest Template

> The one sentence to carry to the keyboard: **the template is pasted at
> minute 0, before the first problem is read — a skeleton that is never a
> surprise is a skeleton you can extend at 4:30 AM.**

This appendix is the team's paste-ready starter: one file,
`code/template.cpp`, that the keyboarder pastes into the judge's editor
the moment the contest opens (Ch. 17 §17.2, Ch. 19). It carries fast
I/O, the book's typedefs, and the team's small shared library — and
nothing else. The rule is Chapter 2 §2.7's: a template stores the things
you type on *every* problem and nothing more, because a template line
you do not understand is a line you cannot debug under the clock. This
appendix is the artifact that rule has been building toward since
Chapter 2; the chapter's `template.hpp` was the build-as-you-learn seed,
and this is the team's finished starter.

## A.1 The template

Paste this file verbatim. Every line is justified below; the header
comment (in the committed file) carries the usage ritual and the
testing discipline.

```cpp
#include <bits/stdc++.h>
using namespace std;

// ---- typedefs: the abbreviations the whole book uses (Ch. 2 §2.7) ----
using ll = long long;
using ull = unsigned long long;
using vi = vector<int>;
using vll = vector<ll>;
using pi = pair<int, int>;
using vpi = vector<pi>;

// ---- I/O: one call, first thing in main (§2.4) ----
inline void init_io() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
}

// ---- __int128 printing — no iostream support exists (§2.5) ----
inline void print128(__int128 x) {
    if (x < 0) {
        cout << '-';
        x = -x;  // never call with the minimum: -(INT128_MIN) is not representable
    }
    if (x == 0) {
        cout << '0';
        return;
    }
    string s;
    while (x > 0) {
        s += char('0' + int(x % 10));
        x /= 10;
    }
    reverse(s.begin(), s.end());
    cout << s;
}

// ---- floor/ceil division, positive b (§2.5) ----
// C++ integer division truncates toward zero; these give the mathematical
// floor/ceil for any a with b > 0.
inline ll floordiv(ll a, ll b) { return a >= 0 ? a / b : (a - b + 1) / b; }
inline ll ceildiv(ll a, ll b) { return a >= 0 ? (a + b - 1) / b : a / b; }

// ---- modular exponentiation: b^e mod m, m >= 1 (Ch. 4) ----
// Binary exponentiation, O(log e).  The __int128 cast guards the r*b and
// b*b products for any m < ~1.7e19; b is normalized into [0, m) so every
// intermediate is non-negative.
inline ll modpow(ll b, ll e, ll m) {
    ll r = 1 % m;
    b = ((b % m) + m) % m;
    while (e > 0) {
        if (e & 1) r = (ll)((__int128)r * b % m);
        b = (ll)((__int128)b * b % m);
        e >>= 1;
    }
    return r;
}

// ---- main skeleton: the only thing that changes per problem ----
#ifndef TEMPLATE_NO_MAIN
int main() {
    init_io();
    // --- solve here ---
    return 0;
}
#endif
```

## A.2 The sections, one by one

**The typedefs** (`ll`, `ull`, `vi`, `vll`, `pi`, `vpi`) are the
abbreviations the whole book uses from Chapter 2 §2.7 on. They are not
convenience for its own sake: `ll` is the type the bound arithmetic of
Chapter 1 §1.6.3 reaches for whenever a product can exceed 2·10⁹, and
`vi`/`vll` are the containers every solution's data lives in. A rename
here would ripple through every chapter, which is why the smoke test
checks their identity at compile time (A.4).

**`init_io()`** is Chapter 2 §2.4's two lines — `sync_with_stdio(false)`
and `cin.tie(nullptr)` — wrapped in one call so the keyboarder types it
once, first thing in `main`. The one-way-door caveat (§2.4.1: do not mix
with `printf`/`scanf` afterward) is a chapter lesson, not a template
comment.

**`print128`** exists because `__int128` has no `operator<<`
(§2.5.5). It is the escape hatch for the products that overflow `ll` —
the same products Chapter 19's overflow tripwire watches for. The
comment pins the one call it cannot take: the minimum `__int128`, whose
negation is not representable.

**`floordiv` / `ceildiv`** exist because C++ integer division truncates
toward zero (§2.5.4), and the mathematical floor/ceil idiom is four
characters longer than memory allows you to retype under pressure. Both
assume `b > 0`, which is the domain every contest problem's division
lives in.

**`modpow`** is the shared library's one borderline case. Chapter 2 §2.7
says algorithm implementations belong in your head, not your header —
and modular exponentiation *is* an algorithm. It is kept anyway because
it is memorized boilerplate that appears in nearly every number-theory
problem (Ch. 4): the team agrees on these six lines the way it agrees on
`floordiv`. The `__int128` cast guards the `r*b` and `b*b` products for
any modulus below about 1.7·10¹⁹, and `b` is normalized into `[0, m)` so
every intermediate is non-negative — the negative-base trap that a bare
`b % m` would leave open.

**The `main` skeleton** is the only thing that changes per problem:
`init_io()`, then the solution under the `// --- solve here ---` marker.
The `#ifndef TEMPLATE_NO_MAIN` guard exists so the smoke test can
include this file and exercise the helpers without dragging `main` along
(A.4) — the guard is test infrastructure, and it costs the keyboarder
nothing.

## A.3 How the team uses it

The ritual, from Chapter 17 §17.2 (the roles) and Chapter 19 (the
implementation under pressure):

1. **Minute 0, before reading a problem.** The keyboarder pastes
   `code/template.cpp` (or `cat`s it into the submission box). The
   skeleton is never a surprise, so the first problem's clock starts on
   the *model*, not on boilerplate.
2. **The solution goes under the marker.** `init_io()` stays; the
   `// --- solve here ---` comment is replaced by the solution. Nothing
   else in the file changes.
3. **The shared library is typed from memory, not copied.** The point of
   the template is that the keyboarder *knows* these lines; the file is
   the safety net, not the source. A team that pastes a helper it cannot
   explain has not learned it (Ch. 2 §2.7's 4:30 AM rule).

## A.4 The template is code, and it gets tested

Chapter 2 §2.7's discipline applies to the appendix's artifact too: the
template is tested against the exact bytes that get pasted.
`code/appendix_a_template/template_smoke.cpp` `#include`s
`code/template.cpp` with `TEMPLATE_NO_MAIN` defined, so it runs the
template's own helpers — not a copy — and exercises every piece on
fixed data:

- **compile-time typedef identity** — `static_assert(is_same<ll, long
  long>::value)` and friends, so a rename of `ll` fails to *compile*:
  the template cannot drift from its documentation;
- **`floordiv` / `ceildiv`** on positive and negative dividends (the
  truncation-toward-zero trap): `floordiv(-7, 2) == -4`,
  `ceildiv(-7, 2) == -3`, exact division its own floor and ceil;
- **`modpow`** on the book's worked values and edges: `modpow(2, 10,
  1000) == 24`, `modpow(3, 0, 7) == 1` (anything⁰), `modpow(0, 5, 7) ==
  0`, `modpow(-1, 3, 7) == 6` (negative base normalized), `modpow(2, 6,
  7) == 1` (Fermat, Ch. 4);
- **`print128`** on a value beyond `long long`'s range
  (`12345678901234567890`), on zero, and on a negative.

Every value is hand-derived, and `tests/template_smoke.out` is the
byte-exact capture of the program's output — a changed helper fails the
diff. The harness: `code/appendix_a_template/run_tests.sh`, **2/2 checks
passing** (the smoke fixture run twice — plain `-O2` and ASan/UBSan),
and `code/template.cpp` itself compiles with **zero warnings** under
`-std=c++20 -O2 -Wall -Wextra`.

## A.5 Pitfalls checklist

1. **Pasting a template you cannot extend.** Every line must be one the
   keyboarder can rewrite from memory at 4:30 AM (Ch. 2 §2.7).
2. **Mixing `printf`/`scanf` after `init_io()`.** `sync_with_stdio(false)`
   is a one-way door (§2.4.1); pick one I/O family per submission.
3. **`print128` with the minimum `__int128`.** Its negation is not
   representable; never call it with `INT128_MIN`.
4. **A bare `b % m` in `modpow`.** C++ modulo keeps the sign of the
   dividend; normalize `b` into `[0, m)` or a negative base leaks a
   negative intermediate.
5. **`floordiv`/`ceildiv` with `b ≤ 0`.** Both assume `b > 0`; a
   negative divisor inverts the floor/ceil relationship.
6. **Editing the template mid-contest.** The skeleton is fixed at minute
   0; a helper added under pressure is a helper nobody tested.

## A.6 Colophon

*End of appendix. Code: `code/template.cpp` (the paste-ready starter,
quoted verbatim in A.1) and `code/appendix_a_template/` (the smoke test,
its fixtures, and `run_tests.sh`). Verification notes, honestly
recorded: the quoted block in A.1 is a byte-exact capture of
`code/template.cpp` (lines 28–91, the code body); every helper value in
A.4 is hand-derived and captured in `tests/template_smoke.out`;
`code/template.cpp` compiles with zero warnings under `-std=c++20 -O2
-Wall -Wextra`; the smoke test passes 2/2 checks (plain `-O2` +
ASan/UBSan) via `./run_tests.sh`. The template is the artifact Chapter 2
§2.7's rule has been building toward — small on purpose, tested against
the exact bytes the team pastes.*
