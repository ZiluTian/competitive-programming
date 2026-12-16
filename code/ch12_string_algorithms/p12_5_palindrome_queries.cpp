// P12.5 — CSES 2420 "Palindrome Queries" (Chapter 12, §12.2).
// https://cses.fi/problemset/task/2420
//
// Dynamic palindrome substring queries: point character updates, and
// "is s[a..b] a palindrome?" queries.  A substring is a palindrome iff
// its hash equals the hash of its reverse.  Two segment trees over
// (hash, length) pairs — one over s, one over the reversed string —
// give both hashes in O(log n) per query, so a query is ONE comparison:
//   hash(s[a..b])        from tree A over [a-1, b-1]
//   hash(reverse s[a..b]) = hash of tree B (built over reversed s)
//                           over [n-b, n-a]
//
// Modulus: the 61-bit Mersenne prime 2^61 - 1 with __int128 multiply —
// collision-safe by a wide margin for these bounds (§12.2.3).  The base
// is FIXED here for reproducible fixtures; in adversarial settings seed
// it randomly per run and/or double-hash (the chapter's safety ladder).
//
// This is the first appearance of a segment tree in the book — a
// Chapter 13 tool used early, because the problem demands it.  The
// tree here is the simplest possible form: point update, range query,
// non-commutative merge (hash of a concatenation).
//
// Input:  line 1 = n m; line 2 = string; then m lines "1 k x" (set
//         position k to x) or "2 a b" (query palindrome s[a..b]).
// Output: YES/NO per query, in order.
#include <array>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

typedef unsigned long long ull;
const ull MOD = (1ULL << 61) - 1;  // Mersenne prime
const ull BASE = 131;              // fixed for reproducibility (§12.2.3)

ull mulmod(ull a, ull b) {
    __uint128_t c = (__uint128_t)a * b;
    ull r = (ull)(c >> 61) + (ull)(c & MOD);
    if (r >= MOD) r -= MOD;
    return r;
}

ull addmod(ull a, ull b) {
    ull r = a + b;
    if (r >= MOD) r -= MOD;
    return r;
}

struct Node {
    ull h;    // hash of the segment
    int len;  // segment length
};

// Segment tree over values val[0..n-1] (single characters as digits).
struct HashTree {
    int n;
    vector<Node> tree;
    vector<ull> pw;

    HashTree(const vector<int>& val) : n((int)val.size()) {
        pw.assign(n + 1, 1);
        for (int i = 1; i <= n; i++) pw[i] = mulmod(pw[i - 1], BASE);
        tree.assign(4 * n, Node{0, 0});
        build(val, 1, 0, n - 1);  // 1-based root: children of v are 2v, 2v+1
    }

    static Node merge(const Node& a, const Node& b, const vector<ull>& pw) {
        // hash(a ++ b) = hash(a) * BASE^len(b) + hash(b)
        return Node{addmod(mulmod(a.h, pw[b.len]), b.h), a.len + b.len};
    }

    void build(const vector<int>& val, int v, int lo, int hi) {
        if (lo == hi) { tree[v] = Node{(ull)val[lo], 1}; return; }
        int mid = (lo + hi) / 2;
        build(val, 2 * v, lo, mid);
        build(val, 2 * v + 1, mid + 1, hi);
        tree[v] = merge(tree[2 * v], tree[2 * v + 1], pw);
    }

    void update(int pos, int val, int v, int lo, int hi) {
        if (lo == hi) { tree[v] = Node{(ull)val, 1}; return; }
        int mid = (lo + hi) / 2;
        if (pos <= mid) update(pos, val, 2 * v, lo, mid);
        else update(pos, val, 2 * v + 1, mid + 1, hi);
        tree[v] = merge(tree[2 * v], tree[2 * v + 1], pw);
    }

    void update(int pos, int val) { update(pos, val, 1, 0, n - 1); }

    // Hash of val[lo..hi] in order.
    Node query(int lo, int hi) { return query(lo, hi, 1, 0, n - 1); }

    Node query(int lo, int hi, int v, int tl, int tr) {
        if (lo == tl && hi == tr) return tree[v];
        int mid = (tl + tr) / 2;
        if (hi <= mid) return query(lo, hi, 2 * v, tl, mid);
        if (lo > mid) return query(lo, hi, 2 * v + 1, mid + 1, tr);
        Node left = query(lo, mid, 2 * v, tl, mid);
        Node right = query(mid + 1, hi, 2 * v + 1, mid + 1, tr);
        return merge(left, right, pw);
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    string s;
    if (!(cin >> n >> m >> s)) return 0;

    vector<int> fwd(n), rev(n);
    for (int i = 0; i < n; i++) {
        fwd[i] = (int)(unsigned char)s[i];
        rev[i] = (int)(unsigned char)s[n - 1 - i];
    }
    HashTree tf(fwd), tr(rev);

    for (int q = 0; q < m; q++) {
        int type;
        cin >> type;
        if (type == 1) {
            int k;
            char x;
            cin >> k >> x;
            tf.update(k - 1, (int)(unsigned char)x);
            tr.update(n - k, (int)(unsigned char)x);  // mirrored position
        } else {
            int a, b;
            cin >> a >> b;
            Node f = tf.query(a - 1, b - 1);       // hash(s[a..b])
            Node r = tr.query(n - b, n - a);       // hash(reverse of s[a..b])
            cout << (f.h == r.h ? "YES" : "NO") << "\n";
        }
    }
    return 0;
}