// pick_theorem.cpp -- lattice points of a simple polygon via Pick's theorem.
// Reads n vertices (integer coordinates, simple polygon) and prints
// "I B": the number of lattice points STRICTLY INSIDE and ON THE BOUNDARY.
//
// Pick's theorem:  A = I + B/2 - 1   =>   I = (2A - B + 2) / 2.
// B is counted edge by edge: an edge from (x1,y1) to (x2,y2) contains
// gcd(|x2-x1|, |y2-y1|) lattice points besides... exactly gcd of them
// including one endpoint per edge, so B = sum of gcds over edges.
//
// 2A is accumulated in __int128 (partial sums can overflow long long;
// the final |2A| always fits -- bounding-box argument).
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

ll absl(ll v) { return v < 0 ? -v : v; }

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<ll> x(n), y(n);
    for (int i = 0; i < n; i++) cin >> x[i] >> y[i];
    __int128 twoA = 0;
    ll B = 0;
    for (int i = 0; i < n; i++) {
        int j = (i + 1) % n;
        twoA += (__int128)x[i] * y[j] - (__int128)x[j] * y[i];
        B += __gcd(absl(x[j] - x[i]), absl(y[j] - y[i]));
    }
    if (twoA < 0) twoA = -twoA;             // orientation does not matter
    ll I = (ll)((twoA - B + 2) / 2);
    cout << I << " " << B << "\n";
    return 0;
}
