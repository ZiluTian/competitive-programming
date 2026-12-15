// point_in_polygon.cpp -- INSIDE / OUTSIDE / BOUNDARY for a simple polygon.
// Reads n polygon vertices, then m query points; prints one verdict per
// point. Exact integer arithmetic throughout -- no epsilon anywhere:
//
//   1. BOUNDARY first: p is on some edge iff cross == 0 and p is inside
//      that edge's bounding box.
//   2. Otherwise crossing number with a +x ray, using the half-open rule
//      (a.y > p.y) != (b.y > p.y) so every vertex is counted exactly once,
//      and comparing the intercept to p.x with a cross-multiplied integer
//      test (numerator fits in long long, num*dy needs __int128).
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
                // edge crosses the horizontal line y = p.y; is the crossing
                // point to the RIGHT of p?  x_int - p.x has the same sign
                // as num * dy where num = dx*(p.y-a.y) - (p.x-a.x)*dy.
                ll dx = b.x - a.x, dy = b.y - a.y;
                ll num = dx * (p.y - a.y) - (p.x - a.x) * dy;
                if ((__int128)num * dy > 0) crossings++;
            }
        }
        cout << (crossings % 2 ? "INSIDE" : "OUTSIDE") << "\n";
    }
    return 0;
}
