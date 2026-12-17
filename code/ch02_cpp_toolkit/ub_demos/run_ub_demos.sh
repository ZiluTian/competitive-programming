#!/usr/bin/env bash
# Build and run every UB demo with the sanitizer that catches it, printing
# each demo's real diagnostics.  This is the artifact Chapter 2 §2.6 cites:
# every sanitizer message quoted in the chapter comes from a run of this
# script (g++ 13.3.0, Ubuntu 24.04).
#
# Sanitizer map (the choice per bug class matters):
#   ub1 out-of-bounds      -> AddressSanitizer (memory errors)
#   ub2 signed overflow    -> UndefinedBehaviorSanitizer (default = report
#                             and recover, so the wrapped value shows too)
#   ub3 null dereference   -> AddressSanitizer (intercepts the SIGSEGV)
#   ub4 use-after-free     -> AddressSanitizer
#   ub5 uninitialized read -> NOT a sanitizer: the COMPILER warning
#                             -Wmaybe-uninitialized (-O2 -Wall -Wextra)
#
# Usage: ./run_ub_demos.sh
set -u
cd "$(dirname "$0")"

BUILD=build
mkdir -p "$BUILD"

run_demo() {
    local name="$1"; shift
    local src="$name.cpp"
    echo "============================================================== $name"
    if ! g++ -std=c++20 -g "$@" -Wall -Wextra -o "$BUILD/$name" "$src" 2>&1; then
        echo "COMPILE FAIL: $src"
        continue
    fi
    echo "-- run:"
    "$BUILD/$name" 2>&1
    echo "-- exit code: $?"
    echo
}

run_demo ub1_out_of_bounds    -fsanitize=address
run_demo ub2_signed_overflow  -fsanitize=undefined
run_demo ub3_null_deref       -fsanitize=address
run_demo ub4_use_after_free   -fsanitize=address

# ub5: the warning IS the point — show it, then show the program running.
echo "============================================================== ub5_uninitialized"
echo "-- compile (-O2 -Wall -Wextra; the warning is the diagnostic):"
g++ -std=c++20 -O2 -Wall -Wextra -o "$BUILD/ub5_uninitialized" ub5_uninitialized.cpp 2>&1
echo "-- run (the all-negative line is UB: whatever the stack slot held —"
echo "   five consecutive runs of this build printed -2, a relic of the"
echo "   input vector's last element; not a computed value):"
"$BUILD/ub5_uninitialized"
echo "-- exit code: $?"
echo