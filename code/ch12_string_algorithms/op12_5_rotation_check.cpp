// OP 12.5 — Rotation check via KMP on the doubled string
// (Chapter 12, §12.3.6).
//
// Original problem.  Is b a rotation of a?
//
// Method: b is a rotation of a  <=>  |a| = |b| and b occurs in a+a.
// (=> each rotation a[p..]+a[..p] occurs in a+a at offset p; <=> an
// occurrence of b at offset p < |a| in a+a reads exactly the rotation
// starting at p; an occurrence at p >= |a| repeats the one at p-|a|
// because a+a is periodic with period |a|.)  One KMP search of b in
// a+a: O(|a| + |b|).
//
// Input:  line 1 = a, line 2 = b (a-z).
// Output: YES or NO.
#include <iostream>
#include <string>
#include <vector>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string a, b;
    if (!(cin >> a >> b)) return 0;
    if (a.size() != b.size()) {
        cout << "NO\n";
        return 0;
    }

    // Prefix function of b.
    const string& pat = b;
    int m = (int)pat.size();
    vector<int> pi(m, 0);
    for (int i = 1; i < m; i++) {
        int j = pi[i - 1];
        while (j > 0 && pat[i] != pat[j]) j = pi[j - 1];
        if (pat[i] == pat[j]) j++;
        pi[i] = j;
    }

    // KMP search of b in a+a.
    string hay = a + a;
    bool found = false;
    int j = 0;
    for (int i = 0; i < (int)hay.size() && !found; i++) {
        while (j > 0 && hay[i] != pat[j]) j = pi[j - 1];
        if (hay[i] == pat[j]) j++;
        if (j == m) found = true;
    }
    cout << (found ? "YES" : "NO") << "\n";
    return 0;
}