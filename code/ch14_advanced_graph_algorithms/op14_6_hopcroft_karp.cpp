// OP 14.6 — Hopcroft-Karp maximum bipartite matching (§14.8.2).
// Original problem for this book.  Tested program:
// code/ch14_advanced_graph_algorithms/op14_6_hopcroft_karp.cpp.
//
// Definition.  A bipartite graph: n boys, m girls, k willing pairs
// (parallel pairs allowed).  Report the maximum number of dance
// pairs — the SIZE only (contrast P14.10, which must also exhibit
// the matching; this OP isolates the algorithm).
//
// Input:  n m k; then k lines "a b"
// Output: one integer — the maximum matching size
//
// Solution: Hopcroft-Karp.  Each phase: BFS from every FREE boy,
// layering the boys by shortest augmenting-path length; then a DFS
// phase (with per-boy edge iterators so no edge is rescanned within a
// phase) finds a maximal set of vertex-disjoint shortest augmenting
// paths and augments all of them.  The shortest augmenting length is
// nondecreasing across phases, so there are O(sqrt(V)) phases, each
// O(E): O(E sqrt(V)) total — the bound Kuhn's algorithm (§14.8.1)
// cannot promise.  n, m <= 2000, k <= 10^5 sit comfortably inside.
#include <iostream>
#include <vector>
#include <queue>
#include <climits>
using namespace std;

const int INF = INT_MAX;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m, k;
    if (!(cin >> n >> m >> k)) return 0;
    vector<vector<int>> g(n + 1);  // boy -> girls
    for (int i = 0; i < k; i++) {
        int a, b;
        cin >> a >> b;
        g[a].push_back(b);
    }
    vector<int> matchL(n + 1, 0), matchR(m + 1, 0);  // 0 = free
    vector<int> dist(n + 1, INF), iter(n + 1, 0);

    // BFS phase: layer the boys; the shortest augmenting length is
    // the layer of the first free-girl hit.  Returns false when no
    // augmenting path exists at all (matching is maximum).
    auto bfs = [&]() -> bool {
        dist.assign(n + 1, INF);
        queue<int> q;
        for (int b = 1; b <= n; b++)
            if (matchL[b] == 0) {
                dist[b] = 0;
                q.push(b);
            }
        bool found = false;
        while (!q.empty()) {
            int b = q.front();
            q.pop();
            for (int girl : g[b]) {
                int b2 = matchR[girl];
                if (b2 == 0) {
                    found = true;  // reached a free girl: augmenting!
                } else if (dist[b2] == INF) {
                    dist[b2] = dist[b] + 1;
                    q.push(b2);
                }
            }
        }
        return found;
    };

    // DFS phase: augment along layered edges only; the iterator keeps
    // each boy's edge scan linear per phase.  dist[b] = INF prunes a
    // boy once his subtree is exhausted.
    auto dfs = [&](auto&& self, int b) -> bool {
        for (int& i = iter[b]; i < (int)g[b].size(); i++) {
            int girl = g[b][i];
            int b2 = matchR[girl];
            if (b2 == 0 || (dist[b2] == dist[b] + 1 && self(self, b2))) {
                matchL[b] = girl;
                matchR[girl] = b;
                return true;
            }
        }
        dist[b] = INF;
        return false;
    };

    int r = 0;
    while (bfs()) {
        fill(iter.begin(), iter.end(), 0);
        for (int b = 1; b <= n; b++)
            if (matchL[b] == 0 && dfs(dfs, b)) r++;
    }

    cout << r << "\n";
    return 0;
}
