// CSES 1707 "Graph Girth" — https://cses.fi/problemset/task/1707
//
// Girth = length of the shortest cycle in an undirected simple graph
// (n <= 2500, m <= 5000), or -1 if acyclic.
//
// Modeling move (constraints as clues): one BFS per edge costs
// m * (n + m) = 5000 * 7500 = 3.75*10^7 steps — and the constraints are
// shaped exactly so that this fits.  Every cycle contains some edge
// (a, b); the shortest cycle through (a, b) is
//     1 + (shortest a->b path in the graph without edge (a, b)).
// The minimum over all edges is the girth.  A tree produces no candidate
// at all, which is exactly the -1 answer.
#include <iostream>
#include <vector>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    cin >> n >> m;
    vector<pair<int, int>> edges(m);
    // adjacency: (neighbor, edge id)
    vector<vector<pair<int, int>>> adj(n + 1);
    for (int e = 0; e < m; ++e) {
        int a, b;
        cin >> a >> b;
        edges[e] = {a, b};
        adj[a].push_back({b, e});
        adj[b].push_back({a, e});
    }

    vector<int> dist(n + 1);
    vector<int> queue(n + 1);
    int best = -1;

    for (int e = 0; e < m; ++e) {
        int src = edges[e].first, dst = edges[e].second;
        // BFS from src to dst, forbidden to use edge e itself.
        fill(dist.begin(), dist.end(), -1);
        int head = 0, tail = 0;
        queue[tail++] = src;
        dist[src] = 0;
        while (head < tail) {
            int u = queue[head++];
            for (auto [v, id] : adj[u]) {
                if (id == e || dist[v] != -1) continue;
                dist[v] = dist[u] + 1;
                if (v == dst) break;  // found; the outer loop re-checks
                queue[tail++] = v;
            }
            if (dist[dst] != -1) break;
        }
        if (dist[dst] != -1 && (best == -1 || dist[dst] + 1 < best))
            best = dist[dst] + 1;
    }

    cout << best << '\n';
    return 0;
}