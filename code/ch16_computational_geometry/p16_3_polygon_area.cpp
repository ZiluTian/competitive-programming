// p16_3_polygon_area.cpp -- CSES 2191 "Polygon Area".
// Reads a simple polygon (n vertices, integer coordinates) and prints 2A,
// the DOUBLED area (always a non-negative integer). Shoelace formula,
// accumulated in __int128 (partial sums can overflow long long; the final
// |2A| <= bounding-box area = 4e18 always fits).
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<ll> x(n), y(n);
    for (int i = 0; i < n; i++) cin >> x[i] >> y[i];
    __int128 s = 0;
    for (int i = 0; i < n; i++) {
        int j = (i + 1) % n;
        s += (__int128)x[i] * y[j] - (__int128)x[j] * y[i];
    }
    if (s < 0) s = -s;                 // orientation: the answer is |2A|
    // print the __int128 directly
    if (s == 0) { cout << 0 << "\n"; return 0; }
    string out;
    while (s > 0) { out += char('0' + int(s % 10)); s /= 10; }
    reverse(out.begin(), out.end());
    cout << out << "\n";
    return 0;
}
