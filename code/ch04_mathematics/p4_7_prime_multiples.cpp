// P4.7 — CSES 2185 "Prime Multiples": k <= 20 distinct primes, n up to
// 10^18; count the integers in [1, n] divisible by at least one prime.
//
// Inclusion-exclusion over the 2^k subsets S of the primes:
//     |divisible by some p| = sum_{S != empty} (-1)^(|S|+1) * floor(n / prod S)
// (odd subsets add, even subsets subtract — "at least one" via the
// alternating sieve).  The search is a DFS that PRUNES: once prod > n,
// floor(n/prod) = 0 and every superset is 0 too, so the whole subtree
// dies.  The multiplication guard `a[i] <= n / prod` keeps prod*a[i]
// within long long without ever forming the overflowed product.
// Worst case is still bounded by 2^20 ~ 10^6 nodes (measured: the
// first-20-primes, n = 10^18 instance runs in well under the limit).
#include <iostream>
#include <vector>
using namespace std;

long long n;
vector<long long> a;
long long ans = 0;

// parity = |S| mod 2 for the current subset (product `prod`, always <= n).
// The term is added ONLY at leaves (i == k): after a subset's LAST prime
// (largest index j) is decided, prod = prod(S) persists along the
// skip-only path down to the leaf — nodes i = j+1 .. k — so accumulating
// at every node would count each subset k - j times, a count that
// depends on WHERE the subset's largest prime sits, not on its size.
// (Node-accumulation is a real development bug of this program: on the
// official example {2} is counted twice, {5} and {2,5} once, printing
// 22 instead of 12 — reproduced in §4.11 drill 4.)
void dfs(int i, long long prod, int parity) {
    if (i == (int)a.size()) {
        if (prod > 1)                    // non-empty subset contributes
            ans += (parity ? n / prod : -(n / prod));
        return;
    }
    dfs(i + 1, prod, parity);              // skip a[i]
    if (a[i] <= n / prod)                  // prod * a[i] <= n, no overflow
        dfs(i + 1, prod * a[i], parity ^ 1);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int k;
    if (!(cin >> n >> k)) return 0;
    a.resize(k);
    for (int i = 0; i < k; i++) cin >> a[i];

    dfs(0, 1, 0);
    cout << ans << '\n';
}