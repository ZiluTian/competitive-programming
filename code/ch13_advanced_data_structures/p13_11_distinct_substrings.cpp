// P13.11 — CSES 2105 "Distinct Substrings" (Chapter 13, §13.10).
// https://cses.fi/problemset/task/2105
//
// Count distinct substrings of a string, n <= 10^5.  Brute force is
// O(n^2) substrings; the suffix-array identity makes it O(n log n):
//
//   total substrings (with multiplicity)      = n(n+1)/2
//   distinct substrings                       = n(n+1)/2 - sum(LCP)
//
// where LCP[i] = longest common prefix of consecutive suffixes in
// suffix-array order.  Reason: sorting the suffixes groups every
// repeated substring exactly once per duplicate — each adjacency
// whose LCP is h re-counts h substrings that were already counted by
// an earlier adjacency.
//
// Construction: prefix doubling, O(n log^2 n) with std::sort per
// round (n = 10^5: ~17 rounds — comfortably inside 1 s).  LCP array:
// Kasai's algorithm, O(n), using the rank array.
//
// This is the deterministic answer to Chapter 12 §12.4.4's dead
// idea: repeated/longest common substrings have an exact,
// probability-free solution here — no hashing, no collision odds.
//
// Input:  one line — the string (a-z)
// Output: number of distinct substrings.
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
        if (rnk[sa[n - 1]] == n - 1) break;  // all ranks distinct
    }

    // Kasai's LCP: lcp[i] = LCP(sa[i-1], sa[i]) for i >= 1
    vector<int> lcp(n, 0);
    {
        int h = 0;
        for (int i = 0; i < n; i++) {
            if (rnk[i] > 0) {
                int j = sa[rnk[i] - 1];
                while (i + h < n && j + h < n && s[i + h] == s[j + h]) h++;
                lcp[rnk[i]] = h;
                if (h > 0) h--;
            }
        }
    }

    long long total = (long long)n * (n + 1) / 2;
    long long dup = 0;
    for (int i = 1; i < n; i++) dup += lcp[i];
    cout << total - dup << '\n';
    return 0;
}
