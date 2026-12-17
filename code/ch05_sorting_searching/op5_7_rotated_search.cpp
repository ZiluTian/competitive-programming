// OP 5.7 — Search a rotated sorted array 🟡
//
// §5.5's "recognize the structure" drill: a sorted array of DISTINCT values
// was rotated left by an unknown amount (e.g. [3,4,5,1,2]); find the 1-based
// position of a target, or -1.  The array is NOT globally monotone, so a
// plain binary search fails — but it is monotone on each of two halves, and
// at every mid you can tell which half is sorted by comparing a[lo] with
// a[mid].  That comparison IS the structure-recognition move: the predicate
// "is the target in the sorted half?" is decidable in O(1), and the search
// continues in exactly one half.
//
// At each step with lo, hi (half-open [lo, hi)):
//   - if a[lo] <= a[mid]: the LEFT half [lo, mid] is sorted, holding values
//     in [a[lo], a[mid]].  a[mid] == x was already handled, so the membership
//     test is a[lo] <= x < a[mid] (upper end EXCLUSIVE).
//   - else the RIGHT half [mid, hi) is sorted, holding values in
//     (a[mid], a[hi-1]].  The membership test is a[mid] < x <= a[hi-1] —
//     the upper end INCLUSIVE, because a[hi-1] is a real element of the
//     half.  (Getting this wrong loses targets equal to the half's last
//     element: [3,1,2] with x=2 must return 3, not -1.  The stress suite
//     caught exactly this before the chapter shipped.)
//
// Input:  n, then n distinct integers (a rotation of a sorted array), then
//         the target x (all whitespace-separated; read order is n, array, x).
// Output: the 1-based position of x, or -1.
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<long long> a(n);
    for (long long &v : a) cin >> v;
    long long x;
    cin >> x;

    int lo = 0, hi = n;  // half-open [lo, hi)
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;
        if (a[mid] == x) {
            cout << mid + 1 << "\n";
            return 0;
        }
        if (a[lo] <= a[mid]) {           // left half [lo, mid] sorted
            if (a[lo] <= x && x < a[mid])
                hi = mid;                // target in the sorted left half
            else
                lo = mid + 1;
        } else {                         // right half [mid, hi) sorted
            if (a[mid] < x && x <= a[hi - 1])
                lo = mid + 1;            // target in the sorted right half
            else
                hi = mid;
        }
    }
    cout << -1 << "\n";
    return 0;
}
