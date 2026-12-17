// OP 2.6 — Bracket balance and nesting depth 🟢
// One line: a string over ()[]{}, possibly empty.  Print "YES <depth>" if
// every bracket is properly matched and nested (depth = maximum nesting),
// or "NO" otherwise.  The idiom: a stack of openers — push on an opener,
// on a closer the top must be its matching opener, and depth is the
// running stack height (max tracked as it grows).  The stress oracle uses
// a DIFFERENT mechanism (repeatedly strip adjacent matched pairs until a
// fixpoint), so agreement between the two means something.
// Scale: length <= 10^5.
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string s;
    getline(cin, s);  // the empty line is valid input: getline fails, s stays ""
    stack<char> st;
    int depth = 0, max_depth = 0;
    bool ok = true;
    for (char c : s) {
        if (c == '(' || c == '[' || c == '{') {
            st.push(c);
            ++depth;
            max_depth = max(max_depth, depth);
        } else {
            char need = (c == ')') ? '(' : (c == ']') ? '[' : '{';
            if (st.empty() || st.top() != need) {
                ok = false;
                break;
            }
            st.pop();
            --depth;
        }
    }
    if (ok && st.empty()) cout << "YES " << max_depth << '\n';
    else cout << "NO\n";
    return 0;
}