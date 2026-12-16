// Reference component: the Z-function and the concatenation trick
// (Chapter 12, §12.4).
//
// z[i] = length of the longest common prefix of s and s[i..].
// z[0] is defined as n by convention.  Linear time by the same
// "extend the rightmost reached segment" invariant as Chapter 10's
// sliding windows: [l, r) is the farthest prefix-match reached so far;
// for i inside it, z[i] starts from the mirror z[i-l] (capped at r-i),
// so the while-loop only ever extends r, which never decreases.
//
// Application shown here: all occurrences of pat in text via
// z(pat + '#' + text) — a position i with z[i] == m is an occurrence
// starting at i - (m+1) in text.  The separator '#' never occurs in
// the inputs, so no z-value can cross it.
//
// Driver: line 1 = text, line 2 = pattern (a-z).
// Output: all 1-based start positions in text, increasing, space-
// separated on one line (empty line if none).
#include <iostream>
#include <string>
#include <vector>
using namespace std;

vector<int> z_function(const string& s) {
    int n = (int)s.size();
    vector<int> z(n, 0);
    z[0] = n;
    int l = 0, r = 0;  // [l, r) = farthest prefix-match reached
    for (int i = 1; i < n; i++) {
        if (i < r) z[i] = min(r - i, z[i - l]);
        while (i + z[i] < n && s[z[i]] == s[i + z[i]]) z[i]++;
        if (i + z[i] > r) { l = i; r = i + z[i]; }
    }
    return z;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string text, pat;
    if (!(cin >> text >> pat)) return 0;

    int m = (int)pat.size();
    bool any = false;
    if (m <= (int)text.size()) {
        string comb = pat + '#' + text;
        vector<int> z = z_function(comb);
        for (int i = m + 1; i < (int)comb.size(); i++) {
            if (z[i] == m) {
                if (any) cout << ' ';
                cout << i - m;  // 1-based: (i - (m+1)) + 1
                any = true;
            }
        }
    }
    cout << "\n";
    return 0;
}