// OP 9.8 — Ferry Schedule (original, Ch. 9 §9.4) 🔴
//
// n stops (1..n) and m scheduled flights (u, v, depart, arrive) with
// 0 <= depart < arrive <= 10^9.  You are at stop 1 at time 0 and may
// board a flight from u at its depart time iff you are already at u by
// then (waiting is free).  Report the earliest arrival time at every
// stop, or -1 for stops you can never reach.  (n <= 10^5, m <= 2*10^5.)
//
// Modeling move (time is a dimension, but it stays one-dimensional):
// this looks like a schedule problem, but every flight's arrive time
// exceeds its depart time, so "earliest arrival" propagates strictly
// forward — exactly Dijkstra's monotonicity.  Run Dijkstra where the
// edge weight is not a duration but a timetable: from a finalized u at
// time t, each flight u->v with depart >= t offers arrival `arrive` at
// v.  Because arrive > depart >= t, every pushed candidate is larger
// than the time being finalized, so the priority queue order is valid.
#include <array>
#include <iostream>
#include <queue>
#include <vector>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    cin >> n >> m;
    // per stop: (depart, arrive, destination)
    vector<vector<array<int, 3>>> adj(n + 1);
    for (int e = 0; e < m; ++e) {
        int u, v, dep, arr;
        cin >> u >> v >> dep >> arr;
        adj[u].push_back({dep, arr, v});
    }

    const long long INF = (1LL << 62);
    vector<long long> best(n + 1, INF);
    vector<char> done(n + 1, 0);
    // (time, stop) — min-heap
    priority_queue<pair<long long, int>, vector<pair<long long, int>>,
                   greater<pair<long long, int>>>
        pq;
    best[1] = 0;
    pq.push({0, 1});
    while (!pq.empty()) {
        auto [t, u] = pq.top();
        pq.pop();
        if (done[u] || t > best[u]) continue;
        done[u] = 1;
        for (auto &f : adj[u]) {
            int dep = f[0], arr = f[1], v = f[2];
            if (dep < t) continue;  // missed it
            if (arr < best[v]) {
                best[v] = arr;
                pq.push({arr, v});
            }
        }
    }

    for (int v = 1; v <= n; ++v)
        cout << (best[v] == INF ? -1 : best[v]) << " \n"[v == n];
    return 0;
}