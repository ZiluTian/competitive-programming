// OP 3.4 — The doubling bill 🟡 (original problem for this book).
// Why "amortized O(1)" is true, in exact integers (§3.5, the aggregate
// method): a buffer that starts with capacity 1 and doubles when full
// (copying its existing elements — the copy is the work) receives n
// push_back operations.  Print the EXACT total work and the work of the
// single most expensive push.
//
// The rule, stated precisely: capacity starts at 1, size at 0.  Each
// push increments size; if size == capacity afterwards, capacity doubles
// and work += capacity_before (the elements copied).  Then the total
// work over n pushes is W(n) = 2^m - 1 where 2^m is the smallest power
// of two STRICTLY GREATER than n (the geometric sum 1 + 2 + 4 + ... +
// 2^(m-1)), and the largest single push copies 2^(m-1) elements.
//
// Input:  q, then q lines each one integer n (1 <= n <= 2^60).
// Output: per query one line `W L` (total work, largest single push).
//
// Overflow: n <= 2^60 gives m <= 61, so W <= 2^61 - 1 ≈ 2.3*10^18 and
// L <= 2^60 — both inside int64 (9.2*10^18) with a 4x margin, stated
// here so the choice is auditable (Ch. 2 §2.5.1's margin rule).  The computation is
// a bit-length trick: m = bit_length(n), W = 2^m - 1, L = 2^(m-1) —
// O(1), no loop over n pushes (simulating 10^18 pushes would be the
// wrong lesson; the POINT is that the bill has a closed form).
// Oracle: Python simulation for n <= 10^6 (an independent loop) plus
// Python's own bit_length closed form at scale — two mechanisms, neither
// shared with this program.
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int q;
    if (!(cin >> q)) return 0;
    while (q--) {
        ll n;
        cin >> n;
        // m = bit_length(n) = smallest m with 2^m > n  (n <= 2^60 => m <= 61)
        int m = 64 - __builtin_clzll((unsigned long long)(n));
        ll W = (1LL << m) - 1;      // total work  (<= 2^60 - 1, fits)
        ll L = 1LL << (m - 1);      // largest single push's copy
        printf("%lld %lld\n", W, L);
    }
    return 0;
}
