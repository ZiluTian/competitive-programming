// OP 10.11 — Maximum Divisible Subarray (original, Ch. 10 §10.9)
//
// Given n integers (negatives allowed) and a modulus k, find the
// MAXIMUM sum of a CONTIGUOUS subarray whose sum is divisible by k;
// print 0 if no subarray sum is divisible by k.
//
// Pattern: the §10.3.1 idiom with §10.3.3's third-row payload — "the
// best difference inside a bucket."  For a fixed right endpoint, the
// best divisible subarray ending there is P[j] − (smallest earlier
// prefix with the same residue), so each residue bucket stores the
// RUNNING MINIMUM of its members' prefix VALUES.  The sweep is OP 10.9's
// verbatim: seed, query, then update.
// (Traps: the payload is the min VALUE — storing elements instead
// fabricates sums no subarray has; seed smallest[0] = 0 for the empty
// prefix; query BEFORE the min-update, or every prefix pairs with
// itself and a phantom 0 leaks into the max; and "none found" must stay
// distinguishable from "the best sum is negative" — start at LLONG_MIN
// and map to 0 only at the end, because an accumulator initialized to 0
// can never print a negative answer.  Prefixes and sums reach ±2e14:
// long long everywhere but the int map key.)
//
// Input:  n k   then n integers (1 <= n <= 2e5, |a_i| <= 1e9, 1 <= k <= 1e9).
// Output: one integer: the maximum divisible subarray sum, or 0 if none.
#include <algorithm>
#include <climits>
#include <iostream>
#include <unordered_map>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    long long k;
    cin >> n >> k;

    unordered_map<int, long long> smallest;   // residue -> min prefix value
    smallest.reserve(n * 2);
    smallest[0] = 0;                          // the empty prefix: value 0, residue 0

    long long prefix = 0;
    long long best = LLONG_MIN;               // "none found yet" sentinel
    for (int i = 0; i < n; ++i) {
        long long a;
        cin >> a;
        prefix += a;
        int r = (int)(((prefix % k) + k) % k);  // % keeps the sign of the dividend
        auto it = smallest.find(r);
        if (it != smallest.end()) {
            best = max(best, prefix - it->second);        // query BEFORE updating
            if (prefix < it->second) it->second = prefix;  // keep the running min
        } else {
            smallest[r] = prefix;
        }
    }
    cout << (best == LLONG_MIN ? 0 : best) << '\n';   // none -> 0
    return 0;
}
