// OP 12.4 — Longest common prefix via binary search + hashing
// (Chapter 12, §12.2.4).
//
// Original problem.  Static string s; q queries (l1 r1 l2), 1-based:
// how many characters do s[l1..r1] and the suffix s[l2..n] have in
// common at their start?
//
// Method: the predicate "the first L characters agree" is monotone in
// L (a common prefix of length L is a common prefix of length L-1),
// so binary-search L with an O(1) prefix-hash comparison — the same
// greedy-as-feasibility-oracle shape as Chapter 11 §11.7.1 (Factory
// Machines), with hashing as the oracle.  Single 61-bit Mersenne hash:
// one strong hash beats two weak ones (§12.2.3).
//
// Input:  line 1 = s; line 2 = q; then q lines "l1 r1 l2".
// Output: q lines — one LCP length per query.
#include <iostream>
#include <string>
#include <vector>
using namespace std;

typedef unsigned long long ull;
const ull MOD = (1ULL << 61) - 1;
const ull BASE = 131;

ull mulmod(ull a, ull b) {
    __uint128_t c = (__uint128_t)a * b;
    ull r = (ull)(c >> 61) + (ull)(c & MOD);
    if (r >= MOD) r -= MOD;
    return r;
}

ull subhash(const vector<ull>& P, const vector<ull>& pw, int lo, int hi) {
    // mulmod, NOT raw *: under MOD = 2^61-1 the product P[lo]*pw[..]
    // overflows unsigned 64-bit (both factors are up to ~2^61).
    return (P[hi] + MOD - mulmod(P[lo], pw[hi - lo])) % MOD;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string s;
    int q;
    if (!(cin >> s >> q)) return 0;
    int n = (int)s.size();

    vector<ull> P(n + 1, 0), pw(n + 1, 1);
    for (int i = 0; i < n; i++) {
        pw[i + 1] = mulmod(pw[i], BASE);
        P[i + 1] = (mulmod(P[i], BASE) + (ull)(unsigned char)s[i]) % MOD;
    }

    for (int Qi = 0; Qi < q; Qi++) {
        int l1, r1, l2;
        cin >> l1 >> r1 >> l2;
        int hi = min(r1 - l1 + 1, n - l2 + 1);  // longest possible L
        int lo = 0;
        while (lo < hi) {
            int mid = lo + (hi - lo + 1) / 2;   // upper mid: keep the YES side
            if (subhash(P, pw, l1 - 1, l1 - 1 + mid) ==
                subhash(P, pw, l2 - 1, l2 - 1 + mid)) {
                lo = mid;
            } else {
                hi = mid - 1;
            }
        }
        cout << lo << "\n";
    }
    return 0;
}