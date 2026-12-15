// OP 9.7 — Banner Reorder (original, Ch. 9 §9.3)
//
// A banner spells a string of lowercase letters (n <= 10^5).  Rearrange
// its letters so that no two equal letters are adjacent; among all such
// arrangements print the lexicographically smallest, or "NO" if none
// exists.
//
// Modeling move (feasibility condition first, construction second):
// an arrangement exists iff the most frequent letter appears at most
// ceil(n/2) times (it needs a slot with a different letter on each
// side).  For the lexicographically smallest arrangement, place letters
// one position at a time, always taking the smallest letter that keeps
// the REMAINDER feasible.  With r letters left and the last placed
// letter p (which cannot repeat next), the remainder is feasible iff
// every letter x != p has count(x) <= ceil(r/2) and count(p) <= floor(r/2).
// O(26 n).  The feasibility rule is verified against exhaustive
// backtracking on every string of length <= 7 over {a, b, c, d}.
#include <iostream>
#include <string>
#include <vector>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    string s;
    cin >> s;
    int n = (int)s.size();

    vector<int> cnt(26, 0);
    for (char c : s) ++cnt[c - 'a'];

    int best = 0;
    for (int i = 0; i < 26; ++i) best = max(best, cnt[i]);
    if (best > (n + 1) / 2) {
        cout << "NO\n";
        return 0;
    }

    // feasible(remaining r, forbidden-first p): see header comment.
    auto feasible = [&](int r, int p) {
        if (r == 0) return true;
        if (cnt[p] > r / 2) return false;  // p needs a non-p slot each side
        for (int x = 0; x < 26; ++x)
            if (x != p && cnt[x] > (r + 1) / 2) return false;
        return true;
    };

    string out;
    out.reserve(n);
    int prev = -1;  // no forbidden letter at the very start
    for (int i = 0; i < n; ++i) {
        int r = n - i - 1;  // letters left after placing this one
        for (int x = 0; x < 26; ++x) {
            if (x == prev || cnt[x] == 0) continue;
            --cnt[x];
            if (feasible(r, x)) {
                out += char('a' + x);
                prev = x;
                break;
            }
            ++cnt[x];
        }
    }
    cout << out << '\n';
    return 0;
}