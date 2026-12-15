// CSES 1660 "Subarray Sums I" — https://cses.fi/problemset/task/1660
//
// Count subarrays of an array of POSITIVE integers with sum exactly x.
// n <= 2*10^5, 1 <= x, a_i <= 10^9.
//
// Pattern (two pointers / sliding window): with all a_i positive, the
// window sum is monotone in both pointers — extending right only
// increases the sum, extending left only decreases it.  That monotone
// response is exactly what licenses a two-pointer sweep: advance r, and
// whenever the sum overshoots x, shrink from the left until it does not.
// Every candidate window is visited once.  (With negative values the
// monotonicity dies — that is CSES 1661, the next problem.)
#include <iostream>
#include <vector>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    long long x;
    cin >> n >> x;
    vector<long long> a(n);
    for (int i = 0; i < n; ++i) cin >> a[i];

    long long count = 0;
    long long sum = 0;
    int l = 0;
    for (int r = 0; r < n; ++r) {
        sum += a[r];
        while (sum > x && l <= r) {   // overshoot: shrink from the left
            sum -= a[l];
            ++l;
        }
        if (sum == x) ++count;        // window [l..r] hits the target
    }
    cout << count << '\n';
    return 0;
}