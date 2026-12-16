// P12.7 — CSES 1731 "Word Combinations" (Chapter 12, §12.6.3).
// https://cses.fi/problemset/task/1731
//
// Count the ways to build the string as a concatenation of dictionary
// words, modulo 10^9+7.
//
// THE CONSTRAINT IS THE CLUE (Chapter 9 §9.2): n <= 5000 is small
// enough for O(n^2) — 12.5 million inner steps.  The textbook
// Aho-Corasick solution exists (and §12.6.3 sketches it), but with
// n this small, plain DP + double rolling hash is shorter, and reuses
// the hashing tools of §12.2 instead of building an automaton.
//
// dp[i] = ways to build s[0..i-1]; dp[i] = sum of dp[j] over all j
// where s[j..i-1] is a dictionary word.  Membership test: combined
// 64-bit hash of two independent mods (collision probability ~2^-60
// per test — §12.2.3's safety ladder).  O(n^2) time, O(sum |w|) memory.
//
// Input:  line 1 = string s; line 2 = k; then k dictionary words.
// Output: number of ways modulo 10^9+7.
#include <iostream>
#include <string>
#include <unordered_set>
#include <vector>
using namespace std;

typedef unsigned long long ull;
const long long MOD = 1000000007LL;
const ull M1 = 1000000007ULL, M2 = 998244353ULL;
const ull B1 = 131, B2 = 137;

// hash of s[lo..hi) under (mod) with prefix hashes P, powers pw.
ull subhash(const vector<ull>& P, const vector<ull>& pw, ull mod,
            int lo, int hi) {
    ull r = (P[hi] + mod - P[lo] * pw[hi - lo] % mod) % mod;
    return r;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string s;
    int k;
    if (!(cin >> s >> k)) return 0;
    int n = (int)s.size();

    // Prefix hashes of s under both mods.
    vector<ull> P1(n + 1, 0), P2(n + 1, 0), pw1(n + 1, 1), pw2(n + 1, 1);
    for (int i = 0; i < n; i++) {
        pw1[i + 1] = pw1[i] * B1 % M1;
        pw2[i + 1] = pw2[i] * B2 % M2;
        P1[i + 1] = (P1[i] * B1 + (ull)(unsigned char)s[i]) % M1;
        P2[i + 1] = (P2[i] * B2 + (ull)(unsigned char)s[i]) % M2;
    }

    // Dictionary hashes (words longer than n can never match).
    unordered_set<ull> dict;
    dict.reserve((size_t)k * 2);
    for (int i = 0; i < k; i++) {
        string w;
        cin >> w;
        if ((int)w.size() > n) continue;
        ull h1 = 0, h2 = 0;
        for (char c : w) {
            h1 = (h1 * B1 + (ull)(unsigned char)c) % M1;
            h2 = (h2 * B2 + (ull)(unsigned char)c) % M2;
        }
        dict.insert(h1 * 1000000009ULL + h2);  // combine into one 64-bit key
    }

    vector<long long> dp(n + 1, 0);
    dp[0] = 1;
    for (int i = 1; i <= n; i++) {
        long long ways = 0;
        for (int j = 0; j < i; j++) {
            if (!dp[j]) continue;
            ull h1 = subhash(P1, pw1, M1, j, i);
            ull h2 = subhash(P2, pw2, M2, j, i);
            if (dict.count(h1 * 1000000009ULL + h2)) {
                ways = (ways + dp[j]) % MOD;
            }
        }
        dp[i] = ways;
    }
    cout << dp[n] << "\n";
    return 0;
}