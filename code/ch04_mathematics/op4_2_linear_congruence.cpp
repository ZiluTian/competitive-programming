// OP 4.2 — Solve the linear congruence a*x = b (mod m) for x in [0, m):
// print the NUMBER of solutions and the SMALLEST one, or -1 if none.
// Constraints: 0 <= a, b <= 10^9, 1 <= m <= 10^9.
//
// Extended Euclid does all the work.  With g = gcd(a, m):
//   - solutions exist iff g | b  (the image of x -> a*x mod m is exactly
//     the multiples of g);
//   - when they exist there are exactly g solutions mod m, spaced m/g
//     apart;
//   - the smallest is x0 = (b/g) * inv(a/g, m/g) mod (m/g).  The
//     extended Euclid call on (a, m) returns x with a*x + m*y = g, i.e.
//     a*x = g (mod m); dividing by g gives (a/g)*x = 1 (mod m/g), so
//     that same x IS the inverse of a/g mod m/g.
// Edge cases handled by the same formula: a = 0 (g = m; solutions exist
// iff m | b, and then ALL m residues work), m = 1 (one solution, x = 0).
#include <iostream>
using namespace std;

long long egcd(long long a, long long b, long long& x, long long& y) {
    if (b == 0) {
        x = 1;
        y = 0;
        return a;
    }
    long long x1, y1;
    long long g = egcd(b, a % b, x1, y1);
    x = y1;
    y = x1 - (a / b) * y1;
    return g;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    long long a, b, m;
    if (!(cin >> a >> b >> m)) return 0;

    a %= m;
    b %= m;
    if (a < 0) a += m;
    if (b < 0) b += m;

    long long x, y;
    long long g = egcd(a, m, x, y);       // a*x + m*y = g
    if (b % g != 0) {
        cout << -1 << '\n';
        return 0;
    }
    long long cnt = g;                    // solutions mod m: x0, x0+m/g, ...
    long long mm = m / g;                 // period of the solution set
    long long xi = (x % mm + mm) % mm;    // inverse of a/g mod m/g
    long long x0 = (b / g) % mm * xi % mm;
    cout << cnt << ' ' << x0 << '\n';
}