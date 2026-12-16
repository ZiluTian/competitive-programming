// OP 12.1 — Substring equality queries via double hashing (Chapter 12, §12.2).
//
// Original problem.  Static string s; q queries (l1 r1 l2 r2), 1-based
// inclusive: is s[l1..r1] equal to s[l2..r2]?
//
// Method: prefix hashes under TWO independent mods; a query compares
// the two combined 64-bit keys in O(1).  The double-mod idiom is the
// classic collision-safety rung (§12.2.3): a false positive needs a
// collision under BOTH mods simultaneously.
//
// Input:  line 1 = s; line 2 = q; then q lines "l1 r1 l2 r2".
// Output: q lines — YES / NO.
#include <iostream>
#include <string>
#include <vector>
using namespace std;

typedef unsigned long long ull;
const ull M1 = 1000000007ULL, M2 = 998244353ULL;
const ull B1 = 131, B2 = 137;

ull subhash(const vector<ull>& P, const vector<ull>& pw, ull mod, int lo, int hi) {
    // hash of s[lo..hi) — 0-based half-open
    return (P[hi] + mod - P[lo] * pw[hi - lo] % mod) % mod;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string s;
    int q;
    if (!(cin >> s >> q)) return 0;
    int n = (int)s.size();

    vector<ull> P1(n + 1, 0), P2(n + 1, 0), pw1(n + 1, 1), pw2(n + 1, 1);
    for (int i = 0; i < n; i++) {
        pw1[i + 1] = pw1[i] * B1 % M1;
        pw2[i + 1] = pw2[i] * B2 % M2;
        P1[i + 1] = (P1[i] * B1 + (ull)(unsigned char)s[i]) % M1;
        P2[i + 1] = (P2[i] * B2 + (ull)(unsigned char)s[i]) % M2;
    }

    for (int Qi = 0; Qi < q; Qi++) {
        int l1, r1, l2, r2;
        cin >> l1 >> r1 >> l2 >> r2;
        bool eq = (r1 - l1 == r2 - l2) &&
                  subhash(P1, pw1, M1, l1 - 1, r1) == subhash(P1, pw1, M1, l2 - 1, r2) &&
                  subhash(P2, pw2, M2, l1 - 1, r1) == subhash(P2, pw2, M2, l2 - 1, r2);
        cout << (eq ? "YES" : "NO") << "\n";
    }
    return 0;
}