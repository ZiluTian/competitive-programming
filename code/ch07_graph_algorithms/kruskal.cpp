// Ch7 §7.8 — Kruskal's MST: sort all edges by weight, then add each edge
// that joins two DIFFERENT components (DSU from Ch6 §6.4). O(m log m).
//
// Why it is correct (cut property): for any partition of the vertices, the
// cheapest edge crossing the partition belongs to some MST. Kruskal always
// adds the cheapest edge between two components — an admissible cut — so no
// added edge can be excluded from an MST.
//
// The total can reach n * max_weight = 10^5 * 10^9 = 10^14 -> long long.
//
// Input:  n m, then m lines "a b w" (undirected edge with cost w).
// Output: total MST cost, or IMPOSSIBLE if the graph is disconnected.
// Build: g++ -std=c++20 -O2 kruskal.cpp
// Run:   ./a.out < tests/kruskal.in             -> 14
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

struct DSU {
    vector<int> parent, sz;
    DSU(int n) : parent(n + 1), sz(n + 1, 1) {
        iota(parent.begin(), parent.end(), 0);
    }
    int find(int x) {
        while (parent[x] != x) {
            parent[x] = parent[parent[x]];  // path halving
            x = parent[x];
        }
        return x;
    }
    bool unite(int a, int b) {
        a = find(a);
        b = find(b);
        if (a == b) return false;
        if (sz[a] < sz[b]) swap(a, b);
        parent[b] = a;
        sz[a] += sz[b];
        return true;
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    cin >> n >> m;
    // (weight, a, b) — tuple comparison sorts by weight first.
    vector<tuple<ll, int, int>> edges(m);
    for (int i = 0; i < m; i++) {
        int a, b;
        ll w;
        cin >> a >> b >> w;
        edges[i] = {w, a, b};
    }
    sort(edges.begin(), edges.end());

    DSU dsu(n);
    ll total = 0;
    int used = 0;
    for (auto [w, a, b] : edges) {
        if (dsu.unite(a, b)) {
            total += w;
            if (++used == n - 1) break;   // MST of a connected graph: n-1 edges
        }
    }

    if (used < n - 1)
        cout << "IMPOSSIBLE\n";
    else
        cout << total << '\n';
    return 0;
}