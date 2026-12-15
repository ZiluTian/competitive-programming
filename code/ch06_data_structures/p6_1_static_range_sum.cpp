// P6.1 — solution to CSES 1646 "Static Range Sum Queries" (prefix sums).
// The structure IS the solution: build pre[] once, answer every query with
// one subtraction. Overflow check: n * max|x| = 2e5 * 1e9 = 2e14 -> long long.
// Build: g++ -std=c++20 -O2 p6_1_static_range_sum.cpp
// Run:   ./a.out < tests/p6_1_static_range_sum.in
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, q;
    cin >> n >> q;

    vector<ll> pre(n + 1, 0);            // pre[0] = 0 sentinel, 1-based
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
