// P12.2 — CSES 1732 "Finding Borders" (Chapter 12, §12.3).
// https://cses.fi/problemset/task/1732
//
// A border is a prefix that is also a suffix, but not the whole string.
// Every border of s is on the failure-function chain from pi[n-1]:
// the chain pi[n-1], pi[pi[n-1]-1], ... , 0 lists ALL borders (the
// invariant proof is §12.3.4).  Walk the chain, sort ascending.
// O(n) after the O(n) prefix function; n <= 10^6.
//
// Input:  one line — the string (a-z).
// Output: all border lengths in increasing order, space-separated
//         (empty line if there are none).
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

    vector<int> borders;
    for (int v = pi[n - 1]; v > 0; v = pi[v - 1]) borders.push_back(v);
    sort(borders.begin(), borders.end());

    for (size_t i = 0; i < borders.size(); i++) {
        if (i) cout << ' ';
        cout << borders[i];
    }
    cout << "\n";
    return 0;
}