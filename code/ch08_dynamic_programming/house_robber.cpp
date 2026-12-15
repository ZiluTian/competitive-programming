// house_robber.cpp — 1D DP with a choice: take or skip.
// Maximum sum of a non-adjacent subsequence ("house robber").
//
// Input:  first line n (1 <= n <= 2*10^5); second line n integers (0 <= v <= 10^9)
// Output: maximum sum of values with no two adjacent positions chosen
//
// State: dp[i] = best sum using a prefix of length i.
// Transition: dp[i] = max(dp[i-1], dp[i-2] + v[i]) — skip house i, or take it.
// Space: only the last two values are ever needed -> rolling variables.
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<long long> v(n);
    for (auto& x : v) cin >> x;

    long long prev2 = 0;  // dp[i-2]
    long long prev1 = 0;  // dp[i-1]
    for (int i = 0; i < n; i++) {
        long long cur = max(prev1, prev2 + v[i]);
        prev2 = prev1;
        prev1 = cur;
    }

    cout << prev1 << "\n";
}
