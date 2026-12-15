// OP 11.6 — Fractional Knapsack (ratio exchange; the 0/1 contrast)
// n items with weight w_i and value v_i; capacity W; you may take any
// FRACTION of an item (proportionally valued). Maximize the total value.
// Print the exact optimum: an integer if integral, else "p/q" in lowest
// terms.
//
// Greedy (§11.2): sort by value density v_i / w_i descending; fill the
// knapsack in that order, taking the last item fractionally.
//
// Proof (exchange): in any optimal solution, if some item j with higher
// density is not full while a lower-density item i has a fraction taken,
// swap a fraction eps from i to j: weight is unchanged, value changes by
// eps * (v_j/w_j - v_i/w_i) > 0 — strictly better, contradiction. So an
// optimal solution fills items in density order and has at most one
// fractional item. (Contrast: 0/1 knapsack — Chapter 8's Book Shop — has
// NO such exchange: a fraction of a big item may be untakeable, and the
// greedy fails there; DP is required. Fractional vs integral is exactly
// the boundary where the exchange argument lives or dies.)
//
// Exactness: comparisons use cross multiplication (v_i * w_j vs v_j * w_i,
// <= 10^12 — no floats); the final value is computed as one rational
// (S * w_last + rem * v_last) / w_last and reduced by gcd. Bounds:
// S <= 10^11, numerator <= 10^17 — long long is enough; __int128 is used
// for the products anyway as a habit worth copying.
#include <algorithm>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
using namespace std;

// __int128 has no operator<<; render it by hand (values here are >= 0).
static string to_string_i128(__int128 x) {
    if (x == 0) return "0";
    unsigned __int128 u = x < 0 ? (unsigned __int128)(-(x + 1)) + 1
                                : (unsigned __int128)x;
    string s;
    while (u > 0) { s += char('0' + (int)(u % 10)); u /= 10; }
    if (x < 0) s += '-';
    return string(s.rbegin(), s.rend());
}

// std::gcd rejects __int128 (is_integral_v is false); roll our own.
static __int128 gcd_i128(__int128 a, __int128 b) {
    if (a < 0) a = -a;
    if (b < 0) b = -b;
    while (b != 0) { __int128 t = a % b; a = b; b = t; }
    return a;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    long long W;
    cin >> n >> W;
    vector<pair<long long, long long>> items(n);   // (weight, value)
    for (int i = 0; i < n; ++i) cin >> items[i].first >> items[i].second;

    // density descending, by cross multiplication (exact)
    sort(items.begin(), items.end(), [](const auto& a, const auto& b) {
        return (__int128)a.second * b.first > (__int128)b.second * a.first;
    });

    __int128 S = 0;              // value of the fully taken items
    long long rem = W;
    int last = -1;
    for (int i = 0; i < n; ++i) {
        auto [w, v] = items[i];
        if (w <= rem) {
            rem -= w;
            S += v;
        } else {
            last = i;            // the one fractional item (if any)
            break;
        }
    }

    if (last < 0) {              // everything fits (or capacity spent exactly)
        cout << to_string_i128(S) << "\n";
        return 0;
    }
    auto [w, v] = items[last];
    // total = S + rem * v / w  =  (S * w + rem * v) / w
    __int128 num = S * w + (__int128)rem * v;
    __int128 den = w;
    __int128 g = gcd_i128(num, den);
    num /= g;
    den /= g;
    if (den == 1) cout << to_string_i128(num) << "\n";
    else {
        // print as p/q (guaranteed to fit in long long by the bounds above)
        cout << (long long)num << "/" << (long long)den << "\n";
    }
    return 0;
}
