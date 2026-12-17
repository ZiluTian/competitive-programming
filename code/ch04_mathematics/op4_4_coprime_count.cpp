// OP 4.4 — Count x in [1, n] with gcd(x, m) = 1.
// Constraints: 1 <= n <= 10^18, 1 <= m <= 10^12.
//
// gcd(x, m) = 1 depends only on WHICH PRIMES divide m, not on their
// powers — so factor m first (trial division up to sqrt(10^12) = 10^6,
// the leftover factor is prime), then run inclusion-exclusion over the
// distinct primes p_1..p_k (k <= 11 for m <= 10^12: the product of
// the first 12 primes already exceeds 10^12):
//     count = sum_{S subset} (-1)^|S| * floor(n / prod S)
// The empty subset contributes n.  Same DFS-with-pruning shape as
// P4.7: a subset whose product exceeds n contributes 0 and kills its
// whole subtree; the product guard avoids overflow.
// m = 1 has no prime factors: the answer is n (and the formula gives it
// with the empty subset alone).
#include <iostream>
#include <vector>
#include <functional>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    long long n, m;
    if (!(cin >> n >> m)) return 0;

    vector<long long> primes;
    long long t = m;
    for (long long d = 2; d * d <= t; d++)
        if (t % d == 0) {
            primes.push_back(d);
            while (t % d == 0) t /= d;
        }
    if (t > 1) primes.push_back(t);

    int k = (int)primes.size();
    long long ans = n;                    // empty subset: floor(n/1) = n

    function<void(int, long long, int)> dfs = [&](int i, long long prod,
                                                  int parity) {
        if (i == k) {
            if (prod > 1)                 // non-empty: (-1)^|S| * floor(n/prod)
                ans += (parity ? -(n / prod) : (n / prod));
            return;
        }
        dfs(i + 1, prod, parity);                       // skip p_i
        if (prod <= n / primes[i])                      // prod * p_i <= n
            dfs(i + 1, prod * primes[i], parity ^ 1);   // take p_i
    };
    dfs(0, 1, 0);

    cout << ans << '\n';
}