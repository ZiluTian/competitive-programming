// convex_hull.cpp -- Andrew's monotone chain, STRICT hull.
// Reads n points (guaranteed distinct), prints the convex hull: k on the
// first line, then the k hull vertices in COUNTER-CLOCKWISE order starting
// from the lexicographically smallest point.
//
// STRICT: points lying inside a hull edge (collinear with it) are NOT
// printed -- the pop condition is cross <= 0. (Problem 2195 wants the
// opposite variant: keep collinear boundary points; see p16_6.)
//
// Works in O(n log n) (the sort dominates); all arithmetic is exact
// integer cross products.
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
    p.erase(unique(p.begin(), p.end()), p.end());   // defensive dedup
    n = int(p.size());
    if (n == 1) {
        cout << 1 << "\n" << p[0].x << " " << p[0].y << "\n";
        return 0;
    }
    vector<P> h(2 * n);
    int k = 0;
    // lower hull: left to right, pop on non-left turns (and collinear)
    for (int i = 0; i < n; i++) {
        while (k >= 2 && cross(h[k - 2], h[k - 1], p[i]) <= 0) k--;
        h[k++] = p[i];
    }
    // upper hull: right to left, same rule
    for (int i = n - 2, t = k + 1; i >= 0; i--) {
        while (k >= t && cross(h[k - 2], h[k - 1], p[i]) <= 0) k--;
        h[k++] = p[i];
    }
    h.resize(k - 1);                  // last vertex == first vertex
    cout << h.size() << "\n";
    for (auto& q : h) cout << q.x << " " << q.y << "\n";
    return 0;
}
