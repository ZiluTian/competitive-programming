// OP 3.3 — The memory budget 🟢 (original problem for this book).
// The memory half of §3.4: does an allocation plan fit the memory limit?
//
// A plan is `count` arrays of `n` elements, each element `elems` bytes.
//   plan_bytes = count * n * elems        (1 <= count <= 64, 1 <= elems <= 8)
//   limit      = ml_mb * 2^20             (1 <= ml_mb <= 4096)
// FITS when plan_bytes <= limit (equality counts — the boundary fixture
// pins it), OVER otherwise.
//
// Input:  ml_mb q, then q lines: n elems count
//         (1 <= n <= 10^9).
// Output: q lines, FITS or OVER.
//
// Arithmetic: plan_bytes <= 64 * 10^9 * 8 = 5.12*10^11 and
// limit <= 4096 * 2^20 ≈ 4.3*10^9 — both inside int64, but the product
// is computed in __int128 anyway: the comparison is the whole program,
// and __int128 makes the "does it fit" question about the DATA, never
// about the arithmetic (the accountant's rule, Ch. 2 §2.5).  Oracle:
// Python ints.
#include <bits/stdc++.h>
using namespace std;
using ll = long long;
using i128 = __int128;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    ll ml_mb;
    int q;
    if (!(cin >> ml_mb >> q)) return 0;
    i128 limit = (i128)ml_mb * 1048576;   // 2^20
    while (q--) {
        ll n; ll elems; int count;
        cin >> n >> elems >> count;
        i128 plan = (i128)count * n * elems;
        printf(plan <= limit ? "FITS\n" : "OVER\n");
    }
    return 0;
}
