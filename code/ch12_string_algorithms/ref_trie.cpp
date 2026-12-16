// Reference component: the trie (Chapter 12, §12.5).
//
// A trie stores a set of words as a tree of character prefixes.  Two
// counters per node make prefix queries O(|q|) after O(total length)
// of building:
//   pass[v]  = how many inserted words pass through v (the prefix count)
//   end[v]   = how many inserted words END at v (exact-word count)
// "How many stored words start with q?" is pass[last node of q], or 0
// if the walk dies.
//
// Contrast with Chapter 10 §10.6's binary trie: same tree idea over
// bits instead of characters — but there the walk chooses bits by an
// objective (maximize XOR); here the walk is dictated by the query word.
//
// Driver: first integer n, then n space-separated words to insert,
// then any number of query words (whitespace-separated).
// Output: for each query, the number of inserted words having it as a
// prefix, one per line.
#include <iostream>
#include <array>
#include <string>
#include <vector>
using namespace std;

struct Trie {
    vector<array<int, 26>> nxt;  // child table; -1 = no child
    vector<int> pass, end;       // words through v / words ending at v

    Trie() { newNode(); }

    int newNode() {
        nxt.push_back(array<int, 26>());
        nxt.back().fill(-1);
        pass.push_back(0);
        end.push_back(0);
        return (int)nxt.size() - 1;
    }

    void insert(const string& w) {
        int v = 0;
        pass[v]++;
        for (char c : w) {
            int x = c - 'a';
            if (nxt[v][x] < 0) {
                nxt[v][x] = newNode();
            }
            v = nxt[v][x];
            pass[v]++;
        }
        end[v]++;
    }

    // Number of inserted words with q as a prefix.
    int count_prefix(const string& q) const {
        int v = 0;
        for (char c : q) {
            int x = c - 'a';
            if (x < 0 || x >= 26 || nxt[v][x] < 0) return 0;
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
    string q;
    while (cin >> q) {
        cout << trie.count_prefix(q) << "\n";
    }
    return 0;
}