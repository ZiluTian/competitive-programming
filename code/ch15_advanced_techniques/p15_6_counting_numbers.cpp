// P15.6 — CSES 2220 "Counting Numbers" (https://cses.fi/problemset/task/2220)
// Paraphrased: count the integers in [a, b] (0 <= a <= b <= 1e18) with
// NO two adjacent digits equal. One query per input.
//
// Solution: digit DP. f(x) = count of valid numbers in [0, x]; answer
// = f(b) - f(a-1) with f(-1) = 0. Digits of x are scanned left to
// right with three pieces of state:
//   pos    — current digit position
//   last   — the digit placed just before pos (or -1 if none yet)
//   tight  — whether the prefix so far equals x's prefix (if not, the
//            remaining digits are free: 0..9)
// plus a "started" flag: leading zeros are PADDING (the number 12 is
// written "0012" in a fixed-width scan) and padding zeros must not
// count as digits — the constraint applies only to real digits.
// Convention (matches the standard treatment of this problem): 0 is
// counted — a single digit has no adjacent pair, vacuously valid. The
// statement does not say; if a judge disagrees, the fix is one line
// (skip x = 0 in f).
// Memoized on (pos, last, started) for the free (non-tight) path;
// the tight path is a single chain. 19 digits x 11 last-states.
#include <iostream>
#include <string>
#include <vector>

long long memo[20][11][2];   // [pos][last+1][started]
bool done[20][11][2];
std::string X;

long long dfs(int pos, int last, bool tight, bool started) {
    if (pos == (int)X.size()) return 1;  // any completed prefix is valid
    if (!tight && done[pos][last + 1][started])
        return memo[pos][last + 1][started];
    int limit = tight ? X[pos] - '0' : 9;
    long long total = 0;
    for (int d = 0; d <= limit; d++) {
        if (d == 0 && !started) {
            // padding zero: the number has not started yet
            total += dfs(pos + 1, -1, tight && d == limit, false);
        } else if (started && d == last) {
            continue;  // adjacent equal digits — dead branch
        } else {
            total += dfs(pos + 1, d, tight && d == limit, true);
        }
    }
    if (!tight) {
        done[pos][last + 1][started] = true;
        memo[pos][last + 1][started] = total;
    }
    return total;
}

long long f(long long x) {
    if (x < 0) return 0;
    X = std::to_string(x);
    for (auto& row : memo)
        for (auto& cell : row)
            for (auto& b : cell) b = 0;
    for (auto& row : done)
        for (auto& cell : row)
            for (auto& b : cell) b = false;
    return dfs(0, -1, true, false);
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    long long a, b;
    if (!(std::cin >> a >> b)) return 0;
    std::cout << f(b) - f(a - 1) << '\n';
    return 0;
}
