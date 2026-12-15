// P7.3 — solution to CSES 1667 "Message Route".
//
// Reasoning: every connection has the same "cost" (one hop), so the shortest
// route = fewest hops = plain BFS (§7.3). One BFS pass from computer 1 gives
// both the distance and — via par[] (the node each node was reached from) —
// an actual route: walk par backwards from n to 1 and reverse.
//
// The answer asks for the number of COMPUTERS on the route, which is
// (number of hops) + 1 = dist[n] + 1. That off-by-one (edges vs. vertices)
// is the classic trap in this problem.
//
// Complexity: O(n + m).
//
// Input:  n m, then m lines "a b" (undirected connection).
// Output: k and the route (any valid one), or IMPOSSIBLE.
// Build: g++ -std=c++20 -O2 p7_3_message_route.cpp
// Run:   ./a.out < tests/p7_3_message_route.in      -> 3 / 1 4 5
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    cin >> n >> m;
    vector<vector<int>> adj(n + 1);
    for (int i = 0; i < m; i++) {
        int a, b;
        cin >> a >> b;
        adj[a].push_back(b);
        adj[b].push_back(a);
    }

    const int INF = -1;
    vector<int> dist(n + 1, INF), par(n + 1, 0);
    queue<int> dq;
    dist[1] = 0;
    dq.push(1);
    while (!dq.empty()) {
        int u = dq.front();
        dq.pop();
        for (int v : adj[u]) {
            if (dist[v] == INF) {
                dist[v] = dist[u] + 1;
                par[v] = u;                      // remember how we got here
                dq.push(v);
            }
        }
    }

    if (dist[n] == INF) {
        cout << "IMPOSSIBLE\n";
        return 0;
    }

    vector<int> route;
    for (int v = n; v != 0; v = par[v])          // par[1] stays 0 => stop
        route.push_back(v);
    reverse(route.begin(), route.end());

    cout << route.size() << '\n';
    for (size_t i = 0; i < route.size(); i++)
        cout << route[i] << (i + 1 == route.size() ? '\n' : ' ');
    return 0;
}