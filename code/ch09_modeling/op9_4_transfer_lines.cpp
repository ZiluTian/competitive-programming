// OP 9.4 — Transfer Lines (original, Ch. 9 §9.4)
//
// A city has n stops (1..n) and L bus lines.  Line i visits the stops
// listed for it.  You start at stop S and want stop T; riding a line
// is free, and you may transfer between any two lines that share a
// stop.  Report the minimum number of transfers, or -1 if T is
// unreachable.  (n <= 10^5, total line lengths <= 2*10^5.)
//
// Modeling move (build the graph on the right objects): the naive
// graph — lines as vertices, joined when they share a stop — can have
// O(L^2) edges (one stop on 10^5 lines).  The fix is the bipartite
// incidence graph: stop-nodes and line-nodes, an edge wherever a line
// visits a stop (total edges = total line length).  BFS from S over
// this graph: a shortest path S - L1 - s - L2 - ... - T uses
// (d/2 - 1) lines beyond the first, i.e. d/2 - 1 transfers, where d is
// the BFS distance to T.  S == T needs 0 transfers by definition.
#include <iostream>
#include <queue>
#include <vector>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, L, S, T;
    cin >> n >> L >> S >> T;
    // nodes 0..n-1: stops; nodes n..n+L-1: lines
    int N = n + L;
    vector<vector<int>> adj(N);
    for (int i = 0; i < L; ++i) {
        int k;
        cin >> k;
        for (int j = 0; j < k; ++j) {
            int s;
            cin >> s;
            --s;
            adj[s].push_back(n + i);
            adj[n + i].push_back(s);
        }
    }

    if (S == T) {
        cout << 0 << '\n';
        return 0;
    }

    vector<int> dist(N, -1);
    queue<int> q;
    dist[S - 1] = 0;
    q.push(S - 1);
    while (!q.empty()) {
        int u = q.front();
        q.pop();
        for (int v : adj[u])
            if (dist[v] == -1) {
                dist[v] = dist[u] + 1;
                q.push(v);
            }
    }

    int d = dist[T - 1];
    cout << (d == -1 ? -1 : d / 2 - 1) << '\n';
    return 0;
}