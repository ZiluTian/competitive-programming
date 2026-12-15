// p16_5_point_in_polygon.cpp -- CSES 2192 "Point in Polygon".
// Reads a simple polygon (n vertices) and m query points; prints INSIDE,
// OUTSIDE or BOUNDARY per point. n, m <= 1000, so an O(n) test per point
// (O(n*m) = 1e6 total) is the intended complexity.
//
// Exact integer arithmetic, no epsilon:
//   1. BOUNDARY: p on some edge  <=>  cross(edge, p) == 0 and p within the
//      edge's bounding box.  (Must be tested FIRST.)
//   2. Else crossing number with a +x ray, half-open rule
//      (a.y > p.y) != (b.y > p.y) so vertices are counted exactly once,
//      and the intercept comparison is cross-multiplied:
//      x_int > p.x  <=>  num * dy > 0,  num = dx*(p.y-a.y) - (p.x-a.x)*dy.
//      |num| <= 8e18 (long long), num*dy needs __int128.
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

struct P { ll x, y; };

ll cross(const P& o, const P& a, const P& b) {
    return (a.x - o.x) * (b.y - o.y) - (a.y - o.y) * (b.x - o.x);
}

bool on_seg(const P& a, const P& b, const P& p) {
    return cross(a, b, p) == 0
        && min(a.x, b.x) <= p.x && p.x <= max(a.x, b.x)
        && min(a.y, b.y) <= p.y && p.y <= max(a.y, b.y);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    cin >> n >> m;
    vector<P> poly(n);
    for (auto& p : poly) cin >> p.x >> p.y;
    for (int q = 0; q < m; q++) {
        P p;
        cin >> p.x >> p.y;
        bool boundary = false;
        for (int i = 0; i < n; i++)
            if (on_seg(poly[i], poly[(i + 1) % n], p)) { boundary = true; break; }
        if (boundary) { cout << "BOUNDARY\n"; continue; }
        int crossings = 0;
        for (int i = 0; i < n; i++) {
            const P& a = poly[i];
            const P& b = poly[(i + 1) % n];
            if ((a.y > p.y) != (b.y > p.y)) {
                ll dx = b.x - a.x, dy = b.y - a.y;
                ll num = dx * (p.y - a.y) - (p.x - a.x) * dy;
                if ((__int128)num * dy > 0) crossings++;
            }
        }
        cout << (crossings % 2 ? "INSIDE" : "OUTSIDE") << "\n";
    }
    return 0;
}
