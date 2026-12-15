// angular_sort.cpp -- sort points by polar angle, exactly.
// Reads n points (none at the origin, all distinct) and prints them
// sorted by polar angle around the origin in [0, 2pi): comparator is
// half-plane + cross product -- no atan2, no floating point.
//
// Half-plane split:
//   half 0 = angle in [0, pi):    y > 0, or y == 0 and x > 0
//   half 1 = angle in [pi, 2pi):  y < 0, or y == 0 and x < 0
// Within a half (angular width < pi): a before b iff cross(a, b) > 0
// (b is counter-clockwise from a). Same ray (cross == 0): closer first.
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

struct P { ll x, y; };

ll cross(const P& a, const P& b) {   // origin-based cross product
    return a.x * b.y - a.y * b.x;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<P> p(n);
    for (auto& q : p) cin >> q.x >> q.y;
    auto half = [](const P& q) {
        return (q.y < 0 || (q.y == 0 && q.x < 0)) ? 1 : 0;
    };
    sort(p.begin(), p.end(), [&](const P& a, const P& b) {
        int ha = half(a), hb = half(b);
        if (ha != hb) return ha < hb;
        ll cr = cross(a, b);
        if (cr != 0) return cr > 0;
        ll da = a.x * a.x + a.y * a.y, db = b.x * b.x + b.y * b.y;
        return da < db;              // same ray: closer first
    });
    for (auto& q : p) cout << q.x << " " << q.y << "\n";
    return 0;
}
