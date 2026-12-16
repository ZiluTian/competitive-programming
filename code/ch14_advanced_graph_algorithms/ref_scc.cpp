// ref_scc — the canonical strongly-connected-components component (§14.1).
// The same object computed TWO ways: Kosaraju (two DFS passes, the
// easiest to reason about) and Tarjan (one DFS pass with a low-link
// stack).  Both are written with EXPLICIT stacks: a 10^5-node chain
// graph is 10^5 DFS frames deep and recursion overflows the default
// stack (§13.7's rule, now for arbitrary digraphs).  The two
// implementations cross-check each other on every run: same
// partition, whatever the input.
//
// Input:  n m; then m lines "a b" (directed edge a -> b)
// Output: line 1: the number of SCCs k
//         line 2: n labels — component ids assigned in order of the
//         SMALLEST member (node 1's component is 1, each next
//         unvisited node starts the next id).  Canonical numbering
//         makes fixtures exact-diffable; the real problems (§14.1.4)
//         accept ANY consistent labeling.
#include <iostream>
#include <vector>
#include <algorithm>
using namespace std;

// Canonicalize a labeling: component ids in order of first appearance
// when scanning vertices 1..n (= order of the smallest member).
static vector<int> canonicalize(int n, const vector<int>& comp) {
    vector<int> remap(n + 1, 0);
    int k = 0;
    for (int v = 1; v <= n; v++)
        if (!remap[comp[v]]) remap[comp[v]] = ++k;
    vector<int> out(n + 1);
    for (int v = 1; v <= n; v++) out[v] = remap[comp[v]];
    return out;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    if (!(cin >> n >> m)) return 0;
    vector<vector<int>> g(n + 1), gr(n + 1);
    for (int i = 0; i < m; i++) {
        int a, b;
        cin >> a >> b;
        g[a].push_back(b);
        gr[b].push_back(a);
    }

    // ---- Kosaraju: pass 1 = finish order on G; pass 2 = DFS on G^R
    // in reverse finish order.  Each pass-2 tree is one SCC, and the
    // discovery order is a topological order of the condensation
    // (§14.2.1 uses exactly this fact).
    vector<int> compK(n + 1, 0);
    {
        vector<char> vis(n + 1, 0);
        vector<int> it(n + 1, 0), order, stk;
        order.reserve(n);
        for (int s = 1; s <= n; s++) {
            if (vis[s]) continue;
            vis[s] = 1;
            stk.push_back(s);
            while (!stk.empty()) {
                int v = stk.back();
                if (it[v] < (int)g[v].size()) {
                    int u = g[v][it[v]++];
                    if (!vis[u]) { vis[u] = 1; stk.push_back(u); }
                } else {
                    order.push_back(v);
                    stk.pop_back();
                }
            }
        }
        vis.assign(n + 1, 0);
        int k = 0;
        for (int i = n - 1; i >= 0; i--) {
            int s = order[i];
            if (vis[s]) continue;
            k++;
            vis[s] = 1;
            stk.clear();
            stk.push_back(s);
            while (!stk.empty()) {
                int v = stk.back();
                stk.pop_back();
                compK[v] = k;
                for (int u : gr[v])
                    if (!vis[u]) { vis[u] = 1; stk.push_back(u); }
            }
        }
    }

    // ---- Tarjan: one DFS.  idx[v] = discovery time, low[v] = the
    // earliest vertex reachable from v's subtree through at most one
    // back/cross edge.  When low[v] == idx[v], v tops an SCC: pop it
    // (and everything above it on the stack) out.
    vector<int> compT(n + 1, 0);
    {
        vector<int> idx(n + 1, 0), low(n + 1, 0);
        vector<char> onstk(n + 1, 0);
        vector<int> it(n + 1, 0), stk;
        vector<pair<int, int>> call;  // frames: (vertex, next edge index)
        call.reserve(n);
        int timer = 0, k = 0;
        for (int s = 1; s <= n; s++) {
            if (idx[s]) continue;
            idx[s] = low[s] = ++timer;
            stk.push_back(s);
            onstk[s] = 1;
            call.push_back({s, 0});
            while (!call.empty()) {
                int v = call.back().first;
                if (call.back().second < (int)g[v].size()) {
                    int u = g[v][call.back().second++];
                    if (!idx[u]) {
                        idx[u] = low[u] = ++timer;
                        stk.push_back(u);
                        onstk[u] = 1;
                        call.push_back({u, 0});
                    } else if (onstk[u]) {
                        low[v] = min(low[v], idx[u]);
                    }
                } else {
                    call.pop_back();
                    if (low[v] == idx[v]) {
                        k++;
                        while (true) {
                            int w = stk.back();
                            stk.pop_back();
                            onstk[w] = 0;
                            compT[w] = k;
                            if (w == v) break;
                        }
                    }
                    if (!call.empty()) {
                        int p = call.back().first;
                        low[p] = min(low[p], low[v]);
                    }
                }
            }
        }
    }

    // ---- cross-check: the two algorithms must agree on the partition.
    // Compare CANONICAL labelings (renumbered by order of first
    // appearance): the algorithms discover components in different
    // orders, so raw labels must not be compared.
    if (canonicalize(n, compK) != canonicalize(n, compT)) {
        cerr << "INTERNAL ERROR: Kosaraju and Tarjan disagree\n";
        return 1;
    }

    vector<int> lab = canonicalize(n, compK);
    int k = 0;
    for (int v = 1; v <= n; v++) k = max(k, lab[v]);
    cout << k << "\n";
    for (int v = 1; v <= n; v++)
        cout << lab[v] << (v == n ? "\n" : " ");
    return 0;
}