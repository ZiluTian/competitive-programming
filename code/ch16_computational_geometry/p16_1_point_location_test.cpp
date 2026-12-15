// p16_1_point_location_test.cpp -- CSES 2189 "Point Location Test".
// t tests; each line x1 y1 x2 y2 x3 y3: is p3 = (x3, y3) LEFT, RIGHT or
// TOUCH of the directed line p1 -> p2? One cross product per test, exact
// in long long (|cr| <= 8e18).
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int t;
    cin >> t;
    while (t--) {
        ll x1, y1, x2, y2, x3, y3;
        cin >> x1 >> y1 >> x2 >> y2 >> x3 >> y3;
        ll cr = (x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1);
        if (cr > 0) cout << "LEFT\n";
        else if (cr < 0) cout << "RIGHT\n";
        else cout << "TOUCH\n";
    }
    return 0;
}
