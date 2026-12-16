// P12.1 — CSES 1753 "String Matching" (Chapter 12, §12.3).
// https://cses.fi/problemset/task/1753
//
// Count the positions where the pattern occurs in the text (overlapping
// occurrences count).  KMP: prefix function of the pattern, then a
// single forward scan of the text.  O(n + m), n, m <= 10^6.
//
// Input:  line 1 = text, line 2 = pattern (a-z).
// Output: one integer — the number of occurrences.
#include <iostream>
#include <string>
#include <vector>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string text, pat;
    if (!(cin >> text >> pat)) return 0;
    int n = (int)text.size(), m = (int)pat.size();

    // pi[i] = longest proper border of pat[0..i] that is also a prefix.
    vector<int> pi(m, 0);
    for (int i = 1; i < m; i++) {
        int j = pi[i - 1];
        while (j > 0 && pat[i] != pat[j]) j = pi[j - 1];
        if (pat[i] == pat[j]) j++;
        pi[i] = j;
    }

    long long count = 0;
    int j = 0;
    for (int i = 0; i < n; i++) {
        while (j > 0 && text[i] != pat[j]) j = pi[j - 1];
        if (text[i] == pat[j]) j++;
        if (j == m) {
            count++;
            j = pi[j - 1];  // fall back, keep overlapping matches
        }
    }
    cout << count << "\n";
    return 0;
}