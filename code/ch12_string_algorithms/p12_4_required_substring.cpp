// P12.4 — CSES 1112 "Required Substring" (Chapter 12, §12.3.5).
// https://cses.fi/problemset/task/1112
//
// Count strings of length n over A-Z that CONTAIN the given pattern of
// length m.  Complementary counting: answer = 26^n - (# strings that
// AVOID the pattern).  Avoiding strings are counted by a DP whose state
// is the KMP automaton state of the pattern: state j = "the longest
// prefix of the pattern that is a suffix of what we've built has
// length j".  Transitions use the pattern's failure function to form
// the goto table; any transition into state m means the pattern just
// occurred, so those strings are dropped from the avoid-count.
//
// O(n * m * 26) = 2.6e6 for the worst constraints (n <= 1000, m <= 100).
//
// Input:  line 1 = n, line 2 = pattern (A-Z uppercase).
// Output: number of containing strings modulo 10^9+7.
#include <array>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

const long long MOD = 1000000007LL;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    string pat;
    if (!(cin >> n >> pat)) return 0;
    int m = (int)pat.size();

    // 26^n mod MOD.
    long long total = 1;
    for (int i = 0; i < n; i++) total = total * 26 % MOD;
    if (m > n) {  // a longer pattern cannot occur in a shorter string
        cout << 0 << "\n";
        return 0;
    }

    // Failure function of the pattern.
    vector<int> pi(m, 0);
    for (int i = 1; i < m; i++) {
        int j = pi[i - 1];
        while (j > 0 && pat[i] != pat[j]) j = pi[j - 1];
        if (pat[i] == pat[j]) j++;
        pi[i] = j;
    }

    // Goto table aut[j][c] for safe states j = 0..m-1.
    // State m (full match) is absorbing-and-forbidden: never stored.
    vector<array<int, 26>> aut(m);
    for (int j = 0; j < m; j++) {
        for (int c = 0; c < 26; c++) {
            if (pat[j] == 'A' + c) {
                aut[j][c] = j + 1;  // may be m: occurrence -> dropped
            } else {
                aut[j][c] = (j == 0) ? 0 : aut[pi[j - 1]][c];
            }
        }
    }

    // dp[j] = number of avoid-strings of the current length ending in
    // automaton state j.  Start: the empty string, state 0.
    vector<long long> dp(m, 0), ndp(m, 0);
    dp[0] = 1;
    for (int step = 0; step < n; step++) {
        fill(ndp.begin(), ndp.end(), 0LL);
        for (int j = 0; j < m; j++) {
            if (!dp[j]) continue;
            for (int c = 0; c < 26; c++) {
                int t = aut[j][c];
                if (t < m) ndp[t] = (ndp[t] + dp[j]) % MOD;
                // t == m: pattern occurred — excluded from avoid-count
            }
        }
        dp.swap(ndp);
    }
    long long avoid = 0;
    for (int j = 0; j < m; j++) avoid = (avoid + dp[j]) % MOD;

    long long ans = (total - avoid % MOD + MOD) % MOD;
    cout << ans << "\n";
    return 0;
}