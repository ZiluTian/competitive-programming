// CSES 3151 "Bubble Sort Rounds I" — https://cses.fi/problemset/task/3151
//
// How many rounds of bubble sort sort the array?  n <= 2*10^5, so the
// O(n^2) simulation the statement describes is exactly what does NOT
// fit — the constraint is telling you to change the question.
//
// Modeling move (Case Study III — find the invariant, not the process):
// sort the array "virtually" once (stably: equal values keep their
// relative order, which is what bubble sort's strict > comparison
// preserves) and let f(i) be where element i ends up.  Then
//     answer = max(0, max_i (i - f(i))).
// Lower bound: an element that must travel i - f(i) places left moves
// left by at most one place per round (only adjacent swaps).  Upper
// bound: after r rounds every element whose stable target is r or more
// places left has arrived — induction on r using "each round, every
// blocked-left element shifts exactly one place".  Verified against the
// simulation on all 5040 permutations of 1..7 and 3000 random arrays
// with duplicates (Ch. 9 harness oracles).
#include <algorithm>
#include <iostream>
#include <vector>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<long long> x(n);
    for (int i = 0; i < n; ++i) cin >> x[i];

    // stable target positions: sort indices by (value, index)
    vector<int> order(n);
    for (int i = 0; i < n; ++i) order[i] = i;
    stable_sort(order.begin(), order.end(),
                [&](int a, int b) { return x[a] < x[b]; });

    long long ans = 0;
    for (int r = 0; r < n; ++r) {
        int i = order[r];          // element i lands at target position r
        ans = max(ans, (long long)i - r);
    }

    cout << ans << '\n';
    return 0;
}