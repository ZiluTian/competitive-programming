// code/template.cpp — Appendix A · the team's paste-ready contest template.
//
// HOW TO USE IT (the contest ritual, Ch. 17 §17.2 / Ch. 19):
//   1. Minute 0: the keyboarder pastes this file into the judge's editor
//      (or `cat template.cpp` into the submission box) BEFORE reading the
//      first problem — the skeleton is never a surprise at 4:30 AM.
//   2. Delete the `// --- solve here ---` comment and write the solution in
//      main; nothing else changes.
//   3. The shared library below is the team's agreed set — every line is
//      something the team has typed on more than one problem, and every
//      line is one the keyboarder can extend under pressure.
//
// THE RULE (Ch. 2 §2.7): a template stores the things you type on EVERY
// problem — I/O setup, typedefs, the helpers you rewrite constantly — and
// NOTHING else.  Algorithm implementations belong in your head, not your
// header, because a template line you don't understand is a line you can't
// debug at 4:30 AM.  This file is deliberately small for that reason; the
// "shared library" is the handful of helpers the team agrees are
// boilerplate, not algorithm (modpow is the borderline case, kept because
// it is memorized boilerplate that appears in nearly every number-theory
// problem, Ch. 4).
//
// TESTED: this exact file compiles clean under -std=c++20 -O2 -Wall -Wextra
// (zero warnings) and its helpers are exercised byte-for-byte by
// code/appendix_a_template/template_smoke.cpp, which #includes this file
// with TEMPLATE_NO_MAIN defined — the smoke test runs the same bytes the
// keyboarder pastes, so the template cannot drift from its tests.
#include <bits/stdc++.h>
using namespace std;

// ---- typedefs: the abbreviations the whole book uses (Ch. 2 §2.7) ----
using ll = long long;
using ull = unsigned long long;
using vi = vector<int>;
using vll = vector<ll>;
using pi = pair<int, int>;
using vpi = vector<pi>;

// ---- I/O: one call, first thing in main (§2.4) ----
inline void init_io() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
}

// ---- __int128 printing — no iostream support exists (§2.5) ----
inline void print128(__int128 x) {
    if (x < 0) {
        cout << '-';
        x = -x;  // never call with the minimum: -(INT128_MIN) is not representable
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

// ---- floor/ceil division, positive b (§2.5) ----
// C++ integer division truncates toward zero; these give the mathematical
// floor/ceil for any a with b > 0.
inline ll floordiv(ll a, ll b) { return a >= 0 ? a / b : (a - b + 1) / b; }
inline ll ceildiv(ll a, ll b) { return a >= 0 ? (a + b - 1) / b : a / b; }

// ---- modular exponentiation: b^e mod m, m >= 1 (Ch. 4) ----
// Binary exponentiation, O(log e).  The __int128 cast guards the r*b and
// b*b products for any m < ~1.7e19; b is normalized into [0, m) so every
// intermediate is non-negative.
inline ll modpow(ll b, ll e, ll m) {
    ll r = 1 % m;
    b = ((b % m) + m) % m;
    while (e > 0) {
        if (e & 1) r = (ll)((__int128)r * b % m);
        b = (ll)((__int128)b * b % m);
        e >>= 1;
    }
    return r;
}

// ---- main skeleton: the only thing that changes per problem ----
#ifndef TEMPLATE_NO_MAIN
int main() {
    init_io();
    // --- solve here ---
    return 0;
}
#endif