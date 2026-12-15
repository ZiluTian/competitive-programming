// calipers.cpp -- rotating calipers: the squared diameter of a convex polygon.
// Reads a convex polygon in COUNTER-CLOCKWISE order (n >= 3, no three
// consecutive vertices collinear) and prints the maximum SQUARED distance
// between any two vertices (the squared diameter) in O(n).
//
// Method: the diameter pair is an ANTIPODAL pair -- two vertices with
// parallel supporting lines. For every edge (k, k+1), the vertex farthest
// from that edge's line is an antipodal candidate; the complete candidate
// set is {(k, A(k)), (k+1, A(k))} over all edges, where A(k) is the
// farthest vertex. As k advances, A(k) advances monotonically, so one
// pointer suffices -- O(n) total. Ties (the supporting line parallel to an
// edge) mean TWO farthest vertices: both are checked.
//
// Verified against an O(n^2) brute force on random convex polygons by
// stress_tests/stress_calipers.py.
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

struct P { ll x, y; };

ll cross(const P& o, const P& a, const P& b) {
    return (a.x - o.x) * (b.y - o.y) - (a.y - o.y) * (b.x - o.x);
}

ll d2(const P& a, const P& b) {
    ll dx = a.x - b.x, dy = a.y - b.y;
    return dx * dx + dy * dy;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<P> p(n);
    for (auto& q : p) cin >> q.x >> q.y;
    if (n == 1) { cout << 0 << "\n"; return 0; }
    if (n == 2) { cout << d2(p[0], p[1]) << "\n"; return 0; }
    auto tri = [&](int a, int b, int c) { return cross(p[a], p[b], p[c]); };
    int j = 1;                       // tracks the farthest vertex of edge k
    ll best = 0;
    for (int k = 0; k < n; k++) {
        int k1 = (k + 1) % n;
        // advance j to a farthest vertex from the line through edge (k, k1)
        while (tri(k, k1, (j + 1) % n) > tri(k, k1, j))
            j = (j + 1) % n;
        // tie: the next vertex is EQUALLY far -- both are valid antipodes
        if (tri(k, k1, (j + 1) % n) == tri(k, k1, j)) {
            int nj = (j + 1) % n;
            best = max(best, d2(p[k], p[nj]));
            best = max(best, d2(p[k1], p[nj]));
        }
        best = max(best, d2(p[k], p[j]));
        best = max(best, d2(p[k1], p[j]));
    }
    cout << best << "\n";
    return 0;
}
