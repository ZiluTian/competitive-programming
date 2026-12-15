#!/usr/bin/env bash
# Compile every solution and diff its output against tests/<name>*.out.
# Usage: ./run_tests.sh          (override compiler: CXX=clang++ ./run_tests.sh)
set -u
cd "$(dirname "$0")"

CXX=${CXX:-g++}
CXXFLAGS=${CXXFLAGS:--std=c++20 -O2 -Wall -Wextra}
BUILD=build
mkdir -p "$BUILD"

pass=0
fail=0

for src in *.cpp; do
    name="${src%.cpp}"
    if ! $CXX $CXXFLAGS -o "$BUILD/$name" "$src"; then
        echo "COMPILE FAIL: $src"
        fail=$((fail + 1))
        continue
    fi
    found=0
    for tin in tests/"$name"*.in; do
        [ -e "$tin" ] || continue
        found=1
        tout="${tin%.in}.out"
        if got=$("$BUILD/$name" < "$tin" 2>/dev/null) && [ "$got" = "$(cat "$tout")" ]; then
            echo "PASS  $name  < $(basename "$tin")"
            pass=$((pass + 1))
        else
            echo "FAIL  $name  < $(basename "$tin")"
            echo "  expected:"; sed 's/^/    /' "$tout"
            echo "  got:";      echo "$got" | sed 's/^/    /'
            fail=$((fail + 1))
        fi
    done
    [ "$found" -eq 1 ] || echo "SKIP  $name (no tests)"
done

echo "----------------------------------------"
echo "$pass passed, $fail failed"
[ "$fail" -eq 0 ]