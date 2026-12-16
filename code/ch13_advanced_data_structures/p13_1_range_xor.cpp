// P13.1 — CSES 1650 "Range Xor Queries" (Chapter 13, §13.1).
// https://cses.fi/problemset/task/1650
//
// The structure you DON'T need.  XOR is its own inverse, so the
// prefix-xor array pre[i] = x_1 ^ ... ^ x_i answers every range query
// with ONE xor:  xor(a..b) = pre[b] ^ pre[a-1].  O(1) per query after
// O(n) preprocessing — no segment tree, no Fenwick, no lazy tags.
// The chapter's first lesson: match the structure to the operation's
// algebra.  XOR's algebra (commutative, self-inverse, associative)
// gives you prefix aggregates for free; min/max do NOT (no inverse),
// which is why those need the heavier tools of §13.2 onward.
//
// Input:  n q; the array; q lines "a b"
// Output: xor of a..b per query, one per line.
#include <iostream>
#include <vector>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, q;
    if (!(cin >> n >> q)) return 0;
    vector<long long> pre(n + 1, 0);
    for (int i = 1; i <= n; i++) {
        long long x;
        cin >> x;
        pre[i] = pre[i - 1] ^ x;
    }
    while (q--) {
        int a, b;
        cin >> a >> b;
        cout << (pre[b] ^ pre[a - 1]) << '\n';
    }
    return 0;
}
