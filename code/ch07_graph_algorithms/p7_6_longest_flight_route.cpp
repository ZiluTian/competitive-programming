// P7.6 — solution to CSES 1680 "Longest Flight Route".
//
// Reasoning: the flight network is a DAG (guaranteed: "no directed cycles"),
// so "longest route by number of cities" = longest path in a DAG, solved by
// relaxing edges in TOPOLOGICAL ORDER (§7.6):
//   1. Kahn's algorithm produces an order where every prerequisite comes
//      before its dependents.
//   2. len[v] = max cities on a 1->v route; relax len[v] = len[u] + 1 over
//      edges u->v, but only from REACHED cities (len[u] > 0). In topological
//      order, len[u] is already final when u is processed — that invariant
//      is the entire reason topological sorts exist.
//   3. len[n] == 0 => n is unreachable from 1 => IMPOSSIBLE. Otherwise
//      walk par[] back from n and reverse.
//
// (On a graph WITH cycles, longest simple path is NP-hard — the DAG promise
// is what makes this linear.)
//
// Complexity: O(n + m).
//
// Input:  n m, then m lines "a b" (one-way flight a -> b).
// Output: max number of cities + the route, or IMPOSSIBLE.
// Build: g++ -std=c++20 -O2 p7_6_longest_flight_route.cpp
// Run:   ./a.out < tests/p7_6_longest_flight_route.in   -> 4 / 1 3 4 5
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    cin >> n >> m;
    vector<vector<int>> adj(n + 1);
    vector<int> indeg(n + 1, 0);
    for (int i = 0; i < m; i++) {
        int a, b;
        cin >> a >> b;
        adj[a].push_back(b);
        indeg[b]++;
    }

    // 1. Kahn: topological order (graph is a DAG, so all n nodes come out).
    queue<int> dq;
    for (int i = 1; i <= n; i++)
        if (indeg[i] == 0)
            dq.push(i);
    vector<int> order;
    order.reserve(n);
    while (!dq.empty()) {
        int u = dq.front();
        dq.pop();
        order.push_back(u);
        for (int v : adj[u])
            if (--indeg[v] == 0)
                dq.push(v);
    }

    // 2. Longest-path DP in topological order.
    vector<int> len(n + 1, 0), par(n + 1, 0);
    len[1] = 1;                       // the route "1" has one city
    for (int u : order) {
        if (len[u] == 0) continue;    // unreachable from 1: relax nothing
        for (int v : adj[u]) {
            if (len[u] + 1 > len[v]) {
                len[v] = len[u] + 1;
                par[v] = u;
            }
        }
    }

    // 3. Report.
    if (len[n] == 0) {
        cout << "IMPOSSIBLE\n";
        return 0;
    }
    vector<int> route;
    for (int v = n; v != 0; v = par[v])   // par[1] stays 0 => stop
        route.push_back(v);
    reverse(route.begin(), route.end());

    cout << len[n] << '\n';
    for (size_t i = 0; i < route.size(); i++)
        cout << route[i] << (i + 1 == route.size() ? '\n' : ' ');
    return 0;
}