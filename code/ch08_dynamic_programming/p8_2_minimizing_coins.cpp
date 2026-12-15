// p8_2_minimizing_coins.cpp — CSES 1634 (Minimizing Coins).
// Fewest coins summing exactly to x, or -1. https://cses.fi/problemset/task/1634
//
// Input:  n and x (1 <= n <= 100, 1 <= x <= 10^6); then n distinct coin values
//         (1 <= c <= 10^6)
// Output: minimum number of coins, or -1
//
// dp[s] = fewest coins summing to s; dp[0] = 0; INF = unreachable.
// dp[s] = min over coins c <= s of dp[s-c] + 1. Unbounded reuse: any
// order of the same multiset counts once because we minimize a count.
// O(n * x).
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, x;
    cin >> n >> x;
    vector<int> c(n);
    for (auto& coin : c) cin >> coin;

    const int INF = 1000000000;
    vector<int> dp(x + 1, INF);
    dp[0] = 0;
    for (int s = 1; s <= x; s++) {
        for (int coin : c) {
            if (coin <= s && dp[s - coin] != INF) {
                dp[s] = min(dp[s], dp[s - coin] + 1);
            }
        }
    }

    cout << (dp[x] == INF ? -1 : dp[x]) << "\n";
}
