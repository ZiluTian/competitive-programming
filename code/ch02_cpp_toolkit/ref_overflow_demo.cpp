// ref_overflow_demo.cpp — Chapter 2 §2.5 reference component: overflow
// discipline and the integer-division traps.  Fixed demo (no stdin); every
// line is pinned by tests/ref_overflow_demo.out.
//
// The one rule this demo lives by: it NEVER executes undefined behavior.
// Signed overflow is UB (Chapter 2 §2.6), so the demo shows the SAFE
// pattern (widen before multiplying) and lets unsigned wraparound — which
// IS well-defined in C++ — carry the "what wrapping looks like" weight.
// The unsafe versions are what ub_demos/ is for: compiled under sanitizers,
// executed there, caught there.
#include <bits/stdc++.h>
using namespace std;

// __int128 has no operator<< — every program that uses it needs this helper.
// (It is in the book template, Chapter 2 §2.7 / Appendix A.)
void print128(__int128 x) {
    if (x < 0) {
        cout << '-';
        x = -x;  // never called with the minimum value: -(INT128_MIN) is not representable
    }
    if (x == 0) {
        cout << '0';
        return;
    }
    string s;
    while (x > 0) {
        s += char('0' + int(x % 10));
        x /= 10;
    }
    reverse(s.begin(), s.end());
    cout << s;
}

// Floor and ceiling division for positive b — the two idioms you will type
// a dozen times per contest.  C++ / truncates toward ZERO; these floor/ceil.
long long floordiv(long long a, long long b) { return a >= 0 ? a / b : (a - b + 1) / b; }
long long ceildiv(long long a, long long b) { return a >= 0 ? (a + b - 1) / b : a / b; }

int main() {
    // ---- widths and ceilings: know the numbers cold ----
    cout << "widths: sizeof(int)=" << sizeof(int)
         << " sizeof(long long)=" << sizeof(long long) << '\n';
    cout << "widths: INT_MAX=" << numeric_limits<int>::max()
         << " INT_MIN=" << numeric_limits<int>::min() << '\n';
    cout << "widths: LLONG_MAX=" << numeric_limits<long long>::max()
         << " LLONG_MIN=" << numeric_limits<long long>::min() << '\n';

    // ---- unsigned wraparound is well-defined (modulo 2^32) ----
    unsigned u = 0;
    cout << "unsigned: 0u - 1u = " << (u - 1) << '\n';
    unsigned big = 4294967295u;
    cout << "unsigned: 4294967295u + 2u = " << (big + 2) << '\n';

    // ---- signed overflow is UB: WIDEN BEFORE MULTIPLYING ----
    int a = 100000, b = 100000;
    cout << "safe: (long long)a * b = " << (long long)a * b << '\n';
    cout << "safe: a * (long long)b = " << a * (long long)b << '\n';
    // (a * b in plain int would be UB — this program never runs it.
    //  §2.6 and ub_demos/ are where UB gets executed, under sanitizers.)

    // ---- division truncates toward zero; the remainder takes the
    //      dividend's sign ----
    cout << "division: -7 / 2 = " << (-7 / 2) << "   -7 % 2 = " << (-7 % 2) << '\n';
    cout << "division: 7 / -2 = " << (7 / -2) << "   7 % -2 = " << (7 % -2) << '\n';
    cout << "division: -7 / -2 = " << (-7 / -2) << "   -7 % -2 = " << (-7 % -2) << '\n';
    cout << "identity: (a/b)*b + a%b == a for a=-7, b=2: "
         << (((-7 / 2) * 2 + (-7 % 2)) == -7 ? "yes" : "NO") << '\n';

    // ---- floor/ceil division idioms (positive b) ----
    cout << "floordiv: -7/2 -> " << floordiv(-7, 2)
         << "   ceildiv: -7/2 -> " << ceildiv(-7, 2) << '\n';
    cout << "floordiv: 7/3 -> " << floordiv(7, 3)
         << "   ceildiv: 7/3 -> " << ceildiv(7, 3) << '\n';
    cout << "ceildiv use: 10 people, boats of 3 -> " << ceildiv(10, 3) << " boats\n";

    // ---- __int128: 127 value bits + sign; NO iostream support ----
    __int128 huge = (__int128)1000000000000000000LL * 1000000000000000000LL;  // 10^36
    cout << "int128: 10^18 * 10^18 = ";
    print128(huge);
    cout << '\n';
    __int128 imax = (__int128)((unsigned __int128)~(unsigned __int128)0 >> 1);  // 2^127 - 1,
    // built via UNSIGNED wraparound-free shifts: signed (1 << 127) would itself be UB
    cout << "int128: max = ";
    print128(imax);
    cout << '\n';
    return 0;
}