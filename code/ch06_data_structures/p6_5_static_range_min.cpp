// P6.5 — solution to CSES 1647 "Static Range Minimum Queries" (sparse table).
// No updates in the statement -> sparse table (§6.6): O(n log n) build,
// O(1) per query. Same struct as sparse_table.cpp; values <= 1e9 fit in int.
// Build: g++ -std=c++20 -O2 p6_5_static_range_min.cpp
// Run:   ./a.out < tests/p6_5_static_range_min.in
#include <bits/stdc++.h>
using namespace std;

struct SparseTable {
    vector<vector<int>> tbl;  // tbl[k][i] = min of a[i .. i + 2^k - 1]
    vector<int> lg;           // lg[len] = floor(log2(len))

    SparseTable(const vector<int> &a) {
        int n = (int)a.size();
        int K = 1;
        while ((1 << K) <= n) K++;  // levels 0 .. K-1
        tbl.assign(K, vector<int>(n));
        lg.assign(n + 1, 0);
        for (int i = 2; i <= n; i++) lg[i] = lg[i / 2] + 1;

        for (int i = 0; i < n; i++) tbl[0][i] = a[i];
        for (int k = 1; k < K; k++)
            for (int i = 0; i + (1 << k) <= n; i++)
                tbl[k][i] = min(tbl[k - 1][i],
                                tbl[k - 1][i + (1 << (k - 1))]);
    }

    // Min of a[l..r] inclusive, 0-indexed. The two halves overlap;
    // that is safe because min is idempotent.
    int query(int l, int r) {
        int k = lg[r - l + 1];
        return min(tbl[k][l], tbl[k][r - (1 << k) + 1]);
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, q;
    cin >> n >> q;
    vector<int> a(n);
    for (int &x : a) cin >> x;  // note the &
    SparseTable st(a);

    while (q--) {
        int l, r;
        cin >> l >> r;
        cout << st.query(l - 1, r - 1) << '\n';  // input is 1-indexed
    }
    return 0;
}
