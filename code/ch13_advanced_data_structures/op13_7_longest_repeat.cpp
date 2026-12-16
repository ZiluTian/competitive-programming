// OP 13.7 — Longest REPEATED substring: suffix array + Kasai
// (Chapter 13, §13.10).  Original problem for the book.
//
// Given a string s, find the length of the longest substring that
// occurs at least twice (as a contiguous, possibly overlapping
// occurrence).  0 if every substring is unique.
//
// This is the direct companion of CSES 2105 (count distinct
// substrings): that problem SUMS the LCP array, this one takes its
// MAXIMUM.  One Kasai pass produces both answers.
//
// Why it matters (§13.10): Chapter 12 §12.4.4 killed the "hash every
// substring" idea for longest common / repeated substrings because
// hashing is probabilistic — collisions are a matter of odds.  The
// suffix array is the deterministic alternative: sort all n suffixes
// explicitly (O(n log n) prefix doubling), build the LCP array with
// Kasai's O(n) sweep, and the answer is exact, with no probability
// anywhere.
//
// Input:  one line — the string (a-z)
// Output: length of the longest repeated substring (0 if none).
#include <iostream>
#include <vector>
#include <numeric>
#include <algorithm>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string s;
    if (!(cin >> s)) return 0;
    int n = (int)s.size();
    if (n <= 1) {
        cout << 0 << '\n';
        return 0;
    }

    // suffix array by prefix doubling
    vector<int> sa(n), rnk(n), tmp(n);
    iota(sa.begin(), sa.end(), 0);
    sort(sa.begin(), sa.end(), [&](int a, int b) { return s[a] < s[b]; });
    rnk[sa[0]] = 0;
    for (int i = 1; i < n; i++)
        rnk[sa[i]] = rnk[sa[i - 1]] + (s[sa[i]] != s[sa[i - 1]]);

    auto key2 = [&](int i, int k) { return i + k < n ? rnk[i + k] : -1; };
    for (int k = 1; k < n; k <<= 1) {
        auto cmp = [&](int a, int b) {
            if (rnk[a] != rnk[b]) return rnk[a] < rnk[b];
            return key2(a, k) < key2(b, k);
        };
        sort(sa.begin(), sa.end(), cmp);
        tmp[sa[0]] = 0;
        for (int i = 1; i < n; i++)
            tmp[sa[i]] = tmp[sa[i - 1]] +
                         ((rnk[sa[i - 1]] != rnk[sa[i]] ||
                           key2(sa[i - 1], k) != key2(sa[i], k)) ? 1 : 0);
        rnk = tmp;
        if (rnk[sa[n - 1]] == n - 1) break;
    }

    // Kasai's LCP + max (longest repeat = max LCP over adjacencies)
    int best = 0;
    {
        int h = 0;
        vector<int> lcp(n, 0);
        for (int i = 0; i < n; i++) {
            if (rnk[i] > 0) {
                int j = sa[rnk[i] - 1];
                while (i + h < n && j + h < n && s[i + h] == s[j + h]) h++;
                lcp[rnk[i]] = h;
                best = max(best, h);
                if (h > 0) h--;
            }
        }
    }
    cout << best << '\n';
    return 0;
}