// polygon_area.cpp -- the signed shoelace area.
// Reads n >= 3 vertices of a simple polygon and prints the SIGNED doubled
// area 2A: positive if the vertices are counter-clockwise, negative if
// clockwise. (Problem 2191 asks for |2A|; the sign is the orientation.)
//
// Shoelace:  2A = sum over edges (x_i * y_{i+1} - x_{i+1} * y_i).
// Accumulation is in __int128: each term reaches 2e18 and partial sums of
// many terms can overflow long long even though the FINAL value always fits
// (a simple polygon lives in its bounding box: |2A| <= (2e9)^2 = 4e18).
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

int main() {
    int n;
    cin >> n;
    vector<ll> x(n), y(n);
    for (int i = 0; i < n; i++) cin >> x[i] >> y[i];
    __int128 s = 0;
    for (int i = 0; i < n; i++) {
        int j = (i + 1) % n;
        s += (__int128)x[i] * y[j] - (__int128)x[j] * y[i];
    }
    // print the __int128 (it always fits in long long here, but print it
    // directly -- no risky cast)
    if (s == 0) { cout << 0 << "\n"; return 0; }
    bool neg = s < 0;
    if (neg) s = -s;
    string out;
    while (s > 0) { out += char('0' + int(s % 10)); s /= 10; }
    if (neg) out += '-';
    reverse(out.begin(), out.end());
    cout << out << "\n";
    return 0;
}
