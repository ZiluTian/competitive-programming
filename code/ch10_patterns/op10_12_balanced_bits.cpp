// OP 10.12 — Balanced Bits (original, Ch. 10 §10.9)
//
// Given n bits (0s and 1s), count the CONTIGUOUS subarrays containing
// an equal number of 0s and 1s.
//
// Pattern: the §10.3.1 counting idiom after a mapping — send 0 to −1
// and keep 1 as +1; a subarray is balanced exactly when its mapped sum
// is 0, i.e. when its two endpoint prefixes are EQUAL.  The bucket key
// is therefore the mapped prefix VALUE (not a residue), the payload is
// the count of earlier prefixes with that value, and the sweep is OP
// 10.9's verbatim: seed cnt[0] = 1, query BEFORE insert.  Since
// |prefix| ≤ n the keys are bounded, so a fixed array of size 2n+1
// replaces the hash map.
// (Traps: the answer reaches n^2/4 = 1e10 on alternating bits at
// n = 2e5 — every even-length window is balanced — long long; the
// query fires at EVERY step, not only when the prefix is 0 — pairs
// meet at any value; and the seed keeps subarrays starting at index 0
// alive, as always.)
//
// Input:  n   then n integers, each 0 or 1 (1 <= n <= 2e5).
// Output: the number of balanced subarrays.
#include <iostream>
#include <vector>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;

    vector<int> cnt(2 * n + 1, 0);     // mapped prefix value -> how many seen
    cnt[n] = 1;                        // the empty prefix sums to 0 (index n)

    long long prefix = 0;
    long long answer = 0;
    for (int i = 0; i < n; ++i) {
        int x;
        cin >> x;
        prefix += (x == 0 ? -1 : 1);   // 0 -> -1, 1 -> +1
        answer += cnt[prefix + n];     // earlier prefixes with THIS value
        ++cnt[prefix + n];             // query BEFORE insert
    }
    cout << answer << '\n';
    return 0;
}
