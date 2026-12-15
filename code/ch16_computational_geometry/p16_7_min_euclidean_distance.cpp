// p16_7_min_euclidean_distance.cpp -- CSES 2194 "Minimum Euclidean Distance".
// Reads n >= 2 distinct points and prints the minimum SQUARED Euclidean
// distance d^2 (the judge asks for d^2 precisely so the answer stays an
// exact integer -- no floating point is needed ANYWHERE in this solution).
//
// Sweep line: sort by x; keep an active window (multiset keyed by (y, x))
// of points whose x is within sqrt(best) of the current point. For each
// new point, only active points with |dy| <= floor(sqrt(best)) can beat
// the current best; both bounds are integer-exact (isqrt is adjusted by
// hand, never trusted to double rounding). O(n log n).
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

struct P { ll x, y; };

ll d2(const P& a, const P& b) {
    ll dx = a.x - b.x, dy = a.y - b.y;
    return dx * dx + dy * dy;
}

ll isqrt(ll v) {                    // floor(sqrt(v)), exact for v <= 8e18
    ll r = (ll)sqrtl((long double)v);
    while (r > 0 && r * r > v) r--;
    while ((r + 1) * (r + 1) <= v) r++;
    return r;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<P> p(n);
    for (auto& q : p) cin >> q.x >> q.y;
    sort(p.begin(), p.end(), [](const P& a, const P& b) {
        return a.x != b.x ? a.x < b.x : a.y < b.y;
    });
    ll best = d2(p[0], p[1]);               // any real pair: a valid bound
    multiset<pair<ll, ll>> act;             // active window, keyed by (y, x)
    act.insert({p[0].y, p[0].x});           // p[0] must be a CANDIDATE too
    int l = 0;
    for (int i = 1; i < n; i++) {
        ll x = p[i].x, y = p[i].y;
        // drop points too far left in x (their dx^2 already exceeds best)
        while (l < i && (x - p[l].x) * (x - p[l].x) > best) {
            act.erase({p[l].y, p[l].x});
            l++;
        }
        ll d = isqrt(best);                 // candidates need |dy| <= d
        auto it = act.lower_bound({y - d, LLONG_MIN});
        for (; it != act.end() && it->first <= y + d; ++it)
            best = min(best, d2({it->second, it->first}, {x, y}));
        act.insert({y, x});
    }
    cout << best << "\n";
    return 0;
}
