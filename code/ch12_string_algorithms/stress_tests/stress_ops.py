#!/usr/bin/env python3
"""Stress test: the six OP programs against independent oracles.

op12_1 substring equality : direct slice comparison
op12_2 word break         : set-membership reachability DP (no trie)
op12_3 trie prefix counts : linear scan per query (startswith)
op12_4 LCP via hash+bsearch : direct character-by-character comparison
op12_5 rotation check     : try every rotation of a
op12_6 AC first position  : text.find per pattern (start positions)

Usage: python3 stress_ops.py [iterations]   (default 300)
"""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "tests"))
from stress_lib import build, run, dump_failure  # noqa: E402
import oracles as orc  # noqa: E402

ITERS = int(sys.argv[1]) if len(sys.argv) > 1 else 300
rng = random.Random(73313)  # stress seed, different from fixture seed


def rnd_str(alpha, lo, hi):
    return "".join(rng.choice(alpha) for _ in range(rng.randint(lo, hi)))


def stress_op12_1():
    exe = build("op12_1_substring_equal")
    for it in range(ITERS):
        s = rnd_str("ab", 4, 50)
        q = rng.randint(1, 20)
        qs = []
        for _ in range(q):
            r = rng.random()
            if r < 0.3:  # duplicate ranges -> YES
                l = rng.randint(1, len(s))
                ln = rng.randint(1, len(s) - l + 1)
                qs.append((l, l + ln - 1, l, l + ln - 1))
            elif r < 0.5:  # same content, different place
                l1 = rng.randint(1, len(s))
                ln = rng.randint(1, min(6, len(s) - l1 + 1))
                l2 = rng.randint(1, len(s) - ln + 1)
                qs.append((l1, l1 + ln - 1, l2, l2 + ln - 1))
            else:
                a, b = rng.randint(1, len(s)), rng.randint(1, len(s))
                c, d = rng.randint(1, len(s)), rng.randint(1, len(s))
                if a > b:
                    a, b = b, a
                if c > d:
                    c, d = d, c
                qs.append((a, b, c, d))
        inp = s + "\n" + str(q) + "\n" + "".join(
            f"{a} {b} {c} {d}\n" for a, b, c, d in qs)
        got = run(exe, inp).split()
        want = ["YES" if orc.substr_equal(s, a, b, c, d) else "NO"
                for a, b, c, d in qs]
        if got != want:
            dump_failure(f"op12_1_it{it}", inp, " ".join(got),
                         " ".join(want))


def stress_op12_2():
    exe = build("op12_2_word_break")
    for it in range(ITERS):
        s = rnd_str("ab", 3, 50)
        w = rng.randint(1, 8)
        words = [rnd_str("ab", 1, 6) for _ in range(w)]
        inp = s + "\n" + str(w) + "\n" + "".join(x + "\n" for x in words)
        got = run(exe, inp).strip()
        want = "YES" if orc.word_break_possible(s, words) else "NO"
        if got != want:
            dump_failure(f"op12_2_it{it}", inp, got, want)


def stress_op12_3():
    exe = build("op12_3_trie_prefix_count")
    for it in range(ITERS):
        n = rng.randint(1, 20)
        words = [rnd_str("ab", 1, 8) for _ in range(n)]
        q = rng.randint(1, 20)
        queries = [rnd_str("ab", 1, 6) for _ in range(q)]
        inp = (str(n) + "\n" + "".join(x + "\n" for x in words) + "\n"
               + str(q) + "\n" + "".join(x + "\n" for x in queries))
        got = list(map(int, run(exe, inp).split()))
        want = orc.prefix_counts(words, queries)
        if got != want:
            dump_failure(f"op12_3_it{it}", inp, got, want)


def stress_op12_4():
    exe = build("op12_4_lcp_hash")
    for it in range(ITERS):
        s = rnd_str("ab" if it % 2 else "abc", 4, 50)
        q = rng.randint(1, 20)
        qs = []
        for _ in range(q):
            l1 = rng.randint(1, len(s))
            r1 = rng.randint(l1, len(s))
            l2 = rng.randint(1, len(s))
            qs.append((l1, r1, l2))
        inp = s + "\n" + str(q) + "\n" + "".join(
            f"{a} {b} {c}\n" for a, b, c in qs)
        got = list(map(int, run(exe, inp).split()))
        want = [orc.lcp_len(s, a, b, c) for a, b, c in qs]
        if got != want:
            dump_failure(f"op12_4_it{it}", inp, got, want)


def stress_op12_5():
    exe = build("op12_5_rotation_check")
    for it in range(ITERS):
        a = rnd_str("ab", 3, 50)
        r = it % 3
        if r == 0:
            p = rng.randrange(len(a))
            b = a[p:] + a[:p]
        elif r == 1:
            b = a  # identical
        else:
            b = rnd_str("ab", 3, 50)
        inp = f"{a}\n{b}\n"
        got = run(exe, inp).strip()
        want = "YES" if orc.is_rotation(a, b) else "NO"
        if got != want:
            dump_failure(f"op12_5_it{it}", inp, got, want)


def stress_op12_6():
    exe = build("op12_6_ac_first_position")
    for it in range(ITERS):
        text = rnd_str("ab", 5, 60)
        k = rng.randint(1, 6)
        pats = [rnd_str("ab", 1, 8) for _ in range(k)]
        if pats and rng.random() < 0.5:  # nested/prefix patterns
            pats.append(pats[0][:rng.randint(1, len(pats[0]))])
            k += 1
        inp = text + "\n" + str(k) + "\n" + "".join(p + "\n" for p in pats)
        got = list(map(int, run(exe, inp).split()))
        want = orc.ac_first_positions(text, pats)
        if got != want:
            dump_failure(f"op12_6_it{it}", inp, got, want)


print("stress op12_1..op12_6 ...", flush=True)
for fn in [stress_op12_1, stress_op12_2, stress_op12_3, stress_op12_4,
           stress_op12_5, stress_op12_6]:
    fn()
    print(f"  {fn.__name__}: OK", flush=True)
print(f"all OP stress tests passed ({ITERS} iterations each)")
