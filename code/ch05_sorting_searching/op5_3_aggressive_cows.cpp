// OP 5.3 — Aggressive cows: maximize the minimum distance 🟡
//
// The ICPC classic for the MAXIMIZE-THE-MINIMUM half of binary-search-on-
// the-answer (§5.4).  n stalls on a line at given positions; place c cows
// so that the MINIMUM distance between any two cows is as large as possible.
// Output that maximum minimum distance.
//
// The predicate: "can we place c cows with every pairwise gap >= d?"  It is
// monotone DEcreasing in d — if d works, every smaller d works — so the
// feasible d's are a PREFIX of the number line and the answer is the LAST
// feasible d.  (Array Division, P5.7, is the mirror: there feasibility is a
// suffix and the answer is the FIRST feasible value.)
//
// Feasibility is greedy: sort the stalls, put the first cow in the first
// stall, then each next cow in the first stall at least d away from the last
// placed cow.  Greedy is optimal because placing each cow as far LEFT as
// possible leaves the most room for the remaining cows.
//
// Search range: [0, max_pos - min_pos].  int64 for positions up to 10^9.
//
// Input:  n c, then n stall positions (unsorted).
// Output: the largest achievable minimum pairwise distance.
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, c;
    cin >> n >> c;
    vector<long long> pos(n);
    for (long long &v : pos) cin >> v;
    sort(pos.begin(), pos.end());

    // feasible(d): greedy placement of c cows with gaps >= d ?
    auto feasible = [&](long long d) {
        long long last = pos[0];
        int placed = 1;
        for (int i = 1; i < n; ++i) {
            if (pos[i] - last >= d) {
                ++placed;
                last = pos[i];
                if (placed >= c) return true;
            }
        }
        return placed >= c;
    };

    // Last feasible d: half-open [lo, hi+1) so that hi stays feasible and
    // lo the candidate; loop ends with lo == the answer.
    long long lo = 0, hi = pos[n - 1] - pos[0];
    // Invariant: feasible(lo) true (d=0 always), answer in [lo, hi].
    while (lo < hi) {
        long long mid = lo + (hi - lo + 1) / 2;  // round UP: mid > lo
        if (feasible(mid))
            lo = mid;          // mid works: answer is mid or right of it
        else
            hi = mid - 1;      // mid fails: answer is left of it
    }
    cout << lo << "\n";
    return 0;
}
