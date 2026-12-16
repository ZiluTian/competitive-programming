#!/usr/bin/env python3
"""Python oracles for the Ch. 12 harness, shared by make_fixtures.py and
the stress scripts (so the oracle that validated the fixtures is the same
one the stress tests run against).

Every oracle is deliberately a DIFFERENT engine from the C++ solution —
straightforward brute force or Python stdlib — so a bug in a C++ program
shows up as a mismatch.  Each oracle is self-tested against the official
CSES examples (in make_fixtures.py) before it is allowed to generate
anything.
"""
import itertools
from functools import lru_cache

MOD = 10**9 + 7

# ------------------------------------------------------------------
# Occurrence counting / positions (CSES 1753, refs, OP 12.6, 12.5)
# ------------------------------------------------------------------
def find_all(text, pat):
    """All 0-based start positions of pat in text, overlapping allowed."""
    res, i = [], text.find(pat)
    while i != -1:
        res.append(i)
        i = text.find(pat, i + 1)
    return res


def count_occ(text, pat):
    return len(find_all(text, pat))


def first_pos_1based(text, pat):
    f = find_all(text, pat)
    return f[0] + 1 if f else -1


def is_rotation(a, b):
    """OP 12.5 oracle: try every rotation of a directly."""
    return len(a) == len(b) and any(a[i:] + a[:i] == b for i in range(len(a)))


# ------------------------------------------------------------------
# Borders / periods (CSES 1732 / 1733) — direct substring comparison
# ------------------------------------------------------------------
def borders(s):
    n = len(s)
    return sorted(k for k in range(1, n) if s[:k] == s[n - k:])


def periods(s):
    n = len(s)
    out = []
    for p in range(1, n + 1):
        # p is a period iff shifting by p agrees everywhere it is defined
        if all(s[i] == s[i + p] for i in range(n - p)):
            out.append(p)
    return sorted(out)


# ------------------------------------------------------------------
# Minimal rotation (CSES 1110) — try every rotation
# ------------------------------------------------------------------
def min_rotation(s):
    return min(s[i:] + s[:i] for i in range(len(s)))


# ------------------------------------------------------------------
# Word-combination counting (CSES 1731) / word break (OP 12.2)
# Membership by exact string set — not by hash, not by trie.
# ------------------------------------------------------------------
def word_combos(s, words):
    wordset = set(words)
    n = len(s)
    dp = [0] * (n + 1)
    dp[0] = 1
    for i in range(1, n + 1):
        for j in range(i):
            if dp[j] and s[j:i] in wordset:
                dp[i] = (dp[i] + dp[j]) % MOD
    return dp[n]


def word_break_possible(s, words):
    n = len(s)
    dp = [False] * (n + 1)
    dp[0] = True
    for j in range(n):
        if not dp[j]:
            continue
        for w in words:
            if w and s.startswith(w, j):
                dp[j + len(w)] = True
    return dp[n]


# ------------------------------------------------------------------
# Palindrome queries (CSES 2420) — keep the actual string
# ------------------------------------------------------------------
def palindrome_queries(n, s, ops):
    s = list(s)
    out = []
    for op in ops:
        if op[0] == 1:
            s[op[1] - 1] = op[2]
        else:
            sub = "".join(s[op[1] - 1:op[2]])
            out.append("YES" if sub == sub[::-1] else "NO")
    return out


# ------------------------------------------------------------------
# Required substring (CSES 1112)
# The goto function is computed by DIRECT SUFFIX SEARCH ("what is the
# longest prefix of pat that is a suffix of pat[:j] + c?") instead of
# the failure-function chain the C++ uses — structurally independent.
# ------------------------------------------------------------------
def required_substring_contains(n, pat, alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZ"):
    m = len(pat)
    if m > n:
        return 0

    @lru_cache(maxsize=None)
    def goto(j, c):
        t = pat[:j] + c
        for k in range(m, -1, -1):
            if t.endswith(pat[:k]):
                return k
        return 0  # unreachable (k=0 always matches) but kept explicit

    dp = [0] * m  # states 0..m-1; state m = occurrence, dropped
    dp[0] = 1
    for _ in range(n):
        ndp = [0] * m
        for j in range(m):
            if not dp[j]:
                continue
            for c in alphabet:
                t = goto(j, c)
                if t < m:
                    ndp[t] = (ndp[t] + dp[j]) % MOD
        dp = ndp
    avoid = sum(dp) % MOD
    total = pow(len(alphabet), n, MOD)
    return (total - avoid) % MOD


def contains_by_enumeration(n, pat, alphabet):
    """Pure brute force: try every string.  Only for tiny alphabets."""
    cnt = 0
    for tup in itertools.product(alphabet, repeat=n):
        if pat in "".join(tup):
            cnt += 1
    return cnt


# ------------------------------------------------------------------
# Longest palindrome (CSES 1111): maximal length via center expansion
# (the checker for the special-judge output uses this).
# ------------------------------------------------------------------
def longest_palindrome_len(s):
    n = len(s)
    if n == 0:
        return 0
    best = 0
    for c in range(2 * n - 1):
        l, r = c // 2, c // 2 + c % 2
        while l >= 0 and r < n and s[l] == s[r]:
            l -= 1
            r += 1
        best = max(best, r - l - 1)
    return best


def check_longest_palindrome(s, ans):
    """Validity mirror for CSES 1111: ans must be a palindromic
    substring of s of maximal length."""
    if not ans:
        return False
    if ans != ans[::-1]:
        return False
    if s.find(ans) < 0:
        return False
    return len(ans) == longest_palindrome_len(s)


# ------------------------------------------------------------------
# Trie prefix counts (OP 12.3, ref_trie) — linear scan per query
# ------------------------------------------------------------------
def prefix_counts(words, queries):
    return [sum(1 for w in words if w.startswith(q)) for q in queries]


# ------------------------------------------------------------------
# LCP by direct character comparison (OP 12.4)
# ------------------------------------------------------------------
def lcp_len(s, l1, r1, l2):
    a = s[l1 - 1:r1]
    b = s[l2 - 1:]
    k = 0
    lim = min(len(a), len(b))
    while k < lim and a[k] == b[k]:
        k += 1
    return k


# ------------------------------------------------------------------
# Substring equality (OP 12.1) — direct slice comparison
# ------------------------------------------------------------------
def substr_equal(s, l1, r1, l2, r2):
    return s[l1 - 1:r1] == s[l2 - 1:r2]


# ------------------------------------------------------------------
# Aho-Corasick first position (OP 12.6) — text.find per pattern
# ------------------------------------------------------------------
def ac_first_positions(text, pats):
    return [first_pos_1based(text, p) for p in pats]


# ------------------------------------------------------------------
# Aho-Corasick existence (CSES 2102) — `in` per pattern
# ------------------------------------------------------------------
def ac_exists(text, pats):
    return ["YES" if p in text else "NO" for p in pats]


# ------------------------------------------------------------------
# Aho-Corasick counts (ref_aho_corasick) — find_all per pattern
# ------------------------------------------------------------------
def ac_counts(text, pats):
    return [count_occ(text, p) for p in pats]
