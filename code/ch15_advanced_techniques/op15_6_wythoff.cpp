// OP 15.6 — Wythoff's game: who wins? (original problem).
// Input: t (1 <= t <= 1e4), then t lines "a b" (0 <= a, b <= 300): two
// piles. A move removes ANY positive number of coins from ONE pile, or
// the SAME positive number from BOTH. The player who takes the last
// coin wins; a player facing (0, 0) loses. Print "first"/"second" per
// query.
//
// Solution: Sprague-Grundy by memoized mex over the move tree.
// g(a, b) = mex{ g(a-j, b) : 1<=j<=a }  U  { g(a, b-j) : 1<=j<=b }
//            U { g(a-j, b-j) : 1<=j<=min(a,b) }.
// First wins iff g(a, b) != 0. The zero positions are the Wythoff
// pairs (0,0), (1,2), (3,5), (4,7), (6,10), ... — the cold positions
// are Beatty sequences floor(m*phi), floor(m*phi^2); the DP redis-
// covers them without ever mentioning the golden ratio.
// Memo shared across queries: at most 301*301 states, each with
// O(a+b+min(a,b)) options — well under a second in total.
//
// The mex scan uses a FRESH local seen-vector per state. An earlier
// version shared ONE global mark array across every grundy() call,
// never clearing it between states — and that is WRONG here: marks
// leaked between states. Every state that can move to (0, 0) marks
// seen[0] — such states are everywhere in the tree — so once the
// first of them ran, every later scan skipped that phantom 0 and
// reported mex >= 1: cold positions called winning. The stress suite
// caught it on (14, 23), a Wythoff cold position the program
// confidently called a first-player win. (A leaked mark can only ADD
// seen values, so the corruption flips cold positions to winners and
// never the reverse.) The mark array IS safe in the iterative DPs
// (p15_4, op15_1) — nothing you call can mutate it between a state's
// marks and its scan. Recursion + shared mark array = pitfall §15.9.
#include <iostream>
#include <vector>

const int N = 300;
int memo[N + 1][N + 1];   // -1 = uncomputed

int grundy(int a, int b) {
    if (a > b) { int t = a; a = b; b = t; }  // the game is symmetric
    if (memo[a][b] >= 0) return memo[a][b];
    // distinct successor values <= a + b + min(a,b) <= a + 2b (a <= b),
    // so this size can never clip a value the mex could reach
    std::vector<char> seen(a + 2 * b + 2, 0);
    for (int j = 1; j <= a; j++) {
        int v = grundy(a - j, b);
        if (v < (int)seen.size()) seen[v] = 1;
    }
    for (int j = 1; j <= b; j++) {
        int v = grundy(a, b - j);
        if (v < (int)seen.size()) seen[v] = 1;
    }
    for (int j = 1; j <= a; j++) {  // j <= min(a, b) since a <= b
        int v = grundy(a - j, b - j);
        if (v < (int)seen.size()) seen[v] = 1;
    }
    int m = 0;
    while (m < (int)seen.size() && seen[m]) m++;
    return memo[a][b] = m;
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    for (int i = 0; i <= N; i++)
        for (int j = 0; j <= N; j++) memo[i][j] = -1;
    int t;
    if (!(std::cin >> t)) return 0;
    while (t--) {
        int a, b;
        std::cin >> a >> b;
        std::cout << (grundy(a, b) ? "first" : "second") << '\n';
    }
    return 0;
}
