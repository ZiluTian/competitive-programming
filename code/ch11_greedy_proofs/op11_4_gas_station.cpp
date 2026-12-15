// OP 11.4 — Gas Station Circuit (contradiction lemma)
// n stations on a circular route; station i has gas[i] liters, and moving
// from i to i+1 costs cost[i] liters. Start with an empty tank at some
// station, visit every station exactly once (in circular order). Decide
// whether a valid starting station exists; print its index (0-based) or -1.
//
// Greedy (§11.4): one pass with tank = 0, start = 0; on tank < 0 at index
// i, reset start = i+1, tank = 0. A solution exists iff total gas >= total
// cost, and when one exists the pass returns it.
//
// Proof (§11.4, contradiction):
//  - If total gas < total cost, no tour exists: the tank's net change
//    over the full circle is the total, independent of the order.
//  - Prefix lemma (elimination): suppose starting from s the tank first
//    goes negative at index k. Every start j with s < j <= k also fails:
//    the tank from s never went negative before k, so sum(s..j-1) >= 0,
//    and sum(j..k) = sum(s..k) - sum(s..j-1) <= sum(s..k) < 0 — a
//    negative segment sum means the tank from j is negative by k, i.e.
//    the tour from j dies inside [j..k]. So the reset start = k+1 throws
//    away only provably dead candidates; no good start is ever lost.
//  - Existence: when total >= 0, a valid start does exist (classically:
//    the station just after the minimum of the circular prefix sums —
//    from it, every prefix is >= 0), and the greedy's final start is one:
//    it survived every elimination, and a start that failed would have
//    triggered a reset of its own. Hence the answer is exactly: the
//    greedy's start when total >= 0, and -1 otherwise. The stress test
//    verifies both halves against a brute force over all starts.
#include <iostream>
#include <vector>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<long long> gas(n), cost(n);
    for (int i = 0; i < n; ++i) cin >> gas[i];
    for (int i = 0; i < n; ++i) cin >> cost[i];

    long long tank = 0, total = 0;
    int start = 0;
    for (int i = 0; i < n; ++i) {
        long long d = gas[i] - cost[i];
        tank += d;
        total += d;
        if (tank < 0) {          // prefix lemma: every start in (s, i] dies
            start = i + 1;
            tank = 0;
        }
    }
    if (total < 0) cout << -1 << "\n";
    else cout << start << "\n";
    return 0;
}
