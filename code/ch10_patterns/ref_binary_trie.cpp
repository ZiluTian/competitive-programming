// REFERENCE — Binary trie for max-XOR queries (Ch. 10 §10.6 template)
//
// A binary trie over the bits of a set of integers answers "which stored
// value maximizes XOR with query x?" in O(bits).  Walk from the top bit,
// always preferring the child whose bit is OPPOSITE to x's current bit (that
// child sets the result's bit to 1, which dominates all lower bits).
//
// Here the set is built once from n values, then q queries are answered.
// The same trie, fed prefix-xors instead of values, solves Maximum Xor
// Subarray (CSES 1655); the linear basis in OP 10.7 is the subset-XOR
// cousin.  30 bits covers values < 2^30 > 10^9.
#include <array>
#include <iostream>
#include <vector>

using namespace std;

struct Trie {
    static const int BITS = 30;
    vector<array<int, 2>> ch{{-1, -1}};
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
    int query_max_xor(int v) const {
        int cur = 0, result = 0;
        for (int b = BITS - 1; b >= 0; --b) {
            int bit = (v >> b) & 1;
            int want = bit ^ 1;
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
    for (int i = 0; i < n; ++i) {
        int v;
        cin >> v;
        trie.insert(v);
    }
    int q;
    cin >> q;
    string out;
    for (int i = 0; i < q; ++i) {
        int x;
        cin >> x;
        out += to_string(trie.query_max_xor(x));
        out += '\n';
    }
    cout << out;
    return 0;
}