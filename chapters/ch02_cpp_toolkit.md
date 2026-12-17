# Chapter 2 · C++ for Competitive Programming

> **Goal.** By the end of this chapter your C++ will be fast, correct, and
> — the hard part — *boring*. You will compile with the one command that
> matters (`g++ -std=c++20 -O2 -Wall -Wextra`) and treat every warning as
> a confession; you will know every container in the essential STL well
> enough to pick one without thinking, including the two traps they carry
> (unordered iteration order is unspecified; `bitset` is compile-time
> sized); you will read input at full speed with the EOF idiom and never
> be ambushed by a stray newline again; you will do overflow arithmetic
> the way accountants do it — widen first, ask second — and know the
> exact ceilings of every integer type cold; you will have watched five
> undefined-behavior bugs get named, located to the line, and diagnosed
> by real sanitizer output; and you will leave with a personal template
> and a test harness, because a contest programmer without either is
> debugging in the dark. The thesis of the chapter: **C++ gives you
> speed by handing you responsibility. Every container, every operator,
> every optimization is a contract — and the compilers' job is to enforce
> none of it. This chapter is about knowing the contracts, and building
> the harness that catches you when you break them.**

This is the book's toolkit chapter, and it is shaped differently from
every chapter after it. The algorithm chapters cite real problems from
CSES, Codeforces, and friends, because algorithms are learned against
real judges. This chapter cites none: its job is the *language and the
workflow*, and the way to practice those is original drills written for
the book — six of them below (§2.10), every one with a committed,
oracle-verified solution. The one thing this chapter borrows from the
rest of the book is the harness pattern: ten programs, 26 fixtures,
a two-pass test runner, and two stress suites whose oracles share no
code with the solutions. Every output line quoted in this chapter was
produced by running the committed code; every sanitizer message is
real, captured from `ub_demos/run_ub_demos.sh` on g++ 13.3.0 (Ubuntu
24.04) — none of them is reconstructed from memory.

**Code for this chapter** lives in `code/ch02_cpp_toolkit/`. Every
program is a complete, tested solution you can compile and run:

```bash
cd code/ch02_cpp_toolkit
./run_tests.sh              # compiles all 10 programs, runs 26 fixtures
                            # twice: plain -O2, then ASan+UBSan (52 checks)
cd ub_demos && ./run_ub_demos.sh   # the five UB demos under their detectors
```

Difficulty tags: 🟢 easy · 🟡 medium · 🔴 hard.

**Every practice problem is inlined in this chapter.** Each "Try it"
section carries the full statement, a worked example that is a committed
test fixture, and the solution sketch; nothing is left for the reader to
go find.

## 2.1 Why C++ wins here — and what it costs you

A contest second is a budget. Judges typically allow one to a few
seconds per test case, and the workhorse budget rule of the whole book
is roughly **10⁸ simple operations per second** — Chapter 3 turns that
rule of thumb into a full constraint-reading skill, but you can already
use it: with n, q ≤ 2·10⁵ (the most common ICPC-shaped constraint pair),
an O(n log n) solution runs in a few million operations — hundreds of
times inside budget — while an O(n²) solution needs 4·10¹⁰ and is dead
on arrival. Python can absolutely *write* an O(n log n) solution; the
question is whether the interpreter's per-operation cost keeps it inside
the budget once the constant factors (interpreter dispatch, object
allocation, no native integers) are counted. C++ answers that question
with compiled machine code and 64-bit integers as first-class citizens,
and it does so with a standard library — the STL — that has already
contained, sorted, hashed, heapified, and bit-set everything a
contestant will ever ask for.

That is the prize. The price is the subject of this chapter: C++ is a
loaded language. `v[i]` does not check that `i` is in bounds. `x + y`
on signed integers does not check that the result fits. Reading an
uninitialized variable does not warn you unless you ask it to — and
even then, only if the optimizer can see far enough. None of these are
"gotchas" in the trivia sense; they are the language's delegation of
responsibility from the runtime to you. Undefined behavior (UB) is not
"the program does something weird sometimes." UB means the standard
makes **no** promise, which in practice means the optimizer is allowed
to assume the UB never happens — and then delete the code paths that
handle your "impossible" cases. §2.6 watches that happen, five times,
with the sanitizer output as the witness.

The rest of the chapter is the toolbox that makes the price payable:
the one compile command (§2.2), the essential STL (§2.3), fast I/O
(§2.4), overflow discipline (§2.5), the five UB bugs and their
detectors (§2.6), a personal template (§2.7), the local-debugging
harness (§2.8), a pitfalls checklist (§2.9), and six original practice
problems (§2.10).

## 2.2 Compiling: one command, and the warnings that matter

Every program in this book compiles with:

```bash
g++ -std=c++20 -O2 -Wall -Wextra -o solution solution.cpp
```

That is the whole command you need on contest day (judges run their own
compiler settings; this is what you run locally so your local binary
behaves like your submitted one). The flags, and why each is there:

| Flag | What it does | Why you care |
|---|---|---|
| `-std=c++20` | Language level | The book's baseline. C++20 adds nothing you need on day one; it just stops old-standard accidents. |
| `-O2` | Optimization | What you must test against: UB and overflow bugs surface (or vanish) at the optimization level the judge uses. `-O0` hides bugs `-O2` shows. |
| `-Wall -Wextra` | Warnings | Not noise. See below — this chapter's fifth UB bug is *caught by a warning alone*. |
| `-g` | Debug info | For sanitizer line numbers and gdb (§2.6, §2.8). Harmless in submissions. |

The book's own harness adds two more, both visible in
`code/ch02_cpp_toolkit/run_tests.sh`: the fixture pass compiles exactly
as above, and the sanitizer pass compiles with
`-O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all` — one
optimization level down (sanitizers and `-O2` interact badly enough to
confuse line numbers) with every UB check a hard error instead of a
warning.

**Warnings are confessions, not noise.** The default posture — scroll
past warnings, compile anyway — is how UB survives to the judge. Two
examples from this very chapter's code:

- `ub_demos/ub5_uninitialized.cpp` reads a local variable on a code
  path where it was never assigned. No sanitizer here catches that
  (§2.6.5); the *compiler* does: `g++ -O2 -Wall -Wextra` prints
  `warning: 'best' may be used uninitialized [-Wmaybe-uninitialized]`.
  That warning is the whole diagnosis.
- The same file, compiled with `-fsyntax-only` instead of a real
  compile, prints **nothing** — the analysis behind
  `-Wmaybe-uninitialized` lives in the optimizer's passes, and
  `-fsyntax-only` never runs them. A warning system that stays silent
  because you checked the wrong way is worse than none.

The rule for the rest of the book: **compile clean under `-Wall
-Wextra`, or explain every warning in a comment.** A warning you cannot
explain is a bug you have not met yet.

## 2.3 The essential STL — with its two traps demonstrated

The reference component for this section is
`code/ch02_cpp_toolkit/ref_stl_demo.cpp`: one block per container,
fixed input-free output, pinned line-by-line by
`tests/ref_stl_demo_demo.out`. Below, the output quoted is the real
committed output. The tour is deliberately ordered by how often you
will reach for each thing.

### 2.3.1 vector — the default array

`vector<int>` is a dynamic array: contiguous storage, `push_back`
amortized O(1), random access O(1), and a `size()` that is always
truth. It is the default answer to "a sequence of numbers" so often
that the book uses `vi`/`vll` typedefs for it from §2.7 on.

```cpp
vector<int> v = {5, 3, 5, 1};
v.push_back(4);
sort(v.begin(), v.end());
```

```text
vector: size=5 contents=1 3 4 5 5 front=1 back=5
```

`sort` on the `[begin, end)` range is O(n log n) and needs only a
`<` — Chapter 5 §5.1 owns comparators, ties, and the total-order
contract; here the point is just that the verb exists and is one line.

### 2.3.2 string — a vector<char> with syntax

```text
string: size=11 substr(0,4)=comp find("pet")=3 s[2]=m
string: after append size=12 back=!
```

`substr(pos, len)`, `find`, `+=`, `back()` — everything you need for
the string-processing chapters ahead (Chapter 12). Note `s[2]` is
unchecked, like every `operator[]` in the library: in bounds, `s[2]`
is `'m'`; one past the end is UB, not an exception.

### 2.3.3 array — fixed size, zero surprises

```text
array: size=5 sorted=1 1 4 5 9 get<2>=4
```

`array<int, 5>` is a stack object with no heap, no size growth, and a
compile-time size. Use it when the size is a constant you know at
write time (a 3×3 grid, a 26-letter alphabet map).

### 2.3.4 pair / tuple — structured bindings and lexicographic order

```text
tuple: 3 three 3.5
tuple: sorted pairs: 1:alice 2:amy 2:bob
```

`auto [num, word, real] = t;` unpacks a tuple by position. Pairs and
tuples sort lexicographically — compare first, break ties by second,
and so on — which is why `(score, name)` pairs sort into leaderboards
for free (OP 2.4 below does the same job with a heap; Chapter 5 §5.1.2
does it with `sort`).

### 2.3.5 deque — both ends, O(1)

```text
deque: size=4 front=1 back=4
```

`push_front` AND `push_back`, both amortized O(1). The price vs
`vector` is memory layout (chunked, not contiguous) — irrelevant in
contests except when you need raw pointers to elements. Monotonic
deques (Chapter 6 §6.3) are this container plus discipline.

### 2.3.6 set / map — sorted, deduplicated, logarithmic

```text
set: contents=1 3 5 count(5)=1 count(4)=0
map: in key order: apple=3 pear=5
```

Ordered containers: iteration is in key order, `insert`/`erase`/`count`
are O(log n), duplicates are rejected (`set` dropped the second 5 —
`{5, 1, 5, 3}` iterates as `1 3 5`). `map` is `set` with values;
`map[k]` on a missing key **inserts** a value-initialized one (that is
how `cnt["pear"] = 2; cnt["apple"] = 3;` above works, and how a
frequency counter writes itself — OP 2.2).

### 2.3.7 unordered_map — trap #1: iteration order is UNSPECIFIED

```text
unordered_map: size=2 count("pear")=1 count("banana")=0 keys(sorted)= apple pear
```

Hash tables give O(1) average `count`/`insert` — the fastest frequency
counter in the library — but their iteration order is **unspecified**:
it may vary between library versions, between runs, even between
insertion histories. A solution that prints "the first key seen" or
breaks ties "by iteration order" is a solution whose answer changes
when the judge's compiler changes. The demo's honest pattern: collect
the keys, `sort` them, then print — the output line above shows
`keys(sorted)= apple pear` for exactly that reason. OP 2.2's tie rule
("most frequent, ties → smallest value") is stated over *values*, not
over iteration order, and its solution never depends on the hash
order.

### 2.3.8 priority_queue — the comparator points the wrong way on purpose

```text
priority_queue: max-heap pops: 9 7 3 1
priority_queue: min-heap pops: 1 3 7 9
```

`priority_queue<int>` is a max-heap by default: `top()` is the
greatest. The twist that trips everyone: the third template parameter
is a comparator `Comp`, and the queue puts the element that is
greatest **under Comp** on top. With the default `less`, "greatest
under less" is the maximum — the default max-heap. With
`greater<int>`, `Comp(a, b)` reads "a is greater than b", so the
element that is greatest under `greater` — the one no other element
is greater than — is the SMALLEST number. Hence the min-heap line
above (`1 3 7 9`) is the proof. The working rule the rest of the book
uses: **write Comp(a, b) = "a is better than b" and the queue tops the
WORST kept element** — which is exactly the eviction structure OP 2.4
below is built on, and the same convention Chapter 5 §5.1.1
formalizes.

### 2.3.9 bitset — trap #2: fixed size, and strings are most-significant-first

```text
bitset: to_string=00001101 count=3
bitset: after flip(1) set(5) to_string=00101111
bitset: b&c=00000111 b|c=00101111 b^c=00101000
bitset: b<<2=10111100 test(4)=0
```

`bitset<N>` is N bits with whole-word operations — `&`, `|`, `^`,
`~`, `count()`, `test()`, `set()`, `reset()`, `flip()` — running
64 bits per machine instruction. Two things to internalize:

1. **N is a compile-time constant.** `bitset<100001>` allocates
   100001 bits whether you use them or not; there is no runtime-sized
   bitset (the runtime-sized alternative is `vector<bool>`, at the
   price of slower whole-word operations and a proxy-reference
   `operator[]` — you cannot take a `bool&` to its elements).
2. **The string form is most-significant-first.**
   `bitset<8>("00001101")` sets bits 0, 2, 3 — read the string right
   to left. And the last line above is a twofer: `b << 2` returns a
   NEW bitset (the shift's result has bit 4 set), while `b.test(4)`
   probes the ORIGINAL `b` — bit 4 unset, `0`. Shifts do not mutate.

OP 2.5 below is the drill: set algebra over a universe of 10⁵ with
`bitset`, and the stress suite checks every answer against Python
`set` operations — a different mechanism entirely.

## 2.4 Fast I/O, the EOF idiom, and the newline trap

The reference component is `code/ch02_cpp_toolkit/ref_io_demo.cpp`,
driven by the real fixture `tests/ref_io_demo_demo.in` — the EOF
behavior below is real, not simulated.

### 2.4.1 The setup: two lines, once, first

```cpp
ios::sync_with_stdio(false);
cin.tie(nullptr);
```

`sync_with_stdio(false)` detaches C++ streams from C's `stdio`
buffers; `cin.tie(nullptr)` unties `cin` from `cout` so an output no
longer flushes the input before every read. Together they are the
difference between cin being "fast enough for 10⁵ numbers" and "fast
enough for 10⁷" — which matters the moment I/O is your bottleneck
(OP 2.1's whole job is reading). Two cautions, both real:

- **It is a one-way door.** Once `false`, it never goes back to
  `true`. Fine for a program that starts at `main` and ends at
  `return`; wrong for anything that mixes `printf` and `cout`
  afterwards (their buffers will interleave unpredictably).
- It buys nothing if you then print with `endl` in a loop — `endl`
  flushes; use `'\n'`.

### 2.4.2 The EOF idiom: while (cin >> x)

```cpp
long long x, count = 0, sum = 0;
while (cin >> x) {
    ++count;
    sum += x;
}
```

Extraction returns the stream, which converts to `false` at end of
file (or on malformed input) — so this loop reads "until the input is
spent", with no count header to parse. On the fixture
`5\n10 20\n30 40 50\n` it reads **six** integers — the leading `5` is
just another token, there is no header — for a sum of 155:

```text
tokens: read 6 integers, sum = 155
tokens: eof is set: yes (the stream is spent; that is what EOF means)
```

That last line is the honest definition of EOF you will meet again:
the stream is not "broken", it is *spent* — `eof()` is set, and every
later read fails the same way. (OP 2.1 is this idiom with count, sum,
max, and min accumulated in one pass.)

### 2.4.3 The newline trap: getline after >>

The single most common I/O bug in C++ contests, demonstrated on the
same data inside the demo:

```cpp
int n;
cin >> n;              // reads 5, stops BEFORE the newline
string line;
getline(cin, line);    // returns the EMPTY rest of the extraction line
```

```text
trap: getline right after >> returns '' (length 0)
fix: subsequent getline calls read real lines:
fix:   10 20
fix:   30 40 50
```

`>>` leaves the newline in the stream; `getline` reads "up to and
including the next newline" — so it immediately consumes that leftover
newline and returns empty. The fix is either the empty `getline`
above (it IS the fix: it ate the newline, so every LATER `getline`
reads a real line) or the classic `cin.ignore(numeric_limits<streamsize>::max(), '\n')`
— same effect, more typing. The demo's output shows both halves: the
trap line, then the three real lines read correctly after it.

When your input is line-shaped (OP 2.6 reads a whole bracket string
with one `getline`), `getline` is the right tool and the trap does not
arise — the rule is just: **pick one reading style per stream, or pay
the newline tax explicitly.**

## 2.5 Overflow discipline: the accountant's way

The reference component is `code/ch02_cpp_toolkit/ref_overflow_demo.cpp`
— and it lives by one rule: it never executes undefined behavior.
Every unsafe operation is *described*; every unsafe execution happens
in §2.6, under sanitizers. The numbers below are the real output.

### 2.5.1 The ceilings, cold

```text
widths: sizeof(int)=4 sizeof(long long)=8
widths: INT_MAX=2147483647 INT_MIN=-2147483648
widths: LLONG_MAX=9223372036854775807 LLONG_MIN=-9223372036854775808
```

An `int` is 32 bits: ceiling ≈ 2.1·10⁹. A `long long` is 64 bits:
ceiling ≈ 9.2·10¹⁸. The contest arithmetic that decides which you
need is always a product or a sum of constraint-scale quantities:

- n, q ≤ 2·10⁵ with values ≤ 10⁹ → a sum of all values reaches
  2·10¹⁴ — fits `long long` with ~46,000× to spare, does NOT fit
  `int` (off by a factor of ~10⁵).
- Chapter 5's pair sums reached 2·10⁹ — those fit `int32` by only a
  ~7% margin (2·10⁹ < 2.147·10⁹), which is why that chapter's audit
  had to check the arithmetic four times. Margins that small are a
  smell: if a quantity is within 2× of an integer ceiling, one
  constraint tweak away from UB, widen it.
- Products of two `long long`s (10¹⁸ × 10¹⁸ = 10³⁶) fit NEITHER —
  that is what `__int128` (§2.5.5) and OP 2.3 below are for.

The working rule: **any quantity that is a sum or product of
constraint-scale numbers is `long long` until proven otherwise.**
`int` is for indices, loop counters, and values you know are small.

### 2.5.2 Unsigned wraps; signed does not

```text
unsigned: 0u - 1u = 4294967295
unsigned: 4294967295u + 2u = 1
```

Unsigned arithmetic is defined modulo 2ᴺ — `0u - 1u` is not UB, it is
4294967295, and `4294967295u + 2u` wraps to 1. This is why "unsigned
underflow" bugs are *detectable* (the result is a specific, huge
number) while signed overflow is not (it is UB — the compiler may
assume it never happens). It is also why contest code rarely uses
unsigned: the wrap is defined, but the *reasoning* around it
(`for (unsigned i = n - 1; i >= 0; --i)` never terminates — when
`i` wraps, it is 4294967295, never ≥ 0 false) is a classic trap.
Signed, with `long long` headroom, is the boring correct default.

### 2.5.3 Widen before you multiply

```text
safe: (long long)a * b = 10000000000
safe: a * (long long)b = 10000000000
```

With `a = b = 100000` (each fits `int`), the PRODUCT does not. The
cast goes on ONE operand and the other is promoted — `(long long)a * b`
computes in 64 bits. Writing `a * b` and casting the result,
`(long long)(a * b)`, is too late: the multiplication already
overflowed (as UB) before the cast sees anything. The demo never runs
the unsafe version — that is §2.6.2's job, with UBSan watching.

### 2.5.4 Division truncates toward zero; the remainder takes the dividend's sign

```text
division: -7 / 2 = -3   -7 % 2 = -1
division: 7 / -2 = -3   7 % -2 = 1
division: -7 / -2 = 3   -7 % -2 = -1
identity: (a/b)*b + a%b == a for a=-7, b=2: yes
```

C++ `/` truncates toward ZERO (not toward −∞ like Python's `//`), and
`%` takes the sign of the DIVIDEND. The identity
`(a/b)*b + a%b == a` holds for every sign combination — it is the
specification. When you need floor or ceiling division with a
positive divisor (grid indexing, "how many boats for p people"),
use the two idioms from the demo:

```cpp
long long floordiv(long long a, long long b) { return a >= 0 ? a / b : (a - b + 1) / b; }
long long ceildiv(long long a, long long b) { return a >= 0 ? (a + b - 1) / b : a / b; }
```

```text
floordiv: -7/2 -> -4   ceildiv: -7/2 -> -3
floordiv: 7/3 -> 2   ceildiv: 7/3 -> 3
ceildiv use: 10 people, boats of 3 -> 4 boats
```

Both are in the template (§2.7) because you will type them a dozen
times per contest. (For positive operands — the overwhelmingly common
contest case — `ceildiv(a, b) == (a + b - 1) / b` is all you need;
the negative branches exist because the identities must hold for the
stress suite's negative inputs too.)

### 2.5.5 __int128: 127 value bits, and no iostream support

```text
int128: 10^18 * 10^18 = 1000000000000000000000000000000000000
int128: max = 170141183460469231731687303715884105727
```

`__int128` (a GCC/Clang extension, present on every judge that matters
for ICPC) holds 127 value bits — 2¹²⁷ − 1 = the 39-digit number
above. Two rules: it has **no `operator<<`**, so every program using
it carries the `print128` helper (§2.7's template does); and building
its maximum must avoid signed-shift UB itself — the demo computes
2¹²⁷ − 1 via an *unsigned* shift,
`(__int128)((unsigned __int128)~(unsigned __int128)0 >> 1)`, because
the obvious `(1 << 127) - 1` overflows `__int128` at compile time
(g++ says so with `-Woverflow` — the one constant-expression overflow
this chapter refuses to ship). When you need it: products of two
values near 10¹⁸, or exact arithmetic past 10¹⁹. OP 2.3 below is the
drill, and its oracle is Python's arbitrary-precision `int` — the
language that never overflows, checking the language that must.

## 2.6 Undefined behavior: five demos, real diagnostics

UB is the chapter's central villain, so it gets its own directory:
`code/ch02_cpp_toolkit/ub_demos/`. Five programs, five bug classes,
five detectors — and `run_ub_demos.sh` builds and runs each with the
detector that catches it. Everything quoted below is captured output
from that script on g++ 13.3.0 (Ubuntu 24.04) — the quotes are verbatim
from one run, so the PIDs, addresses, and stack frames shown are from
that run and will differ on your machine.

| # | Bug class | Demo | Detector |
|---|---|---|---|
| 1 | Out-of-bounds access | `ub1_out_of_bounds.cpp` | AddressSanitizer |
| 2 | Signed integer overflow | `ub2_signed_overflow.cpp` | UndefinedBehaviorSanitizer |
| 3 | Null pointer dereference | `ub3_null_deref.cpp` | AddressSanitizer |
| 4 | Use-after-free | `ub4_use_after_free.cpp` | AddressSanitizer |
| 5 | Uninitialized read | `ub5_uninitialized.cpp` | the COMPILER (`-Wmaybe-uninitialized`) |

The mental model first: **UB is not a runtime error the language
defines — it is the absence of any definition.** The optimizer is
entitled to assume UB never happens. That sounds academic until it
deletes your error handling: code like `if (n < 0) { handle error; }`
can have the branch REMOVED when `n` is unsigned-by-contract, because
"n < 0" is impossible in a world where UB never occurs. The five demos
are the five ways contestants actually violate the contracts.

### 2.6.1 Out of bounds: the subscript is pointer arithmetic

```cpp
vector<int> v(5);            // indices 0..4 are legal
for (int i = 0; i <= 5; ++i) // THE BUG: <= where < is meant
    v[i] = i * i;
```

Compiled with `-fsanitize=address`, the write at `i == 5` is caught
at the exact instruction:

```text
==3789285==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x503000000054 at pc 0x... bp 0x... sp 0x...
WRITE of size 4 at 0x503000000054 thread T0
    #0 0x... in main .../ub_demos/ub1_out_of_bounds.cpp:16
...
0x503000000054 is located 0 bytes after 20-byte region [0x503000000040,0x503000000054)
...
SUMMARY: AddressSanitizer: heap-buffer-overflow .../ub_demos/ub1_out_of_bounds.cpp:16 in main
```

Three gifts in that report: the bug is a WRITE (not a read — reads
corrupt silently, writes corrupt *now*); it is "0 bytes after
20-byte region" — the vector's 5 ints × 4 bytes, i.e., exactly one
element past the end; and the SUMMARY line names file and line.
Without the sanitizer, the same code compiles, runs, and may even
print the right answer — while corrupting whatever lives next door.
`v.at(i)` would have thrown instead (bounds-checked, at the cost of a
branch and an exception path); the contest default stays `[]` plus
sanitizers in development.

### 2.6.2 Signed overflow: the report names the operation

```cpp
int a = 2000000000;
int b = a + a;  // UB: 4e9 cannot be represented in int
```

Compiled with `-fsanitize=undefined` (default mode: report and
recover), the run produces:

```text
ub2_signed_overflow.cpp:19:9: runtime error: signed integer overflow: 2000000000 * 2 cannot be represented in type 'int'
a + a printed as int: -294967296
widened first: 4000000000
```

Read every line of that. The report names the file, line, the exact
operation, and the exact operands. Note the shape of the reported
operation — `2000000000 * 2`, where the source says `a + a`: the
addition was rewritten somewhere between source text and
instrumentation, and the report describes the program as compiled,
not as written. (A two-variable variant of the same source reports
`2000000000 + 2000000000` — the report is always the compiled form.) Then the program CONTINUES — UBSan's
default mode recovers — and prints `-294967296`, which is
4·10⁹ − 2³²: the two's-complement wrap. That number is what UBSan's
recovery mode produced; it is NOT a promise about what a plain
`-O2` build does. A plain build has no obligation to wrap at all —
it may print anything, or compile the "impossible" branches away.
The last line is the fix: widen first, `(long long)a + a`, and the
same computation is defined and correct.

### 2.6.3 Null dereference: ASan turns "Segmentation fault" into a diagnosis

```cpp
int* p = nullptr;
*p = 42;            // UB: dereferencing null
```

```text
==3789383==ERROR: AddressSanitizer: SEGV on unknown address 0x000000000000 (pc 0x... bp 0x... sp 0x... T0)
==3789383==The signal is caused by a WRITE memory access.
==3789383==Hint: address points to the zero page.
    #0 0x... in main .../ub_demos/ub3_null_deref.cpp:15
SUMMARY: AddressSanitizer: SEGV .../ub_demos/ub3_null_deref.cpp:15 in main
```

Bare Linux would say `Segmentation fault` and nothing else. ASan
intercepts the fault and tells you the address (zero — the null page),
the access type (WRITE), and the faulting line. In contests the null
dereference usually arrives via a `find()` that returned `end()`, or
a pointer into a freed structure — the report's line number is the
whole difference between "RE on test 7" and a fix.

### 2.6.4 Use-after-free: the report shows BOTH stacks

```cpp
int* p = new int(42);
delete p;             // memory returned to the allocator
cout << "stale read: " << *p << '\n';  // UB: p dangles
```

```text
==3789390==ERROR: AddressSanitizer: heap-use-after-free on address 0x502000000010 at pc 0x... bp 0x... sp 0x...
READ of size 4 at 0x502000000010 thread T0
    #0 0x... in main .../ub_demos/ub4_use_after_free.cpp:18
...
freed by thread T0 here:
    #1 0x... in main .../ub_demos/ub4_use_after_free.cpp:17
...
previously allocated by thread T0 here:
    #1 0x... in main .../ub_demos/ub4_use_after_free.cpp:16
SUMMARY: AddressSanitizer: heap-use-after-free .../ub_demos/ub4_use_after_free.cpp:18 in main
```

The pointer still holds the old address, so the code reads fine to
the human eye — but the memory belongs to the allocator now. ASan
quarantines freed blocks, catches the very next dereference, and —
the real gift — prints the FREE stack (line 17) and the ALLOCATION
stack (line 16) beside the bad read (line 18). When the dangling
pointer is ten frames away from its `delete`, those two stacks are
how you find out WHICH free was premature. (Contest C++ rarely uses
`new`/`delete` directly — the same bug arrives via iterators
invalidated by `push_back`, references into a resized vector, or
`string_view`s into a modified string.)

### 2.6.5 Uninitialized reads: the one bug class the sanitizers here miss

```cpp
int first_positive(const vector<int>& a) {
    int best;                       // indeterminate: no initializer
    for (int x : a) {
        if (x > 0) {                // assigned ONLY on this path
            best = x;
            break;
        }
    }
    return best;                    // UB if the loop never assigned
}
```

The classic contest shape: loop, assign inside a conditional, use the
result after — with no guarantee the loop ever ran the assignment.
AddressSanitizer tracks memory *validity*, not *initialization*;
UBSan's supported checks do not include indeterminate reads. (The
detector for this class is MemorySanitizer, which requires an
instrumented libc++ and is impractical with system GCC — verified:
this file compiled with `-fsanitize=address,undefined` runs the bad
path silently, exit code 0.) What catches it is the compiler itself:

```text
ub5_uninitialized.cpp:42:12: warning: 'best' may be used uninitialized [-Wmaybe-uninitialized]
   42 |     return best;                    // UB if the loop never assigned
      |            ^~~~
ub5_uninitialized.cpp:35:9: note: 'best' was declared here
   35 |     int best;                       // indeterminate: no initializer
```

And the runtime behavior when you ignore the warning, from the same
script's run section:

```text
with positive: 5
all negative:  -2
```

The `all negative` line is UB — `-2` is whatever the stack slot held
from its last use (five consecutive runs of this build printed `-2`,
a relic of the input vector's last element). It is not computed; it
is memory archaeology, and it differs between builds, inputs, and
machines. Three lessons bundled in one demo: (1) `-Wall -Wextra` is
the uninitialized-memory detector, and it only works on a REAL
compile — `-fsyntax-only` never runs the analysis and stays silent;
(2) the bug hides behind smoke tests that happen to exercise the
assigned path; (3) `int best = LLONG_MIN;` or restructure-the-loop is
the fix — initialization is one token.

## 2.7 Building your personal template

A contest template stores the things you type on EVERY problem — I/O
setup, typedefs, the two or three helpers you rewrite constantly — and
NOTHING else. Algorithm implementations belong in your head, not your
header: a template line you don't understand is a line you can't
debug at 4:30 AM, and a template you can't extend is a liability.
This book's seed template is `code/ch02_cpp_toolkit/template/template.hpp`,
and it is deliberately small:

```cpp
#pragma once
#include <bits/stdc++.h>
using namespace std;

using ll = long long;
using ull = unsigned long long;
using vi = vector<int>;
using vll = vector<ll>;
using pi = pair<int, int>;
using vpi = vector<pi>;

inline void init_io() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
}

inline void print128(__int128 x);      // §2.5.5 — no iostream support
inline ll floordiv(ll a, ll b);        // §2.5.4
inline ll ceildiv(ll a, ll b);         // §2.5.4
```

(Elisions shown; the committed file has the full bodies.) Four
decisions, each earned earlier in the chapter: the typedefs are the
abbreviations the rest of the book uses from here on; `init_io` is
§2.4's two lines, one call, first thing in `main`; `print128` exists
because `__int128` has no `operator<<` (§2.5.5); `floordiv`/`ceildiv`
exist because integer division truncates toward zero (§2.5.4) and the
correct idiom is four characters longer than memory allows you to
retype under pressure.

**The template is code, and it gets tested.**
`template/template_smoke.cpp` includes the header and exercises every
piece on fixed data — including compile-time checks that the typedefs
are what they claim to be:

```cpp
static_assert(is_same<ll, long long>::value, "ll must be long long");
static_assert(is_same<vi, vector<int>>::value, "vi");
```

If a future edit renames `ll` to something else, the smoke test fails
to COMPILE — the template cannot drift from its documentation without
the harness noticing. The committed fixture
`tests/template_smoke_demo.out` pins the runtime half: 10³⁶ printed
through `print128`, a negative value, and the four floor/ceil results
`-4 -3 2 4`.

Two closing notes. First, the book's FINAL contest template is
Appendix A (`code/template.cpp`) — this chapter's header is its seed,
grown by the chapters that follow; when Appendix A lands, it will
contain everything here plus the structures the algorithm chapters
earn. Second, on a team this is a shared artifact, agreed on day one
and known to all three members: a template nobody on the team
understands is slower than no template at all.

## 2.8 Local debugging: the harness IS the methodology

Everything above was developed — and every claim above was verified —
against one workflow, and this section is that workflow, because the
debugging method and the testing method are the same thing.

**The two-pass runner.** `run_tests.sh` compiles every program twice:
plain `-std=c++20 -O2 -Wall -Wextra` for the fixture pass, then
`-O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all` for
the sanitizer pass, and runs the same fixtures under both — 26
fixtures, 52 checks. A program that passes plain and fails sanitized
has UB; a program that fails both has a logic bug. The split tells you
which kind of bug you have before you read a single line.

**Fixtures are hand-derived first.** `tests/make_fixtures.py` carries
every fixture's expected output as a HAND-DERIVED string (worked
examples plus edge cases), compiles each program, runs it, and writes
the fixture only if program output == hand derivation. The script also
re-verifies on every later run — edit a `.cpp`, and a stale fixture
fails loudly instead of silently passing.

This discipline caught ME, twice, in this chapter's own fixture
design — both times in the same example (OP 2.1's
`5\n10 20\n30 40 50\n`):

1. I hand-computed the sum as 157. The program said 155. The program
   was right — 5+10+20+30+40+50 = 155 — and my mental arithmetic had
   dropped the leading `5`, which is a data token like any other
   (§2.4.2). A comment in `ref_io_demo.cpp` repeating the wrong sum
   was caught by the same assert.
2. Then I hand-computed the minimum as 10. The program said 5. Same
   dropped token: the minimum over all SIX tokens is 5.

The lesson is not "be careful." It is structural: **a hand-derived
expectation is a HYPOTHESIS; program-plus-oracle agreement is
EVIDENCE.** Write the expectation, let the machine adjudicate, and
never let a fixture be written by simply running the solution and
pasting its output — that direction makes the fixture a mirror of the
bug instead of a check on it.

**Stress suites: oracles that share no code.** Two scripts, two seeds:

- `stress_tests/stress_ops.py` (seed 212121, 100 iterations per OP):
  random instances through every OP, each answer cross-checked against
  `tests/oracles.py` — Python builtins for the EOF stats,
  `collections.Counter` for the frequency counter, Python's
  arbitrary-precision ints for the tripwire, a plain sort for the
  heap, Python `set` operations for the bitset queries, and
  adjacent-pair STRIPPING plus interval containment for bracket
  balance (the C++ solution uses an opener stack; the oracle never
  touches one — agreement between two different mechanisms means
  something, agreement between two copies of the same idea means
  nothing).
- `stress_tests/stress_scales.py` (seed 232323, 3 rounds): every OP at
  its stated maximum — n = 2·10⁵ accumulators, 2·10⁵ tripwire queries
  including all twelve exact int64 boundary rows (2⁶³−1 fits, 2⁶³
  does not; −2⁶³ fits, −2⁶³−1 does not), k = 10⁵ with a score range
  of four so every heap slot is a tie, depth-49998 bracket nesting,
  and a 10⁵-character wall of openers. This is the suite that catches
  what n = 80 random instances cannot: the accumulator that is fine
  small and overflows big, the comparator that never sees a tie.

The scale suite also caught a bug — in its own generator. Its first
version built the bitset instance with a `while total < 10**6` loop
that wrote ~667 set lines while the header declared `m = 200`; the
C++ program read 200 sets, then parsed the leftover set lines as
QUERIES, read out-of-bounds set indices, and died of SIGSEGV. The
program was right — its input violated the problem's contract — and
the fix was the generator writing exactly `m` sets. The standing rule
that fell out: **when a stress instance fails, suspect the generator
first.** The instance is code too, and code that produces
out-of-contract inputs produces out-of-contract crashes.

**asserts, and what they cannot do.** Keep `assert` in contest code —
it is one token and it fires on contract violations (`assert(lo <= hi)`,
`assert(!q.empty())`). But remember what an assert checks: a
condition YOU thought to write. It cannot catch the UB you did not
think of — that is the sanitizer pass's job, and §2.6's five demos are
the inventory of what it catches.

**When you need to step.** gdb is installed and sufficient: compile
that one file with `-g -O0`, `break main` (or the suspect function),
`run < tests/fixture.in`, then `next`/`print`. For contest-shaped
bugs the harness above usually finds them first; gdb is for the bugs
the harness cannot express.

## 2.9 Chapter pitfalls checklist

The chapter's bugs first — every one of these actually happened during
this chapter's development, in this harness:

1. **Hand-derived expectations are wrong more often than you think.**
   Two errors in one example (§2.8): the sum 157-for-155 and the
   min 10-for-5, both from dropping the leading token. Structure the
   fix: expectations are hypotheses, the machine adjudicates.
2. **The stress generator can be the bug.** The scale suite's first
   bitset generator wrote more set lines than its header declared;
   the program's SIGSEGV was correct behavior on invalid input
   (§2.8). Suspect the generator first.
3. **A sanitizer build is not the same build.** The sanitizer pass
   runs at `-O1`, the fixture pass at `-O2`: UB and overflow bugs
   surface at the level the JUDGE uses, and the optimizer's
   assumptions are part of what you are testing.

The classics — well-documented traps, attributed as such:

4. **Signed overflow is UB, not wraparound** (§2.6.2). The wrapped
   value UBSan printed (`-294967296`) is a diagnosis aid, not a
   specification; a plain build may do anything.
5. **`int` ceilings are ~2.1·10⁹** (§2.5.1). Any sum or product of
   constraint-scale numbers is `long long` until proven otherwise;
   Chapter 5's pair sums fit int32 by ~7% — margins that small are
   the smell of a coming bug.
6. **Widen ONE operand before multiplying**, not the result
   (§2.5.3): `(long long)a * b`, never `(long long)(a * b)`.
7. **`operator[]` never bounds-checks** (§2.6.1) — on vectors,
   strings, arrays, everything. `at()` throws; `[]` plus sanitizers
   is the contest default.
8. **Unordered containers have unspecified iteration order**
   (§2.3.7). Never break ties, print, or "take the first" by
   iteration order; sort the keys first or state the tie rule over
   VALUES (OP 2.2's rule is "smallest value", checked against a
   Counter oracle).
9. **`getline` after `>>` returns the empty rest of the line**
   (§2.4.3). Eat the newline deliberately — empty `getline` or
   `ignore` — or read the whole input with one style.
10. **`sync_with_stdio(false)` is a one-way door** (§2.4.1), and
    `endl` in a loop re-introduces the flush cost it removed.
11. **`priority_queue`'s comparator points the wrong way on purpose**
    (§2.3.8): Comp(a, b) = "a is better" tops the WORST kept element;
    `greater<int>` is the min-heap. Write the convention down once,
    use it forever.
12. **`bitset` is compile-time sized and its string form is
    most-significant-first** (§2.3.9); `<<` returns a new bitset and
    never mutates the operand.
13. **Division truncates toward zero; `%` takes the dividend's sign**
    (§2.5.4). Floor/ceil need the explicit idioms — and the identity
    `(a/b)*b + a%b == a` holds for every sign combination, which is
    the spec to test against.
14. **`__int128` has no `operator<<`** (§2.5.5) — carry `print128`;
    and building 2¹²⁷−1 via signed shift is itself UB (g++ says so
    with `-Woverflow`); build it via unsigned.
15. **Warnings need a real compile.** `-fsyntax-only` never runs the
    passes behind `-Wmaybe-uninitialized` and stays silent (§2.2,
    §2.6.5). The uninitialized-read class is invisible to ASan/UBSan
    on this toolchain — the compiler warning is the detector.
16. **`vector<bool>` is not `vector<int>` of bools.** It is a
    bit-packed specialization: `operator[]` returns a proxy (no
    `bool&`), and whole-word operations are slower than `bitset`'s.
    Fine for runtime-sized flags; wrong for the bitset drills.

## 2.10 Practice: six original problems

This is the book's toolkit chapter, so there are no cited problems —
every statement below was written for this book, and every one has a
committed, oracle-verified solution under
`code/ch02_cpp_toolkit/`. The worked example of each is a committed
fixture (`tests/<program>_<tag>.in/.out`). Scale lines state the
limits the stress suites enforce.

### 2.10.1 OP 2.1 — Read until EOF 🟢

> Original problem written for this book. Tested program:
> `code/ch02_cpp_toolkit/op2_1_read_until_eof.cpp`.

**Definition.** Read all integers until end of input; print count,
sum, max, min. There is NO count header — every whitespace-separated
token is data.
**Input.** An integer per line or space-separated; at least one, at
most 2·10⁵ of them, each with |v| ≤ 10⁹.
**Output.** One line: `count sum max min`.

**Worked example** (fixture `op2_1_read_until_eof_example`): input
`5` then `10 20` then `30 40 50` → `6 155 50 5`. Note the count is
SIX and the min is FIVE — the header-less format means the leading 5
is data (§2.8's double-caught hand-derivation error lives in this
example).

**The idea.** One pass, four accumulators, the EOF idiom of §2.4.2:
`while (cin >> x)`. The sum reaches 2·10¹⁴ at scale — `long long`,
per §2.5.1; the max/min sentinels start at `LLONG_MIN`/`LLONG_MAX`
because the input is never empty. The stress oracle is Python's
`len`/`sum`/`max`/`min` — builtins that share no code with the loop.

### 2.10.2 OP 2.2 — The frequency counter 🟢

> Original problem written for this book. Tested program:
> `code/ch02_cpp_toolkit/op2_2_frequency_counter.cpp`.

**Definition.** n integers; print the most frequent value — ties
broken by SMALLEST value — and its count.
**Input.** n, then n integers. 1 ≤ n ≤ 2·10⁵; 1 ≤ v ≤ 10⁹.
**Output.** One line: `value count`.

**Worked example** (fixture `op2_2_frequency_counter_example`):
`7` then `3 1 3 2 1 3 5` → `3 3`. The tie fixture
(`op2_2_frequency_counter_tie`): `4` then `5 5 2 2` → `2 2` — both
values occur twice, the smaller wins.

**The idea.** Count with `unordered_map` (O(1) average) — with
`reserve()` to avoid rehashing while filling — then scan every
distinct value once, keeping the best by (count desc, value asc).
The tie rule is stated over VALUES, never over iteration order
(pitfall 8): the committed solution's comparison is
`c > best_c || (c == best_c && v < best_v)`, and the stress oracle is
`collections.Counter` plus `max` over `(count, -value)`. The scale
suite's adversarial round builds an exact two-way tie at n = 2·10⁵
and requires the smaller value to win.

### 2.10.3 OP 2.3 — The overflow tripwire 🟡

> Original problem written for this book. Tested program:
> `code/ch02_cpp_toolkit/op2_3_overflow_tripwire.cpp`.

**Definition.** Each query gives a, b, c; print the EXACT value of
a·b + c and whether it fits in a signed 64-bit integer.
**Input.** q, then q lines `a b c`. 1 ≤ q ≤ 2·10⁵;
|a|, |b|, |c| ≤ 10¹⁸.
**Output.** q lines: `value FITS` or `value OVERFLOWS`.

**Worked example** (fixture `op2_3_overflow_tripwire_example`):

```text
input                                   output
1000000000000000000 1000000000000000000 0   1000000000000000000000000000000000000 OVERFLOWS
4611686018427387903 2 1                     9223372036854775807 FITS
4611686018427387904 2 0                     9223372036854775808 OVERFLOWS
-4611686018427387904 2 0                    -9223372036854775808 FITS
-4611686018427387904 2 -1                   -9223372036854775809 OVERFLOWS
```

The four middle rows are the int64 boundaries exactly: 2⁶³−1 fits,
2⁶³ does not, −2⁶³ fits, −2⁶³−1 does not.

**The idea.** The exact value reaches 10³⁶ + 10¹⁸ — past int64 — so
the computation is done in `__int128` (§2.5.5) and printed with
`print128`; "FITS" is the range test `LLONG_MIN <= exact <= LLONG_MAX`
with both bounds explicitly cast to `__int128` first, so the test
itself never touches 64-bit arithmetic (implicit promotion would also
be correct — the cast just says so out loud). The oracle is Python's
arbitrary-precision `int` — the language that never overflows,
checking the language that must. The scale suite adds the twelve
boundary rows every round, including the two that fit exactly at the
edges.

### 2.10.4 OP 2.4 — Top-k with a bounded heap 🟡

> Original problem written for this book. Tested program:
> `code/ch02_cpp_toolkit/op2_4_heap_top_k.cpp`.

**Definition.** n records (name, score); print the top k by
(score descending, name ascending), best first, one per line.
**Input.** n k, then n lines `name score`. 1 ≤ k ≤ n ≤ 2·10⁵; names
are ≤ 20 lowercase letters; 0 ≤ score ≤ 10⁹.
**Output.** k lines.

**Worked example** (fixture `op2_4_heap_top_k_example`):

```text
input            output
5 3              alice 20
bob 10           eve 20
alice 20         bob 10
carol 10
dave 5
eve 20
```

`alice 20` and `eve 20` tie on score — the smaller name leads;
`bob 10` beats `carol 10` the same way; `dave 5` never enters the
top 3.

**The idea.** A size-k heap of "the best kept so far": push every
record, and while `size() > k`, pop — which must evict the WORST kept
record. Per §2.3.8's convention, the comparator is written
`Comp(a, b) = "a is better than b"` (higher score, or equal score and
smaller name), so the queue tops the worst kept element and eviction
is `pop()` with no thinking. At the end, drain the heap (worst-first)
into a vector and reverse — best-first. The oracle sorts the records
with a plain key `(-score, name)`; the scale suite runs n = 2·10⁵,
k = 10⁵, scores drawn from {0,1,2,3} so every heap slot is a tie and
the name rule does all the work.

### 2.10.5 OP 2.5 — Bitset set algebra 🟢

> Original problem written for this book. Tested program:
> `code/ch02_cpp_toolkit/op2_5_bitset_algebra.cpp`.

**Definition.** m sets over the universe {0, …, n−1}; answer q
queries: `cnt i` (size of set i), `inter i j`, `uni i j`, `diff i j`
(= set i minus set j), `test i x` (is x in set i?).
**Input.** n m q; then m lines `s` followed by s elements; then q
query lines. 1 ≤ n ≤ 10⁵; 1 ≤ m ≤ 1000; total elements ≤ 10⁶;
1 ≤ q ≤ 10⁵.
**Output.** One line per query.

**Worked example** (fixture `op2_5_bitset_algebra_example`): set0 =
{0,2,4}, set1 = {2,4,5}, set2 = {1}; queries `cnt 0`, `inter 0 1`,
`uni 0 1`, `diff 0 1`, `test 1 2`, `test 1 3` → `3`, `2`, `4`, `1`,
`1`, `0`.

**The idea.** `bitset<N>` with N = 100001 — the universe bound is a
compile-time constant (§2.3.9's trap), and the program simply never
touches an index ≥ n. Every query is one whole-word expression:
`count()`, `(a & b).count()`, `(a | b).count()`, `(a & ~b).count()`,
`test()`. The oracle is Python `set` operations — `&`, `|`, `-`,
`in` — a different machine doing the same algebra; the scale suite
runs the stated maximum (n = 10⁵, m = 200 sets of 1000–5000 elements,
q = 10⁵ queries) and the C++ program answers the whole instance in
0.20 s on the book's dev machine (g++ 13.3.0, `-O2`).

### 2.10.6 OP 2.6 — Bracket balance and nesting depth 🟢

> Original problem written for this book. Tested program:
> `code/ch02_cpp_toolkit/op2_6_bracket_balance.cpp`.

**Definition.** One line: a string over `()[]{}`, possibly empty.
Print `YES <depth>` if every bracket is properly matched and nested
(depth = maximum nesting depth), else `NO`.
**Input.** One line, length ≤ 10⁵ (the empty line is valid input).
**Output.** One line.

**Worked example** (fixture `op2_6_bracket_balance_example`):
`{[()]}` → `YES 3` — three levels of nesting. The flat fixture
`()[]{}` → `YES 1`; the empty fixture → `YES 0`; the unbalanced
fixtures `(]`, `[(», `())` → `NO`.

**The idea.** A stack of openers: push on an opener; on a closer, the
top must be its matching opener or the string is `NO`; depth is the
running stack height, tracked as a maximum. Two details the fixtures
pin: the empty line is VALID (`getline` fails on truly-empty input,
the string stays empty, the answer is `YES 0`), and `([(` is `NO`
because the stack is non-empty at the end — "every bracket closed"
is half the contract, "well-nested" is the other half. The stress
oracle uses a different mechanism entirely: repeatedly strip adjacent
matched pairs until a fixpoint, then compute each pair's depth as
1 + the number of pairs whose original interval contains it (the
strip loop never touches a stack). The scale suite runs depth-49998
nesting, 10⁵-character random strings, and a 10⁵-character wall of
openers.

### 2.10.7 Drills: predict, then run

Each drill is a prediction you should be able to make from the
chapter alone; every answer below was empirically reproduced before
publication (paste the snippet, compile, run — or for D5, run the
committed binary).

**D1.** `bitset<8> b("00000011"); cout << (b << 6).to_string();`
prints what?
**Answer:** `11000000`. The string form is most-significant-first
(§2.3.9): the constructor set bits {0, 1}; the shift moves them to
{6, 7}; printed left-to-right from bit 7, that is `11000000`. (And
`b` itself is unchanged — shifts return a new bitset.)

**D2.** With `int a = -5, b = 2;` what do `a / b`, `a % b`, and
`-a / b`, `-a % b` print?
**Answer:** `-2 -1 2 1`. Division truncates toward ZERO (§2.5.4):
−5/2 → −2 (not −3); the remainder takes the dividend's sign:
−5 % 2 = −1; and 5/2 = 2, 5 % 2 = 1. Check the identity:
(−2)·2 + (−1) = −5 ✓.

**D3.** `unsigned u = 3; cout << u - 5;` prints what?
**Answer:** `4294967294`. Unsigned arithmetic is defined modulo 2³²
(§2.5.2): 3 − 5 = −2 ≡ 4294967294. Well-defined — unlike the signed
version, which would be a different conversation.

**D4.** With a = 10⁹ and b = 10⁹ + 1: does `a * b` fit in `int`? In
`long long`?
**Answer:** Not `int` (the product is ~10¹⁸, against int's ~2.1·10⁹
ceiling — and as UB, "doesn't fit" means "the compiler may assume it
never happens"). It fits `long long` exactly: 1000000001000000000,
against the 9223372036854775807 ceiling — with ~9.2× to spare, which
is headroom, not comfort (§2.5.1's margin rule).

**D5.** What does the committed OP 2.6 binary print for `([)]` and
for `()[]`?
**Answer:** `NO` and `YES 1`. `([)]` is matched-but-interleaved —
the stack's top when `]` arrives is `(`, not `[`, so it is `NO`
(§2.10.6's "well-nested is the other half"). `()[]` never nests:
each pair opens and closes at height 1. Reproduce:
`echo '([)]' | ./build/op2_6_bracket_balance`.

## 2.11 Where this chapter leads

Everything after this chapter assumes the toolkit you built here.
Chapter 3 turns §2.1's budget rule into the full constraint-reading
skill — deriving the intended complexity from the constraints, the
single most useful contest habit there is. Chapter 4's modular
arithmetic is §2.5's discipline applied under a modulus (and its
modpow is the first program whose correctness argument needs your
overflow sense, not just your number theory). Chapter 5 formalizes
§2.3.8's comparator convention into the total-order contract and
builds the bounds family on top of it. Chapters 6–16 use the
containers, the I/O patterns, the overflow rules, and the harness as
their working surface without re-teaching any of it — and Appendix A
finalizes `code/template.cpp` from this chapter's seed, so that by the
end of the book your template is a year's worth of earned lines, every
one of them understood.

The practice roster for this chapter is the six OPs above plus the
five drills — and two habits worth more than any roster: **retype the
template from memory once a week** until `init_io`, `print128`, and
the typedefs are reflex; and **run every submission through the
sanitizer pass once** before you believe it. The bugs §2.6 named are
not theoretical for anyone who has watched a correct-looking solution
die on test 14 — the harness is how you find them while you still
have the source.

*End of chapter. Code: `code/ch02_cpp_toolkit/` — 10 programs
(3 reference components + 6 original problems + 1 template smoke
test), 52/52 checks passing under `./run_tests.sh` (26 fixtures ×
plain `-O2` + ASan/UBSan), 2 stress scripts (seed 212121 × 100
iterations per OP; seed 232323 × 3 rounds at stated maximum scale)
cross-checking every answer-producing program against oracles that
share no code with it — Python builtins, `collections.Counter`,
arbitrary-precision ints, plain sorts, `set` algebra, and
adjacent-pair stripping with interval containment for the bracket
oracle — plus `ub_demos/`: five undefined-behavior demos whose quoted
diagnostics are captured output of `run_ub_demos.sh` (g++ 13.3.0,
Ubuntu 24.04), covering out-of-bounds, signed overflow, null
dereference, use-after-free, and the uninitialized read that only the
compiler's `-Wmaybe-uninitialized` catches.*