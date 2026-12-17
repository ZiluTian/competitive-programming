// OP 3.2 — The fit verdict 🟡 (original problem for this book).
// The chapter's decision arithmetic as a program: given a problem size n,
// a complexity tier, a per-operation cost in nanoseconds, and a time
// limit, classify the algorithm FITS / TIGHT / OVER.
//
// Bands (integer nanosecond arithmetic — no floating point anywhere):
//   est_ns = ops(n, tier) * cost_ns
//   tl_ns  = tl_ms * 10^6
//   FITS   when 2 * est_ns <= tl_ns      (at least a 2x margin)
//   TIGHT  when est_ns <= tl_ns          (inside the limit, thin margin)
//   OVER   otherwise
//
// Tiers (the integer proxies of §3.2): 1 = n, 2 = n*ceil(log2 n),
// 3 = n*floor(sqrt n), 4 = n^2, 5 = n^3.
//
// Input:  q, then q lines: n tier cost_ns tl_ms
//         (1 <= n <= 10^9; 1 <= tier <= 5; 1 <= cost_ns <= 10^4;
//          1 <= tl_ms <= 10^4).
// Output: q lines, one verdict each.
//
// Overflow: est_ns can reach 10^18 * 10^4 = 10^22 — past int64, so the
// product is __int128 (Ch. 2 §2.5.5).  The n^3 tier at n > 10^6 is cut
// off without computing: (10^6+1)^3 > 10^18 and tl_ns <= 10^10, so the
// verdict is OVER for sure (a sound cutoff, not a convenience).  Oracle:
// Python bigints — no cutoffs, no __int128, same verdicts.
#include <bits/stdc++.h>
using namespace std;
using ll = long long;
using i128 = __int128;

static int ceil_log2(ll n) {
    return n <= 1 ? 0 : 64 - __builtin_clzll((unsigned long long)(n - 1));
}

static ll isqrt_ll(ll n) {
    ll r = (ll)sqrtl((long double)n);
    while (r > 0 && (i128)r * r > n) --r;
    while ((i128)(r + 1) * (r + 1) <= n) ++r;
    return r;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int q;
    if (!(cin >> q)) return 0;
    while (q--) {
        ll n; int tier; ll cost, tl_ms;
        cin >> n >> tier >> cost >> tl_ms;
        i128 ops = 0;
        bool over_cutoff = false;
        switch (tier) {
            case 1: ops = n; break;
            case 2: ops = (i128)n * ceil_log2(n); break;
            case 3: ops = (i128)n * isqrt_ll(n); break;
            case 4: ops = (i128)n * n; break;
            case 5:
                // cutoff: n > 10^6 => n^3 > 10^18 > tl_ns (<= 10^10) => OVER
                if (n > 1000000) over_cutoff = true;
                else ops = (i128)n * n * n;
                break;
        }
        i128 est_ns = over_cutoff ? 0 : ops * cost;
        i128 tl_ns = (i128)tl_ms * 1000000;
        const char* verdict;
        if (over_cutoff)                verdict = "OVER";
        else if (2 * est_ns <= tl_ns)   verdict = "FITS";
        else if (est_ns <= tl_ns)       verdict = "TIGHT";
        else                            verdict = "OVER";
        printf("%s\n", verdict);
    }
    return 0;
}
