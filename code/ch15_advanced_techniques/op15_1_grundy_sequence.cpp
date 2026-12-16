// OP 15.1 — Grundy numbers of a subtraction game (original problem).
// Input: n (heap size bound, 1 <= n <= 1e5), k (1 <= k <= 100), then k
// distinct move sizes p_i (1 <= p_i <= n). Output the FULL Sprague-
// Grundy sequence g(1), g(2), ..., g(n) space-separated (not just the
// W/L verdicts of Stick Game P15.4 — the values themselves).
//
// g[0] = 0 (terminal); g[i] = mex{ g[i-p] : p in P, p <= i }. Every
// g[i] <= k (mex of at most k values), so values fit in a char.
// O(n*k).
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
    std::vector<int> seen(k + 2, -1);  // stamp array for the mex scan
    for (int i = 1; i <= n; i++) {
        for (int j = 0; j < k; j++) {
            if (p[j] <= i) {
                int v = g[i - p[j]];
                if (v <= k) seen[v] = i;
            }
        }
        int m = 0;
        while (m <= k && seen[m] == i) m++;
        g[i] = m;
    }

    for (int i = 1; i <= n; i++) {
        std::cout << g[i];
        if (i < n) std::cout << ' ';
    }
    std::cout << '\n';
    return 0;
}
