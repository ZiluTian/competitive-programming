// p8_4_coin_combinations_ii.cpp — CSES 1636 (Coin Combinations II).
// Count UNORDERED ways (multisets) of coins summing to x, modulo 10^9+7.
// https://cses.fi/problemset/task/1636
// NOTE: the live statement says "ordered ways", but its own example —
// coins {2,3,5}, x=9 -> 3, listing {2,2,5}, {3,3,3}, {2,2,2,3} — and the
// judge count multisets. The example is the spec. (Known CSES wording bug.)
//
// Input:  n and x (1 <= n <= 100, 1 <= x <= 10^6); then n distinct coins
// Output: number of unordered ways modulo 10^9+7
//
// dp[s] = ways to sum to s. COIN-OUTER loop: for each coin, sweep s upward
// — each multiset is counted exactly once, in the order the coins appear
// in the input. (Sum-outer would count permutations — problem 1635.)
// O(n * x).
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
    for (int coin : c) {
        for (int s = coin; s <= x; s++) {
            dp[s] = (dp[s] + dp[s - coin]) % MOD;
        }
    }

    cout << dp[x] << "\n";
}
