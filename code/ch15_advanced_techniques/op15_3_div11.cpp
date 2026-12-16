// OP 15.3 — Digit DP with a modulus state: multiples of 11 (original
// problem). Input: a, b (0 <= a <= b <= 1e18). Output: the count of x
// in [a, b] with 11 | x. Convention: 0 IS counted (0 = 11*0 — unlike
// P15.6's vacuous-truth convention this one is plain arithmetic).
//
// Solution: the same tight/free digit-DP skeleton as P15.6, with the
// "last digit" state replaced by the value MOD 11: building the number
// left to right, mod' = (mod*10 + d) mod 11. Leading zeros need no
// "started" flag here — padding zeros contribute 0 to the modulus,
// exactly as they contribute nothing to the value. At the end, count
// completions with mod == 0. Answer = f(b) - f(a-1), f(-1) = 0.
// Memoized on (pos, mod) for the free path: 19 x 11 states.
#include <iostream>
#include <string>
#include <vector>

long long memo[20][11];
bool done[20][11];
std::string X;

long long dfs(int pos, int mod, bool tight) {
    if (pos == (int)X.size()) return mod == 0 ? 1 : 0;
    if (!tight && done[pos][mod]) return memo[pos][mod];
    int limit = tight ? X[pos] - '0' : 9;
    long long total = 0;
    for (int d = 0; d <= limit; d++)
        total += dfs(pos + 1, (mod * 10 + d) % 11, tight && d == limit);
    if (!tight) {
        done[pos][mod] = true;
        memo[pos][mod] = total;
    }
    return total;
}

long long f(long long x) {
    if (x < 0) return 0;
    X = std::to_string(x);
    for (auto& row : memo)
        for (auto& v : row) v = 0;
    for (auto& row : done)
        for (auto& v : row) v = false;
    return dfs(0, 0, true);
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    long long a, b;
    if (!(std::cin >> a >> b)) return 0;
    std::cout << f(b) - f(a - 1) << '\n';
    return 0;
}
