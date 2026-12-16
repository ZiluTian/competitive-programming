// P15.4 — CSES 1729 "Stick Game" (https://cses.fi/problemset/task/1729)
// Paraphrased: one heap of sticks; a set P of k allowed move sizes
// (1 in P, all distinct, p_i <= n) determines the legal moves: remove
// any number of sticks in P. The player who removes the last stick
// WINS. For each heap size 1..n print W (first player wins) or L
// (second wins). n <= 1e6, k <= 100.
//
// Solution: subtraction-game DP. g[i] = mex{ g[i-p] : p in P, p <= i },
// g[0] = 0 (terminal). Position i is winning iff g[i] != 0. Since g[i]
// is the mex of at most k values, g[i] <= k, so a stamp array of size
// k+2 suffices. O(n*k) time, O(n + k) memory.
#include <iostream>
#include <vector>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    int n, k;
    if (!(std::cin >> n >> k)) return 0;
    std::vector<int> p(k);
    for (int i = 0; i < k; i++) std::cin >> p[i];

    std::vector<int> g(n + 1, 0);
    // seen[v] = iteration stamp; a value counts as seen iff stamp matches
    std::vector<int> seen(k + 2, -1);
    for (int i = 1; i <= n; i++) {
        for (int j = 0; j < k; j++) {
            if (p[j] <= i) {
                int v = g[i - p[j]];
                if (v <= k) seen[v] = i;  // g values are <= k by induction
            }
        }
        int m = 0;
        while (m <= k && seen[m] == i) m++;
        g[i] = m;
    }

    std::string out;
    out.reserve(n);
    for (int i = 1; i <= n; i++) out += (g[i] ? 'W' : 'L');
    std::cout << out << '\n';
    return 0;
}
