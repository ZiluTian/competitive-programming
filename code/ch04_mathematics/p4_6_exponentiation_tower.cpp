// P4.6 — CSES 1712 "Exponentiation II": a^(b^c) mod 1e9+7 for n <= 10^5
// queries, 0 <= a, b, c <= 10^9, with 0^0 = 1.
//
// The exponent e = b^c is itself up to (10^9)^(10^9) — uncomputable.
// Euler's theorem saves us: MOD is PRIME, so for gcd(a, MOD) = 1,
//     a^e = a^(e mod (MOD-1))  (mod MOD).
// Since a <= 10^9 < MOD, gcd(a, MOD) != 1 happens only for a = 0.
//
// The committed form handles every case with ONE formula plus ONE
// special case:
//   special: b == 0 and c > 0  =>  e = 0  =>  a^0 = 1 (including 0^0 = 1)
//   otherwise: e' = (b^c mod (MOD-1)) + (MOD-1), answer = a^e' mod MOD.
// The "+ (MOD-1)" shift is the trick for a = 0: e' >= MOD-1 >= 1 always,
// so 0^e' = 0, which is correct for every e >= 1; and for a >= 1 the
// shift multiplies by a^(MOD-1) = 1 (Fermat), changing nothing.  Note
// b^c mod (MOD-1) is computed modulo the COMPOSITE number MOD-1 = 10^9+6
// — that is fine: the modulus of the inner pow is only a reduction
// target for the exponent, never a "prove it's prime" site.
#include <iostream>
using namespace std;

const long long MOD = 1000000007LL;
const long long PHI = MOD - 1;

long long pw_mod(long long a, long long e, long long m) {
    long long r = 1 % m;
    a %= m;
    while (e > 0) {
        if (e & 1) r = r * a % m;
        a = a * a % m;
        e >>= 1;
    }
    return r;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    if (!(cin >> n)) return 0;
    while (n--) {
        long long a, b, c;
        cin >> a >> b >> c;
        if (b == 0 && c > 0) {          // e = 0^c = 0  ->  a^0 = 1
            cout << 1 << '\n';
            continue;
        }
        long long e = pw_mod(b, c, PHI) + PHI;   // e' < 2*(MOD-1) fits
        cout << pw_mod(a, e, MOD) << '\n';
    }
}