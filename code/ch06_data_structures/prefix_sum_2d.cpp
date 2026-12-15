// Ch6 §6.2.2 — 2D prefix sums: sub-rectangle sum in O(1) via inclusion-exclusion.
// Build: g++ -std=c++20 -O2 prefix_sum_2d.cpp
// Run:   ./a.out < tests/prefix_sum_2d.in
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int r, c, q;
    cin >> r >> c >> q;

    // pre[i][j] = sum of rectangle (1,1)..(i,j).
    vector<vector<ll>> pre(r + 1, vector<ll>(c + 1, 0));
    for (int i = 1; i <= r; i++)
        for (int j = 1; j <= c; j++) {
            ll x;
            cin >> x;
            pre[i][j] = x + pre[i - 1][j] + pre[i][j - 1] - pre[i - 1][j - 1];
        }

    while (q--) {
        int r1, c1, r2, c2;
        cin >> r1 >> c1 >> r2 >> c2;
        cout << pre[r2][c2] - pre[r1 - 1][c2] - pre[r2][c1 - 1]
             + pre[r1 - 1][c1 - 1] << '\n';
    }
    return 0;
}