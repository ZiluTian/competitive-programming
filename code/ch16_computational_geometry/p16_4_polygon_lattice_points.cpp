// p16_4_polygon_lattice_points.cpp -- CSES 2193 "Polygon Lattice Points".
// Reads a simple polygon and prints "I B": the number of lattice points
// strictly inside and on the boundary. Pick's theorem:
//     A = I + B/2 - 1   =>   I = (2A - B + 2) / 2
//     B = sum over edges of gcd(|dx|, |dy|)
// 2A via the shoelace formula in __int128; B and I fit in long long
// (B <= n * 2e9 = 2e14; I <= 2A/2 <= 2e18).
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
    if (twoA < 0) twoA = -twoA;
    ll I = (ll)((twoA - B + 2) / 2);
    cout << I << " " << B << "\n";
    return 0;
}
