#!/usr/bin/env python3
"""Stress test: the nine cited CSES solutions against independent oracles.

p12_1 String Matching     : str.find loop counts overlapping occurrences
p12_2 Finding Borders     : direct prefix==suffix comparison for every k
p12_3 Finding Periods     : shift-agreement check for every p
p12_4 Required Substring  : suffix-search automaton DP (cross-validated
                            against exhaustive enumeration on tiny alphabets
                            in make_fixtures.py; here: random A-Z cases)
p12_5 Palindrome Queries  : keep the actual string, compare with its reverse
p12_6 Finding Patterns    : Python `in` per pattern
p12_7 Word Combinations   : exact-set membership DP (no hashing)
p12_8 Minimal Rotation    : min over every rotation
p12_9 Longest Palindrome  : SPECIAL JUDGE — validity mirror: the printed
                            string must be a palindromic substring of
                            maximal length (oracles.check_longest_palindrome)

Usage: python3 stress_cited.py [iterations]   (default 300)
"""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "tests"))
from stress_lib import build, run, dump_failure  # noqa: E402
import oracles as orc  # noqa: E402

ITERS = int(sys.argv[1]) if len(sys.argv) > 1 else 300
rng = random.Random(91212)  # stress seed, different from fixture seed


def rnd_str(alpha, lo, hi):
    return "".join(rng.choice(alpha) for _ in range(rng.randint(lo, hi)))


def runish():
    block = rnd_str("ab", 1, 3)
    return (block * rng.randint(2, 8))[:rng.randint(4, 60)]


# ------------------------------------------------------------------
def stress_p12_1():
    exe = build("p12_1_string_matching")
    for it in range(ITERS):
        alpha = "abc" if it % 2 else "ab"
        text = rnd_str(alpha, 5, 60)
        pat = rnd_str(alpha, 1, 8)
        inp = f"{text}\n{pat}\n"
        got = run(exe, inp).strip()
        want = str(orc.count_occ(text, pat))
        if got != want:
            dump_failure(f"p12_1_it{it}", inp, got, want)


def stress_p12_2():
    exe = build("p12_2_finding_borders")
    for it in range(ITERS):
        s = runish() if it % 2 else rnd_str("ab", 4, 40)
        inp = f"{s}\n"
        got = run(exe, inp).strip()
        want = " ".join(map(str, orc.borders(s)))
        if got != want:
            dump_failure(f"p12_2_it{it}", inp, got, want)


def stress_p12_3():
    exe = build("p12_3_finding_periods")
    for it in range(ITERS):
        s = runish() if it % 2 else rnd_str("ab", 4, 40)
        inp = f"{s}\n"
        got = run(exe, inp).strip()
        want = " ".join(map(str, orc.periods(s)))
        if got != want:
            dump_failure(f"p12_3_it{it}", inp, got, want)


def stress_p12_4():
    exe = build("p12_4_required_substring")
    for it in range(ITERS):
        if it % 5 == 4:
            n = rng.randint(1, 6)
            pat = rnd_str("ABC", 7, 9)  # m > n edge
        else:
            n = rng.randint(1, 40)
            pat = rnd_str("ABC", 1, 8)
        inp = f"{n}\n{pat}\n"
        got = run(exe, inp).strip()
        want = str(orc.required_substring_contains(n, pat))
        if got != want:
            dump_failure(f"p12_4_it{it}", inp, got, want)


def stress_p12_5():
    exe = build("p12_5_palindrome_queries")
    for it in range(ITERS):
        n = rng.randint(2, 40)
        alpha = "abc" if it % 2 else "ab"
        s = "".join(rng.choice(alpha) for _ in range(n))  # EXACTLY n chars
        ops = []
        for _ in range(rng.randint(2, 30)):
            if rng.random() < 0.4:
                ops.append((1, rng.randint(1, n), rng.choice("abc")))
            else:
                a = rng.randint(1, n)
                b = rng.randint(a, n)
                ops.append((2, a, b))
        lines = [f"{n} {len(ops)}", s]
        for op in ops:
            lines.append(f"{op[0]} {op[1]} {op[2]}")
        inp = "\n".join(lines) + "\n"
        got = run(exe, inp).split()
        want = orc.palindrome_queries(n, s, ops)
        if got != want:
            dump_failure(f"p12_5_it{it}", inp, " ".join(got),
                         " ".join(want))


def stress_p12_6():
    exe = build("p12_6_finding_patterns")
    for it in range(ITERS):
        text = rnd_str("ab", 5, 60)
        k = rng.randint(1, 6)
        pats = [rnd_str("ab", 1, 8) for _ in range(k)]
        # adversarial: sometimes include a prefix of another pattern
        if pats and rng.random() < 0.5:
            pats.append(pats[0][:rng.randint(1, len(pats[0]))])
            k += 1
        inp = text + "\n" + str(k) + "\n" + "".join(p + "\n" for p in pats)
        got = run(exe, inp).split()
        want = orc.ac_exists(text, pats)
        if got != want:
            dump_failure(f"p12_6_it{it}", inp, " ".join(got),
                         " ".join(want))


def stress_p12_7():
    exe = build("p12_7_word_combinations")
    for it in range(ITERS):
        s = rnd_str("ab", 3, 40)
        k = rng.randint(1, 10)
        words = [rnd_str("ab", 1, 6) for _ in range(k)]
        inp = s + "\n" + str(k) + "\n" + "".join(w + "\n" for w in words)
        got = run(exe, inp).strip()
        want = str(orc.word_combos(s, words))
        if got != want:
            dump_failure(f"p12_7_it{it}", inp, got, want)


def stress_p12_8():
    exe = build("p12_8_minimal_rotation")
    for it in range(ITERS):
        r = it % 3
        if r == 0:
            s = rnd_str("abc", 3, 80)
        elif r == 1:
            s = rnd_str("ab", 3, 80)
        else:
            block = rnd_str("abc", 1, 5)
            s = (block * rng.randint(2, 10))[:rng.randint(3, 80)]
        inp = f"{s}\n"
        got = run(exe, inp).strip()
        want = orc.min_rotation(s)
        if got != want:
            dump_failure(f"p12_8_it{it}", inp, got, want)


def stress_p12_9():
    exe = build("p12_9_longest_palindrome")
    for it in range(ITERS):
        r = it % 3
        if r == 0:
            s = rnd_str("abc", 3, 100)
        elif r == 1:
            s = rnd_str("ab", 3, 100)
        else:  # palindrome-heavy: mirror + center
            half = rnd_str("abc", 1, 30)
            c = rng.choice("abc")
            s = half + c + half[::-1]
        inp = f"{s}\n"
        got = run(exe, inp).strip()
        if not orc.check_longest_palindrome(s, got):
            dump_failure(f"p12_9_it{it}", inp, got,
                         f"longest length {orc.longest_palindrome_len(s)}")


print("stress p12_1..p12_9 ...", flush=True)
for fn in [stress_p12_1, stress_p12_2, stress_p12_3, stress_p12_4,
           stress_p12_5, stress_p12_6, stress_p12_7, stress_p12_8,
           stress_p12_9]:
    fn()
    print(f"  {fn.__name__}: OK", flush=True)
print(f"all cited stress tests passed ({ITERS} iterations each)")
