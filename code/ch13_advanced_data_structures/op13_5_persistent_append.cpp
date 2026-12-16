// OP 13.5 — Versioned warehouse: persistent segment tree with
// APPEND (Chapter 13, §13.9).  Original problem for the book.
//
// A warehouse keeps a growing stock array.  Operations (each creates
// a NEW version; versions form a history you can query by number):
//   "1 k a x"  version k with position a set to x   -> new version
//   "2 k a b"  sum of positions a..b in version k   -> print
//   "3 k v"    version k with v APPENDED at the end -> new version
//
// This is CSES 1737's machinery with one twist: the array GROWS.
// The tree is built over the maximum possible length (2*10^5); a
// version additionally stores its length, and an append is a
// path-copying point-set at position len+1 followed by len+1.
// Everything else — shared subtrees, O(log n) clone per update,
// query-by-root — is identical to §13.9.
//
// Input:  n q; t_1..t_n; q lines as above
// Output: sum per "2" query, one per line.
#include <iostream>
#include <vector>
using namespace std;

const int MAXN = 400000;  // n + q <= 4*10^5: initial + all appends fit

struct PersistSegTree {
    vector<int> left, right;
    vector<long long> sum;
    vector<long long> a;
    vector<int> roots;   // roots[v] for version v (1-based versions)
    vector<int> lens;    // length of each version

    PersistSegTree(const vector<long long>& a_) : a(a_), roots(1, 0), lens(1, 0) {
        // build uses <= 2*MAXN nodes; each of <= 2*10^5 updates clones
        // <= ceil(log2(MAXN))+1 = 20 nodes.
        int reserveNodes = 2 * MAXN + 20 * 200000 + 10;
        left.reserve(reserveNodes);
        right.reserve(reserveNodes);
        sum.reserve(reserveNodes);
        left.push_back(0);
        right.push_back(0);
        sum.push_back(0);  // node 0: null
        roots[0] = build(1, MAXN);
        lens[0] = 0;
    }
    int build(int l, int r) {
        int v = (int)sum.size();
        left.push_back(0);
        right.push_back(0);
        sum.push_back(0);
        if (l == r) {
            sum[v] = (l <= (int)a.size() - 1) ? a[l] : 0;
            return v;
        }
        int m = (l + r) / 2;
        int L = build(l, m), R = build(m + 1, r);
        left[v] = L;
        right[v] = R;
        sum[v] = sum[L] + sum[R];
        return v;
    }
    int upd(int v, int l, int r, int pos, long long x) {
        int node = (int)sum.size();
        left.push_back(0);
        right.push_back(0);
        sum.push_back(0);
        if (l == r) {
            sum[node] = x;
            return node;
        }
        int m = (l + r) / 2;
        if (pos <= m) {
            left[node] = upd(left[v], l, m, pos, x);
            right[node] = right[v];
        } else {
            left[node] = left[v];
            right[node] = upd(right[v], m + 1, r, pos, x);
        }
        sum[node] = sum[left[node]] + sum[right[node]];
        return node;
    }
    long long query(int v, int l, int r, int ql, int qr) const {
        if (ql <= l && r <= qr) return sum[v];
        int m = (l + r) / 2;
        long long res = 0;
        if (ql <= m) res += query(left[v], l, m, ql, qr);
        if (qr > m) res += query(right[v], m + 1, r, ql, qr);
        return res;
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, q;
    if (!(cin >> n >> q)) return 0;
    vector<long long> a(n + 1);
    for (int i = 1; i <= n; i++) cin >> a[i];
    PersistSegTree pst(a);
    // queries are 1-based: version 1 = the initial array.
    // (copy the root to a local first: push_back may reallocate, which
    // would invalidate a reference into the same vector)
    int initRoot = pst.roots[0];
    pst.roots.push_back(initRoot);
    pst.lens.push_back(n);
    while (q--) {
        int type, k;
        cin >> type >> k;
        if (type == 1) {
            int pos;
            long long x;
            cin >> pos >> x;
            pst.roots.push_back(pst.upd(pst.roots[k], 1, MAXN, pos, x));
            pst.lens.push_back(pst.lens[k]);
        } else if (type == 2) {
            int l, r;
            cin >> l >> r;
            cout << pst.query(pst.roots[k], 1, MAXN, l, r) << '\n';
        } else {
            long long v;
            cin >> v;
            int pos = pst.lens[k] + 1;
            pst.roots.push_back(pst.upd(pst.roots[k], 1, MAXN, pos, v));
            pst.lens.push_back(pos);
        }
    }
    return 0;
}