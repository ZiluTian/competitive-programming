// CSES 1194 "Monsters" — https://cses.fi/problemset/task/1194
//
// You ('A') and the monsters ('M') move simultaneously, one step per
// turn, through a labyrinth of walls ('#').  Reach any boundary square
// without ever sharing a square with a monster.  Your plan must work
// against ANY monster strategy — the monsters know your path.
// n, m <= 1000.
//
// Modeling move (run the clock backwards — the chapter's Case Study I):
// "the monsters know your path" sounds adversarial, but it collapses the
// game: a monster's power is exactly its earliest arrival time at each
// cell, computable with one multi-source BFS from all monsters.  A cell
// is safe for you at time t iff mt[cell] > t ("may take one step" = monsters
// may also wait, so once a monster can reach a cell it can hold it).
// Then your escape is an ordinary BFS where entering a cell at time t+1
// requires mt[cell] > t+1.  Two BFS passes, O(n*m).
#include <algorithm>
#include <iostream>
#include <queue>
#include <string>
#include <tuple>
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

    // --- monster earliest-arrival field (multi-source BFS) ---
    // UNREACH = cells no monster can ever stand on: they are safe for
    // you at every time, so they must NOT be treated as -1 (which would
    // read as "a monster is here at time -1" and block you forever).
    const int UNREACH = 1000000000;
    vector mt(n, vector<int>(m, UNREACH));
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
            if (grid[nr][nc] == '#' || mt[nr][nc] != UNREACH) continue;
            mt[nr][nc] = mt[r][c] + 1;
            q.push({nr, nc});
        }
    }

    // --- your BFS: enter (nr, nc) at time t+1 only if mt > t+1 ---
    int sr = -1, sc = -1;
    for (int i = 0; i < n; ++i)
        for (int j = 0; j < m; ++j)
            if (grid[i][j] == 'A') sr = i, sc = j;

    auto on_boundary = [&](int r, int c) {
        return r == 0 || r == n - 1 || c == 0 || c == m - 1;
    };

    if (on_boundary(sr, sc)) {  // already escaped before the first move
        cout << "YES\n0\n\n";
        return 0;
    }

    vector<vector<int>> parent(n, vector<int>(m, -1));      // flat: r*m + c
    vector<vector<char>> move_dir(n, vector<char>(m, -1));  // which move entered
    vector<vector<char>> visited(n, vector<char>(m, 0));
    visited[sr][sc] = 1;
    queue<tuple<int, int, int>> bq;  // r, c, time
    bq.push({sr, sc, 0});
    bool escaped = false;
    int er = -1, ec = -1;
    while (!bq.empty() && !escaped) {
        auto [r, c, t] = bq.front();
        bq.pop();
        for (int d = 0; d < 4; ++d) {
            int nr = r + dr[d], nc = c + dc[d];
            if (nr < 0 || nr >= n || nc < 0 || nc >= m) continue;
            if (grid[nr][nc] == '#' || visited[nr][nc]) continue;
            if (mt[nr][nc] <= t + 1) continue;  // a monster can be here at t+1
            visited[nr][nc] = 1;
            parent[nr][nc] = r * m + c;
            move_dir[nr][nc] = d;
            if (on_boundary(nr, nc)) {
                escaped = true;
                er = nr;
                ec = nc;
                break;
            }
            bq.push({nr, nc, t + 1});
        }
    }

    if (!escaped) {
        cout << "NO\n";
        return 0;
    }

    // reconstruct: walk parents back to the start, then reverse
    string path;
    int r = er, c = ec;
    while (!(r == sr && c == sc)) {
        path += mv[(int)move_dir[r][c]];
        int p = parent[r][c];
        r = p / m;
        c = p % m;
    }
    reverse(path.begin(), path.end());
    cout << "YES\n" << path.size() << '\n' << path << '\n';
    return 0;
}