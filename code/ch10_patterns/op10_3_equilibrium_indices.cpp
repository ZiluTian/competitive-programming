// OP 10.3 — Equilibrium Indices (original, Ch. 10 §10.3)
//
// Prefix-sum technique.  An index i (0-based) is an equilibrium point if
// the sum of everything left of it equals the sum of everything right of
// it: a[0]+...+a[i-1] == a[i+1]+...+a[n-1].  Count them.
//
// Pattern: one total sum plus a running left prefix.  The right side at i
// is total - left - a[i], so each index is checked in O(1).  O(n).
// (Beware the off-by-one: the element a[i] belongs to NEITHER side.)
//
// Input:  n   then n integers (|a_i| <= 1e9).
// Output: the number of equilibrium indices.
#include <iostream>
#include <vector>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<long long> a(n);
    long long total = 0;
    for (int i = 0; i < n; ++i) {
        cin >> a[i];
        total += a[i];
    }

    long long left = 0;
    int count = 0;
    for (int i = 0; i < n; ++i) {
        long long right = total - left - a[i];   // everything after i
        if (left == right) ++count;
        left += a[i];
    }
    cout << count << '\n';
    return 0;
}