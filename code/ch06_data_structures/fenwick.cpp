// Ch6 §6.5 — Fenwick tree (BIT): point add + range sum, both O(log n).
// Input: n q, then n values, then q ops: "1 p v" (a[p] += v) | "2 l r" (sum l..r).
// Build: g++ -std=c++20 -O2 fenwick.cpp
// Run:   ./a.out < tests/fenwick.in
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

struct Fenwick {
    int n;
    vector<ll> bit;  // 1-indexed; bit[0] unused

    Fenwick(int n) : n(n), bit(n + 1, 0) {}

    void add(int i, ll v) {  // a[i] += v
        for (; i <= n; i += i & -i) bit[i] += v;
    }
    ll prefix(int i) {  // sum a[1..i]
        ll s = 0;
        for (; i > 0; i -= i & -i) s += bit[i];
        return s;
    }
    ll range(int l, int r) { return prefix(r) - prefix(l - 1); }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, q;
    cin >> n >> q;
    Fenwick fw(n);
    for (int i = 1; i <= n; i++) {
        ll v;
        cin >> v;
        fw.add(i, v);
    }

    while (q--) {
        int type;
        cin >> type;
        if (type == 1) {
            int p;
            ll v;
            cin >> p >> v;
            fw.add(p, v);
        } else {
            int l, r;
            cin >> l >> r;
            cout << fw.range(l, r) << '\n';
        }
    }
    return 0;
}