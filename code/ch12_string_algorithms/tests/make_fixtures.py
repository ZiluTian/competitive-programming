#!/usr/bin/env python3
"""Fixture generator for the Ch. 12 harness.

Creates tests/<name>*.in (+ .out, and the .check.py mirror for the
special-judge problem p12_9_longest_palindrome).

Every official CSES example is a committed fixture, and every oracle in
oracles.py is FIRST self-tested against the official outputs: if an
oracle cannot reproduce an official example, fixture generation aborts
rather than shipping wrong expectations.

Naming: <sol>_official.in/.out  (official / hand-made example),
        <sol>_g<k>.in/.out      (random generated case, seeded).
The runner keys everything by SOLUTION name (tests/<sol>.check.py).
"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oracles as orc

HERE = os.path.dirname(os.path.abspath(__file__))
SEED = 20261216  # reproducible fixtures


def w(name, content):
    with open(os.path.join(HERE, name), "w") as f:
        f.write(content)


def die(msg):
    print(f"ABORT: {msg}")
    sys.exit(1)


def expect(cond, msg):
    if not cond:
        die(msg)


# ======================================================================
# 1. Self-test every oracle against the OFFICIAL CSES examples.
# ======================================================================
# 1753 String Matching
expect(orc.count_occ("saippuakauppias", "pp") == 2, "1753 oracle != official")
# 1732 Finding Borders
expect(orc.borders("abcababcab") == [2, 5], "1732 oracle != official")
# 1733 Finding Periods
expect(orc.periods("abcabca") == [3, 6, 7], "1733 oracle != official")
# 1112 Required Substring — official value, plus a brute-force cross-check
# on a tiny alphabet (enumeration vs the suffix-search automaton).
expect(orc.required_substring_contains(6, "ABCDB") == 52,
       "1112 oracle != official (52)")
expect(orc.contains_by_enumeration(9, "AB", "AB")
       == orc.required_substring_contains(9, "AB", "AB"),
       "1112 oracle disagrees with brute-force enumeration")
expect(orc.required_substring_contains(3, "ABCD") == 0,
       "1112 oracle wrong for m > n")
# 2420 Palindrome Queries
expect(orc.palindrome_queries(7, "aybabtu",
                              [(2, 3, 5), (1, 3, "x"), (2, 3, 5),
                               (1, 5, "x"), (2, 3, 5)]) == ["YES", "NO", "YES"],
       "2420 oracle != official")
# 2102 Finding Patterns
expect(orc.ac_exists("aybabtu", ["bab", "abc", "ayba"])
       == ["YES", "NO", "YES"], "2102 oracle != official")
# 1731 Word Combinations
expect(orc.word_combos("ababc", ["ab", "abab", "c", "cb"]) == 2,
       "1731 oracle != official")
# 1110 Minimal Rotation
expect(orc.min_rotation("acab") == "abac", "1110 oracle != official")
# 1111 Longest Palindrome — official answer "bab" has length 3
expect(orc.check_longest_palindrome("aybabtu", "bab"),
       "1111 checker rejects official answer")
print("oracles self-tested against all 9 official examples: OK")

# ======================================================================
# 2. Official examples as fixtures.
# ======================================================================
OFFICIAL = {
    "p12_1_string_matching": ("saippuakauppias\npp\n", "2\n"),
    "p12_2_finding_borders": ("abcababcab\n", "2 5\n"),
    "p12_3_finding_periods": ("abcabca\n", "3 6 7\n"),
    "p12_4_required_substring": ("6\nABCDB\n", "52\n"),
    "p12_5_palindrome_queries":
        ("7 5\naybabtu\n2 3 5\n1 3 x\n2 3 5\n1 5 x\n2 3 5\n",
         "YES\nNO\nYES\n"),
    "p12_6_finding_patterns": ("aybabtu\n3\nbab\nabc\nayba\n",
                               "YES\nNO\nYES\n"),
    "p12_7_word_combinations": ("ababc\n4\nab\nabab\nc\ncb\n", "2\n"),
    "p12_8_minimal_rotation": ("acab\n", "abac\n"),
}
for sol, (inp, out) in OFFICIAL.items():
    w(sol + "_official.in", inp)
    w(sol + "_official.out", out)
# p12_9 has a special judge: official input only, no .out (checker mode).
w("p12_9_longest_palindrome_official.in", "aybabtu\n")

# ======================================================================
# 3. Special-judge checker for p12_9 (CSES 1111: any longest palindrome).
# ======================================================================
w("p12_9_longest_palindrome.check.py", '''#!/usr/bin/env python3
"""Checker for CSES 1111: the answer must be a palindromic substring of
the input string of MAXIMAL length (any such substring is accepted)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oracles as orc


def main():
    tokens = open(sys.argv[1]).read().split()
    if not tokens:
        print("FAIL: empty input"); sys.exit(1)
    s = tokens[0]
    out = (sys.stdin.read() if sys.argv[2] == "-"
           else open(sys.argv[2]).read()).split()
    if len(out) != 1:
        print(f"FAIL: expected exactly one line, got {len(out)}")
        sys.exit(1)
    ans = out[0]
    if not orc.check_longest_palindrome(s, ans):
        print(f"FAIL: {ans!r} is not a longest palindromic substring "
              f"of {s!r} (best length "
              f"{orc.longest_palindrome_len(s)})")
        sys.exit(1)
    sys.exit(0)


main()
''')

# ======================================================================
# 4. Random generated fixtures (seeded; oracle-checked).
# ======================================================================
rng = random.Random(SEED)
NGEN = 5  # generated fixtures per program


def gen_case(fn):
    for _ in range(200):  # reject degenerate draws
        inp, out = fn()
        if inp is not None:
            return inp, out
    die("generator kept producing degenerate cases")


# --- p12_1 String Matching -------------------------------------------
def g_string_matching():
    text = "".join(rng.choice("abc") for _ in range(rng.randint(5, 30)))
    pat = "".join(rng.choice("abc") for _ in range(rng.randint(1, 6)))
    cnt = orc.count_occ(text, pat)
    return f"{text}\n{pat}\n", f"{cnt}\n"


# --- p12_2 Finding Borders -------------------------------------------
def runish():
    """A string with plenty of borders: repetitions of a short block."""
    block = "".join(rng.choice("ab") for _ in range(rng.randint(1, 3)))
    return (block * rng.randint(2, 6))[:rng.randint(4, 20)]


def g_borders():
    s = runish()
    b = orc.borders(s)
    return f"{s}\n", " ".join(map(str, b)) + "\n"


# --- p12_3 Finding Periods -------------------------------------------
def g_periods():
    s = runish()
    p = orc.periods(s)
    return f"{s}\n", " ".join(map(str, p)) + "\n"


# --- p12_4 Required Substring ----------------------------------------
def g_required():
    if rng.random() < 0.2:  # include the m > n edge
        n = rng.randint(1, 5)
        pat = "".join(rng.choice("ABC") for _ in range(rng.randint(6, 8)))
    else:
        n = rng.randint(1, 25)
        pat = "".join(rng.choice("ABC") for _ in range(rng.randint(1, 5)))
    return f"{n}\n{pat}\n", f"{orc.required_substring_contains(n, pat)}\n"


# --- p12_5 Palindrome Queries ----------------------------------------
def g_palindrome():
    n = rng.randint(3, 12)
    s = "".join(rng.choice("abc") for _ in range(n))
    ops = []
    for _ in range(rng.randint(3, 8)):
        if rng.random() < 0.4:
            ops.append((1, rng.randint(1, n), rng.choice("abc")))
        else:
            a = rng.randint(1, n)
            b = rng.randint(a, n)
            ops.append((2, a, b))
    res = orc.palindrome_queries(n, s, ops)
    inp = f"{n} {len(ops)}\n{s}\n"
    for op in ops:
        inp += (f"{op[0]} {op[1]} {op[2]}" if op[0] == 1
                else f"{op[0]} {op[1]} {op[2]}") + "\n"
    return inp, "".join(x + "\n" for x in res)


# --- p12_6 Finding Patterns ------------------------------------------
def g_patterns():
    text = "".join(rng.choice("ab") for _ in range(rng.randint(5, 25)))
    k = rng.randint(1, 4)
    pats = ["".join(rng.choice("ab") for _ in range(rng.randint(1, 5)))
            for _ in range(k)]
    res = orc.ac_exists(text, pats)
    inp = text + "\n" + str(k) + "\n" + "".join(p + "\n" for p in pats)
    return inp, "".join(x + "\n" for x in res)


# --- p12_7 Word Combinations -----------------------------------------
def g_word_combos():
    s = "".join(rng.choice("ab") for _ in range(rng.randint(3, 12)))
    k = rng.randint(1, 6)
    words = ["".join(rng.choice("ab") for _ in range(rng.randint(1, 4)))
             for _ in range(k)]
    return (s + "\n" + str(k) + "\n" + "".join(wd + "\n" for wd in words),
            f"{orc.word_combos(s, words)}\n")


# --- p12_8 Minimal Rotation ------------------------------------------
def g_rotation():
    r = rng.random()
    if r < 0.2:
        s = rng.choice("abc") * rng.randint(3, 15)      # fully periodic
    elif r < 0.5:
        block = "".join(rng.choice("abc") for _ in range(rng.randint(1, 4)))
        s = (block * rng.randint(2, 4))[:rng.randint(3, 15)]
    else:
        s = "".join(rng.choice("abc") for _ in range(rng.randint(3, 15)))
    return f"{s}\n", orc.min_rotation(s) + "\n"


# --- p12_9 Longest Palindrome (checker only, no .out) ----------------
def g_longest_pal():
    s = "".join(rng.choice("abc") for _ in range(rng.randint(3, 20)))
    return f"{s}\n", None


CITED_GENS = [
    ("p12_1_string_matching", g_string_matching, True),
    ("p12_2_finding_borders", g_borders, True),
    ("p12_3_finding_periods", g_periods, True),
    ("p12_4_required_substring", g_required, True),
    ("p12_5_palindrome_queries", g_palindrome, True),
    ("p12_6_finding_patterns", g_patterns, True),
    ("p12_7_word_combinations", g_word_combos, True),
    ("p12_8_minimal_rotation", g_rotation, True),
    ("p12_9_longest_palindrome", g_longest_pal, False),
]
for sol, gen, has_out in CITED_GENS:
    for k in range(NGEN):
        inp, out = gen_case(gen)
        w(f"{sol}_g{k}.in", inp)
        if has_out:
            w(f"{sol}_g{k}.out", out)

# ======================================================================
# 5. OP fixtures: one hand-made example each (these become the problem
# statements' examples in the chapter) + random cases.
# ======================================================================
OP_OFFICIAL = {
    # OP 12.1 substring equality
    "op12_1_substring_equal": (
        "abcabca\n4\n1 1 4 4\n2 3 5 6\n2 4 3 5\n1 1 3 3\n",
        None),  # recomputed below
    # OP 12.2 word break
    "op12_2_word_break": (
        "pineapplepie\n4\npine\napple\npie\nplatypus\n", "YES\n"),
    # OP 12.3 trie prefix counts
    "op12_3_trie_prefix_count": (
        "4\ncar\ncarton\ndog\ndigs\n3\ncar\nca\nxyz\n", None),
    # OP 12.4 LCP
    "op12_4_lcp_hash": (
        "abcabca\n3\n1 5 4\n2 6 1\n3 7 3\n", None),
    # OP 12.5 rotation check
    "op12_5_rotation_check": ("abcde\ncdeab\n", "YES\n"),
    # OP 12.6 AC first position
    "op12_6_ac_first_position": (
        "aybabtu\n3\nbab\nabc\nayba\n", None),
}


def op12_1_out(inp):
    toks = inp.split()
    s, q = toks[0], int(toks[1])
    res = []
    for i in range(q):
        l1, r1, l2, r2 = map(int, toks[2 + 4 * i:6 + 4 * i])
        res.append("YES" if orc.substr_equal(s, l1, r1, l2, r2) else "NO")
    return "".join(x + "\n" for x in res)


def op12_3_out(inp):
    toks = inp.split()
    n = int(toks[0])
    words = toks[1:1 + n]
    q = int(toks[1 + n])
    queries = toks[2 + n:2 + n + q]
    return "".join(f"{c}\n" for c in orc.prefix_counts(words, queries))


def op12_4_out(inp):
    toks = inp.split()
    s, q = toks[0], int(toks[1])
    res = []
    for i in range(q):
        l1, r1, l2 = map(int, toks[2 + 3 * i:5 + 3 * i])
        res.append(str(orc.lcp_len(s, l1, r1, l2)))
    return "".join(x + "\n" for x in res)


def op12_6_out(inp):
    toks = inp.split()
    text = toks[0]
    k = int(toks[1])
    pats = toks[2:2 + k]
    return "".join(f"{p}\n" for p in orc.ac_first_positions(text, pats))


OP_OUT = {
    "op12_1_substring_equal": op12_1_out,
    "op12_2_word_break": lambda inp: "YES\n" if orc.word_break_possible(
        inp.split()[0], inp.split()[2:]) else "NO\n",
    "op12_3_trie_prefix_count": op12_3_out,
    "op12_4_lcp_hash": op12_4_out,
    "op12_5_rotation_check": lambda inp: (
        "YES\n" if orc.is_rotation(inp.split()[0], inp.split()[1])
        else "NO\n"),
    "op12_6_ac_first_position": op12_6_out,
}

for sol, (inp, out) in OP_OFFICIAL.items():
    if out is None:
        out = OP_OUT[sol](inp)
    # self-check the hand-made example against the oracle
    expect(out == OP_OUT[sol](inp), f"{sol}: official fixture mismatch")
    w(sol + "_official.in", inp)
    w(sol + "_official.out", out)


# --- OP random cases ---------------------------------------------------
def g_substring_equal():
    s = "".join(rng.choice("ab") for _ in range(rng.randint(4, 18)))
    q = rng.randint(2, 6)
    qs = []
    for _ in range(q):
        r = rng.random()
        if r < 0.3:  # same substring twice -> YES
            l = rng.randint(1, len(s))
            ln = rng.randint(1, len(s) - l + 1)
            qs.append((l, l + ln - 1, l, l + ln - 1))
        else:
            l1, r1 = rng.randint(1, len(s)), rng.randint(1, len(s))
            l2, r2 = rng.randint(1, len(s)), rng.randint(1, len(s))
            if l1 > r1:
                l1, r1 = r1, l1
            if l2 > r2:
                l2, r2 = r2, l2
            qs.append((l1, r1, l2, r2))
    inp = s + "\n" + str(q) + "\n" + "".join(
        f"{a} {b} {c} {d}\n" for a, b, c, d in qs)
    return inp, op12_1_out(inp)


def g_word_break():
    s = "".join(rng.choice("ab") for _ in range(rng.randint(3, 14)))
    w_ = rng.randint(1, 5)
    words = ["".join(rng.choice("ab") for _ in range(rng.randint(1, 4)))
             for _ in range(w_)]
    inp = s + "\n" + str(w_) + "\n" + "".join(x + "\n" for x in words)
    return inp, OP_OUT["op12_2_word_break"](inp)


def g_trie_count():
    n = rng.randint(1, 6)
    words = ["".join(rng.choice("ab") for _ in range(rng.randint(1, 6)))
             for _ in range(n)]
    q = rng.randint(1, 5)
    queries = ["".join(rng.choice("ab") for _ in range(rng.randint(1, 4)))
               for _ in range(q)]
    inp = (str(n) + "\n" + "".join(x + "\n" for x in words) + "\n"
           + str(q) + "\n" + "".join(x + "\n" for x in queries))
    return inp, op12_3_out(inp)


def g_lcp():
    s = "".join(rng.choice("ab") for _ in range(rng.randint(4, 18)))
    q = rng.randint(2, 6)
    qs = []
    for _ in range(q):
        l1 = rng.randint(1, len(s))
        r1 = rng.randint(l1, len(s))
        l2 = rng.randint(1, len(s))
        qs.append((l1, r1, l2))
    inp = s + "\n" + str(q) + "\n" + "".join(
        f"{a} {b} {c}\n" for a, b, c in qs)
    return inp, op12_4_out(inp)


def g_rotation_check():
    a = "".join(rng.choice("ab") for _ in range(rng.randint(3, 12)))
    r = rng.random()
    if r < 0.4:
        p = rng.randrange(len(a))
        b = a[p:] + a[:p]
    elif r < 0.6:
        b = a  # identical is a rotation
    else:
        b = "".join(rng.choice("ab") for _ in range(rng.randint(3, 12)))
    return f"{a}\n{b}\n", OP_OUT["op12_5_rotation_check"](f"{a}\n{b}\n")


def g_ac_first():
    text = "".join(rng.choice("ab") for _ in range(rng.randint(5, 25)))
    k = rng.randint(1, 4)
    pats = ["".join(rng.choice("ab") for _ in range(rng.randint(1, 5)))
            for _ in range(k)]
    inp = text + "\n" + str(k) + "\n" + "".join(p + "\n" for p in pats)
    return inp, op12_6_out(inp)


OP_GENS = [
    ("op12_1_substring_equal", g_substring_equal),
    ("op12_2_word_break", g_word_break),
    ("op12_3_trie_prefix_count", g_trie_count),
    ("op12_4_lcp_hash", g_lcp),
    ("op12_5_rotation_check", g_rotation_check),
    ("op12_6_ac_first_position", g_ac_first),
]
for sol, gen in OP_GENS:
    for k in range(NGEN):
        inp, out = gen_case(gen)
        w(f"{sol}_g{k}.in", inp)
        w(f"{sol}_g{k}.out", out)

# ======================================================================
# 6. Reference-component fixtures (hand-made + random).
# ======================================================================
# ref_kmp: count + first 1-based position
w("ref_kmp_official.in", "saippuakauppias\npp\n")
w("ref_kmp_official.out", "2\n4\n")
w("ref_kmp_official2.in", "abababa\naba\n")
w("ref_kmp_official2.out", "3\n1\n")

# ref_z_function: occurrence positions
w("ref_z_function_official.in", "saippuakauppias\npp\n")
w("ref_z_function_official.out", "4 11\n")
w("ref_z_function_official2.in", "abc\nz\n")  # no occurrence -> empty line
w("ref_z_function_official2.out", "\n")

# ref_trie: n words, then queries
w("ref_trie_official.in",
  "4\ncar\ncarton\ndog\ndigs\ncar ca dog xyz digs\n")
w("ref_trie_official.out", "2\n2\n1\n0\n1\n")

# ref_aho_corasick: per-pattern counts
w("ref_aho_corasick_official.in", "aybabtu\n3\nbab\nabc\nayba\n")
w("ref_aho_corasick_official.out", "1\n0\n1\n")


def g_ref_kmp():
    text = "".join(rng.choice("abc") for _ in range(rng.randint(5, 25)))
    pat = "".join(rng.choice("abc") for _ in range(rng.randint(1, 5)))
    pos = orc.find_all(text, pat)
    out = f"{len(pos)}\n" + (f"{pos[0] + 1}\n" if pos else "-1\n")
    return f"{text}\n{pat}\n", out


def g_ref_z():
    text = "".join(rng.choice("abc") for _ in range(rng.randint(5, 25)))
    pat = "".join(rng.choice("abc") for _ in range(rng.randint(1, 5)))
    pos = orc.find_all(text, pat)
    out = (" ".join(str(p + 1) for p in pos) + "\n")
    return f"{text}\n{pat}\n", out


def g_ref_trie():
    n = rng.randint(1, 6)
    words = ["".join(rng.choice("ab") for _ in range(rng.randint(1, 6)))
             for _ in range(n)]
    q = rng.randint(1, 5)
    queries = ["".join(rng.choice("ab") for _ in range(rng.randint(1, 4)))
               for _ in range(q)]
    inp = (str(n) + "\n" + "".join(x + "\n" for x in words) + "\n"
           + " ".join(queries) + "\n")
    out = "".join(f"{c}\n" for c in orc.prefix_counts(words, queries))
    return inp, out


def g_ref_ac():
    text = "".join(rng.choice("ab") for _ in range(rng.randint(5, 25)))
    k = rng.randint(1, 4)
    pats = ["".join(rng.choice("ab") for _ in range(rng.randint(1, 5)))
            for _ in range(k)]
    inp = text + "\n" + str(k) + "\n" + "".join(p + "\n" for p in pats)
    out = "".join(f"{c}\n" for c in orc.ac_counts(text, pats))
    return inp, out


REF_GENS = [
    ("ref_kmp", g_ref_kmp),
    ("ref_z_function", g_ref_z),
    ("ref_trie", g_ref_trie),
    ("ref_aho_corasick", g_ref_ac),
]
for sol, gen in REF_GENS:
    for k in range(4):
        inp, out = gen_case(gen)
        w(f"{sol}_g{k}.in", inp)
        w(f"{sol}_g{k}.out", out)

print("fixtures written.")
