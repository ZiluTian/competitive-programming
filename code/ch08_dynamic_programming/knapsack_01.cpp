// knapsack_01.cpp — 0/1 knapsack with solution reconstruction.
//
// Input:  first line n and W (1 <= n <= 500, 0 <= W <= 5000);
//         then n lines "w v" (1 <= w <= W... w may exceed W; 1 <= v <= 10^9)
// Output: line 1: maximum total value achievable with total weight <= W
//         line 2: 1-based indices of the chosen items in increasing order
//                (empty line if no item is chosen)
//
// State: dp[i][w] = best value using only the first i items with budget w.
// Transition: dp[i][w] = max(dp[i-1][w], dp[i-1][w-w_i] + v_i).
// Reconstruction: walk the table backwards; item i was chosen exactly when
// dp[i][w] != dp[i-1][w] (its value was strictly needed at that budget).
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, W;
    cin >> n >> W;
    vector<long long> w(n + 1), v(n + 1);
    for (int i = 1; i <= n; i++) cin >> w[i] >> v[i];

    vector<vector<long long>> dp(n + 1, vector<long long>(W + 1, 0));
    for (int i = 1; i <= n; i++) {
        for (int j = 0; j <= W; j++) {
            dp[i][j] = dp[i - 1][j];  // skip item i
            if (j >= w[i]) {          // take item i (if it fits)
                dp[i][j] = max(dp[i][j], dp[i - 1][j - (int)w[i]] + v[i]);
            }
        }
    }

    cout << dp[n][W] << "\n";

    // Reconstruct: from the full table, backwards.
    vector<int> chosen;
    int j = W;
    for (int i = n; i >= 1; i--) {
        if (dp[i][j] != dp[i - 1][j]) {  // item i contributes at this budget
            chosen.push_back(i);
            j -= (int)w[i];
        }
    }
    reverse(chosen.begin(), chosen.end());
    for (size_t i = 0; i < chosen.size(); i++) {
        if (i) cout << ' ';
        cout << chosen[i];
    }
    cout << "\n";
}
