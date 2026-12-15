// P11.7 — Towers (CSES 1073)
// Process cubes in order; a cube may be placed on a tower only if it is
// strictly smaller than the current top. Minimize the number of towers.
//
// Each tower is a strictly decreasing subsequence of the input order, so
// the problem = partition the sequence into the fewest strictly decreasing
// subsequences; by Dilworth/patience-sorting duality that equals the length
// of the longest non-decreasing subsequence, and the greedy achieves it:
// place each cube on the tower whose top is the SMALLEST value strictly
// greater than the cube (best fit — it keeps the larger tops available for
// future large cubes), or open a new tower if none exists.
//
// Proof sketch (exchange): the multiset of tops maintained by the greedy
// dominates (componentwise, sorted) the multiset of tops of any strategy
// using the same number of towers — placing on the smallest qualifying top
// leaves every other top untouched and as large as possible, which can
// only help later cubes. A new tower is forced exactly when no top exceeds
// the cube, i.e. when the cube extends the longest non-decreasing
// subsequence found so far.
#include <iostream>
#include <set>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    multiset<long long> tops;                 // current top of every tower

    for (int i = 0; i < n; ++i) {
        long long k;
        cin >> k;
        auto it = tops.upper_bound(k);        // first top strictly greater than k
        if (it != tops.end()) {
            tops.erase(it);                   // cube replaces that tower's top
            tops.insert(k);
        } else {
            tops.insert(k);                   // no tower can take it: new tower
        }
    }
    cout << tops.size() << "\n";
    return 0;
}
