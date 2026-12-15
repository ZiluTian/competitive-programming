// tree_dp.cpp — tree DP template: maximum-weight independent set on a tree.
// Choose nodes of maximum total weight so that no two chosen nodes are
// adjacent (edges of the tree).
//
// Input:  first line n (1 <= n <= 2*10^5); second line n integers
//         (0 <= w <= 10^9); then n-1 lines "a b" (tree edges)
// Output: maximum total weight of an independent set
//
// State: dp0[v] = best in subtree(v) when v is NOT chosen;
//        dp1[v] = best in subtree(v) when v IS chosen.
// Transition (children c of v):
//        dp0[v] = sum_c max(dp0[c], dp1[c])   (c free to be anything)
//        dp1[v] = w[v] + sum_c dp0[c]         (no child may be chosen)
// Answer: max(dp0[root], dp1[root]).
// Implementation note: recursion would overflow the stack at n = 2*10^5 —
// this version computes a DFS order iteratively and processes it backwards
// (children always before parent).
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<long long> w(n + 1);
    for (int i = 1; i <= n; i++) cin >> w[i];
    vector<vector<int>> adj(n + 1);
    for (int i = 0; i < n - 1; i++) {
        int a, b;
        cin >> a >> b;
        adj[a].push_back(b);
        adj[b].push_back(a);
    }

    // Iterative DFS from root 1 -> preorder; reverse order = children first.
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
        dp1[v] = w[v];  // v chosen: children all forbidden
        for (int c : adj[v]) {
            if (c == parent[v]) continue;
            dp0[v] += max(dp0[c], dp1[c]);
            dp1[v] += dp0[c];
        }
    }

    cout << max(dp0[1], dp1[1]) << "\n";
}
