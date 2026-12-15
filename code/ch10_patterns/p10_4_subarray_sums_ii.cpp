// CSES 1661 "Subarray Sums II" — https://cses.fi/problemset/task/1661
//
// Count subarrays with sum exactly x, now with NEGATIVE values allowed.
// n <= 2*10^5, -10^9 <= x, a_i <= 10^9.
//
// Pattern (prefix sums + counting): a subarray sum is P[j] - P[i] with
// P the prefix-sum array, so "sum == x" means P[j] - P[i] == x, i.e.
// P[i] == P[j] - x.  Sweep j from left to right keeping a hash map of
// how many earlier prefixes have each value; for each j add the count
// of prefixes equal to P[j] - x.  O(n).  This is the same counting move
// as CSES 1662 (subarray divisibility) with x in place of 0.
#include <iostream>
#include <unordered_map>
#include <vector>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    long long x;
    cin >> n >> x;

    unordered_map<long long, long long> seen;  // prefix value -> how many
    seen.reserve(n * 2);
    seen[0] = 1;               // the empty prefix sums to 0

    long long pref = 0, count = 0;
    for (int i = 0; i < n; ++i) {
        long long a;
        cin >> a;
        pref += a;
        auto it = seen.find(pref - x);         // earlier i with P[i] = pref - x
        if (it != seen.end()) count += it->second;
        ++seen[pref];
    }
    cout << count << '\n';
    return 0;
}