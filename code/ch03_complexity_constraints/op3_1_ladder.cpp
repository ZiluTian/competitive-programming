// OP 3.1 — Reading the ladder 🟢 (original problem for this book).
// For each query n, print the estimated operation count of every tier of
// the §3.2 ladder, with the FITS/OVER verdict against the fixed 10^8
// working budget.  Tiers and integer proxies are exactly ref_budget's
// (c, logn, sqrtn, n, nlogn, nsqrtn, n2, n3, exp2).
//
// Input:  q, then q lines each one integer n (1 <= n <= 10^18).
// Output: per query, 9 lines `name ops VERDICT` (exact count, FITS when
//         ops <= 10^8, else OVER) or `name OVER` when the count is cut
//         off (uncountable AND certainly over budget — sound cutoffs:
//         exp2 at n >= 27 since 2^27 = 134217728 > 10^8; n3 at n > 10^6
//         since (10^6+1)^3 > 10^18 > 10^8), then one line `fits: k`.
//
// Overflow discipline (Ch. 2 §2.5): every product is __int128; n <= 10^18
// makes n2 = 10^36 (still inside __int128's ~1.7*10^38) and n3, exp2
// uncountable — hence the cutoffs.  The oracle (tests/oracles.py)
// recomputes every count with Python bigints (different arithmetic: no
// __int128, no clzll, no sqrtl) and re-derives the same two cutoffs from
// the budget inequality; same counts wherever the counts exist, same
// OVER verdicts wherever they do not.
#include <bits/stdc++.h>
using namespace std;
using ll = long long;
using i128 = __int128;

static const i128 BUDGET = 100000000;  // 10^8 (§3.1)

static int ceil_log2(ll n) {
    return n <= 1 ? 0 : 64 - __builtin_clzll((unsigned long long)(n - 1));
}

static ll isqrt_ll(ll n) {             // exact floor sqrt, n <= 10^18
    ll r = (ll)sqrtl((long double)n);
    while (r > 0 && (i128)r * r > n) --r;
    while ((i128)(r + 1) * (r + 1) <= n) ++r;
    return r;
}

static void print128(i128 x) {
    if (x < 0) { putchar('-'); x = -x; }
    string s;
    while (x > 0) { s += char('0' + int(x % 10)); x /= 10; }
    reverse(s.begin(), s.end());   // digits came out least-significant first
    if (s.empty()) s = "0";
    printf("%s", s.c_str());
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int q;
    if (!(cin >> q)) return 0;
    while (q--) {
        ll n;
        cin >> n;
        int lg = ceil_log2(n);
        ll sq = isqrt_ll(n);
        struct Row { const char* name; bool computed; i128 ops; };
        Row rows[9] = {
            {"c",      true, 1},
            {"logn",   true, (i128)lg},
            {"sqrtn",  true, (i128)sq},
            {"n",      true, (i128)n},
            {"nlogn",  true, (i128)n * lg},
            {"nsqrtn", true, (i128)n * sq},
            {"n2",     true, (i128)n * n},
            {"n3",     n <= 1000000, n <= 1000000 ? (i128)n * n * n : 0},
            {"exp2",   n <= 26,       n <= 26 ? ((i128)1 << n) : 0},
        };
        int fits = 0;
        for (auto& r : rows) {
            if (!r.computed) { printf("%s OVER\n", r.name); continue; }
            bool ok = r.ops <= BUDGET;
            fits += ok;
            printf("%s ", r.name);
            print128(r.ops);
            printf(ok ? " FITS\n" : " OVER\n");
        }
        printf("fits: %d\n", fits);
    }
    return 0;
}
