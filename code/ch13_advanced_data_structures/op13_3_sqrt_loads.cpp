// OP 13.3 — Server loads: range add + range max via SQRT DECOMPOSITION
// (Chapter 13, §13.5).  Original problem for the book.
//
// n servers with load values.  Queries:
//   "1 a b d"  add d to every server in [a, b]
//   "2 a b"    maximum load in [a, b]
//
// The textbook answer is a lazy segment tree (see OP 13.2); this
// problem's point is the ALTERNATIVE that is often easier to get
// right: split the array into ~sqrt(n) blocks of ~sqrt(n) elements.
//
//   - a full block covered by the update: add d to its block-level
//     lazy tag and its max (O(1));
//   - a partial block: push its tag into its elements, update the
//     elements one by one, recompute the block max (O(sqrt n));
//   - a query: partial blocks scan elements (+ tag), full blocks
//     compare block maxes (O(sqrt n)).
//
// O(sqrt n) per operation with a fraction of the code of the tree —
// and the same O(sqrt n) cost profile means it degrades gracefully
// when the operation is not a clean monoid merge.
//
// Input:  n q; s_1..s_n; q lines "1 a b d" or "2 a b"
// Output: max per "2" query, one per line.
#include <iostream>
#include <vector>
#include <cmath>
#include <algorithm>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, q;
    if (!(cin >> n >> q)) return 0;
    vector<long long> s(n + 1);
    for (int i = 1; i <= n; i++) cin >> s[i];

    int B = max(1, (int)sqrt((double)n));  // block size
    int nb = (n + B - 1) / B;              // number of blocks
    vector<long long> lazy(nb, 0), bmax(nb);
    auto blockOf = [&](int i) { return (i - 1) / B; };
    // invariant: true value of element i in block b = s[i] + lazy[b];
    // bmax[b] = max true value in block b.  A PARTIAL touch of a block
    // must first push its lazy into the elements (otherwise rebuild
    // would compute the max from stale s[] values).
    auto push = [&](int b) {
        if (lazy[b] == 0) return;
        int l = b * B + 1, r = min(n, (b + 1) * B);
        for (int i = l; i <= r; i++) s[i] += lazy[b];
        lazy[b] = 0;
    };
    auto rebuild = [&](int b) {
        int l = b * B + 1, r = min(n, (b + 1) * B);
        bmax[b] = s[l];
        for (int i = l + 1; i <= r; i++) bmax[b] = max(bmax[b], s[i]);
    };
    for (int b = 0; b < nb; b++) rebuild(b);

    while (q--) {
        int type;
        cin >> type;
        if (type == 1) {
            int a, b;
            long long d;
            cin >> a >> b >> d;
            int ba = blockOf(a), bb = blockOf(b);
            if (ba == bb) {
                push(ba);
                for (int i = a; i <= b; i++) s[i] += d;
                rebuild(ba);
            } else {
                push(ba);
                for (int i = a; i <= (ba + 1) * B; i++) s[i] += d;
                rebuild(ba);
                for (int k = ba + 1; k < bb; k++) {
                    lazy[k] += d;
                    bmax[k] += d;
                }
                push(bb);
                for (int i = bb * B + 1; i <= b; i++) s[i] += d;
                rebuild(bb);
            }
        } else {
            int a, b;
            cin >> a >> b;
            int ba = blockOf(a), bb = blockOf(b);
            long long res = -(1LL << 60);
            if (ba == bb) {
                for (int i = a; i <= b; i++) res = max(res, s[i] + lazy[ba]);
            } else {
                for (int i = a; i <= (ba + 1) * B; i++) res = max(res, s[i] + lazy[ba]);
                for (int k = ba + 1; k < bb; k++) res = max(res, bmax[k]);
                for (int i = bb * B + 1; i <= b; i++) res = max(res, s[i] + lazy[bb]);
            }
            cout << res << '\n';
        }
    }
    return 0;
}