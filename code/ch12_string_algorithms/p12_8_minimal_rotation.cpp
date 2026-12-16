// P12.8 — CSES 1110 "Minimal Rotation" (Chapter 12, §12.7.1).
// https://cses.fi/problemset/task/1110
//
// Lexicographically minimal rotation, in O(n) with the two-cursor
// comparison: cursors i and j walk candidate rotation starts, k counts
// how many characters they have matched.  On the first mismatch, the
// losing cursor jumps past everything it has matched — the elimination
// lemma (§12.7.1) proves every start in [loser, loser+k] is worse than
// the winner's start, so nothing is lost by skipping them.  k resets;
// total work is O(n) because i + j only ever advance.
//
// Input:  one line — the string (a-z), n <= 10^6.
// Output: the lexicographically minimal rotation.
#include <iostream>
#include <string>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string s;
    if (!(cin >> s)) return 0;
    int n = (int)s.size();

    int i = 0, j = 1, k = 0;
    while (i < n && j < n && k < n) {
        char a = s[(i + k) % n], b = s[(j + k) % n];
        if (a == b) {
            k++;
            continue;
        }
        if (a > b) i += k + 1;  // rotation i loses; skip the matched span
        else j += k + 1;
        if (i == j) j = i + 1;
        k = 0;
    }
    int ans = min(i, j);  // one cursor ran off the end, or the string
                          // is periodic (k == n) — both ends are valid
    cout << s.substr(ans) << s.substr(0, ans) << "\n";
    return 0;
}