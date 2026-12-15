// climbing_stairs.cpp — the 1D DP template: state, transition, order, base case.
// Count the ways to climb n stairs using steps of size 1, 2, or 3.
//
// Input:  n (1 <= n <= 60)
// Output: number of ways (fits in long long for n <= 60: tribonacci growth ~1.84^n)
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;

    // State: dp[i] = number of ways to reach stair i.
    // Base:  dp[0] = 1 (standing on the ground is one way).
    // Order: increasing i — dp[i] only needs smaller indices.
    // Transition: the last step was 1, 2, or 3:
    //             dp[i] = dp[i-1] + dp[i-2] + dp[i-3] (only indices >= 0).
    vector<long long> dp(n + 1, 0);
    dp[0] = 1;
    for (int i = 1; i <= n; i++) {
        for (int step = 1; step <= 3; step++) {
            if (i - step >= 0) dp[i] += dp[i - step];
        }
    }

    cout << dp[n] << "\n";
}
