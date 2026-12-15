// P6.10 — solution to CSES 1735 "Range Updates and Sums" (lazy segment tree).
//
// Three operation types interleave: range ADD, range ASSIGN, range SUM.
//  - the difference array (§6.2.3) is offline-only -> dead,
//  - a Fenwick tree (§6.5) cannot do range assignment -> dead,
//  -> segment tree with lazy propagation (full treatment: Chapter 13).
// Here is a complete working version so you can test your intuition NOW.
//
// Each node carries up to two pending tags:
//   set tag: "everything under me becomes v"   (overrides any pending adds)
//   add tag: "everything under me gains v"
// Invariant: a node never holds both tags at once — applySet clears pending
// adds below it, and applyAdd folds v into a pending set tag instead.
//
// Overflow: max value <= 1e6 + q*1e6 ~ 2e11; max sum <= n * that ~ 4e16
// -> long long everywhere.
//
// Build: g++ -std=c++20 -O2 p6_10_range_updates_sums.cpp
// Run:   ./a.out < tests/p6_10_range_updates_sums.in
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

struct LazySegTree {
    int n;
    vector<ll> sum;                     // sum over node's interval (tags applied)
    vector<char> hasSet;  vector<ll> setTag;   // pending assignment
    vector<char> hasAdd;  vector<ll> addTag;   // pending addition

    LazySegTree(const vector<ll> &a) : n((int)a.size()), sum(4 * n) {
        hasSet.assign(4 * n, 0); setTag.assign(4 * n, 0);
        hasAdd.assign(4 * n, 0); addTag.assign(4 * n, 0);
        build(1, 0, n - 1, a);
    }

    void build(int node, int l, int r, const vector<ll> &a) {
        if (l == r) { sum[node] = a[l]; return; }
        int m = (l + r) / 2;
        build(2 * node, l, m, a);
        build(2 * node + 1, m + 1, r, a);
        sum[node] = sum[2 * node] + sum[2 * node + 1];
    }

    void applySet(int node, int l, int r, ll v) {
        sum[node] = v * (ll)(r - l + 1);
        hasSet[node] = 1; setTag[node] = v;
        hasAdd[node] = 0; addTag[node] = 0;    // set wipes pending adds
    }
    void applyAdd(int node, int l, int r, ll v) {
        sum[node] += v * (ll)(r - l + 1);
        if (hasSet[node]) setTag[node] += v;   // set happened first; add lands on top
        else { hasAdd[node] = 1; addTag[node] += v; }
    }
    void push(int node, int l, int r) {
        if (!hasSet[node] && !hasAdd[node]) return;
        int m = (l + r) / 2;
        if (hasSet[node]) {
            applySet(2 * node, l, m, setTag[node]);
            applySet(2 * node + 1, m + 1, r, setTag[node]);
            hasSet[node] = 0;
        }
        if (hasAdd[node]) {
            applyAdd(2 * node, l, m, addTag[node]);
            applyAdd(2 * node + 1, m + 1, r, addTag[node]);
            hasAdd[node] = 0; addTag[node] = 0;
        }
    }

    void rangeSet(int node, int l, int r, int ql, int qr, ll v) {
        if (qr < l || r < ql) return;                       // disjoint
        if (ql <= l && r <= qr) { applySet(node, l, r, v); return; }  // covered
        push(node, l, r);                                   // partial: descend
        int m = (l + r) / 2;
        rangeSet(2 * node, l, m, ql, qr, v);
        rangeSet(2 * node + 1, m + 1, r, ql, qr, v);
        sum[node] = sum[2 * node] + sum[2 * node + 1];      // pull up
    }
    void rangeAdd(int node, int l, int r, int ql, int qr, ll v) {
        if (qr < l || r < ql) return;
        if (ql <= l && r <= qr) { applyAdd(node, l, r, v); return; }
        push(node, l, r);
        int m = (l + r) / 2;
        rangeAdd(2 * node, l, m, ql, qr, v);
        rangeAdd(2 * node + 1, m + 1, r, ql, qr, v);
        sum[node] = sum[2 * node] + sum[2 * node + 1];
    }
    ll rangeSum(int node, int l, int r, int ql, int qr) {
        if (qr < l || r < ql) return 0;                     // identity for +
        if (ql <= l && r <= qr) return sum[node];
        push(node, l, r);
        int m = (l + r) / 2;
        return rangeSum(2 * node, l, m, ql, qr)
             + rangeSum(2 * node + 1, m + 1, r, ql, qr);
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, q;
    cin >> n >> q;
    vector<ll> a(n);
    for (ll &x : a) cin >> x;
    LazySegTree st(a);

    while (q--) {
        int type;
        cin >> type;
        if (type == 3) {
            int l, r;
            cin >> l >> r;
            cout << st.rangeSum(1, 0, n - 1, l - 1, r - 1) << '\n';
        } else {
            int l, r; ll x;
            cin >> l >> r >> x;
            if (type == 1) st.rangeAdd(1, 0, n - 1, l - 1, r - 1, x);
            else           st.rangeSet(1, 0, n - 1, l - 1, r - 1, x);
        }
    }
    return 0;
}
