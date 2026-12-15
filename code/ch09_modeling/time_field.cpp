// Reference implementation — the time field (Ch. 9 §9.5, Case Study I)
//
// Multi-source BFS primitive: every 'M' cell seeds a wavefront at time
// 0; the field mt[r][c] is the earliest turn at which some monster
// could stand on (r, c).  Walls '#' block; unreachable cells stay -1.
// Prints the field as an n x m grid of integers.
//
// This is the "run the clock backwards" move: instead of asking where
// the monsters ARE, ask when they COULD BE — one number per cell that
// summarizes every monster strategy at once.
//
// Input:  n m, then n lines of m characters over {., #, M}.
// Output: n lines of m space-separated integers.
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

    const int dr[4] = {-1, 1, 0, 0};
    const int dc[4] = {0, 0, -1, 1};

    vector<vector<int>> mt(n, vector<int>(m, -1));
    queue<pair<int, int>> q;
    for (int i = 0; i < n; ++i)
        for (int j = 0; j < m; ++j)
            if (grid[i][j] == 'M') {
                mt[i][j] = 0;
                q.push({i, j});
            }
    while (!q.empty()) {
        auto [r, c] = q.front();
        q.pop();
        for (int d = 0; d < 4; ++d) {
            int nr = r + dr[d], nc = c + dc[d];
            if (nr < 0 || nr >= n || nc < 0 || nc >= m) continue;
            if (grid[nr][nc] == '#' || mt[nr][nc] != -1) continue;
            mt[nr][nc] = mt[r][c] + 1;
            q.push({nr, nc});
        }
    }

    for (int i = 0; i < n; ++i) {
        for (int j = 0; j < m; ++j)
            cout << mt[i][j] << " \n"[j == m - 1];
    }
    return 0;
}