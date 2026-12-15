// interval_dp.cpp — interval DP template: stone merging.
// n piles in a row; one move merges two ADJACENT piles into one whose size
// is their sum; the move's cost is the size of the merged pile. Minimize
// the total cost of merging everything into one pile.
//
// Input:  first line n (1 <= n <= 300); second line n integers (1 <= x <= 10^9)
// Output: minimum total merge cost (0 for a single pile)
//
// State: dp[l][r] = min cost to merge piles l..r into one pile.
// Base:  dp[l][l] = 0.
// Transition: dp[l][r] = min over split k of dp[l][k] + dp[k+1][r] + S(l..r),
// where S is the pile sum of l..r (the final merge of the interval always
// costs S(l..r), no matter how the inside was merged).
// Order: increasing interval length. O(n^3) time, O(n^2) memory.
// (Knuth's optimization applies when the cost satisfies the quadrangle
// inequality — merge costs do — dropping this to O(n^2).)
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<long long> x(n), pre(n + 1, 0);
    for (int i = 0; i < n; i++) cin >> x[i];
    for (int i = 0; i < n; i++) pre[i + 1] = pre[i] + x[i];
    auto S = [&](int l, int r) { return pre[r + 1] - pre[l]; };  // sum x[l..r]

    const long long INF = (long long)4e18;
    vector<vector<long long>> dp(n, vector<long long>(n, 0));
    for (int len = 2; len <= n; len++) {
        for (int l = 0; l + len - 1 < n; l++) {
            int r = l + len - 1;
            dp[l][r] = INF;
            for (int k = l; k < r; k++) {
                dp[l][r] = min(dp[l][r], dp[l][k] + dp[k + 1][r] + S(l, r));
            }
        }
    }

    cout << (n == 1 ? 0LL : dp[0][n - 1]) << "\n";
}
