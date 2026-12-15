// bitmask_tsp.cpp — Held-Karp TSP: minimum-cost cycle through all cities.
//
// Input:  first line n (1 <= n <= 18); then n lines of n integers: the
//         symmetric distance matrix (d[i][i] = 0, d[i][j] = d[j][i] >= 0)
// Output: minimum total distance of a cycle visiting every city once
//         and returning to the start (0 for n = 1)
//
// State: dp[mask][i] = min cost of a path starting at city 0, visiting
// exactly the cities of mask, ending at city i.
// Base:  dp[{0}][0] = 0.
// Transition: dp[mask | {j}][j] = min(dp[mask][i] + d[i][j]) over i in mask.
// Answer: min over i of dp[full][i] + d[i][0] (close the cycle).
// O(2^n * n^2) time, O(2^n * n) memory — the standard "bitmask DP" workhorse.
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<vector<long long>> d(n, vector<long long>(n));
    for (auto& row : d)
        for (auto& x : row) cin >> x;

    if (n == 1) {
        cout << 0 << "\n";
        return 0;
    }

    const long long INF = (long long)4e18;
    int full = 1 << n;
    vector<vector<long long>> dp(full, vector<long long>(n, INF));
    dp[1][0] = 0;  // path of just city 0
    for (int mask = 1; mask < full; mask++) {
        if (!(mask & 1)) continue;  // every path starts at city 0
        for (int i = 0; i < n; i++) {
            if (!(mask >> i & 1) || dp[mask][i] == INF) continue;
            for (int j = 0; j < n; j++) {
                if (mask >> j & 1) continue;
                int nxt = mask | (1 << j);
                dp[nxt][j] = min(dp[nxt][j], dp[mask][i] + d[i][j]);
            }
        }
    }

    long long best = INF;
    int fm = full - 1;
    for (int i = 0; i < n; i++) {
        if (dp[fm][i] == INF) continue;
        best = min(best, dp[fm][i] + d[i][0]);
    }
    cout << best << "\n";
}
