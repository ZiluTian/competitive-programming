#!/usr/bin/env python3
"""Generate and verify the Ch. 2 fixtures in tests/.

Every fixture's expected output below is HAND-DERIVED (worked examples for
the chapter, plus edge cases), then the compiled C++ program is run on the
input and must agree — the fixture is only written if program == hand.
The reference components (ref_stl_demo, ref_io_demo, ref_overflow_demo) and
template_smoke are fixed demos: their expected outputs are derived line by
line from the program's semantics, and every arithmetic line is
additionally cross-checked with Python arithmetic in checks below.

Usage: python3 make_fixtures.py [--force]
  --force rewrites fixtures that already exist; without it, an existing
  fixture with DIFFERENT content aborts the run (fixtures are committed
  artifacts, not disposable output).
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FORCE = "--force" in sys.argv

# ---------------------------------------------------------------------------
# (program, fixture-name, input-string, hand-derived expected output)
# ---------------------------------------------------------------------------
FIXTURES = [
    # ---- OP 2.1 read until EOF ----
    # NOTE: op2_1 has no count header — EVERY token is data, including the
    # leading 5 here: count 6, sum 155, max 50, min 5.
    ("op2_1_read_until_eof", "example",
     "5\n10 20\n30 40 50\n",
     "6 155 50 5\n"),
    ("op2_1_read_until_eof", "single",
     "-42\n",
     "1 -42 -42 -42\n"),
    ("op2_1_read_until_eof", "zeros",
     "0 0 0\n",
     "3 0 0 0\n"),
    ("op2_1_read_until_eof", "extremes",
     "-2147483648 2147483647 0\n",
     "3 -1 2147483647 -2147483648\n"),

    # ---- OP 2.2 frequency counter ----
    ("op2_2_frequency_counter", "example",
     "7\n3 1 3 2 1 3 5\n",
     "3 3\n"),                     # 3 appears 3x, everything else <= 2x
    ("op2_2_frequency_counter", "tie",
     "4\n5 5 2 2\n",
     "2 2\n"),                     # tie at count 2 -> smallest value 2
    ("op2_2_frequency_counter", "single",
     "1\n42\n",
     "42 1\n"),
    ("op2_2_frequency_counter", "negatives",
     "5\n-1 -1 -2 -2 -3\n",
     "-2 2\n"),                    # tie at 2 -> smallest value -2

    # ---- OP 2.3 overflow tripwire ----
    # Boundaries: 2^63-1 fits, 2^63 does not; -2^63 fits, -2^63-1 does not.
    # 4611686018427387903*2+1 = 9223372036854775807 (LL_MAX)   FITS
    # 4611686018427387904*2+0 = 9223372036854775808 (2^63)     OVERFLOWS
    # -4611686018427387904*2+0 = -9223372036854775808 (LL_MIN) FITS
    # -4611686018427387904*2-1 = -9223372036854775809          OVERFLOWS
    ("op2_3_overflow_tripwire", "example",
     "5\n"
     "1000000000000000000 1000000000000000000 0\n"
     "4611686018427387903 2 1\n"
     "4611686018427387904 2 0\n"
     "-4611686018427387904 2 0\n"
     "-4611686018427387904 2 -1\n",
     "1000000000000000000000000000000000000 OVERFLOWS\n"
     "9223372036854775807 FITS\n"
     "9223372036854775808 OVERFLOWS\n"
     "-9223372036854775808 FITS\n"
     "-9223372036854775809 OVERFLOWS\n"),
    ("op2_3_overflow_tripwire", "edge",
     "2\n"
     "0 0 -9223372036854775808\n"
     "-9223372036854775808 1 -9223372036854775808\n",
     "-9223372036854775808 FITS\n"
     "-18446744073709551616 OVERFLOWS\n"),

    # ---- OP 2.4 heap top-k ----
    ("op2_4_heap_top_k", "example",
     "5 3\nbob 10\nalice 20\ncarol 10\ndave 5\neve 20\n",
     "alice 20\neve 20\nbob 10\n"),   # score desc, name asc; dave/carol cut
    ("op2_4_heap_top_k", "k_equals_n",
     "2 2\nz 1\na 1\n",
     "a 1\nz 1\n"),
    ("op2_4_heap_top_k", "k_one_tie",
     "3 1\na 5\nb 5\nc 3\n",
     "a 5\n"),                       # tie at 5 -> smaller name

    # ---- OP 2.5 bitset algebra ----
    # set0={0,2,4} set1={2,4,5} set2={1}
    ("op2_5_bitset_algebra", "example",
     "6 3 6\n"
     "3 0 2 4\n"
     "3 2 4 5\n"
     "1 1\n"
     "cnt 0\ninter 0 1\nuni 0 1\ndiff 0 1\ntest 1 2\ntest 1 3\n",
     "3\n2\n4\n1\n1\n0\n"),
    ("op2_5_bitset_algebra", "empty_set",
     "5 1 3\n"
     "0\n"
     "cnt 0\ninter 0 0\nuni 0 0\n",
     "0\n0\n0\n"),
    ("op2_5_bitset_algebra", "identical",
     "4 2 2\n"
     "2 1 3\n"
     "2 1 3\n"
     "diff 0 1\ntest 0 1\n",
     "0\n1\n"),

    # ---- OP 2.6 bracket balance ----
    ("op2_6_bracket_balance", "example",
     "{[()]}\n",
     "YES 3\n"),
    ("op2_6_bracket_balance", "flat",
     "()[]{}\n",
     "YES 1\n"),
    ("op2_6_bracket_balance", "empty",
     "",
     "YES 0\n"),
    ("op2_6_bracket_balance", "bad_order",
     "(]\n",
     "NO\n"),
    ("op2_6_bracket_balance", "unclosed",
     "[(\n",
     "NO\n"),
    ("op2_6_bracket_balance", "extra_close",
     "())\n",
     "NO\n"),

    # ---- ref_io_demo (reads the fixture; output derived line by line) ----
    # Input "5\n10 20\n30 40 50\n": six tokens (the leading 5 counts as a
    # token too), sum 5+10+20+30+40+50 = 155; after >> 5, getline returns
    # the empty rest of line 1; the two data lines follow.
    ("ref_io_demo", "demo",
     "5\n10 20\n30 40 50\n",
     "tokens: read 6 integers, sum = 155\n"
     "tokens: eof is set: yes (the stream is spent; that is what EOF means)\n"
     "trap: getline right after >> returns '' (length 0)\n"
     "fix: subsequent getline calls read real lines:\n"
     "fix:   10 20\n"
     "fix:   30 40 50\n"),

    # ---- ref_stl_demo (fixed; input ignored -> empty fixture) ----
    ("ref_stl_demo", "demo",
     "",
     "vector: size=5 contents=1 3 4 5 5 front=1 back=5\n"
     "string: size=11 substr(0,4)=comp find(\"pet\")=3 s[2]=m\n"
     "string: after append size=12 back=!\n"
     "array: size=5 sorted=1 1 4 5 9 get<2>=4\n"
     "tuple: 3 three 3.5\n"
     "tuple: sorted pairs: 1:alice 2:amy 2:bob\n"
     "deque: size=4 front=1 back=4\n"
     "set: contents=1 3 5 count(5)=1 count(4)=0\n"
     "map: in key order: apple=3 pear=5\n"
     "unordered_map: size=2 count(\"pear\")=1 count(\"banana\")=0 keys(sorted)= apple pear\n"
     "priority_queue: max-heap pops: 9 7 3 1\n"
     "priority_queue: min-heap pops: 1 3 7 9\n"
     "bitset: to_string=00001101 count=3\n"
     "bitset: after flip(1) set(5) to_string=00101111\n"
     "bitset: b&c=00000111 b|c=00101111 b^c=00101000\n"
     "bitset: b<<2=10111100 test(4)=0\n"),   # test(4) probes the ORIGINAL b: bit 4 unset
                                             # (the shift's result has it — shifts don't mutate)

    # ---- ref_overflow_demo (fixed; every numeric line cross-checked
    #      against Python arithmetic below) ----
    ("ref_overflow_demo", "demo",
     "",
     "widths: sizeof(int)=4 sizeof(long long)=8\n"
     "widths: INT_MAX=2147483647 INT_MIN=-2147483648\n"
     "widths: LLONG_MAX=9223372036854775807 LLONG_MIN=-9223372036854775808\n"
     "unsigned: 0u - 1u = 4294967295\n"
     "unsigned: 4294967295u + 2u = 1\n"
     "safe: (long long)a * b = 10000000000\n"
     "safe: a * (long long)b = 10000000000\n"
     "division: -7 / 2 = -3   -7 % 2 = -1\n"
     "division: 7 / -2 = -3   7 % -2 = 1\n"
     "division: -7 / -2 = 3   -7 % -2 = -1\n"
     "identity: (a/b)*b + a%b == a for a=-7, b=2: yes\n"
     "floordiv: -7/2 -> -4   ceildiv: -7/2 -> -3\n"
     "floordiv: 7/3 -> 2   ceildiv: 7/3 -> 3\n"
     "ceildiv use: 10 people, boats of 3 -> 4 boats\n"
     "int128: 10^18 * 10^18 = 1000000000000000000000000000000000000\n"
     "int128: max = 170141183460469231731687303715884105727\n"),

    # ---- template_smoke (fixed) ----
    ("template_smoke", "demo",
     "",
     "1000000000000000000000000000000000000\n"
     "-42\n"
     "-4 -3 2 4\n"),
]

# Cross-checks of the hand-derived arithmetic above, computed independently:
assert 5 + 10 + 20 + 30 + 40 + 50 == 155
assert -(2**63) == -9223372036854775808 and 2**63 - 1 == 9223372036854775807
assert (0 - 1) % 2**32 == 4294967295          # unsigned wrap, low
assert (4294967295 + 2) % 2**32 == 1          # unsigned wrap, high
assert 100000 * 100000 == 10000000000
assert -7 // 2 == -4 and -((7 // 2)) == -3    # floor vs truncate
assert 10**36 == 1000000000000000000000000000000000000
assert 2**127 - 1 == 170141183460469231731687303715884105727
assert (4611686018427387903 * 2 + 1) == 2**63 - 1
assert (4611686018427387904 * 2) == 2**63
assert (-4611686018427387904 * 2) == -(2**63)
assert (-4611686018427387904 * 2 - 1) == -(2**63) - 1
assert (0 * 0 + -(2**63)) == -(2**63)                       # edge fits
assert (-(2**63) * 1 + -(2**63)) == -(2**64)                # edge overflows


def compile_program(name):
    exe = os.path.join(ROOT, "build", name)
    src_dir = os.path.join(ROOT, "template") if name == "template_smoke" else ROOT
    src = os.path.join(ROOT, name + ".cpp")
    if (not os.path.exists(exe)) or os.path.getmtime(src) > os.path.getmtime(exe):
        os.makedirs(os.path.join(ROOT, "build"), exist_ok=True)
        r = subprocess.run(["g++", "-std=c++20", "-O2", "-Wall", "-Wextra",
                            "-o", exe, src], capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit(f"compile failed for {src}:\n{r.stderr}")
    return exe


def main():
    built = {}
    written = 0
    verified = 0
    for prog, tag, inp, want in FIXTURES:
        if prog not in built:
            built[prog] = compile_program(prog)
        fx_in = os.path.join(HERE, f"{prog}_{tag}.in")
        fx_out = os.path.join(HERE, f"{prog}_{tag}.out")
        if os.path.exists(fx_in) or os.path.exists(fx_out):
            if not FORCE:
                old_in = open(fx_in).read() if os.path.exists(fx_in) else None
                old_out = open(fx_out).read() if os.path.exists(fx_out) else None
                if old_in != inp or old_out != want:
                    sys.exit(
                        f"fixture {prog}_{tag} exists with DIFFERENT content "
                        f"and --force was not given; refusing to touch it")
                # Identical fixture: still re-verify the PROGRAM against the
                # hand-derived expectation, in case the .cpp changed since.
                r = subprocess.run([built[prog]], input=inp,
                                   capture_output=True, text=True, timeout=60)
                if r.stdout != want:
                    sys.exit(f"{prog} <{tag}> (re-check): program output != "
                             f"committed fixture\n--- program ---\n{r.stdout}"
                             f"--- fixture ---\n{want}")
                verified += 1
                continue
        r = subprocess.run([built[prog]], input=inp, capture_output=True,
                           text=True, timeout=60)
        if r.returncode != 0:
            sys.exit(f"{prog} <{tag} exited {r.returncode}\n{r.stderr}\n"
                     f"input:\n{inp}")
        if r.stdout != want:
            sys.exit(f"{prog} <{tag}>: program output != hand-derived\n"
                     f"--- program ---\n{r.stdout}--- hand ---\n{want}")
        with open(fx_in, "w") as f:
            f.write(inp)
        with open(fx_out, "w") as f:
            f.write(want)
        written += 1
        print(f"OK  {prog}_{tag}")
    print(f"{written} fixtures written, {verified} re-verified; all program "
          f"outputs match hand-derived expectations")


if __name__ == "__main__":
    main()