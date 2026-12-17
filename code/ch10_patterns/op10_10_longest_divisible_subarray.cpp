// OP 10.10 — Longest Divisible Subarray (original, Ch. 10 §10.9)
//
// Given n integers (negatives allowed) and a modulus k, find the length
// of the longest CONTIGUOUS subarray whose sum is divisible by k, or 0
// if no such subarray exists.
//
// Pattern: OP 10.9's residue buckets with §10.3.3's second payload —
// the bucket stores the FIRST-OCCURRENCE prefix index of its residue,
// frozen at first arrival.  Later starts of the same residue are
// strictly dominated (§10.3.3: same endpoint, earlier start wins), so a
// repeated residue is used when it arrives but never stored over: the
// if/else asymmetry below is the whole variant.
// (Traps: seed first[0] = 0 — the empty prefix — or every subarray
// starting at index 0 is lost; overwriting the stored index reports
// end − late_start; C++ % keeps the dividend's sign, so a negative
// prefix needs ((prefix % k) + k) % k.  The prefix reaches ±2e14
// (long long); the length never exceeds n.)
//
// Input:  n k   then n integers (1 <= n <= 2e5, |a_i| <= 1e9, 1 <= k <= 1e9).
// Output: the length of the longest such subarray, or 0 if none exists.
#include <algorithm>
#include <iostream>
#include <unordered_map>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    long long k;
    cin >> n >> k;

    unordered_map<int, int> first;      // residue -> first prefix index with it
    first.reserve(n * 2);
    first[0] = 0;                       // P[0] = 0: the empty prefix, index 0

    long long prefix = 0;
    int best = 0;
    for (int i = 0; i < n; ++i) {
        long long a;
        cin >> a;
        prefix += a;                             // prefix is now P[i + 1]
        int r = (int)(((prefix % k) + k) % k);   // % keeps the sign of the dividend
        auto it = first.find(r);
        if (it == first.end()) {
            first[r] = i + 1;                    // record ONLY the first
        } else {
            best = max(best, i + 1 - it->second);  // use, never overwrite
        }
    }
    cout << best << '\n';
    return 0;
}
