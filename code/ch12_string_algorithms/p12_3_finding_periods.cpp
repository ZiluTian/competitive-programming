// P12.3 — CSES 1733 "Finding Periods" (Chapter 12, §12.3).
// https://cses.fi/problemset/task/1733
//
// A period is a prefix that generates the whole string by repetition
// (the last repetition may be partial).  Period p corresponds to the
// border of length n - p (possibly empty), so periods are exactly
// { n - b : b in borders(s) U {0} }.  One prefix function, walk the
// chain, complement, sort.  O(n); n <= 10^6.
//
// Input:  one line — the string (a-z).
// Output: all period lengths in increasing order, space-separated.
#include <iostream>
#include <string>
#include <vector>
#include <algorithm>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string s;
    if (!(cin >> s)) return 0;
    int n = (int)s.size();

    vector<int> pi(n, 0);
    for (int i = 1; i < n; i++) {
        int j = pi[i - 1];
        while (j > 0 && s[i] != s[j]) j = pi[j - 1];
        if (s[i] == s[j]) j++;
        pi[i] = j;
    }

    vector<int> periods;
    periods.push_back(n);  // the empty border b = 0 gives period n
    for (int v = pi[n - 1]; v > 0; v = pi[v - 1]) periods.push_back(n - v);
    sort(periods.begin(), periods.end());

    for (size_t i = 0; i < periods.size(); i++) {
        if (i) cout << ' ';
        cout << periods[i];
    }
    cout << "\n";
    return 0;
}