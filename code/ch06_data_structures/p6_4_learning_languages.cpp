// P6.4 — solution to Codeforces 277A "Learning Languages" (DSU over employees).
// Answer = (# employees knowing no language)
//        + (# components among language-knowers, minus 1 if >= 2 else 0).
// Build: g++ -std=c++20 -O2 p6_5_learning_languages.cpp
// Run:   ./a.out < tests/p6_5_learning_languages.in
#include <bits/stdc++.h>
using namespace std;

struct DSU {
    vector<int> parent, sz;
    DSU(int n) : parent(n + 1), sz(n + 1, 1) { iota(parent.begin(), parent.end(), 0); }
    int find(int x) {
        while (parent[x] != x) {
            parent[x] = parent[parent[x]];
            x = parent[x];
        }
        return x;
    }
    bool unite(int a, int b) {
        a = find(a); b = find(b);
        if (a == b) return false;
        if (sz[a] < sz[b]) swap(a, b);
        parent[b] = a; sz[a] += sz[b];
        return true;
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    cin >> n >> m;

    DSU dsu(n);                      // one node per employee, 1..n
    vector<int> first_with(m + 1, 0); // language -> first employee known to know it
    vector<char> knows(n + 1, 0);
    int empty = 0;

    for (int e = 1; e <= n; e++) {
        int k;
        cin >> k;
        if (k == 0) { empty++; continue; }
        knows[e] = 1;
        for (int i = 0; i < k; i++) {
            int lang;
            cin >> lang;
            if (first_with[lang] == 0) first_with[lang] = e;
            else dsu.unite(first_with[lang], e);  // star: everyone meets the first
        }
    }

    // Components among employees who know at least one language.
    int comps = 0;
    for (int e = 1; e <= n; e++)
        if (knows[e] && dsu.find(e) == e) comps++;

    // Merging comps components costs comps-1 lessons (one employee in one
    // component learns a language already known in another). If comps <= 1,
    // no merging is needed; empty employees each need exactly one lesson.
    cout << empty + (comps > 1 ? comps - 1 : 0) << '\n';
    return 0;
}