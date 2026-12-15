// OP 10.4 — Minimum Arrows (original, Ch. 10 §10.4)
//
// Greedy interval stabbing.  n intervals [l, r] on a line; shoot arrows at
// integer points so that every interval contains at least one arrow.
// Minimize the number of arrows.
//
// Pattern: this is the DUAL of Movie Festival (CSES 1629).  Sort by RIGHT
// endpoint and shoot an arrow at the current interval's right end whenever
// the previous arrow (the leftmost useful point) does not already reach
// this interval's start.  Shooting as far right as still legal is optimal
// (exchange argument: any point stabbing the earliest-ending interval can
// be moved to that interval's right end without losing coverage).
// O(n log n).
//
// Input:  n   then n lines "l r" (1 <= l < r <= 1e9).
// Output: the minimum number of arrows.
#include <algorithm>
#include <iostream>
#include <vector>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<pair<long long, long long>> seg(n);  // (start, end)
    for (int i = 0; i < n; ++i) cin >> seg[i].first >> seg[i].second;

    sort(seg.begin(), seg.end(), [](const auto& u, const auto& v) {
        if (u.second != v.second) return u.second < v.second;
        return u.first < v.first;
    });

    int arrows = 0;
    long long last = -1;             // position of the most recent arrow
    for (auto [l, r] : seg) {
        if (l > last) {              // previous arrow cannot reach this one
            ++arrows;
            last = r;                // shoot at the earliest legal point
        }
    }
    cout << arrows << '\n';
    return 0;
}