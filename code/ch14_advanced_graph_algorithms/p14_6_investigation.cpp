// P14.6 — CSES 1202 "Investigation" (Chapter 14, §14.5.2).
// https://cses.fi/problemset/task/1202
//
// Dijkstra with three side-aggregates riding along the distance:
// the NUMBER of shortest routes (mod 1e9+7), the MINIMUM number of
// flights, and the MAXIMUM number of flights among shortest routes.
// The trick that makes the aggregates legal: every edge costs at least
// 1, so any route with a cycle is strictly longer — every shortest
// route is SIMPLE, and each vertex's aggregates only ever receive
// contributions from vertices of strictly smaller distance (settled
// earlier by the heap).  Order-of-relaxation therefore cannot corrupt
// count/min/max: they are commutative and associative, and every
// contributor arrives before the vertex is popped.
//
// Input:  n m; then m lines "a b c"
// Output: dist  count  minFlights  maxFlights  (one line)
#include <iostream>
#include <vector>
#include <queue>
#include <climits>
#include <algorithm>
using namespace std;

const long long MOD = 1000000007;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    if (!(cin >> n >> m)) return 0;
    vector<vector<pair<int, long long>>> g(n + 1);
    for (int i = 0; i < m; i++) {
        int a, b;
        long long c;
        cin >> a >> b >> c;
        g[a].push_back({b, c});
    }

    const long long INF = LLONG_MAX;
    vector<long long> dist(n + 1, INF), cnt(n + 1, 0);
    vector<int> mnE(n + 1, 0), mxE(n + 1, 0);
    priority_queue<pair<long long, int>,
                   vector<pair<long long, int>>,
                   greater<pair<long long, int>>>
        pq;
    dist[1] = 0;
    cnt[1] = 1;
    mnE[1] = mxE[1] = 0;
    pq.push({0, 1});
    while (!pq.empty()) {
        auto [d, v] = pq.top();
        pq.pop();
        if (d != dist[v]) continue;
        for (auto [u, c] : g[v]) {
            long long nd = d + c;
            if (nd < dist[u]) {
                dist[u] = nd;
                cnt[u] = cnt[v];
                mnE[u] = mnE[v] + 1;
                mxE[u] = mxE[v] + 1;
                pq.push({nd, u});
            } else if (nd == dist[u] && cnt[v]) {
                cnt[u] = (cnt[u] + cnt[v]) % MOD;
                mnE[u] = min(mnE[u], mnE[v] + 1);
                mxE[u] = max(mxE[u], mxE[v] + 1);
                // no re-push needed: dist[u] is already final-ordered
                // (all contributors have dist < dist[u], c >= 1).
            }
        }
    }

    cout << dist[n] << " " << cnt[n] % MOD << " " << mnE[n] << " "
         << mxE[n] << "\n";
    return 0;
}
