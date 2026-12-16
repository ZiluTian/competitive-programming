// REF — Sprague-Grundy engine (reference component for Ch. 15 §15.1).
// The one algorithm behind every impartial game in this chapter:
//
//   g(position) = mex{ g(successor) : successor reachable in one move }
//
// with g(terminal) = 0, and the SUM-game rule: a disjoint sum of
// games is a win for the mover iff the XOR of the components' Grundy
// values is nonzero. This reference demonstrates the engine on three
// games whose values are known in closed form, so the output is a
// fixture that pins the machinery itself:
//
//   1. subtraction game {1, 2, 3}   — g(x) = x mod 4
//   2. subtraction game {1, 3, 4}   — the Stick Game move set
//   3. Wythoff's game               — zeros exactly at the Wythoff
//                                     pairs (1,2), (3,5), (4,7), ...
//
// Every value below is COMPUTED by the mex recursion, never looked up.
// Output format (pinned by fixtures):
//   subtraction {1,2,3}: <g(0..12) space-separated>
//   subtraction {1,3,4}: <g(0..20) space-separated>
//   wythoff: 11 rows, row a = <g(a,0..10) space-separated>
#include <iostream>
#include <vector>

// Generic engine: g[i] = mex{ g[i-p] : p in moves, p <= i } on 0..n.
std::vector<int> subtraction_grundy(int n, const std::vector<int>& moves) {
    std::vector<int> g(n + 1, 0);
    std::vector<char> seen(moves.size() + 2, 0);
    for (int i = 1; i <= n; i++) {
        std::fill(seen.begin(), seen.end(), 0);
        for (int p : moves)
            if (p <= i) {
                int gv = g[i - p];
                if (gv < (int)seen.size()) seen[gv] = 1;
            }
        int m = 0;
        while (m < (int)seen.size() && seen[m]) m++;
        g[i] = m;
    }
    return g;
}

// Generic engine for Wythoff's game on 0..n x 0..n (memoized mex).
std::vector<std::vector<int>> wythoff_grundy(int n) {
    std::vector<std::vector<int>> g(n + 1, std::vector<int>(n + 1, -1));
    // iterative: states depend only on strictly smaller states
    for (int a = 0; a <= n; a++) {
        for (int b = 0; b <= n; b++) {
            std::vector<char> seen(a + b + 2, 0);
            for (int j = 1; j <= a; j++) {
                int v = g[a - j][b];
                if (v >= 0 && v < (int)seen.size()) seen[v] = 1;
            }
            for (int j = 1; j <= b; j++) {
                int v = g[a][b - j];
                if (v >= 0 && v < (int)seen.size()) seen[v] = 1;
            }
            for (int j = 1; j <= a && j <= b; j++) {
                int v = g[a - j][b - j];
                if (v >= 0 && v < (int)seen.size()) seen[v] = 1;
            }
            int m = 0;
            while (m < (int)seen.size() && seen[m]) m++;
            g[a][b] = m;
        }
    }
    return g;
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    auto print_row = [](const std::vector<int>& v) {
        for (size_t i = 0; i < v.size(); i++) {
            std::cout << v[i];
            if (i + 1 < v.size()) std::cout << ' ';
        }
        std::cout << '\n';
    };

    std::cout << "subtraction {1,2,3}: ";
    print_row(subtraction_grundy(12, {1, 2, 3}));

    std::cout << "subtraction {1,3,4}: ";
    print_row(subtraction_grundy(20, {1, 3, 4}));

    std::cout << "wythoff:\n";
    auto g = wythoff_grundy(10);
    for (int a = 0; a <= 10; a++) {
        std::vector<int> row(11);
        for (int b = 0; b <= 10; b++) row[b] = g[a][b];
        print_row(row);
    }
    return 0;
}
