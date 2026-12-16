// P14.10 — CSES 1696 "School Dance" (Chapter 14, §14.8.1).
// https://cses.fi/problemset/task/1696
//
// Bipartite maximum matching via Kuhn's algorithm: process boys one
// by one; each tries to find an augmenting path (a route from the boy
// to a free girl that flips the pairing along the way).  Augmenting
// paths exist exactly while the matching is not maximum (Berge's
// lemma, §14.8.1), so "no augmenting path from anyone left" IS the
// optimality certificate.  n, m <= 500 and k <= 1000 put this deep
// inside O(V*E); Hopcroft-Karp (§14.8.2, OP 14.6) is the scalability
// answer, not needed here.  The judge accepts ANY maximum matching,
// checked by tests/p14_10_school_dance.check.py.
//
// Input:  n m k; then k lines "a b" (boy a, girl b)
// Output: r, then r lines "boy girl"
#include <iostream>
#include <vector>
#include <cstring>
using namespace std;

vector<vector<int>> g;   // boy -> girls
vector<int> matchG;      // girl -> boy (0 = free)
vector<char> used;       // per-augmentation girl marks

// try to augment from boy b; returns true if the matching grew
bool augment(int b) {
    for (int girl : g[b]) {
        if (used[girl]) continue;
        used[girl] = 1;
        if (matchG[girl] == 0 || augment(matchG[girl])) {
            matchG[girl] = b;
            return true;
        }
    }
    return false;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m, k;
    if (!(cin >> n >> m >> k)) return 0;
    g.resize(n + 1);
    for (int i = 0; i < k; i++) {
        int a, b;
        cin >> a >> b;
        g[a].push_back(b);
    }
    matchG.assign(m + 1, 0);

    int r = 0;
    for (int b = 1; b <= n; b++) {
        used.assign(m + 1, 0);
        if (augment(b)) r++;
    }

    cout << r << "\n";
    for (int girl = 1; girl <= m; girl++)
        if (matchG[girl])
            cout << matchG[girl] << " " << girl << "\n";
    return 0;
}
