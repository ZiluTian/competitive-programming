// OP 12.2 — Word-break existence: trie walk + DP (Chapter 12, §12.5.3).
//
// Original problem.  Can string s be split into a sequence of
// dictionary words?  (Words may be reused; every character must be
// covered.)
//
// Method: dp[i] = "s[0..i) can be built".  From every reachable j,
// walk the TRIE forward consuming s[j], s[j+1], ...; whenever the walk
// lands on a node where a word ends, mark dp one further.  O(n * L)
// with L the longest word — no hashing, no O(n^2) membership tests.
// Contrast with P12.7 (CSES 1731), which COUNTS the breakups with a
// hash-set membership engine: same DP skeleton, two membership
// engines, and the trie walk is the one that scales to long words.
//
// Input:  line 1 = s; line 2 = w (number of words); then w lines.
// Output: YES or NO.
#include <array>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string s;
    int w;
    if (!(cin >> s >> w)) return 0;
    int n = (int)s.size();

    // Trie with end-marks.
    vector<array<int, 26>> nxt{{}};
    nxt[0].fill(-1);
    vector<char> is_end{0};
    auto add_node = [&]() {
        nxt.push_back(array<int, 26>());
        nxt.back().fill(-1);
        is_end.push_back(0);
        return (int)nxt.size() - 1;
    };
    for (int i = 0; i < w; i++) {
        string word;
        cin >> word;
        int v = 0;
        for (char c : word) {
            int x = c - 'a';
            if (nxt[v][x] < 0) nxt[v][x] = add_node();
            v = nxt[v][x];
        }
        is_end[v] = 1;
    }

    vector<char> dp(n + 1, 0);
    dp[0] = 1;
    for (int j = 0; j < n; j++) {
        if (!dp[j]) continue;
        int v = 0;
        for (int i = j; i < n; i++) {
            int x = s[i] - 'a';
            if (nxt[v][x] < 0) break;  // no dictionary word continues here
            v = nxt[v][x];
            if (is_end[v]) dp[i + 1] = 1;
        }
    }
    cout << (dp[n] ? "YES" : "NO") << "\n";
    return 0;
}