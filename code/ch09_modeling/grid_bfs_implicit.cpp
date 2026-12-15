// Reference implementation — implicit-grid BFS (Ch. 9 §9.1, §9.4)
//
// The chapter's baseline primitive: a grid with 'S' and 'T' (and walls
// '#') is a graph you BUILD, not one you read — vertices are the open
// cells, edges are the four offsets.  Prints the shortest distance and
// one shortest path as a move string (U/D/L/R), or -1.
//
// Input:  n m, then n lines of m characters.
// Output: distance on line 1, move string on line 2 (empty if S == T),
//         or -1 when T is unreachable.
#include <algorithm>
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
    const char mv[4] = {'U', 'D', 'L', 'R'};

    int sr = -1, sc = -1, tr = -1, tc = -1;
    for (int i = 0; i < n; ++i)
        for (int j = 0; j < m; ++j) {
            if (grid[i][j] == 'S') sr = i, sc = j;
            if (grid[i][j] == 'T') tr = i, tc = j;
        }

    // BFS over the implicit graph; pdir[cell] = the move that entered it,
    // which doubles as the BFS-tree parent pointer.
    vector<vector<int>> dist(n, vector<int>(m, -1));
    vector<vector<int>> pdir(n, vector<int>(m, -1));
    queue<pair<int, int>> q;
    dist[sr][sc] = 0;
    q.push({sr, sc});
    while (!q.empty()) {
        auto [r, c] = q.front();
        q.pop();
        for (int d = 0; d < 4; ++d) {
            int nr = r + dr[d], nc = c + dc[d];
            if (nr < 0 || nr >= n || nc < 0 || nc >= m) continue;
            if (grid[nr][nc] == '#' || dist[nr][nc] != -1) continue;
            dist[nr][nc] = dist[r][c] + 1;
            pdir[nr][nc] = d;
            q.push({nr, nc});
        }
    }

    if (dist[tr][tc] == -1) {
        cout << -1 << '\n';
        return 0;
    }
    cout << dist[tr][tc] << '\n';

    string path;
    int r = tr, c = tc;
    while (!(r == sr && c == sc)) {
        int d = pdir[r][c];
        path += mv[d];
        r -= dr[d];
        c -= dc[d];
    }
    reverse(path.begin(), path.end());
    cout << path << '\n';
    return 0;
}