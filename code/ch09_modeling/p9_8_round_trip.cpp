// CSES 1669 "Round Trip" — https://cses.fi/problemset/task/1669
//
// Undirected simple graph (n <= 10^5 cities, m <= 2*10^5 roads).  Find a
// round trip: start in a city, visit two or more other distinct cities,
// return to the start.  Output k then the k cities in order (the start
// city appears twice, first and last); "IMPOSSIBLE" if none exists.
//
// Modeling move (Case Study II — read what the graph is NOT): the route
// described is a cycle of length >= 3.  In a SIMPLE UNDIRECTED graph a
// 2-cycle cannot exist (no multi-edges, no self-loops), so "cycle of
// length >= 3" is just "any cycle" — the constraints did the filtering
// for us.  Any DFS back edge (u, v) with v an ancestor closes a cycle:
// the tree path v -> ... -> u plus the back edge.  Implemented
// iteratively: a 10^5-city corridor would blow a recursive DFS stack.
#include <iostream>
#include <vector>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    cin >> n >> m;
    vector<vector<pair<int, int>>> adj(n + 1);  // (neighbor, edge id)
    for (int e = 0; e < m; ++e) {
        int a, b;
        cin >> a >> b;
        adj[a].push_back({b, e});
        adj[b].push_back({a, e});
    }

    // 0 = untouched, 1 = on the current DFS stack, 2 = finished
    vector<char> state(n + 1, 0);
    vector<int> pos(n + 1, -1);  // index on the current DFS path
    vector<int> path;

    struct Frame {
        int v;
        size_t ei;  // next adjacency slot
        int pe;     // parent edge id (-1 at the root)
    };

    for (int s = 1; s <= n; ++s) {
        if (state[s]) continue;
        vector<Frame> st;
        st.push_back({s, 0, -1});
        state[s] = 1;
        pos[s] = (int)path.size();
        path.push_back(s);

        bool found = false;
        while (!st.empty() && !found) {
            Frame &f = st.back();
            if (f.ei < adj[f.v].size()) {
                auto [w, id] = adj[f.v][f.ei++];
                if ((int)id == f.pe) continue;  // the tree edge we came by
                if (state[w] == 1) {
                    // back edge f.v -> w closes a cycle: path[pos[w] .. end]
                    int lo = pos[w];
                    int k = (int)path.size() - lo + 1;  // + the repeated start
                    cout << k << '\n';
                    for (int i = lo; i < (int)path.size(); ++i)
                        cout << path[i] << ' ';
                    cout << path[lo] << '\n';
                    found = true;
                    break;
                }
                if (state[w] == 0) {
                    state[w] = 1;
                    pos[w] = (int)path.size();
                    path.push_back(w);
                    st.push_back({w, 0, (int)id});
                }
                // state[w] == 2: in an undirected DFS this edge would have
                // been seen from w's side as a back edge already — and any
                // cycle found there would have ended the search.
            } else {
                state[f.v] = 2;
                path.pop_back();
                st.pop_back();
            }
        }
        if (found) return 0;
    }

    cout << "IMPOSSIBLE\n";
    return 0;
}