// P11.1 — Stick Lengths (CSES 1074)
// Make all n sticks equal length; cost of changing a stick to length x is
// |p_i - x|; minimize the total cost.
//
// Proof (exchange, §11.2): pair the sorted lengths from the outside in,
// (p_1, p_n), (p_2, p_{n-1}), ... For any target x outside the pair, moving
// x toward the pair strictly decreases |p_i - x| + |p_j - x|; for any x
// inside the pair, the sum is constant = p_j - p_i. So every pair pays at
// least p_j - p_i, and x = median achieves the bound for every pair at once
// (when n is odd) or for the best inner pair (when n is even, any x between
// the two middle values is optimal). The median is the unique choice that
// is simultaneously optimal for every pair.
#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<long long> p(n);
    for (int i = 0; i < n; ++i) cin >> p[i];

    sort(p.begin(), p.end());
    long long median = p[n / 2];

    long long cost = 0;
    for (long long x : p) cost += llabs(x - median);

    cout << cost << "\n";
    return 0;
}
