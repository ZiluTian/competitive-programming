// Ch6 §6.2.3 — Difference array: q range updates in O(q), rebuild in O(n).
// Build: g++ -std=c++20 -O2 difference_array.cpp
// Run:   ./a.out < tests/difference_array.in
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, q;
    cin >> n >> q;

    // diff[i] = a[i] - a[i-1]. Range update (l, r, v):
    //   diff[l] += v;  diff[r+1] -= v;
    vector<ll> diff(n + 2, 0);
    while (q--) {
        int l, r;
        ll v;
        cin >> l >> r >> v;
        diff[l] += v;
        diff[r + 1] -= v;
    }

    // Reconstruct: a[i] = diff[1] + ... + diff[i].
    ll cur = 0;
    for (int i = 1; i <= n; i++) {
        cur += diff[i];
        cout << cur << (i == n ? '\n' : ' ');
    }
    return 0;
}