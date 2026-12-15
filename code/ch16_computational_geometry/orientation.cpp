// orientation.cpp -- the side-of-a-line oracle.
// Reads three points p1 p2 p3 (one line, six integers).
// Prints LEFT / RIGHT / TOUCH: which side of the directed line p1 -> p2
// the point p3 lies on (looking from p1 toward p2).
//
// The whole test is one cross product:
//     cr = (p2 - p1) x (p3 - p1)
//     cr > 0  ->  p3 is to the LEFT of the line
//     cr < 0  ->  p3 is to the RIGHT
//     cr == 0 ->  p3 is exactly ON the (infinite) line
//
// Coordinates up to 1e9 in absolute value: each product is at most
// (2e9)^2 = 4e18 and the difference at most 8e18 -- a long long holds it,
// so the test is EXACT. No epsilon, no floating point.
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

int main() {
    ll x1, y1, x2, y2, x3, y3;
    cin >> x1 >> y1 >> x2 >> y2 >> x3 >> y3;
    ll cr = (x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1);
    if (cr > 0) cout << "LEFT\n";
    else if (cr < 0) cout << "RIGHT\n";
    else cout << "TOUCH\n";
    return 0;
}
