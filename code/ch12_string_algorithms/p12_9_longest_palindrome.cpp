// P12.9 — CSES 1111 "Longest Palindrome" (Chapter 12, §12.7.2).
// https://cses.fi/problemset/task/1111
//
// Longest palindromic substring, any one if there are ties.  Manacher's
// algorithm in O(n): transform s into t = #s(1)#s(2)#...#s(n)# so every
// palindrome in t has an odd length and a single center character;
// rad[i] = the largest k with t[i-k+1..i+k-1] a palindrome.  The mirror
// trick reuses the rightmost palindrome reached so far, [l, r]: for
// i <= r, rad[i] starts at min(rad[l+r-i], r-i+1) and only the excess
// is verified by direct comparison — the same "the window never moves
// backward" amortization as Chapter 10's sliding windows.
//
// Output conversion: a t-palindrome of radius k at center i contains
// exactly k-1 original characters; its first original character sits
// at t-index (i-k+1) rounded up to odd, i.e. original start
// (u-1)/2 with u = i-k+1 bumped to odd.
//
// Input:  one line — the string (a-z), n <= 10^6.
// Output: any longest palindromic substring (special judge).
#include <iostream>
#include <string>
#include <vector>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string s;
    if (!(cin >> s)) return 0;
    int n = (int)s.size();

    string t;
    t.reserve(2 * n + 1);
    t += '#';
    for (char c : s) {
        t += c;
        t += '#';
    }
    int m = (int)t.size();

    vector<int> rad(m, 0);
    int l = 0, r = 0;  // rightmost palindrome reached: t[l..r]
    for (int i = 0; i < m; i++) {
        int k = 1;
        if (i <= r) k = min(rad[l + r - i], r - i + 1);
        while (i - k >= 0 && i + k < m && t[i - k] == t[i + k]) k++;
        rad[i] = k;
        if (i + k - 1 > r) {
            l = i - k + 1;
            r = i + k - 1;
        }
    }

    int best_i = 0, best_len = 0;
    for (int i = 0; i < m; i++) {
        int len = rad[i] - 1;  // original characters inside
        if (len > best_len) {
            best_len = len;
            best_i = i;
        }
    }
    int u = best_i - best_len;  // = i - k + 1 with k = len + 1
    if (u % 2 == 0) u++;        // first ODD t-index inside the span
    int start = (u - 1) / 2;
    cout << s.substr(start, best_len) << "\n";
    return 0;
}