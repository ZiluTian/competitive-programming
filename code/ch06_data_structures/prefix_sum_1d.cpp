// Ch6 §6.2.1 — Prefix sums: static range sum, O(1) per query.
// Build: g++ -std=c++20 -O2 prefix_sum_1d.cpp
// Run:   ./a.out < tests/prefix_sum_1d.in
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, q;
    cin >> n >> q;

    // pre[i] = sum of a[1..i]; pre[0] = 0 sentinel.
    vector<ll> pre(n + 1, 0);
    for (int i = 1; i <= n; i++) {
        ll x;
        cin >> x;
        pre[i] = pre[i - 1] + x;
    }

    while (q--) {
        int l, r;
        cin >> l >> r;
        cout << pre[r] - pre[l - 1] << '\n';
    }
    return 0;
}