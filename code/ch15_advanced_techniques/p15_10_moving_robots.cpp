// P15.10 — CSES 1726 "Moving Robots" (https://cses.fi/problemset/task/1726)
// Paraphrased: an 8x8 chessboard has one robot on every square. Each
// robot independently makes k steps (1 <= k <= 100); each step moves
// one square left/right/up/down, chosen uniformly among the directions
// that stay on the board (no self-loops, no leaving the board).
// Compute the EXPECTED NUMBER OF EMPTY SQUARES after k steps. Print
// rounded to six decimal places.
//
// Solution: linearity of expectation over the 64 target squares, and
// INDEPENDENCE across robots:
//   E[empty] = sum over squares t of P(t empty)
//            = sum over t of prod over start squares s of (1 - p_s(t)),
// where p_s(t) = probability of a single random walk from s landing on
// t after k steps. Each p_s(t) comes from a k-step distribution DP on
// the 64-square graph (transition 1/deg(v), deg in {2, 3, 4}).
// 64 walks x k steps x 64 squares x 4 transitions ~ 1.6e6 ops.
// (Official example: k=10 gives 23.120740.)
#include <cmath>
#include <cstdio>
#include <vector>

int main() {
    int k;
    if (std::scanf("%d", &k) != 1) return 0;

    // neighbors + degrees on the 8x8 board, square id = r * 8 + c
    std::vector<std::vector<int>> adj(64);
    for (int r = 0; r < 8; r++)
        for (int c = 0; c < 8; c++) {
            int v = r * 8 + c;
            int dr[] = {-1, 1, 0, 0}, dc[] = {0, 0, -1, 1};
            for (int d = 0; d < 4; d++) {
                int nr = r + dr[d], nc = c + dc[d];
                if (nr >= 0 && nr < 8 && nc >= 0 && nc < 8)
                    adj[v].push_back(nr * 8 + nc);
            }
        }

    // p[s][t] = walk from s lands on t after k steps
    std::vector<std::vector<double>> p(64, std::vector<double>(64, 0.0));
    for (int s = 0; s < 64; s++) {
        std::vector<double> d(64, 0.0), q(64);
        d[s] = 1.0;
        for (int step = 0; step < k; step++) {
            std::fill(q.begin(), q.end(), 0.0);
            for (int v = 0; v < 64; v++) {
                if (d[v] == 0.0) continue;  // parity zeroes stay zero
                double share = d[v] / (double)adj[v].size();
                for (int w : adj[v]) q[w] += share;
            }
            d.swap(q);
        }
        p[s] = d;
    }

    double ans = 0.0;
    for (int t = 0; t < 64; t++) {
        double empty = 1.0;
        for (int s = 0; s < 64; s++) empty *= (1.0 - p[s][t]);
        ans += empty;
    }
    std::printf("%.6f\n", ans);
    return 0;
}
