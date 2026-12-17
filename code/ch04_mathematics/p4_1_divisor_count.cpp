// P4.1 — CSES 1713 "Counting Divisors".
// For each query x, print the number of divisors of x.
//
// The divisor-count sieve: every d votes for each of its multiples, so
// cnt[m] = #{d : d | m}. Built in O(MAX log MAX) (harmonic sum), then
// O(1) per query. No factorization, no sqrt loops — the whole table
// comes from the same "every multiple gets a vote" loop that builds
// the classic prime sieve.
#include <iostream>
#include <vector>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    const int MAXV = 1000000;          // constraint: x <= 10^6
    vector<int> cnt(MAXV + 1, 0);
    for (int d = 1; d <= MAXV; d++)
        for (int m = d; m <= MAXV; m += d)
            cnt[m]++;                  // d divides m: one more divisor

    int n;
    if (!(cin >> n)) return 0;
    while (n--) {
        int x;
        cin >> x;
        cout << cnt[x] << '\n';
    }
}