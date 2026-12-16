// Reference component: KMP search (Chapter 12, §12.3).
//
// The prefix function pi[i] = length of the longest proper border of
// s[0..i] that is also a prefix.  The matching loop never re-reads the
// text: on a mismatch the pattern pointer falls back along pi, and the
// text pointer only ever moves forward.  Total work O(n + m): the amortized
// argument is the same "potential" argument as Chapter 10's amortized
// analysis — j can rise at most n times in total, and every fall is paid
// for by a previous rise (j decreases by at least 2 per fall via pi[j-1] < j).
//
// Driver: line 1 = text, line 2 = pattern (a-z).
// Output: line 1 = number of (overlapping) occurrences,
//         line 2 = first 1-based start position, or -1 if none.
#include <iostream>
#include <string>
#include <vector>
using namespace std;

// Longest proper border that is also a prefix, for every prefix length.
vector<int> prefix_function(const string& s) {
    int n = (int)s.size();
    vector<int> pi(n, 0);
    for (int i = 1; i < n; i++) {
        int j = pi[i - 1];
        while (j > 0 && s[i] != s[j]) j = pi[j - 1];
        if (s[i] == s[j]) j++;
        pi[i] = j;
    }
    return pi;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string text, pat;
    if (!(cin >> text >> pat)) return 0;

    vector<int> pi = prefix_function(pat);
    long long count = 0;
    int first = -1;
    int j = 0;  // matched prefix length
    for (int i = 0; i < (int)text.size(); i++) {
        while (j > 0 && text[i] != pat[j]) j = pi[j - 1];
        if (text[i] == pat[j]) j++;
        if (j == (int)pat.size()) {
            count++;
            if (first < 0) first = i - j + 2;  // 1-based start
            j = pi[j - 1];                     // keep matching overlaps
        }
    }
    cout << count << "\n" << first << "\n";
    return 0;
}