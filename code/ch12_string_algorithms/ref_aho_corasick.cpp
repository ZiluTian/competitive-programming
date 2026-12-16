// Reference component: Aho-Corasick (Chapter 12, §12.6).
//
// Aho-Corasick runs KMP on a trie.  The trie holds all k patterns;
// suffix links point from each node to the node representing its
// longest proper suffix that is also a trie prefix — exactly the
// failure-function fallback, generalized from "one pattern's prefixes"
// to "many patterns' prefixes".  Building the automaton (BFS over the
// trie, replacing missing edges with link-target edges) makes the text
// scan O(n + total pattern length), and every occurrence of every
// pattern is found in one pass.
//
// Counting occurrences: when the scan is at node v after consuming a
// text character, every pattern whose terminal node t lies on v's
// suffix-link path ends here.  So a pattern's total count is the sum
// of visit counts over its subtree in the suffix-link tree — computed
// by one reverse-BFS pass (children before parents).
//
// Driver: line 1 = text, line 2 = k, then k pattern lines (a-z).
// Output: k lines — the number of (overlapping) occurrences of each
// pattern in the text, in input order.
#include <array>
#include <iostream>
#include <queue>
#include <string>
#include <vector>
using namespace std;

struct AhoCorasick {
    vector<array<int, 26>> nxt{{}};  // goto table after build()
    vector<int> link{0};             // suffix links
    vector<long long> visits{0};     // text positions ending at each node
    vector<int> order;               // build()'s BFS order = link-tree
                                     // topological order (links before nodes)

    AhoCorasick() { nxt[0].fill(-1); }

    int add(const string& w) {
        int v = 0;
        for (char c : w) {
            int x = c - 'a';
            if (nxt[v][x] < 0) {
                nxt.push_back(array<int, 26>());
                nxt.back().fill(-1);
                link.push_back(0);
                visits.push_back(0);
                nxt[v][x] = (int)nxt.size() - 1;
            }
            v = nxt[v][x];
        }
        return v;  // terminal node of w
    }

    // BFS: fix missing edges to link-targets and set suffix links.
    // The root's missing edges point at the root (state 0): without
    // this, link[v] = nxt[link[u]][c] can store -1 (when link[u] is
    // the root and c is unused), and the scan / BFS would then read
    // nxt[-1] out of bounds.
    void build() {
        for (int c = 0; c < 26; c++) {
            if (nxt[0][c] < 0) nxt[0][c] = 0;
        }
        queue<int> q;
        for (int c = 0; c < 26; c++) {
            int v = nxt[0][c];
            if (v > 0) { link[v] = 0; q.push(v); }  // v != 0: skip root self-loops
        }
        while (!q.empty()) {
            int u = q.front();
            q.pop();
            order.push_back(u);
            for (int c = 0; c < 26; c++) {
                int v = nxt[u][c];
                if (v < 0) {
                    nxt[u][c] = nxt[link[u]][c];  // automaton edge
                } else {
                    link[v] = nxt[link[u]][c];
                    q.push(v);
                }
            }
        }
    }

    // Scan the text; returns per-node visit counts (in `visits`).
    void run(const string& text) {
        int v = 0;
        for (char c : text) {
            v = nxt[v][c - 'a'];
            visits[v]++;
        }
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string text;
    int k;
    if (!(cin >> text >> k)) return 0;

    AhoCorasick ac;
    vector<int> term(k);
    for (int i = 0; i < k; i++) {
        string p;
        cin >> p;
        term[i] = ac.add(p);
    }
    ac.build();
    ac.run(text);

    // Aggregate visits along suffix links: reverse BFS order processes
    // every node after all of its link-children.  (Node IDS are not a
    // valid order — a suffix link can point to a node created later,
    // e.g. insert "ab" then "b": link["ab"] is node "b", id 3 > 2.
    // The BFS order from build() is the link tree's topological order,
    // because link[v] is always strictly shallower than v.)
    for (int i = (int)ac.order.size() - 1; i >= 0; i--) {
        int v = ac.order[i];
        ac.visits[ac.link[v]] += ac.visits[v];
    }
    for (int i = 0; i < k; i++) {
        cout << ac.visits[term[i]] << "\n";
    }
    return 0;
}