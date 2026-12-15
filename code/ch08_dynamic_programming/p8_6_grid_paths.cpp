// p8_6_grid_paths.cpp — CSES 1638 (Grid Paths I).
// Count right/down paths from the top-left to the bottom-right of an
// n x n grid avoiding traps ('*'), modulo 10^9+7.
// https://cses.fi/problemset/task/1638
//
// Input:  n (1 <= n <= 1000); then n lines of n characters ('.' free, '*' trap)
// Output: number of paths modulo 10^9+7
//
// dp[i][j] = paths from (0,0) to (i,j): trap -> 0, else dp[i-1][j] + dp[i][j-1].
// Rolling row: dp[j] holds the row above until overwritten in place;
// adding dp[j-1] (already updated = current row) on the left is the
// from-the-left term. O(n^2) time, O(n) memory.
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1000000007;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<string> g(n);
    for (auto& row : g) cin >> row;

    vector<long long> dp(n, 0);
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            if (g[i][j] == '*') {
                dp[j] = 0;
                continue;
            }
            if (i == 0 && j == 0) {
                dp[j] = 1;
                continue;
            }
            long long v = 0;
            if (i > 0) v += dp[j];        // from above (dp[j] = previous row)
            if (j > 0) v += dp[j - 1];    // from the left (current row)
            dp[j] = v % MOD;
        }
    }

    cout << dp[n - 1] << "\n";
}
