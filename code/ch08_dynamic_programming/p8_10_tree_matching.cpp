// p8_10_tree_matching.cpp — CSES 1130 (Tree Matching).
// Maximum matching on a tree: most edges with no shared endpoints.
// https://cses.fi/problemset/task/1130  (Tree Algorithms section)
//
// Input:  n (1 <= n <= 2*10^5); then n-1 edges "a b"
// Output: maximum number of edges in a matching
//
// Tree DP: dp0[v] = max matching in subtree(v) with v unmatched;
//          dp1[v] = max matching in subtree(v) with v matched to a child.
// dp0[v] = sum_c max(dp0[c], dp1[c]).
// dp1[v] = max over child c of [1 + dp0[c] + sum_{c' != c} max(dp0[c'], dp1[c'])]
//        = dp0[v] + 1 + max_c (dp0[c] - max(dp0[c], dp1[c])).
// Matching v to child c forces c unmatched within its own subtree, but
// c's children may still match among themselves — that is dp0[c] + 1.
// Iterative DFS (n = 2*10^5 would overflow a recursive stack). O(n).
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<vector<int>> adj(n + 1);
    for (int i = 0; i < n - 1; i++) {
        int a, b;
        cin >> a >> b;
        adj[a].push_back(b);
        adj[b].push_back(a);
    }

    vector<int> order;
    order.reserve(n);
    vector<int> parent(n + 1, 0);
    vector<char> vis(n + 1, 0);
    vector<int> stk{1};
    vis[1] = 1;
    while (!stk.empty()) {
        int v = stk.back();
        stk.pop_back();
        order.push_back(v);
        for (int u : adj[v]) {
            if (!vis[u]) {
                vis[u] = 1;
                parent[u] = v;
                stk.push_back(u);
            }
        }
    }

    vector<long long> dp0(n + 1, 0), dp1(n + 1, 0);
    for (int i = n - 1; i >= 0; i--) {
        int v = order[i];
        long long base = 0;          // sum_c max(dp0[c], dp1[c]) = dp0[v]
        long long bestSwing = LLONG_MIN;  // max_c (dp0[c] - max(dp0[c], dp1[c]))
        bool hasChild = false;
        for (int c : adj[v]) {
            if (c == parent[v]) continue;
            hasChild = true;
            long long best = max(dp0[c], dp1[c]);
            base += best;
            bestSwing = max(bestSwing, dp0[c] - best);
        }
        dp0[v] = base;
        dp1[v] = hasChild ? base + 1 + bestSwing : -1;  // -1 = v unmatched-able
    }

    cout << max(dp0[1], dp1[1]) << "\n";
}
