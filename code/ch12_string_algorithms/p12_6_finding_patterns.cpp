// P12.6 — CSES 2102 "Finding Patterns" (Chapter 12, §12.6).
// https://cses.fi/problemset/task/2102
//
// For each of k patterns, does it occur in the text?  Aho-Corasick:
// one trie over all patterns, suffix links = the failure-function
// fallback generalized to many patterns, one scan of the text.
//
// Occurrence test: pattern p occurs iff its terminal node's subtree in
// the suffix-link tree contains a node where the text scan stopped.
// Propagate "some visited node lies in my subtree" upward along links
// in reverse BFS order (children before parents), then every pattern
// reads its answer off its terminal node.  O(n + total pattern length).
//
// Input:  line 1 = text; line 2 = k; then k pattern lines (a-z).
// Output: k lines — YES / NO in input order.
#include <array>
#include <iostream>
#include <queue>
#include <string>
#include <vector>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string text;
    int k;
    if (!(cin >> text >> k)) return 0;

    // Trie over all patterns.
    vector<array<int, 26>> nxt{{}};
    nxt[0].fill(-1);
    vector<int> link{0};
    vector<char> visited{0};

    auto add_node = [&]() {
        nxt.push_back(array<int, 26>());
        nxt.back().fill(-1);
        link.push_back(0);
        visited.push_back(0);
        return (int)nxt.size() - 1;
    };

    vector<int> term(k);
    for (int i = 0; i < k; i++) {
        string p;
        cin >> p;
        int v = 0;
        for (char c : p) {
            int x = c - 'a';
            if (nxt[v][x] < 0) nxt[v][x] = add_node();
            v = nxt[v][x];
        }
        term[i] = v;
    }

    // Build: BFS, missing edges become automaton edges, links set.
    // Root's missing edges point at the root itself (state 0) — WITHOUT
    // this, nxt[link[u]][c] below can read -1 and propagate it into a
    // link, and the scan would follow a -1 edge out of bounds.
    for (int c = 0; c < 26; c++) {
        if (nxt[0][c] < 0) nxt[0][c] = 0;
    }
    vector<int> order;  // BFS order = link-tree topological order
    {
        queue<int> q;
        for (int c = 0; c < 26; c++) {
            int v = nxt[0][c];
            if (v >= 0 && v != 0) { link[v] = 0; q.push(v); }
        }
        while (!q.empty()) {
            int u = q.front();
            q.pop();
            order.push_back(u);
            for (int c = 0; c < 26; c++) {
                int v = nxt[u][c];
                if (v < 0) {
                    nxt[u][c] = nxt[link[u]][c];
                } else {
                    link[v] = nxt[link[u]][c];
                    q.push(v);
                }
            }
        }
    }

    // One scan of the text.
    int v = 0;
    for (char c : text) {
        v = nxt[v][c - 'a'];
        visited[v] = 1;
    }

    // Subtree propagation along suffix links (reverse BFS order).
    vector<char> hit(nxt.size(), 0);
    for (int i = (int)order.size() - 1; i >= 0; i--) {
        int u = order[i];
        hit[u] |= visited[u];
        hit[link[u]] |= hit[u];
    }

    for (int i = 0; i < k; i++) {
        cout << (hit[term[i]] ? "YES" : "NO") << "\n";
    }
    return 0;
}