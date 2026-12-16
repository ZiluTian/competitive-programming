// OP 14.4 — 0-1 BFS on a grid (§14.5.3).
// Original problem for this book.  Tested program:
// code/ch14_advanced_graph_algorithms/op14_4_grid_01.cpp.
//
// Definition.  An n x m grid; each cell is '.' (blocked), '0' or '1'
// (a toll).  The cost of a route is the sum of the tolls of all cells
// ENTERED, the starting cell INCLUDED.  Find the minimum cost from the
// top-left to the bottom-right cell, or -1 if no route exists.
//
// Input:  n m; then n lines of m characters from {'.', '0', '1'}
// Output: the minimum cost, or -1
//
// Solution: Dijkstra with a deque instead of a heap.  Edge weights
// are only 0 or 1, so the "settled in nondecreasing distance"
// invariant Dijkstra needs is maintained by pushing 0-weight moves to
// the FRONT of the deque and 1-weight moves to the BACK: the deque
// stays sorted by distance, and every cell is settled once.  O(nm),
// no heap, no log factor — the cheapest correct shortest-path code
// there is.  (The generalizations — weights in {0..K-1} via K buckets
// — are the Dial's-algorithm family; §14.5.1's state doubling is the
// other generalization.)
#include <iostream>
#include <vector>
#include <deque>
#include <climits>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    if (!(cin >> n >> m)) return 0;
    vector<int> w(n * m, -1);  // -1 = blocked
    for (int i = 0; i < n; i++)
        for (int j = 0; j < m; j++) {
            char c;
            cin >> c;
            if (c != '.') w[i * m + j] = c - '0';
        }

    const int INF = INT_MAX;
    vector<int> dist(n * m, INF);
    deque<int> dq;
    if (w[0] >= 0) {
        dist[0] = w[0];
        dq.push_back(0);
    }
    while (!dq.empty()) {
        int v = dq.front();
        dq.pop_front();
        int r = v / m, c = v % m;
        const int dr[4] = {-1, 1, 0, 0};
        const int dc[4] = {0, 0, -1, 1};
        for (int d = 0; d < 4; d++) {
            int nr = r + dr[d], nc = c + dc[d];
            if (nr < 0 || nr >= n || nc < 0 || nc >= m) continue;
            int u = nr * m + nc;
            if (w[u] < 0) continue;  // blocked
            int nd = dist[v] + w[u];
            if (nd < dist[u]) {
                dist[u] = nd;
                if (w[u] == 0) dq.push_front(u);
                else dq.push_back(u);
            }
        }
    }

    int ans = dist[n * m - 1];
    cout << (ans == INF ? -1 : ans) << "\n";
    return 0;
}
