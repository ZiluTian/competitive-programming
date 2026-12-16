// OP 12.3 — Trie prefix counts (Chapter 12, §12.5.2).
//
// Original problem.  A dictionary of n distinct words, then q queries:
// how many dictionary words have the query as a prefix?
//
// Method: the reference trie component (ref_trie.cpp) — one pass of
// insertion maintaining pass[v] (words through v), then each query is
// a walk of O(|q|) ending at pass[v].  Total O(sum |w| + sum |q|).
//
// Input:  line 1 = n; then n lines (the words); then a line with q;
//         then q lines (the queries).
// Output: q lines — one count per query.
#include <array>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

struct Trie {
    vector<array<int, 26>> nxt{{}};
    vector<int> pass{0};

    Trie() { nxt[0].fill(-1); }

    int add_node() {
        nxt.push_back(array<int, 26>());
        nxt.back().fill(-1);
        pass.push_back(0);
        return (int)nxt.size() - 1;
    }

    void insert(const string& w) {
        int v = 0;
        pass[v]++;
        for (char c : w) {
            int x = c - 'a';
            if (nxt[v][x] < 0) nxt[v][x] = add_node();
            v = nxt[v][x];
            pass[v]++;
        }
    }

    int count_prefix(const string& q) const {
        int v = 0;
        for (char c : q) {
            int x = c - 'a';
            if (nxt[v][x] < 0) return 0;
            v = nxt[v][x];
        }
        return pass[v];
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    Trie trie;
    for (int i = 0; i < n; i++) {
        string w;
        cin >> w;
        trie.insert(w);
    }
    int q;
    cin >> q;
    for (int i = 0; i < q; i++) {
        string query;
        cin >> query;
        cout << trie.count_prefix(query) << "\n";
    }
    return 0;
}