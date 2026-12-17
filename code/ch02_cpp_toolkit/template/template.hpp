// template.hpp — the Chapter 2 §2.7 personal template.  The book's full
// contest template is Appendix A (code/template.cpp); this is the
// chapter's smaller, build-as-you-learn version.
//
// The rule of §2.7: a template stores the things you type on EVERY
// problem — I/O setup, typedefs, the two or three helpers you rewrite
// constantly — and NOTHING else.  Algorithm implementations belong in
// your head, not your header, because a template line you don't
// understand is a line you can't debug at 4:30 AM.
#pragma once

#include <bits/stdc++.h>
using namespace std;

// ---- typedefs: the abbreviations the whole book uses ----
using ll = long long;
using ull = unsigned long long;
using vi = vector<int>;
using vll = vector<ll>;
using pi = pair<int, int>;
using vpi = vector<pi>;

// ---- I/O: call once, first thing in main (§2.4) ----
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
inline ll floordiv(ll a, ll b) { return a >= 0 ? a / b : (a - b + 1) / b; }
inline ll ceildiv(ll a, ll b) { return a >= 0 ? (a + b - 1) / b : a / b; }