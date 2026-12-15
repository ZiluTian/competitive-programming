// closest_pair_dc.cpp -- closest pair by divide and conquer, O(n log n).
// Reads n >= 2 distinct points and prints the minimum SQUARED Euclidean
// distance d^2. Pure integer arithmetic: distances are compared as
// dx*dx + dy*dy, never square-rooted. (Problem 2194 also prints d^2 --
// the sweep-line variant for that problem is p16_7; this reference is the
// classic D&C, and stress_closest.py checks BOTH against brute force.)
//
// Recursion: split by the median x, recurse on both halves, then examine
// the "stripe" of points within x-distance sqrt(best) of the split line,
// sorted by y. A packing argument bounds the number of stripe points each
// point must be compared against by a constant; the inner loop breaks as
// soon as dy^2 >= best.
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

struct P { ll x, y; };

ll d2(const P& a, const P& b) {
    ll dx = a.x - b.x, dy = a.y - b.y;
    return dx * dx + dy * dy;
}

vector<P> pts;   // sorted by (x, y)

ll rec(int lo, int hi) {           // inclusive range [lo..hi]
    if (hi - lo < 3) {             // at most 3 points: brute force
        ll best = LLONG_MAX;
        for (int i = lo; i <= hi; i++)
            for (int j = i + 1; j <= hi; j++)
                best = min(best, d2(pts[i], pts[j]));
        return best;
    }
    int mid = (lo + hi) / 2;
    ll mx = pts[mid].x;
    ll best = min(rec(lo, mid), rec(mid + 1, hi));
    // stripe: points whose x is within sqrt(best) of the split line
    vector<P> s;
    for (int i = lo; i <= hi; i++) {
        ll dx = pts[i].x - mx;
        if (dx * dx <= best) s.push_back(pts[i]);
    }
    sort(s.begin(), s.end(), [](const P& a, const P& b) { return a.y < b.y; });
    for (size_t i = 0; i < s.size(); i++)
        for (size_t j = i + 1; j < s.size(); j++) {
            ll dy = s[j].y - s[i].y;
            if (dy * dy >= best) break;    // y-sorted: dy only grows
            best = min(best, d2(s[i], s[j]));
        }
    return best;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    pts.resize(n);
    for (auto& q : pts) cin >> q.x >> q.y;
    sort(pts.begin(), pts.end(), [](const P& a, const P& b) {
        return a.x != b.x ? a.x < b.x : a.y < b.y;
    });
    cout << rec(0, n - 1) << "\n";
    return 0;
}
