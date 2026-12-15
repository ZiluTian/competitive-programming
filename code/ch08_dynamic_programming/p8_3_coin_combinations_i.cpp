// p8_3_coin_combinations_i.cpp — CSES 1635 (Coin Combinations I).
// Count ORDERED ways (sequences) of coins summing to x, modulo 10^9+7.
// https://cses.fi/problemset/task/1635
// (Official example: coins {2,3,5}, x=9 -> 8, listing all 8 orderings.)
//
// Input:  n and x (1 <= n <= 100, 1 <= x <= 10^6); then n distinct coins
// Output: number of ordered ways modulo 10^9+7
//
// dp[s] = ways to sum to s. SUM-OUTER loop: dp[s] = sum over coins c of
// dp[s-c] — building s from every previous sum counts every permutation
// of each multiset exactly once. (Coin-outer would count multisets —
// that is problem 1636.) O(n * x).
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1000000007;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, x;
    cin >> n >> x;
    vector<int> c(n);
    for (auto& coin : c) cin >> coin;

    vector<long long> dp(x + 1, 0);
    dp[0] = 1;
    for (int s = 1; s <= x; s++) {
        for (int coin : c) {
            if (coin <= s) {
                dp[s] = (dp[s] + dp[s - coin]) % MOD;
            }
        }
    }

    cout << dp[x] << "\n";
}
