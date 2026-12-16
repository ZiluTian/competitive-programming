// P14.7 — CSES 1196 "Flight Routes" (Chapter 14, §14.6.1).
// https://cses.fi/problemset/task/1196
//
// k-shortest WALKS (cities may repeat) — the k-shortest-path problem
// is not what this is.  The standard "keep the k best distances per
// vertex" pruning is WRONG here because a walk may revisit, but the
// fix is the same shape: run Dijkstra's heap, and expand each vertex
// at most k times instead of once.  Every pop of the heap is one walk
// arrival; the first k pops of city n are the k cheapest routes.
// Why the bound is safe: if the k-th cheapest route's prefix to some
// intermediate vertex v were NOT among the k best walks to v, those k
// better walks, extended by the same suffix, would already produce k
// routes at least as cheap — so the k best arrivals at every vertex
// suffice.  Equal-price routes count individually (the example has
// two routes priced 4), so no de-duplication by price.
//
// Input:  n m k; then m lines "a b c"
// Output: the k cheapest route prices, sorted, one line
#include <iostream>
#include <vector>
#include <queue>
#include <algorithm>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m, k;
    if (!(cin >> n >> m >> k)) return 0;
    vector<vector<pair<int, long long>>> g(n + 1);
    for (int i = 0; i < m; i++) {
        int a, b;
        long long c;
        cin >> a >> b >> c;
        g[a].push_back({b, c});
    }

    priority_queue<pair<long long, int>,
                   vector<pair<long long, int>>,
                   greater<pair<long long, int>>>
        pq;
    vector<int> expanded(n + 1, 0);
    vector<long long> found;
    found.reserve(k);
    pq.push({0, 1});
    while (!pq.empty() && (int)found.size() < k) {
        auto [d, v] = pq.top();
        pq.pop();
        if (expanded[v] >= k) continue;  // this vertex is done
        expanded[v]++;
        if (v == n) found.push_back(d);
        // n IS expanded too: a route may pass through n and come
        // back (walks may revisit cities), so arrivals at n are both
        // recorded AND extended.
        for (auto [u, c] : g[v]) pq.push({d + c, u});
    }

    sort(found.begin(), found.end());
    for (int i = 0; i < k; i++)
        cout << found[i] << (i + 1 == k ? "\n" : " ");
    return 0;
}
