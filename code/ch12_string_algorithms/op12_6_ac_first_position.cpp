// OP 12.6 — First occurrence of each pattern: Aho-Corasick + suffix-link
// subtree minimum (Chapter 12, §12.6.2).
//
// Original problem (the "first position" face of the CSES 2102/2103/
// 2104 family).  Text + k patterns: for each pattern, the 1-based
// position of its FIRST occurrence in the text, or -1.
//
// Method: same automaton as P12.6, different aggregation.  Pattern p
// occurs at text position i iff the scan state u_i has p's terminal on
// its suffix-link path — i.e. u_i lies in p's subtree in the suffix-link
// tree.  So the first occurrence is the MINIMUM visit position over
// that subtree: propagate minima upward along links in reverse BFS
// order (P12.6 propagates a boolean, ref_aho_corasick propagates sums —
// one tree, three aggregates, same traversal).
//
// Input:  line 1 = text; line 2 = k; then k pattern lines (a-z).
// Output: k lines — first 1-based position or -1, in input order.
#include <array>
#include <cstdint>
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

    vector<array<int, 26>> nxt{{}};
    nxt[0].fill(-1);
    vector<int> link{0};

    auto add_node = [&]() {
        nxt.push_back(array<int, 26>());
        nxt.back().fill(-1);
        link.push_back(0);
        return (int)nxt.size() - 1;
    };

    vector<int> term(k);
    vector<int> plen(k);
    for (int i = 0; i < k; i++) {
        string p;
        cin >> p;
        plen[i] = (int)p.size();
        int v = 0;
        for (char c : p) {
            int x = c - 'a';
            if (nxt[v][x] < 0) nxt[v][x] = add_node();
            v = nxt[v][x];
        }
        term[i] = v;
    }

    // Root's missing edges point at the root (state 0) — otherwise
    // link[v] = nxt[link[u]][c] can store -1 and the scan reads OOB.
    for (int c = 0; c < 26; c++) {
        if (nxt[0][c] < 0) nxt[0][c] = 0;
    }
    vector<int> order;
    {
        queue<int> q;
        for (int c = 0; c < 26; c++) {
            int v = nxt[0][c];
            if (v > 0) { link[v] = 0; q.push(v); }  // skip root self-loops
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

    // Scan, recording the FIRST position each state is reached.
    // NOTE: this is the position where a match ENDING here finishes
    // (1-based).  The answer needs the START position; since every
    // occurrence of a pattern has the same length, the minimal end
    // corresponds to the minimal start: start = end - |p| + 1.
    const int INF = INT32_MAX;
    vector<int> best(nxt.size(), INF);
    int v = 0;
    for (int i = 0; i < (int)text.size(); i++) {
        v = nxt[v][text[i] - 'a'];
        if (best[v] == INF) best[v] = i + 1;  // 1-based END position
    }

    // Propagate minima up the suffix-link tree (reverse BFS order).
    for (int i = (int)order.size() - 1; i >= 0; i--) {
        int u = order[i];
        if (best[link[u]] > best[u]) best[link[u]] = best[u];
    }

    for (int i = 0; i < k; i++) {
        cout << (best[term[i]] == INF ? -1 : best[term[i]] - plen[i] + 1)
             << "\n";
    }
    return 0;
}