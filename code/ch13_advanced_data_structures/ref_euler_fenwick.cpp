// ref_euler_fenwick — the canonical Euler-tour + Fenwick reduction
// (§13.7): subtree sum with point updates, O(log n) per operation.
//
// Template shape: DFS -> tin/tout -> Fenwick over the tour array ->
// "1 s x" is a point delta at tin[s], "2 s" is a range sum over
// [tin[s], tout[s]].  Input format matches CSES 1137.
//
// Input:  n q; values v_1..v_n; n-1 edges; q lines "1 s x" or "2 s"
// Output: subtree sum per "2" query, one per line.
#include <iostream>
#include <vector>
using namespace std;

struct Fenwick {
    int n;
    vector<long long> t;
    Fenwick(int n_) : n(n_), t(n_ + 1, 0) {}
    void add(int i, long long v) {
        for (; i <= n; i += i & -i) t[i] += v;
    }
    long long sum(int i) const {
        long long s = 0;
        for (; i > 0; i -= i & -i) s += t[i];
        return s;
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, q;
    if (!(cin >> n >> q)) return 0;
    vector<long long> val(n + 1);
    for (int i = 1; i <= n; i++) cin >> val[i];
    vector<int> ea(n - 1), eb(n - 1), deg(n + 2, 0);
    for (int e = 0; e < n - 1; e++) {
        cin >> ea[e] >> eb[e];
        deg[ea[e]]++;
        deg[eb[e]]++;
    }
    vector<int> start(n + 2, 0);
    for (int i = 1; i <= n; i++) start[i + 1] = start[i] + deg[i];
    vector<int> adj(max(1, 2 * (n - 1)));
    {
        vector<int> fp = start;
        for (int e = 0; e < n - 1; e++) {
            adj[fp[ea[e]]++] = eb[e];
            adj[fp[eb[e]]++] = ea[e];
        }
    }
    // iterative DFS: tin/tout/parent
    vector<int> tin(n + 1, 0), tout(n + 1, 0), parent(n + 1, 0), it(n + 1, 0);
    vector<int> stk;
    stk.reserve(n);
    it[1] = start[1];
    tin[1] = 1;
    stk.push_back(1);
    int timer = 2;
    while (!stk.empty()) {
        int v = stk.back();
        if (it[v] < start[v + 1]) {
            int u = adj[it[v]++];
            if (u == parent[v]) continue;
            parent[u] = v;
            it[u] = start[u];
            tin[u] = timer++;
            stk.push_back(u);
        } else {
            tout[v] = timer - 1;
            stk.pop_back();
        }
    }
    Fenwick fw(n);
    for (int v = 1; v <= n; v++) fw.add(tin[v], val[v]);
    while (q--) {
        int type, s;
        cin >> type >> s;
        if (type == 1) {
            long long x;
            cin >> x;
            fw.add(tin[s], x - val[s]);
            val[s] = x;
        } else {
            cout << fw.sum(tout[s]) - fw.sum(tin[s] - 1) << '\n';
        }
    }
    return 0;
}