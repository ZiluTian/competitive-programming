// P11.6 — Factory Machines (CSES 1620)
// n machines, machine i makes one product in k_i seconds (all work in
// parallel); make t products; minimize the total time.
//
// Structure (§11.7.1): bisect the answer T over [1, min(k) * t]; the
// feasibility check is itself a greedy lemma: in time T, machine i can
// produce exactly floor(T / k_i) products (k products need k * k_i seconds
// — no schedule beats that), so T is feasible iff sum_i floor(T / k_i) >= t.
// The predicate is monotone in T (more time never produces fewer products),
// which licenses the bisect; the lemma is what makes the check O(n).
//
// Overflow: T can reach min(k) * t = 10^9 * 10^9 = 10^18 — long long
// everywhere, and the check must not overflow when summing floor(T/k_i)
// (each term <= 10^18 / 1 = 10^18... sum of 2*10^5 terms bounded by
// t <= 10^9 at the feasible end; still, sum in long long).
#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    long long t;
    cin >> n >> t;
    vector<long long> k(n);
    for (int i = 0; i < n; ++i) cin >> k[i];

    long long lo = 1, hi = *min_element(k.begin(), k.end()) * t;  // fastest machine alone
    while (lo < hi) {
        long long mid = lo + (hi - lo) / 2;
        long long made = 0;
        for (long long ki : k) made += mid / ki;
        if (made >= t) hi = mid;
        else lo = mid + 1;
    }
    cout << lo << "\n";
    return 0;
}
