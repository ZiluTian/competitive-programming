// p16_6_convex_hull.cpp -- CSES 2195 "Convex Hull".
// Reads n distinct points and prints the convex hull: k, then k lines of
// points IN ANY ORDER -- and the judge wants ALL points that lie on the
// hull, INCLUDING collinear points inside hull edges.
//
// Andrew's monotone chain with the pop condition relaxed to cross < 0
// (keep collinear points instead of popping them). The final vertex list
// is sorted+deduplicated so the degenerate all-collinear case (where the
// two chains share every interior point) prints each point once.
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

struct P {
    ll x, y;
    bool operator<(const P& o) const {
        return x != o.x ? x < o.x : y < o.y;
    }
    bool operator==(const P& o) const { return x == o.x && y == o.y; }
};

ll cross(const P& o, const P& a, const P& b) {
    return (a.x - o.x) * (b.y - o.y) - (a.y - o.y) * (b.x - o.x);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<P> p(n);
    for (auto& q : p) cin >> q.x >> q.y;
    sort(p.begin(), p.end());
    p.erase(unique(p.begin(), p.end()), p.end());
    n = int(p.size());
    if (n <= 2) {                       // degenerate: every point is on it
        cout << n << "\n";
        for (auto& q : p) cout << q.x << " " << q.y << "\n";
        return 0;
    }
    vector<P> h(2 * n);
    int k = 0;
    for (int i = 0; i < n; i++) {       // lower hull, KEEP collinear
        while (k >= 2 && cross(h[k - 2], h[k - 1], p[i]) < 0) k--;
        h[k++] = p[i];
    }
    for (int i = n - 2, t = k + 1; i >= 0; i--) {   // upper hull
        while (k >= t && cross(h[k - 2], h[k - 1], p[i]) < 0) k--;
        h[k++] = p[i];
    }
    h.resize(k - 1);
    sort(h.begin(), h.end());           // canonical order; judge takes any
    h.erase(unique(h.begin(), h.end()), h.end());
    cout << h.size() << "\n";
    for (auto& q : h) cout << q.x << " " << q.y << "\n";
    return 0;
}
