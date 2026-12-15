// CSES 2431 "Digit Queries" — https://cses.fi/problemset/task/2431
//
// The string is "123456789101112..." and q queries ask for the digit at
// position k (1 <= k <= 10^18).  The string can never be built: the
// constraint says "decompose by digit length".  Numbers with d digits are
// 9 * 10^(d-1) many and contribute d digits each; subtract whole buckets
// until k lands inside one, then locate the number and the digit within it.
//
// Overflow note: the bucket sizes 9*10^(d-1)*d exceed 64-bit range around
// d = 18, so the comparison runs in __int128.  (For k <= 10^18 the loop
// never needs d > 18, but the *comparison* at d = 18 would overflow —
// this is the kind of bound the constraints hand you for free.)
#include <iostream>
#include <string>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int q;
    cin >> q;
    while (q--) {
        long long k;
        cin >> k;
        long long d = 1;       // current bucket: numbers with d digits
        long long count = 9;   // how many such numbers
        long long start = 1;   // first such number
        while ((__int128)k > (__int128)count * d) {
            k -= count * d;
            ++d;
            count *= 10;
            start *= 10;
        }
        // k-th digit of the concatenation start, start+1, ... (all d digits)
        long long number = start + (k - 1) / d;
        string s = to_string(number);
        cout << s[(k - 1) % d] << '\n';
    }
    return 0;
}