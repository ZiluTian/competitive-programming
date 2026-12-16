// OP 13.6 — Value counts: MERGE SORT TREE (Chapter 13, §13.6).
// Original problem for the book.
//
// A static array a_1..a_n.  Queries:
//   "2 a b v"  how many indices i in [a, b] have a_i <= v ?
//
// This is the STATIC sibling of CSES 1144 (Salary Queries): there the
// values change and a Fenwick over compressed values wins; here the
// array never changes and the query is two-dimensional (position
// range AND value threshold).  The merge sort tree stores a sorted
// copy of every segment-tree node's range:
//
//   node [l, r] holds sort(a[l..r]); its children hold sort(a[l..m])
//   and sort(a[m+1..r]).  A query descends only into nodes that
//   overlap [a, b] — O(log n) of them — and binary-searches v in each
//   sorted copy: O(log^2 n) per query.  Build: O(n log n).
//
// The structure is the "what must a range structure store?" lesson
// applied to a 2-D query: position range needs the tree, value
// threshold needs sortedness, so each node stores BOTH.
//
// Input:  n q; a_1..a_n; q lines "2 a b v"
// Output: count per query, one per line.
#include <iostream>
#include <vector>
#include <algorithm>
using namespace std;

struct MergeSortTree {
    int n;
    vector<vector<int>> t;  // t[v] = sorted values of node v's range

    MergeSortTree(const vector<int>& a) : n((int)a.size() - 1), t(4 * n + 4) {
        build(1, 1, n, a);
    }
    void build(int v, int l, int r, const vector<int>& a) {
        if (l == r) {
            t[v] = {a[l]};
            return;
        }
        int m = (l + r) / 2;
        build(2 * v, l, m, a);
        build(2 * v + 1, m + 1, r, a);
        t[v].resize(r - l + 1);
        merge(t[2 * v].begin(), t[2 * v].end(),
              t[2 * v + 1].begin(), t[2 * v + 1].end(), t[v].begin());
    }
    // count of values <= v in [ql, qr]
    long long countLE(int v, int l, int r, int ql, int qr, int vval) const {
        if (ql <= l && r <= qr) {
            return upper_bound(t[v].begin(), t[v].end(), vval) - t[v].begin();
        }
        int m = (l + r) / 2;
        long long res = 0;
        if (ql <= m) res += countLE(2 * v, l, m, ql, qr, vval);
        if (qr > m) res += countLE(2 * v + 1, m + 1, r, ql, qr, vval);
        return res;
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, q;
    if (!(cin >> n >> q)) return 0;
    vector<int> a(n + 1);
    for (int i = 1; i <= n; i++) cin >> a[i];
    MergeSortTree mst(a);
    while (q--) {
        int type;
        cin >> type;
        int l, r, v;
        cin >> l >> r >> v;
        cout << mst.countLE(1, 1, n, l, r, v) << '\n';
    }
    return 0;
}