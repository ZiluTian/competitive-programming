// p8_1_dice_combinations.cpp — CSES 1633 (Dice Combinations).
// Count ordered ways to throw dice (faces 1..6) so the outcomes sum to n.
// https://cses.fi/problemset/task/1633
//
// Input:  n (1 <= n <= 10^6)
// Output: number of ways modulo 10^9+7
//
// dp[s] = ways to sum to s; dp[0] = 1 (the empty throw sequence).
// dp[s] = dp[s-1] + ... + dp[s-6] (last throw was that face). O(6n).
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1000000007;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<long long> dp(n + 1, 0);
    dp[0] = 1;
    for (int s = 1; s <= n; s++) {
        for (int face = 1; face <= 6 && face <= s; face++) {
            dp[s] = (dp[s] + dp[s - face]) % MOD;
        }
    }

    cout << dp[n] << "\n";
}
