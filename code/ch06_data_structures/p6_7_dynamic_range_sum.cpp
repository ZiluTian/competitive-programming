// P6.7 — solution to CSES 1648 "Dynamic Range Sum Queries".
//
// The problem ASSIGNS values ("1 k u": set a[k] = u), while the Fenwick tree
// natively ADDS. Bridge the gap by remembering the current value of each
// position and adding the delta (u - a[k]):
//     assignment  ==  add(new - old)
//
// Build: g++ -std=c++20 -O2 p6_7_dynamic_range_sum.cpp
// Run:   ./a.out < tests/p6_7_dynamic_range_sum.in
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

struct Fenwick {
    int n;
    vector<ll> bit;                 // 1-indexed
    Fenwick(int n) : n(n), bit(n + 1, 0) {}
    void add(int i, ll v) { for (; i <= n; i += i & -i) bit[i] += v; }
    ll prefix(int i) { ll s = 0; for (; i > 0; i -= i & -i) s += bit[i]; return s; }
    ll range(int l, int r) { return prefix(r) - prefix(l - 1); }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, q;
    cin >> n >> q;

    vector<ll> a(n + 1);            // current values, needed for the delta trick
    Fenwick fw(n);
    for (int i = 1; i <= n; i++) {
        cin >> a[i];
        fw.add(i, a[i]);
    }

    while (q--) {
        int type;
        cin >> type;
        if (type == 1) {
            int k;
            ll u;
            cin >> k >> u;
            fw.add(k, u - a[k]);    // assignment as a delta
            a[k] = u;
        } else {
            int l, r;
            cin >> l >> r;
            cout << fw.range(l, r) << '\n';
        }
    }
    return 0;
}