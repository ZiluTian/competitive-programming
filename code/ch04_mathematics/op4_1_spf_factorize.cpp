// OP 4.1 — Factorize q numbers (1 <= x <= 10^7) with a smallest-prime-
// factor (SPF) sieve.  For each x, print its factorization as
// "p1 e1 p2 e2 ..." (exponents >= 1, primes ascending); x = 1 prints "1".
//
// The sieve marks spf[v] = the SMALLEST prime dividing v.  Built by the
// same "every multiple votes" loop as the prime sieve, but each cell
// keeps its FIRST (hence smallest) voter: O(N log log N) build, then
// each x factorizes in O(log x) divisions — no trial division up to
// sqrt(x), no re-sieving per query.
#include <iostream>
#include <vector>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    const int N = 10000000;               // constraint: x <= 10^7
    vector<int> spf(N + 1, 0);
    for (int i = 2; i <= N; i++)
        if (spf[i] == 0)                  // i is prime: it is the smallest
            for (int j = i; j <= N; j += i)   // factor of every multiple
                if (spf[j] == 0) spf[j] = i;

    int q;
    if (!(cin >> q)) return 0;
    while (q--) {
        int x;
        cin >> x;
        if (x == 1) {
            cout << 1 << '\n';
            continue;
        }
        bool first = true;
        while (x > 1) {
            int p = spf[x], e = 0;
            while (x % p == 0) {
                x /= p;
                e++;
            }
            if (!first) cout << ' ';
            cout << p << ' ' << e;
            first = false;
        }
        cout << '\n';
    }
}