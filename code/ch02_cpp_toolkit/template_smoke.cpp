// template_smoke.cpp — the template's smoke test: include
// template/template.hpp and exercise every piece of it on fixed data.
// Fixed demo (reads nothing from stdin); pinned by
// tests/template_smoke.out.  If this program passes, the template
// compiles clean under -Wall -Wextra and its helpers behave.
#include "template/template.hpp"

int main() {
    init_io();
    // The typedefs are what they claim (checked at compile time):
    static_assert(is_same<ll, long long>::value, "ll must be long long");
    static_assert(is_same<ull, unsigned long long>::value, "ull");
    static_assert(is_same<vi, vector<int>>::value, "vi");
    static_assert(is_same<vll, vector<ll>>::value, "vll");
    static_assert(is_same<pi, pair<int, int>>::value, "pi");
    static_assert(is_same<vpi, vector<pi>>::value, "vpi");
    // print128: a product past int64, then a negative:
    print128((__int128)1000000000000000000LL * 1000000000000000000LL);
    cout << '\n';
    print128(-42);
    cout << '\n';
    // floordiv / ceildiv on both signs:
    cout << floordiv(-7, 2) << ' ' << ceildiv(-7, 2) << ' '
         << floordiv(7, 3) << ' ' << ceildiv(10, 3) << '\n';
    return 0;
}