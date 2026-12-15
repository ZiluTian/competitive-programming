// p8_11_elevator_rides.cpp — CSES 1653 (Elevator Rides).
// Minimum number of elevator rides: n <= 20 people, elevator limit x.
// https://cses.fi/problemset/task/1653
//
// Input:  n and x (1 <= n <= 20, 1 <= x <= 10^9); then n weights (1 <= w <= x)
// Output: minimum number of rides
//
// Bitmask DP with a PAIR state — the state-sufficiency masterclass:
// dp[mask] = (minimum rides to carry exactly the people of mask,
//             and among those, the minimum weight of the LAST ride).
// Transition (add person i of mask to dp[mask \ {i}]):
//   if last + w[i] <= x: (rides, last + w[i])   // i joins the last ride
//   else:                (rides + 1, w[i])      // i starts a new ride
// Keep the LEXICOGRAPHIC minimum. Why one pair per mask suffices:
// fewer rides always dominates, and for an equal ride count a smaller
// last-ride weight leaves more room for the future (the combine step is
// monotone in the pair order) — see the chapter's proof sketch.
// The naive "enumerate the last ride as a submask" DP is O(3^n) ~ 1.7e9
// at n = 20 — too slow; this pair DP is O(2^n * n) = 2e7.
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    long long x;
    cin >> n >> x;
    vector<long long> w(n);
    for (auto& v : w) cin >> v;

    int full = 1 << n;
    vector<pair<int, long long>> dp(full, {INT_MAX, LLONG_MAX});
    dp[0] = {0, 0};
    for (int mask = 1; mask < full; mask++) {
        for (int i = 0; i < n; i++) {
            if (!(mask >> i & 1)) continue;
            auto [r, last] = dp[mask ^ (1 << i)];
            if (r == INT_MAX) continue;  // unreachable (cannot happen: w_i <= x)
            // r == 0 (mask was empty): there is no current ride yet — the
            // first person always STARTS one. (Joining the fictitious empty
            // ride at dp[0] would undercount every answer by exactly one.)
            auto cand = (r == 0)
                            ? make_pair(1, w[i])
                            : (last + w[i] <= x)
                                ? make_pair(r, last + w[i])
                                : make_pair(r + 1, w[i]);
            if (cand < dp[mask]) dp[mask] = cand;
        }
    }

    cout << dp[full - 1].first << "\n";
}
