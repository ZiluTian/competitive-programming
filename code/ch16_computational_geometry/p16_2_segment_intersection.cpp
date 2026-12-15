// p16_2_segment_intersection.cpp -- CSES 2190 "Line Segment Intersection".
// t tests; each line has eight integers: segment (x1,y1)-(x2,y2) and
// segment (x3,y3)-(x4,y4). Print YES if they share at least one point.
// Full case analysis via the orientation predicate: proper crossing,
// endpoint-on-segment (T-junctions, shared endpoints), collinear overlap.
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

struct P { ll x, y; };

ll cross(const P& o, const P& a, const P& b) {
    return (a.x - o.x) * (b.y - o.y) - (a.y - o.y) * (b.x - o.x);
}

bool on_seg(const P& a, const P& b, const P& p) {   // assumes collinear
    return min(a.x, b.x) <= p.x && p.x <= max(a.x, b.x)
        && min(a.y, b.y) <= p.y && p.y <= max(a.y, b.y);
}

bool intersects(const P& a1, const P& a2, const P& b1, const P& b2) {
    ll d1 = cross(a1, a2, b1), d2 = cross(a1, a2, b2);
    ll d3 = cross(b1, b2, a1), d4 = cross(b1, b2, a2);
    if (((d1 > 0 && d2 < 0) || (d1 < 0 && d2 > 0)) &&
        ((d3 > 0 && d4 < 0) || (d3 < 0 && d4 > 0)))
        return true;                                  // proper crossing
    if (d1 == 0 && on_seg(a1, a2, b1)) return true;   // endpoint touches
    if (d2 == 0 && on_seg(a1, a2, b2)) return true;
    if (d3 == 0 && on_seg(b1, b2, a1)) return true;
    if (d4 == 0 && on_seg(b1, b2, a2)) return true;
    return false;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int t;
    cin >> t;
    while (t--) {
        P a1, a2, b1, b2;
        cin >> a1.x >> a1.y >> a2.x >> a2.y >> b1.x >> b1.y >> b2.x >> b2.y;
        cout << (intersects(a1, a2, b1, b2) ? "YES" : "NO") << "\n";
    }
    return 0;
}
