// P4.3 — CSES 1081 "Common Divisors": the array has n <= 2*10^5 values
// (each <= 10^6); print the LARGEST gcd of any pair of elements.
// Checking all pairs is O(n^2) = 4*10^10 — too slow. Instead ask the
// question backwards: for a candidate d, how many array elements are
// divisible by d?  If TWO elements are divisible by d, their gcd is a
// multiple of d, hence >= d — so "multiples(d) >= 2" is SUFFICIENT for
// a pair with gcd >= d.  Scanning d DOWNWARD makes the first qualifying
// d the exact answer: at d = G (the true max pair gcd) the predicate
// holds (the maximizing pair is two multiples of G), and for any d > G
// it cannot (two multiples of d would have gcd >= d > G).
//
//   cnt[v] = how many times value v occurs;
//   multiples(d) = cnt[d] + cnt[2d] + cnt[3d] + ...
//
// Scan d from 10^6 down to 1; the first d with multiples(d) >= 2 is the
// answer (d = 1 always qualifies when n >= 2, so an answer exists).
// The scan is the harmonic sum O(MAX log MAX) ~ 1.4*10^7 steps, and the
// early break makes typical runs far cheaper.
#include <iostream>
#include <vector>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    const int MAXV = 1000000;            // constraint: x_i <= 10^6
    int n;
    if (!(cin >> n)) return 0;

    vector<int> cnt(MAXV + 1, 0);
    for (int i = 0; i < n; i++) {
        int x;
        cin >> x;
        cnt[x]++;
    }

    for (int d = MAXV; d >= 1; d--) {
        int c = 0;
        for (int m = d; m <= MAXV; m += d) {
            c += cnt[m];
            if (c >= 2) break;           // two multiples found: d works
        }
        if (c >= 2) {
            cout << d << '\n';
            return 0;
        }
    }
    return 0;                            // unreachable: d = 1 always works
}