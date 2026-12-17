// REF — The sieve family (reference component for Ch. 4 §4.2/§4.4).
// One loop shape — "every multiple of d gets a vote" — builds three
// different tables, each voting for a different question:
//
//   divcount[v]:  count ALL voters (d | v)   -> number of divisors
//   sigma[v]:     sum the voters             -> sum of divisors
//   spf[v]:       the FIRST voter among d >= 2 (built in a separate
//                 prime-first pass: a number no smaller prime divides
//                 keeps its first voter as its smallest prime factor)
//
// This demo pins the machinery on small ranges so the tables themselves
// are fixtures: primes <= 50, divisor counts and divisor sums for
// 1..20, and SPF factorizations of 12, 360, 997 (prime), 1000.
// Output format (pinned by tests/ref_sieve_demo.out):
//   primes<=50: <space-separated>
//   divcount 1..20: <space-separated>
//   sigma 1..20: <space-separated>
//   factor <v>: <p1 e1 p2 e2 ...>   (one line per demo value)
#include <iostream>
#include <vector>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    const int N = 1000;                  // demo scale: everything <= 1000

    vector<int> divcount(N + 1, 0), sigma(N + 1, 0), spf(N + 1, 0);

    // Divisor table: every d votes for each of its multiples.
    for (int d = 1; d <= N; d++)
        for (int m = d; m <= N; m += d) {
            divcount[m]++;               // d | m: one more divisor
            sigma[m] += d;               // d | m: add d to the sum
        }

    // Smallest-prime-factor table: prime-first pass, first voter wins.
    for (int i = 2; i <= N; i++)
        if (spf[i] == 0)                 // i has no smaller prime factor
            for (int j = i; j <= N; j += i)
                if (spf[j] == 0) spf[j] = i;

    // primes <= 50: v is prime iff its only voter >= 2 is itself
    cout << "primes<=50:";
    for (int v = 2; v <= 50; v++)
        if (spf[v] == v) cout << ' ' << v;
    cout << '\n';

    // divisor counts and sums for 1..20
    cout << "divcount 1..20:";
    for (int v = 1; v <= 20; v++) cout << ' ' << divcount[v];
    cout << '\n';
    cout << "sigma 1..20:";
    for (int v = 1; v <= 20; v++) cout << ' ' << sigma[v];
    cout << '\n';

    // SPF factorizations
    for (int v : {12, 360, 997, 1000}) {
        cout << "factor " << v << ':';
        int x = v;
        while (x > 1) {
            int p = spf[x], e = 0;
            while (x % p == 0) {
                x /= p;
                e++;
            }
            cout << ' ' << p << ' ' << e;
        }
        cout << '\n';
    }
}