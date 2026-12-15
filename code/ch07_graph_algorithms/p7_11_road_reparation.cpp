// P7.11 — solution to CSES 1675 "Road Reparation".
//
// Reasoning: "repair some roads, all cities connected, minimum total cost"
// is EXACTLY a minimum spanning tree on the candidate roads (§7.8): Kruskal
// — sort by cost, add with DSU if it joins two components, stop at n-1
// roads. If fewer than n-1 roads were usable, the graph is disconnected =>
// IMPOSSIBLE.
//
// Overflow: n-1 <= 10^5-1 roads of cost <= 10^9 => total up to ~10^14 =>
// long long (the same trap as P6.1).
//
// Complexity: O(m log m) for the sort; DSU is near-linear.
//
// Input:  n m, then m lines "a b c" (undirected road, repair cost c).
// Output: minimum total cost, or IMPOSSIBLE.
// Build: g++ -std=c++20 -O2 p7_11_road_reparation.cpp
// Run:   ./a.out < tests/p7_11_road_reparation.in   -> 14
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
    vector<tuple<ll, int, int>> edges(m);   // (cost, a, b): sorts by cost
    for (int i = 0; i < m; i++) {
        int a, b;
        ll c;
        cin >> a >> b >> c;
        edges[i] = {c, a, b};
    }
    sort(edges.begin(), edges.end());

    DSU dsu(n);
    ll total = 0;
    int used = 0;
    for (auto [w, a, b] : edges) {
        if (dsu.unite(a, b)) {
            total += w;
            if (++used == n - 1) break;
        }
    }

    if (used < n - 1)
        cout << "IMPOSSIBLE\n";
    else
        cout << total << '\n';
    return 0;
}