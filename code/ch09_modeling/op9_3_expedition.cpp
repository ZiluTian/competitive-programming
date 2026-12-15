// OP 9.3 — Expedition (original, Ch. 9 §9.4)
//
// A cave map (n x m, 1 <= n, m <= 100): '#' rock, '.' floor, 'S' start,
// 'T' target, and up to three keyed doors: '1', '2', '3' are key
// pickups; 'A', 'B', 'C' are doors that open only if you carry the
// matching key (A<->1, B<->2, C<->3).  Keys are consumed on pickup
// (each key cell can be taken once — stepping on it adds the bit).
// Find the shortest path S -> T, or -1.
//
// Modeling move (state augmentation — the Chapter 7 §7.11 promise):
// "did you take the key?" is a bit of state the map does not show.
// Add it to every vertex: the real graph has (r, c, mask) vertices,
// mask in 0..7, and plain BFS runs on the enlarged graph.  8 * n * m
// states is still tiny.
#include <iostream>
#include <queue>
#include <string>
#include <vector>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    cin >> n >> m;
    vector<string> grid(n);
    for (int i = 0; i < n; ++i) cin >> grid[i];

    auto key_bit = [](char c) { return c == '1' ? 1 : c == '2' ? 2 : c == '3' ? 4 : 0; };
    auto door_bit = [](char c) { return c == 'A' ? 1 : c == 'B' ? 2 : c == 'C' ? 4 : 0; };

    int sr = -1, sc = -1, tr = -1, tc = -1;
    for (int i = 0; i < n; ++i)
        for (int j = 0; j < m; ++j) {
            if (grid[i][j] == 'S') sr = i, sc = j;
            if (grid[i][j] == 'T') tr = i, tc = j;
        }

    const int dr[4] = {-1, 1, 0, 0};
    const int dc[4] = {0, 0, -1, 1};

    // dist[r][c][mask]
    vector dist(n, vector<vector<int>>(m, vector<int>(8, -1)));
    queue<tuple<int, int, int, int>> q;  // r, c, mask, time
    dist[sr][sc][0] = 0;
    q.push({sr, sc, 0, 0});
    while (!q.empty()) {
        auto [r, c, mask, t] = q.front();
        q.pop();
        for (int d = 0; d < 4; ++d) {
            int nr = r + dr[d], nc = c + dc[d];
            if (nr < 0 || nr >= n || nc < 0 || nc >= m) continue;
            char ch = grid[nr][nc];
            if (ch == '#') continue;
            int db = door_bit(ch);
            if (db && !(mask & db)) continue;  // locked door
            int nmask = mask | key_bit(ch);
            if (dist[nr][nc][nmask] != -1) continue;
            dist[nr][nc][nmask] = t + 1;
            if (nr == tr && nc == tc) {  // BFS layers: first hit is optimal
                cout << t + 1 << '\n';
                return 0;
            }
            q.push({nr, nc, nmask, t + 1});
        }
    }
    cout << -1 << '\n';
    return 0;
}