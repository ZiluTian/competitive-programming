// P5.8 — CSES 1163 "Traffic Lights" (https://cses.fi/problemset/task/1163)
// A street [0, x] gets n traffic lights one at a time at distinct positions;
// after each addition print the length of the longest passage without a
// traffic light.  x <= 10^9, n <= 2*10^5, 0 < p_i < x.
//
// This is §5.2's bounds family doing real work inside an ORDERED SET: the
// set of lights is sorted automatically, and "which gap does the new light
// fall into?" is a binary search (upper_bound) for the light's position.
// The gap containing p is (prev_light, next_light); inserting p splits it
// into (prev, p) and (p, next).  A multiset of current gap lengths tracks
// the answer in O(log n) per light — recomputing the max gap from scratch
// each step would be O(n) per light, O(n^2) overall, and TLE at n = 2*10^5.
//
// Sentinels: the street ends 0 and x are permanent "lights", so the first
// light splits the single gap [0, x] just like any other.
//
// Input:  x n, then n positions.
// Output: n integers — the longest gap after each addition (space-separated).
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    long long x;
    int n;
    cin >> x >> n;

    set<long long> lights;   // includes the sentinel ends 0 and x
    lights.insert(0);
    lights.insert(x);
    multiset<long long> gaps;  // current gap lengths
    gaps.insert(x);            // before any light: the whole street

    for (int q = 0; q < n; ++q) {
        long long p;
        cin >> p;

        // The gap containing p is (prev, next): prev = the largest light
        // <= p... careful, p is NEW, so prev = largest light < p.  After
        // inserting p, upper_bound(p) lands ON p; stepping back once gives
        // prev, and the iterator at upper_bound(p) (before insertion) gives
        // next.  Do the search BEFORE inserting.
        auto it = lights.upper_bound(p);  // first light > p (p not in yet)
        long long nxt = *it;
        --it;                             // now: last light < p
        long long prv = *it;

        gaps.erase(gaps.find(nxt - prv));   // remove the old gap
        lights.insert(p);
        gaps.insert(p - prv);               // its two halves
        gaps.insert(nxt - p);

        cout << *gaps.rbegin() << " \n"[q == n - 1];
    }
    return 0;
}
