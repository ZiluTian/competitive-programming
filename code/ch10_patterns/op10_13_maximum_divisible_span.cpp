// OP 10.13 — Maximum Divisible Span (original, Ch. 10 §10.9)
//
// Given n integers (negatives allowed) and a modulus k, find the
// MAXIMUM-sum CONTIGUOUS subarray whose sum is divisible by k and
// report the winner: its sum, then its 0-based inclusive endpoints
// l and r.  Ties on the sum prefer the smaller r, then the smaller
// l.  If no subarray sum is divisible by k, report "0 -1 -1".
//
// Pattern: the §10.3.1 idiom with §10.3.3's fourth-row payload —
// OP 10.11's running minimum PLUS the index that achieved it, a
// (value, index) pair written in lockstep on every update.  The
// sweep is OP 10.11's verbatim — seed, query, then update — with
// three changes: the seed is {0, -1} (the empty prefix consumed no
// elements, so its stored index is -1, and a hit on a stored index
// j reconstructs the subarray as l = j + 1, r = i — every consumer
// of the payload must remember the +1); the query yields three
// things (sum, l, r) at once, stamped into the best-so-far ONLY on
// a strict new maximum — strictness is also what makes both
// tie-breaks free (each iteration proposes exactly one candidate
// and r grows, so equal sums automatically keep the smaller r, and
// the strict-< min-update already stores the earliest index, which
// is what the "then smaller l" clause needs); and the LLONG_MIN
// sentinel maps to "0 -1 -1".
// (Traps: using the stored index directly as l leaks the seed's -1
// into the answer — l = -1 on a one-element hit; stamping the
// endpoints on every hit instead of only on improvement pairs the
// best sum with a later, weaker hit's endpoints; and value and
// index must move together on every write — a payload whose fields
// can disagree reports sums no subarray has.  Prefixes and sums
// reach ±2e14: long long everywhere, int map key.)
//
// Input:  n k   then n integers (1 <= n <= 2e5, |a_i| <= 1e9, 1 <= k <= 1e9).
// Output: three integers on one line: sum l r — or "0 -1 -1" if no
//         subarray sum is divisible by k.
#include <climits>
#include <iostream>
#include <unordered_map>
#include <utility>
#include <vector>

using namespace std;

struct Span {
    long long sum;
    int l, r;
    Span() : sum(0), l(-1), r(-1) {}
    Span(long long s, int a, int b) : sum(s), l(a), r(b) {}
};

Span maximal_subarray_span_divisible_k(vector<int>& nums, int k) {
    unordered_map<int, pair<long long, int>> smallest;
    long long prefix = 0;
    long long ans = LLONG_MIN;

    smallest[0] = {0, -1};
    Span best_so_far;

    for (size_t i = 0; i < nums.size(); ++i) {
        prefix += nums[i];
        int modulo_pref = (int) ((prefix % k + k) % k);

        auto it = smallest.find(modulo_pref);

        if (it != smallest.end()) {
            long long cand = prefix - it->second.first;
            if (cand > ans) {
                ans = cand;
                best_so_far = Span(ans, it->second.second + 1, (int) i);
            }
            if (it->second.first > prefix) {
                it->second.first = prefix;
                it->second.second = i;
            }
        } else {
            smallest[modulo_pref] = {prefix, i};
        }
    }
    return ans == LLONG_MIN ? Span(0, -1, -1) : best_so_far;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, k;
    cin >> n >> k;
    vector<int> a(n);
    for (int i = 0; i < n; ++i) cin >> a[i];

    Span s = maximal_subarray_span_divisible_k(a, k);
    cout << s.sum << ' ' << s.l << ' ' << s.r << '\n';
    return 0;
}
