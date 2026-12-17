// ref_budget — the complexity ladder as code (§3.2).  For a given n, the
// estimated operation count of each tier of the ladder, with the exact
// integer proxies the chapter defines:
//
//   tier    ops(n)                    notes
//   c       1                         constant
//   logn    ceil(log2 n)              log2 n, n = 1 -> 0
//   sqrtn   floor(sqrt n)             integer sqrt, never floating point
//   n       n                         linear
//   nlogn   n * ceil(log2 n)          the 2*10^5 workhorse tier
//   nsqrtn  n * floor(sqrt n)         n^1.5
//   n2      n * n                     quadratic
//   n3      n * n * n                 cubic
//   exp2    2^n                       exponential (n small or OVER)
//
// Every count is computed in __int128 with a documented cutoff: a tier
// whose count cannot be represented (or cannot be anything but OVER)
// prints bare `OVER` with no count.  Cutoffs are SOUND, not convenient:
// exp2 is cutoff at n >= 27 because 2^27 = 134217728 > 10^8 and the tier
// is monotone; n3 is cutoff at n > 10^6 because (10^6+1)^3 > 10^18 > 10^8.
// This is a fixed demo: no input, deterministic output, fixture-pinned
// (tests/ref_budget_demo.out) and cross-checked line by line against
// Python big-int arithmetic in tests/make_fixtures.py.
#include <bits/stdc++.h>
using namespace std;
using ll = long long;
using i128 = __int128;

static const i128 BUDGET = 100000000;  // the 10^8 working budget (§3.1)

static int ceil_log2(ll n) {           // ceil(log2 n), n = 1 -> 0
    return n <= 1 ? 0 : 64 - __builtin_clzll((unsigned long long)(n - 1));
}

static ll isqrt_ll(ll n) {             // exact floor sqrt for n <= 10^18
    ll r = (ll)sqrtl((long double)n);
    while (r > 0 && (i128)r * r > n) --r;
    while ((i128)(r + 1) * (r + 1) <= n) ++r;
    return r;
}

static void print128(i128 x) {         // no iostream support (Ch. 2 §2.5.5)
    if (x < 0) { putchar('-'); x = -x; }
    string s;
    while (x > 0) { s += char('0' + int(x % 10)); x /= 10; }
    reverse(s.begin(), s.end());   // digits came out least-significant first
    if (s.empty()) s = "0";
    printf("%s", s.c_str());
}

// One tier line: `name ops VERDICT`, or `name OVER` when the count is
// cutoff (uncountable, and certainly over budget).
static void tier(const string& name, bool computed, i128 ops) {
    if (!computed) { printf("%-7s OVER\n", name.c_str()); return; }
    printf("%-7s ", name.c_str());
    print128(ops);
    printf(ops <= BUDGET ? "  FITS\n" : "  OVER\n");
}

static void ladder(ll n) {
    int lg = ceil_log2(n);
    ll sq = isqrt_ll(n);
    printf("n = %lld, budget = 100000000\n", n);
    tier("c",      true, 1);
    tier("logn",   true, lg);
    tier("sqrtn",  true, sq);
    tier("n",      true, n);
    tier("nlogn",  true, (i128)n * lg);
    tier("nsqrtn", true, (i128)n * sq);
    tier("n2",     true, (i128)n * n);
    // n3 cutoff: n > 10^6 => n^3 > 10^18 > budget, uncountable in __int128
    // beyond ~5*10^12 anyway; below the cutoff the count is exact.
    tier("n3",     n <= 1000000, n <= 1000000 ? (i128)n * n * n : 0);
    // exp2 cutoff: n >= 27 => 2^n >= 2^27 = 134217728 > budget.
    tier("exp2",   n <= 26,       n <= 26 ? ((i128)1 << n) : 0);
}

int main() {
    // The five n values are the chapter's worked table (§3.2): a tiny
    // problem, three constraint-scale round numbers, and one value past
    // every linear-ish tier's reach.
    ladder(10);
    ladder(1000);
    ladder(200000);
    ladder(1000000);
    ladder(1000000000LL);
    return 0;
}
