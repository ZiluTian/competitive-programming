// OP 11.5 — EDF Feasibility (earliest deadline first)
// n unit-time tasks; task i must finish by deadline d_i. Can ALL tasks be
// scheduled on time (one task per slot, slots 1..n, any order)? Print YES
// or NO.
//
// Greedy + proof (§11.5.3): sort the deadlines ascending and assign slot
// i (1-based) to the i-th smallest deadline; the answer is YES iff every
// assigned slot <= its deadline. This is the EDF (earliest deadline
// first) order.
//
// Proof (adjacent exchange toward EDF): if SOME order schedules all tasks
// on time, then the EDF order does too. Suppose an on-time schedule has
// an adjacent inverted pair: x before y with d_y < d_x, occupying slots
// s and s+1. On time in the old schedule means d_x >= s and d_y >= s+1;
// since d_x > d_y >= s+1, we get d_x >= s+2. After the swap, y finishes
// at slot s (d_y >= s+1 > s: on time) and x at slot s+1 (d_x >= s+2 >
// s+1: on time). The swap preserves on-time-ness and removes one
// inversion relative to EDF; repeating until no inversion remains turns
// any on-time schedule into the EDF order, so EDF is on time whenever
// anything is. Contrapositive: if the sorted check d[i] < i+1 fires, NO
// schedule is on time.
//
// Contrast with P11.5 (CSES 1630): there the deadlines were a red herring
// (the reward made order depend only on durations); here they fully
// dictate the order. Same word "deadline", opposite role — read the
// objective function, not the vocabulary.
#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<int> d(n);
    for (int i = 0; i < n; ++i) cin >> d[i];

    sort(d.begin(), d.end());                 // EDF order
    bool ok = true;
    for (int i = 0; i < n; ++i)
        if (d[i] < i + 1) ok = false;         // slot i+1 exceeds the deadline

    cout << (ok ? "YES" : "NO") << "\n";
    return 0;
}
