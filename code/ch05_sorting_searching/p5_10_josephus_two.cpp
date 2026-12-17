// P5.10 — CSES 2163 "Josephus Problem II" (https://cses.fi/problemset/task/2163)
// n children (1..n) in a circle; repeatedly skip k children and remove one.
// Print the removal order.  n <= 2*10^5, 0 <= k <= 10^9.
// Example: n=7, k=2 -> 3 6 2 7 5 1 4.
//
// THE chapter's climax — §5.3's predicate search, lifted onto a tree:
// binary search is NOT about arrays.  The
// state is a dynamic set of alive children, and every step asks one
// monotone-predicate question — "which child is the t-th ALIVE one?" — whose
// answer is found by BINARY LIFTING on a Fenwick tree of alive flags
// (Chapter 6 §6.5 introduces the tree; Chapter 13 §13.6 runs it over ranks;
// here it answers order-statistic queries).
//
// The index recurrence, derived (not memorized): let i be the 0-based index
// of the child just removed among the m alive children.  The child after it
// now sits at index i (the removed one is gone).  Skipping k alive children
// from there and removing the next one lands at 0-based index
//     (i + k) mod (m - 1)
// in the (m-1)-sized list.  The first removal is at index k mod n.  Check
// against the example: n=7, k=2: i0 = 2 -> child 3; (2+2) mod 6 = 4 ->
// child 6; (4+2) mod 5 = 1 -> child 2; (1+2) mod 4 = 3 -> child 7;
// (3+2) mod 3 = 2 -> child 5; (2+2) mod 2 = 0 -> child 1; then 4. ✓
// k = 0 degenerates to removing the current first alive child each step
// (order 1, 2, ..., n) — the recurrence handles it with no special case.
//
// Input:  n k.
// Output: n integers — the removal order (space-separated).
#include <bits/stdc++.h>
using namespace std;

struct Fenwick {
    int n;
    vector<int> t;
    Fenwick(int n) : n(n), t(n + 1, 0) {}
    void build_all_ones() {  // every position alive
        for (int i = 1; i <= n; ++i) t[i] = i & -i;
    }
    void add(int i, int v) { for (; i <= n; i += i & -i) t[i] += v; }
    // Smallest position p with prefix_sum(p) >= target, by binary lifting
    // down the tree's spans — O(log n), no scan.
    int kth(int target) const {
        int pos = 0;
        int bit = 1;
        while (bit << 1 <= n) bit <<= 1;  // largest power of two <= n
        for (; bit; bit >>= 1) {
            if (pos + bit <= n && t[pos + bit] < target) {
                pos += bit;
                target -= t[pos];
            }
        }
        return pos + 1;  // 1-based child number
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    long long k;
    cin >> n >> k;

    Fenwick fw(n);
    fw.build_all_ones();

    long long idx = k % n;  // 0-based index of the first removal
    for (int m = n; m >= 1; --m) {
        int child = fw.kth(int(idx) + 1);  // (idx+1)-th alive child
        cout << child << " \n"[m == 1];
        fw.add(child, -1);
        if (m > 1) idx = (idx + k) % (m - 1);  // next recurrence
    }
    return 0;
}
