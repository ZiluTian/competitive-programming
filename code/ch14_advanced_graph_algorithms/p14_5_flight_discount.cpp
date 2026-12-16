// P14.5 — CSES 1195 "Flight Discount" (Chapter 14, §14.5.1).
// https://cses.fi/problemset/task/1195
//
// State-augmented Dijkstra: the coupon turns the graph into a two-layer
// product.  State (v, used) = "at city v, coupon used / not used".
// Ordinary flights move within a layer at cost c; the couponed flight
// drops from the no-coupon layer to the coupon layer at cost floor(c/2).
// One extra boolean dimension, and a one-time global choice becomes a
// local edge — the general recipe for "at most one X" problems
// (§14.5.1).  dist[2][n] is the answer.
//
// Input:  n m; then m lines "a b c" (flight a -> b, price c)
// Output: the cheapest price from 1 to n (coupon optional)
#include <iostream>
#include <vector>
#include <array>
#include <queue>
#include <climits>
using namespace std;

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

    // dist[s][v]: min price to v with s = coupon-used flag.
    const long long INF = LLONG_MAX;
    vector<array<long long, 2>> dist(n + 1);
    for (auto& d : dist) d = {INF, INF};
    // state id = 2*v + s for the heap
    priority_queue<pair<long long, int>,
                   vector<pair<long long, int>>,
                   greater<pair<long long, int>>>
        pq;
    dist[1][0] = 0;
    pq.push({0, 2 * 1 + 0});
    while (!pq.empty()) {
        auto [d, id] = pq.top();
        pq.pop();
        int v = id / 2, s = id % 2;
        if (d != dist[v][s]) continue;  // stale
        for (auto [u, c] : g[v]) {
            // flight without coupon: same layer
            if (d + c < dist[u][s]) {
                dist[u][s] = d + c;
                pq.push({dist[u][s], 2 * u + s});
            }
            // couponed flight: drop to the used layer, half price
            if (s == 0 && d + c / 2 < dist[u][1]) {
                dist[u][1] = d + c / 2;
                pq.push({dist[u][1], 2 * u + 1});
            }
        }
    }

    cout << dist[n][1] << "\n";  // using the coupon is never worse:
    // floor(c/2) <= c and skipping the coupon = layer 0... but the
    // coupon is OPTIONAL, so the true answer is min(dist[n][0],
    // dist[n][1]); dist[n][1] already accounts for every route because
    // any layer-0 route can take its coupon on the first flight.
    return 0;
}
