// circle_line.cpp -- line-circle intersection count, exact integer version.
// Reads a line through two distinct points (ax ay bx by) and a circle
// (cx cy r2), where r2 = radius^2 (an integer -- work with r^2, never r!).
// Prints 0, 1 (tangent) or 2 (crosses).
//
// Derivation: points on the line are A + t*d with d = B - A, f = A - C.
// |A + t*d - C|^2 = r2  is a quadratic in t whose discriminant decides:
//     disc = |f|^2 * |d|^2 - <f, d>^2        (= |d|^2 * dist(C, line)^2)
//     rhs  = r2 * |d|^2
//     disc > rhs -> 0,  disc == rhs -> 1,  disc < rhs -> 2.
// NOTE the direction of the inequality -- deriving it backwards turns
// "2" into "0" and the program still compiles.
//
// Overflow: |f|^2, |d|^2 <= 8e18 each, so disc needs __int128 (up to
// ~6.4e37); every intermediate is computed in __int128.
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

int main() {
    ll ax, ay, bx, by, cx, cy, r2;
    cin >> ax >> ay >> bx >> by >> cx >> cy >> r2;
    ll dx = bx - ax, dy = by - ay;
    ll fx = ax - cx, fy = ay - cy;
    __int128 dd  = (__int128)dx * dx + (__int128)dy * dy;   // |d|^2
    __int128 fc  = (__int128)fx * fx + (__int128)fy * fy;   // |f|^2
    __int128 dot = (__int128)fx * dx + (__int128)fy * dy;   // <f, d>
    __int128 disc = fc * dd - dot * dot;
    __int128 rhs  = (__int128)r2 * dd;
    if (disc > rhs)      cout << 0 << "\n";   // the line misses the circle
    else if (disc == rhs) cout << 1 << "\n";  // tangent
    else                  cout << 2 << "\n";  // crosses
    return 0;
}
