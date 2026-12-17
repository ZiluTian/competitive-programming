// ref_stl_demo.cpp — Chapter 2 §2.3 reference component: the essential STL,
// one block per container.  Fixed demo (reads nothing from stdin); every
// output line is deterministic and pinned by tests/ref_stl_demo.out.
//
// This is the chapter's §2.3 demo: for each container, construct, exercise
// the operations that matter in a contest, and print the result.  Two
// honesty rules this file lives by:
//   - The unordered_map block NEVER prints iteration order.  That order is
//     unspecified (it varies between library versions and runs), so printing
//     it would be printing something non-reproducible; the block sorts the
//     keys before printing, which is the honest way to show contents.
//   - No block executes undefined behavior.  The overflow classes are
//     demonstrated by ref_overflow_demo with well-defined operations only,
//     and by ub_demos/ under sanitizers.
#include <bits/stdc++.h>
using namespace std;

int main() {
    // ---- vector: the default array ----
    vector<int> v = {5, 3, 5, 1};
    v.push_back(4);
    sort(v.begin(), v.end());
    cout << "vector: size=" << v.size() << " contents=";
    for (int x : v) cout << x << ' ';
    cout << "front=" << v.front() << " back=" << v.back() << '\n';

    // ---- string: a vector<char> with syntax ----
    string s = "competitive";
    cout << "string: size=" << s.size()
         << " substr(0,4)=" << s.substr(0, 4)
         << " find(\"pet\")=" << s.find("pet")
         << " s[2]=" << s[2] << '\n';
    s += "!";
    cout << "string: after append size=" << s.size()
         << " back=" << s.back() << '\n';

    // ---- array: fixed size, no heap, no size() surprises ----
    array<int, 5> arr = {9, 1, 4, 1, 5};
    sort(arr.begin(), arr.end());
    cout << "array: size=" << arr.size() << " sorted=";
    for (int x : arr) cout << x << ' ';
    cout << "get<2>=" << get<2>(arr) << '\n';

    // ---- tuple: structured bindings + lexicographic ordering ----
    tuple<int, string, double> t = {3, "three", 3.5};
    auto [num, word, real] = t;
    cout << "tuple: " << num << ' ' << word << ' ' << real << '\n';
    vector<pair<int, string>> ranked = {{2, "bob"}, {1, "alice"}, {2, "amy"}};
    sort(ranked.begin(), ranked.end());  // lexicographic: (1,alice) (2,amy) (2,bob)
    cout << "tuple: sorted pairs:";
    for (auto& [score, name] : ranked) cout << ' ' << score << ':' << name;
    cout << '\n';

    // ---- deque: push_front AND push_back in O(1) ----
    deque<int> dq = {2, 3};
    dq.push_front(1);
    dq.push_back(4);
    cout << "deque: size=" << dq.size()
         << " front=" << dq.front() << " back=" << dq.back() << '\n';

    // ---- set / map: sorted, deduplicated, logarithmic ----
    set<int> st = {5, 1, 5, 3};
    cout << "set: contents=";
    for (int x : st) cout << x << ' ';  // sorted AND deduplicated: 1 3 5
    cout << "count(5)=" << st.count(5) << " count(4)=" << st.count(4) << '\n';
    map<string, int> cnt;
    cnt["pear"] = 2;
    cnt["apple"] = 3;
    cnt["pear"] = 5;
    cout << "map: in key order:";
    for (auto& [fruit, n] : cnt) cout << ' ' << fruit << '=' << n;
    cout << '\n';

    // ---- unordered_map: hash order is UNSPECIFIED — sort before printing ----
    unordered_map<string, int> um = {{"pear", 2}, {"apple", 3}};
    um["pear"] = 7;
    vector<string> keys;
    for (auto& [fruit, n] : um) keys.push_back(fruit);  // order unspecified!
    sort(keys.begin(), keys.end());                     // ...so sort before printing
    cout << "unordered_map: size=" << um.size()
         << " count(\"pear\")=" << um.count("pear")
         << " count(\"banana\")=" << um.count("banana")
         << " keys(sorted)=";
    for (auto& k : keys) cout << ' ' << k;
    cout << '\n';

    // ---- priority_queue: max-heap by default; greater<> flips it ----
    priority_queue<int> maxheap;
    for (int x : {3, 9, 1, 7}) maxheap.push(x);
    cout << "priority_queue: max-heap pops:";
    while (!maxheap.empty()) {
        cout << ' ' << maxheap.top();
        maxheap.pop();
    }
    cout << '\n';
    priority_queue<int, vector<int>, greater<int>> minheap;
    for (int x : {3, 9, 1, 7}) minheap.push(x);
    cout << "priority_queue: min-heap pops:";
    while (!minheap.empty()) {
        cout << ' ' << minheap.top();
        minheap.pop();
    }
    cout << '\n';

    // ---- bitset: fixed-size bit vectors with whole-word operations ----
    bitset<8> b("00001101");  // string form is MOST-significant first: bits {0, 2, 3}
    cout << "bitset: to_string=" << b.to_string()
         << " count=" << b.count() << '\n';
    b.flip(1);  // bit 1 was 0 -> now 1: bits {0, 1, 2, 3}
    b.set(5);   // bits {0, 1, 2, 3, 5}
    cout << "bitset: after flip(1) set(5) to_string=" << b.to_string() << '\n';
    bitset<8> c("00000111");  // bits {0, 1, 2}
    cout << "bitset: b&c=" << (b & c).to_string()
         << " b|c=" << (b | c).to_string()
         << " b^c=" << (b ^ c).to_string() << '\n';
    cout << "bitset: b<<2=" << (b << 2).to_string()
         << " test(4)=" << b.test(4) << '\n';
    return 0;
}