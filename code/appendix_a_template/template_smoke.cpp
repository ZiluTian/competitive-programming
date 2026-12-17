// template_smoke.cpp — Appendix A's test for code/template.cpp.
//
// The smoke test #includes the template itself (with TEMPLATE_NO_MAIN
// defined so the template's own main is excluded) and exercises EVERY
// piece on fixed data:
//   - compile-time checks that the typedefs are what they claim to be
//     (a rename of `ll` fails to COMPILE — the template cannot drift
//     from its documentation, the Ch. 2 §2.7 discipline);
//   - floordiv / ceildiv on positive and negative dividends (the
//     truncation-toward-zero trap, §2.5.4);
//   - modpow on the book's worked values, including the e = 0 and
//     base = 0 edges;
//   - print128 on a value beyond long long's range (§2.5.5).
// Every value below is hand-derived and printed; tests/template_smoke.out
// is the byte-exact capture, so a changed helper fails the diff.
//
// Usage: ./run_tests.sh (this file is compiled by the harness like any
// other solution; its only "input" is the fixture file).
#define TEMPLATE_NO_MAIN
#include "../template.cpp"

#include <type_traits>

int main() {
    // ---- typedef identity: fails to compile if the template renames them
    static_assert(is_same<ll, long long>::value, "ll must be long long");
    static_assert(is_same<ull, unsigned long long>::value, "ull");
    static_assert(is_same<vi, vector<int>>::value, "vi");
    static_assert(is_same<vll, vector<ll>>::value, "vll");
    static_assert(is_same<pi, pair<int, int>>::value, "pi");
    static_assert(is_same<vpi, vector<pi>>::value, "vpi");

    // ---- floordiv / ceildiv, positive b (§2.5.4) ----
    // hand: 7/2 truncates to 3; floor(3.5) = 3; ceil(3.5) = 4
    assert(floordiv(7, 2) == 3);
    assert(ceildiv(7, 2) == 4);
    // hand: -7/2 truncates to -3; floor(-3.5) = -4; ceil(-3.5) = -3
    assert(floordiv(-7, 2) == -4);
    assert(ceildiv(-7, 2) == -3);
    // hand: exact division is its own floor and ceil
    assert(floordiv(8, 4) == 2);
    assert(ceildiv(8, 4) == 2);

    // ---- modpow (Ch. 4) ----
    // hand: 2^10 = 1024; 1024 mod 1000 = 24
    assert(modpow(2, 10, 1000) == 24);
    // hand: anything^0 = 1 (mod 7)
    assert(modpow(3, 0, 7) == 1);
    // hand: 0^5 = 0 (mod 7)
    assert(modpow(0, 5, 7) == 0);
    // hand: negative base normalized: (-1)^3 = -1 ≡ 6 (mod 7)
    assert(modpow(-1, 3, 7) == 6);
    // hand: Fermat (Ch. 4): 2^6 ≡ 1 (mod 7) since 7 is prime
    assert(modpow(2, 6, 7) == 1);

    // ---- print128 beyond long long's range (§2.5.5) ----
    // hand: 9223372036854775807 is long long's max; 12345678901234567890
    // needs __int128.  Built as (long long max-ish) * 10 to stay in range:
    __int128 big = (__int128)1234567890123456789LL * 10;  // = 12345678901234567890
    print128(big);
    cout << '\n';
    // hand: zero prints as "0"; negative prints with the sign
    print128(0);
    cout << ' ';
    print128(-42);
    cout << '\n';

    cout << "TEMPLATE OK" << '\n';
    return 0;
}