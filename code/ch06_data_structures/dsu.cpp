// Ch6 §6.4 — Union-Find (DSU): path halving + union by size.
// Reports component count and largest component size after all unions.
// Build: g++ -std=c++20 -O2 dsu.cpp
// Run:   ./a.out < tests/dsu.in
#include <bits/stdc++.h>
using namespace std;

struct DSU {
    vector<int> parent, sz;

    DSU(int n) : parent(n + 1), sz(n + 1, 1) {
        iota(parent.begin(), parent.end(), 0);  // parent[i] = i
    }

    int find(int x) {
        while (parent[x] != x) {
            parent[x] = parent[parent[x]];  // path halving
            x = parent[x];
        }
        return x;
    }

    // Returns false if a and b were already in the same set.
    bool unite(int a, int b) {
        a = find(a);
        b = find(b);
        if (a == b) return false;
        if (sz[a] < sz[b]) swap(a, b);  // attach smaller under larger
        parent[b] = a;
        sz[a] += sz[b];
        return true;
    }

    int size(int x) { return sz[find(x)]; }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    cin >> n >> m;
    DSU dsu(n);
    for (int i = 0; i < m; i++) {
        int u, v;
        cin >> u >> v;
        dsu.unite(u, v);
    }

    int components = 0, largest = 0;
    for (int i = 1; i <= n; i++)
        if (dsu.find(i) == i) {
            components++;
            largest = max(largest, dsu.size(i));
        }
    cout << components << ' ' << largest << '\n';
    return 0;
}