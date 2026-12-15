// segment_intersection.cpp -- the segment-intersection predicate.
// Reads two segments (a1 a2 b1 b2: eight integers) and prints YES if they
// share at least one point, NO otherwise. Handles every case:
//   proper crossing (the interiors intersect in one point),
//   T-junctions and shared endpoints (an endpoint lands inside the other),
//   collinear overlap (the segments lie on one line and share a stretch),
//   collinear disjoint, parallel disjoint.
// Pure integer arithmetic via the orientation (cross-product) predicate.
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

struct P { ll x, y; };

ll cross(const P& o, const P& a, const P& b) {
    return (a.x - o.x) * (b.y - o.y) - (a.y - o.y) * (b.x - o.x);
}

// p is assumed collinear with a-b (cross == 0); check the bounding box.
bool on_seg(const P& a, const P& b, const P& p) {
    return min(a.x, b.x) <= p.x && p.x <= max(a.x, b.x)
        && min(a.y, b.y) <= p.y && p.y <= max(a.y, b.y);
}

bool intersects(const P& a1, const P& a2, const P& b1, const P& b2) {
    // d1, d2: sides of b1, b2 relative to line a1->a2
    // d3, d4: sides of a1, a2 relative to line b1->b2
    ll d1 = cross(a1, a2, b1), d2 = cross(a1, a2, b2);
    ll d3 = cross(b1, b2, a1), d4 = cross(b1, b2, a2);
    // proper crossing: each segment straddles the other's line
    if (((d1 > 0 && d2 < 0) || (d1 < 0 && d2 > 0)) &&
        ((d3 > 0 && d4 < 0) || (d3 < 0 && d4 > 0)))
        return true;
    // degenerate cases: collinear endpoint touching (includes overlaps)
    if (d1 == 0 && on_seg(a1, a2, b1)) return true;
    if (d2 == 0 && on_seg(a1, a2, b2)) return true;
    if (d3 == 0 && on_seg(b1, b2, a1)) return true;
    if (d4 == 0 && on_seg(b1, b2, a2)) return true;
    return false;
}

int main() {
    P a1, a2, b1, b2;
    cin >> a1.x >> a1.y >> a2.x >> a2.y >> b1.x >> b1.y >> b2.x >> b2.y;
    cout << (intersects(a1, a2, b1, b2) ? "YES" : "NO") << "\n";
    return 0;
}
