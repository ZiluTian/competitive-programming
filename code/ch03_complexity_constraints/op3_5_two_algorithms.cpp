// OP 3.5 — Two algorithms 🟡 (original problem for this book).
// The commit-or-abandon decision of §3.7, made executable: two plans for
// the same task, both classified against the time limit, and the pick.
//
//   Plan A (precompute once, then query):  total_A = a*n + b*q
//   Plan B (pay per query):                total_B = c*q*L(n)
//       where L(n) = ceil(log2 n) (L(1) = 0) — a binary-search-shaped
//       query, and a, b, c are per-operation costs in units of one
//       "simple operation" (1..10^6 — heavy constants are allowed, which
//       is exactly why the products need __int128: c*q*L can reach
//       10^6 * 10^9 * 30 = 3*10^16, and times cost_ns 10^4 gives 3*10^20,
//       well past int64's 9.2*10^18).
//
// Bands (integer nanoseconds, as OP 3.2): est = total * cost_ns;
// FITS when 2*est <= tl_ns; TIGHT when est <= tl_ns; else OVER, with
// tl_ns = tl_ms * 10^6.
//
// PICK rule: prefer FITS over TIGHT over OVER (rank 0/1/2); among equal
// ranks the smaller estimated time wins; on a complete tie (equal est)
// PICK A — precompute is preferred when the arithmetic cannot tell them
// apart (stated so the rule is part of the specification, not folklore).
// NEITHER when both plans are OVER: the decision of §3.7 — abandon and
// re-read the constraints.
//
// Input:  one line: n a b c q cost_ns tl_ms
//         (1 <= n, q <= 10^9; 1 <= a, b, c <= 10^6; 1 <= cost_ns <= 10^4;
//          1 <= tl_ms <= 10^4).
// Output: three lines:
//   A <total_A> <verdict>
//   B <total_B> <verdict>
//   PICK <A|B|NEITHER>
//
// Oracle: Python bigints — same formulas, no overflow questions at all.
#include <bits/stdc++.h>
using namespace std;
using ll = long long;
using i128 = __int128;

static int ceil_log2(ll n) {
    return n <= 1 ? 0 : 64 - __builtin_clzll((unsigned long long)(n - 1));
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
    ll n, a, b, c, q, cost, tl_ms;
    if (!(cin >> n >> a >> b >> c >> q >> cost >> tl_ms)) return 0;
    int L = ceil_log2(n);
    i128 totalA = (i128)a * n + (i128)b * q;
    i128 totalB = (i128)c * q * L;
    i128 estA = totalA * cost;
    i128 estB = totalB * cost;
    i128 tl_ns = (i128)tl_ms * 1000000;
    auto rank_of = [&](i128 est) {
        if (2 * est <= tl_ns) return 0;   // FITS
        if (est <= tl_ns)     return 1;   // TIGHT
        return 2;                         // OVER
    };
    int ra = rank_of(estA), rb = rank_of(estB);
    printf("A ");
    print128(totalA);
    printf(ra == 0 ? " FITS\n" : ra == 1 ? " TIGHT\n" : " OVER\n");
    printf("B ");
    print128(totalB);
    printf(rb == 0 ? " FITS\n" : rb == 1 ? " TIGHT\n" : " OVER\n");
    if (ra == 2 && rb == 2) {
        printf("PICK NEITHER\n");
    } else if (ra < rb || (ra == rb && estA <= estB)) {
        printf("PICK A\n");
    } else {
        printf("PICK B\n");
    }
    return 0;
}
