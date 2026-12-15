// p8_12_array_description.cpp — CSES 1746 (Array Description).
// Count arrays of values in [1..m] with |x_i - x_(i+1)| <= 1 matching a
// description where 0 means "unknown", modulo 10^9+7.
// https://cses.fi/problemset/task/1746
//
// Input:  n and m (1 <= n <= 10^5, 1 <= m <= 100); then n integers
//         x_i (0 <= x_i <= m; 0 = unknown)
// Output: number of matching arrays modulo 10^9+7
//
// State: dp[v] = number of ways for the prefix processed so far with
// the current value v. The future depends on the past ONLY through the
// current value — that is why one value-dimension suffices (the Markov
// property the chapter's state-sufficiency section is about).
// Transition: dp'[v] = (x_i unknown or x_i == v) ? dp[v-1] + dp[v] + dp[v+1] : 0.
// O(n * m).
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1000000007;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    cin >> n >> m;
    vector<int> x(n);
    for (auto& v : x) cin >> v;

    vector<long long> dp(m + 2, 0);
    for (int v = 1; v <= m; v++) {
        dp[v] = (x[0] == 0 || x[0] == v) ? 1 : 0;
    }
    for (int i = 1; i < n; i++) {
        vector<long long> ndp(m + 2, 0);
        for (int v = 1; v <= m; v++) {
            if (x[i] != 0 && x[i] != v) continue;
            long long s = dp[v];
            if (v > 1) s += dp[v - 1];
            if (v < m) s += dp[v + 1];
            ndp[v] = s % MOD;
        }
        dp = move(ndp);
    }

    long long ans = 0;
    for (int v = 1; v <= m; v++) ans = (ans + dp[v]) % MOD;
    cout << ans << "\n";
}
