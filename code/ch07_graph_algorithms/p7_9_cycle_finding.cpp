// P7.9 — solution to CSES 1197 "Cycle Finding" (chapter challenge).
//
// Reasoning: detect a negative cycle ANYWHERE in a directed graph
// (n <= 2500, m <= 5000, weights may be negative) and print one. Two ideas
// beyond vanilla Bellman-Ford (§7.7.2):
//
//  1. VIRTUAL SOURCE. Initialize dist[*] = 0 (not dist[1] = 0). Equivalently:
//     a super-source with 0-weight edges to every node. Plain Bellman-Ford
//     from node 1 would MISS negative cycles in components unreachable from
//     1; the problem asks about the graph, not about node 1.
//
//  2. CYCLE EXTRACTION. Run at most n rounds; stop early when a round
//     changes nothing. If round n STILL relaxes an edge into node x, the
//     par-chain from x must contain a cycle (a chain with no cycle could
//     only relax finitely many times). Walk par backwards from x until a
//     node repeats; the segment between the two occurrences is the cycle.
//     The par-chain follows edges BACKWARDS, so reverse the segment.
//
// Output normalization: the judge accepts any negative cycle; we rotate the
// cycle to start at its smallest-numbered node so the program is
// deterministic (and matches the official example "1 2 4 1" exactly).
//
// Complexity: O(n * m) = 2500 * 5000 = 1.25 * 10^7 relaxations. Easy.
//
// Input:  n m, then m lines "a b c" (directed edge a -> b, length c).
// Output: "YES" + the cycle's nodes in order (first repeated at the end),
//         or "NO".
// Build: g++ -std=c++20 -O2 p7_9_cycle_finding.cpp
// Run:   ./a.out < tests/p7_9_cycle_finding.in    -> YES / 1 2 4 1
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

struct Edge {
    int a, b;
    ll w;
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    cin >> n >> m;
    vector<Edge> edges(m);
    for (int i = 0; i < m; i++)
        cin >> edges[i].a >> edges[i].b >> edges[i].w;

    // Virtual source: every distance starts at 0.
    vector<ll> dist(n + 1, 0);
    vector<int> par(n + 1, 0);
    int x = 0;                       // node relaxed during the LAST round

    for (int round = 1; round <= n; round++) {
        x = 0;
        for (const Edge &e : edges) {
            if (dist[e.a] + e.w < dist[e.b]) {
                dist[e.b] = dist[e.a] + e.w;
                par[e.b] = e.a;
                x = e.b;
            }
        }
        if (x == 0) break;           // converged: no negative cycle
    }

    if (x == 0) {
        cout << "NO\n";
        return 0;
    }

    // Walk the par-chain from x until a node repeats; the loop segment is
    // the cycle. (O(n) membership tests per step are fine at n <= 2500.)
    vector<int> path;
    path.push_back(x);
    int v = x;
    while (true) {
        v = par[v];
        if (find(path.begin(), path.end(), v) != path.end())
            break;                   // v already on the path => cycle closed
        path.push_back(v);
    }

    int start = find(path.begin(), path.end(), v) - path.begin();
    vector<int> cyc(path.begin() + start, path.end());
    reverse(cyc.begin(), cyc.end());          // par-chain runs backwards

    // Rotate so the smallest node comes first (deterministic output).
    int pos = min_element(cyc.begin(), cyc.end()) - cyc.begin();
    rotate(cyc.begin(), cyc.begin() + pos, cyc.end());

    cout << "YES\n";
    for (size_t i = 0; i < cyc.size(); i++)
        cout << cyc[i] << ' ';
    cout << cyc[0] << '\n';                   // close the cycle
    return 0;
}