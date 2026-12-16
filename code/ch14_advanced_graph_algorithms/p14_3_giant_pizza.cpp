// P14.3 — CSES 1684 "Giant Pizza" (Chapter 14, §14.2.1).
// https://cses.fi/problemset/task/1684
//
// 2-SAT in its natural habitat.  Each family member contributes a
// clause (l1 OR l2) over topping literals; the classic reduction turns
// every clause into two IMPLICATION edges (¬l1 → l2, ¬l2 → l1) on a
// graph with 2m vertices (two per topping: "false" and "true").  The
// formula is satisfiable iff no topping's two literals share an SCC —
// and when it is, Kosaraju's discovery order (a topological order of
// the condensation) reads off the assignment directly:
//
//     x = true  iff  comp[true-literal] comes LATER than comp[false-literal]
//
// (derived in §14.2.1: a clause violated by the rule forces a cycle
// in component order — contradiction).  The judge accepts ANY valid
// assignment; tests/p14_3_giant_pizza.check.py verifies every wish
// against the input, and brute-forces 2^m assignments on small
// instances to confirm IMPOSSIBLE exactly when nothing works.
//
// Input:  n m; then n lines, each two wishes "+ x" or "- x"
// Output: m symbols "+" / "-" (space-separated) — any valid choice —
//         or the single word IMPOSSIBLE
#include <iostream>
#include <vector>
#include <cstring>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    if (!(cin >> n >> m)) return 0;

    // literal nodes (0-based): false(x) = 2*(x-1), true(x) = 2*(x-1)+1.
    // Negation is xor 1.  Clause (l1 OR l2) -> edges ¬l1 → l2, ¬l2 → l1.
    int N = 2 * m;
    vector<vector<int>> g(N), gr(N);
    for (int i = 0; i < n; i++) {
        char s1[8], s2[8];
        int x1, x2;
        cin >> s1 >> x1 >> s2 >> x2;
        int l1 = (s1[0] == '+') ? 2 * (x1 - 1) + 1 : 2 * (x1 - 1);
        int l2 = (s2[0] == '+') ? 2 * (x2 - 1) + 1 : 2 * (x2 - 1);
        g[l1 ^ 1].push_back(l2);
        g[l2 ^ 1].push_back(l1);
        gr[l2].push_back(l1 ^ 1);
        gr[l1].push_back(l2 ^ 1);
    }

    // Kosaraju, iterative on both passes (N = 2*10^5 admits chains).
    vector<char> vis(N, 0);
    vector<int> it(N, 0), order, stk;
    order.reserve(N);
    for (int s = 0; s < N; s++) {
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
    vector<int> comp(N, 0);
    vis.assign(N, 0);
    int k = 0;
    for (int i = N - 1; i >= 0; i--) {
        int s = order[i];
        if (vis[s]) continue;
        k++;
        vis[s] = 1;
        stk.clear();
        stk.push_back(s);
        while (!stk.empty()) {
            int v = stk.back();
            stk.pop_back();
            comp[v] = k;
            for (int u : gr[v])
                if (!vis[u]) { vis[u] = 1; stk.push_back(u); }
        }
    }

    // satisfiability: a variable whose two literals share an SCC is
    // forced to be both true and false.
    for (int x = 1; x <= m; x++)
        if (comp[2 * (x - 1)] == comp[2 * (x - 1) + 1]) {
            cout << "IMPOSSIBLE\n";
            return 0;
        }

    // assignment: true iff the true-literal's component is LATER in
    // Kosaraju order (= topological order of the condensation).
    for (int x = 1; x <= m; x++) {
        bool t = comp[2 * (x - 1) + 1] > comp[2 * (x - 1)];
        cout << (t ? "+" : "-");
        cout << (x == m ? "\n" : " ");
    }
    return 0;
}