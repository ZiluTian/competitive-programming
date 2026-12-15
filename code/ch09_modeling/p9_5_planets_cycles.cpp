// CSES 1751 "Planets Cycles" — https://cses.fi/problemset/task/1751
//
// n planets, planet i teleports to t_i (possibly itself).  Starting at s,
// how many teleportations until a planet repeats?  n <= 2*10^5, so an
// O(n) walk per start (O(n^2)) is out.
//
// Modeling move (the graph is the array): this functional graph is a
// forest of "rho" shapes — each weakly connected component is a cycle
// with trees hanging off it.  Walking from s, the path either (a) re-
// enters the current walk: everything from the re-entered node onward
// is the cycle, and (b) hits an already-finished node: its answer is
// known, and every node on the current walk inherits answer + distance.
// One iterative walk per component, each node finalized once: O(n).
#include <iostream>
#include <vector>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<int> t(n);
    for (int i = 0; i < n; ++i) {
        cin >> t[i];
        --t[i];  // 0-based destinations
    }

    vector<int> ans(n, 0), state(n, 0), pos(n, -1);
    // state: 0 = untouched, 1 = on the current walk, 2 = finalized
    vector<int> path;

    for (int s = 0; s < n; ++s) {
        if (state[s]) continue;
        path.clear();
        int u = s;
        while (state[u] == 0) {
            state[u] = 1;
            pos[u] = (int)path.size();
            path.push_back(u);
            u = t[u];
        }
        int cycle_len;
        if (state[u] == 1) {
            // u is on the current walk: path[pos[u] .. end] is the cycle.
            cycle_len = (int)path.size() - pos[u];
            for (int i = (int)pos[u]; i < (int)path.size(); ++i)
                ans[path[i]] = cycle_len;
            for (int i = 0; i < (int)pos[u]; ++i)
                ans[path[i]] = cycle_len + (pos[u] - i);
        } else {
            // u was finalized earlier: every walk node inherits from it.
            int tail = (int)path.size();
            for (int i = 0; i < tail; ++i)
                ans[path[i]] = ans[u] + (tail - i);
        }
        for (int v : path) state[v] = 2;
    }

    for (int i = 0; i < n; ++i)
        cout << ans[i] << " \n"[i == n - 1];
    return 0;
}