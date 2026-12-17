// OP 2.3 — The overflow tripwire 🟡
// Each query line: a b c (|a|, |b|, |c| <= 10^18).  Print the EXACT value
// of a*b + c and whether it fits in a signed 64-bit integer.  The exact
// value can reach 10^36 + 10^18 — far past int64 — so the computation is
// done in __int128 and printed with the print128 helper (__int128 has no
// iostream support).  "FITS" means the exact value lies in
// [LLONG_MIN, LLONG_MAX]; the boundary cases are the point of the problem:
// 2^63 - 1 fits, 2^63 does not, -2^63 fits, -2^63 - 1 does not.
// Scale: 1 <= q <= 2·10^5 queries.
#include <bits/stdc++.h>
using namespace std;

void print128(__int128 x) {
    if (x < 0) {
        cout << '-';
        x = -x;  // never called with the minimum: -(INT128_MIN) is not representable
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

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int q;
    if (!(cin >> q)) return 0;
    while (q--) {
        long long a, b, c;
        cin >> a >> b >> c;
        __int128 exact = (__int128)a * b + c;
        print128(exact);
        bool fits = exact >= (__int128)numeric_limits<long long>::min()
                 && exact <= (__int128)numeric_limits<long long>::max();
        cout << (fits ? " FITS" : " OVERFLOWS") << '\n';
    }
    return 0;
}