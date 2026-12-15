// P7.1 — solution to CSES 1666 "Building Roads".
//
// Reasoning:
//  1. The answer's SHAPE is forced: connecting c components needs at least
//     c-1 new roads (each road reduces the component count by at most 1),
//     and c-1 roads always suffice (chain one representative city of each
//     component together). So k = (#components - 1), found with DSU —
//     no traversal needed.
//  2. "Any valid solution" problem: any roads that connect all components
//     pass. This program uses component roots as representatives and chains
//     them to the first root. (On the official example it prints "1 3";
//     the official expected "2 3" is equally valid — the fixture is tested
//     with a validity checker, tests/p7_1_building_roads.check.py.)
//
// Complexity: O((n + m) α(n)).
//
// Input:  n m, then m lines "a b" (existing roads).
// Output: k, then k lines "u v" (new roads).
// Build: g++ -std=c++20 -O2 p7_1_building_roads.cpp
// Run:   ./a.out < tests/p7_1_building_roads.in
#include <bits/stdc++.h>
using namespace std;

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
    void unite(int a, int b) {
        a = find(a);
        b = find(b);
        if (a == b) return;
        if (sz[a] < sz[b]) swap(a, b);
        parent[b] = a;
        sz[a] += sz[b];
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    cin >> n >> m;
    DSU dsu(n);
    for (int i = 0; i < m; i++) {
        int a, b;
        cin >> a >> b;
        dsu.unite(a, b);
    }

    // One representative (root) per component, in node order.
    vector<int> reps;
    for (int i = 1; i <= n; i++)
        if (dsu.find(i) == i)
            reps.push_back(i);

    cout << reps.size() - 1 << '\n';
    for (size_t i = 1; i < reps.size(); i++)
        cout << reps[0] << ' ' << reps[i] << '\n';
    return 0;
}