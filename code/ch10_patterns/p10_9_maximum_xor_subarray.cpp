// CSES 1655 "Maximum Xor Subarray" — https://cses.fi/problemset/task/1655
//
// Maximum XOR of any contiguous subarray.  n <= 2*10^5, 0 <= x_i <= 10^9.
//
// Pattern (prefix Xor + binary trie): subarray xor (i..j) = P[j] ^ P[i-1]
// where P is the prefix-xor array (P[0] = 0).  So the answer is the
// maximum XOR over all pairs of prefix values with the earlier index
// first — but XOR is symmetric, so it is just "max xor pair among
// P[0..n]".  Sweep j, and for each P[j] query a binary trie holding
// P[0..j-1] for the value maximizing P[j] ^ (trie value): walk the trie
// from the top bit, always preferring the opposite bit (which sets that
// result bit to 1).  Then insert P[j].  O(n log(max)).  The trie is the
// reference implementation ref_binary_trie.cpp.
#include <array>
#include <iostream>
#include <vector>

using namespace std;

struct Trie {
    // each node: child[2]; -1 = absent.  30 bits is enough for values < 2^30.
    static const int BITS = 30;
    vector<array<int, 2>> ch;
    Trie() { ch.push_back({-1, -1}); }
    void insert(int v) {
        int cur = 0;
        for (int b = BITS - 1; b >= 0; --b) {
            int bit = (v >> b) & 1;
            if (ch[cur][bit] == -1) {
                ch.push_back({-1, -1});
                ch[cur][bit] = (int)ch.size() - 1;
            }
            cur = ch[cur][bit];
        }
    }
    // maximum v ^ (any inserted value), or 0 if none inserted yet
    int query_max_xor(int v) const {
        int cur = 0, result = 0;
        for (int b = BITS - 1; b >= 0; --b) {
            int bit = (v >> b) & 1;
            int want = bit ^ 1;              // prefer the opposite bit
            if (ch[cur][want] != -1) {
                result |= 1 << b;
                cur = ch[cur][want];
            } else {
                cur = ch[cur][bit];
            }
        }
        return result;
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    Trie trie;
    trie.insert(0);                  // P[0] = 0 (empty prefix)
    long long pref = 0, best = 0;
    for (int i = 0; i < n; ++i) {
        long long x;
        cin >> x;
        pref ^= x;
        best = max(best, (long long)trie.query_max_xor((int)pref));
        trie.insert((int)pref);
    }
    cout << best << '\n';
    return 0;
}