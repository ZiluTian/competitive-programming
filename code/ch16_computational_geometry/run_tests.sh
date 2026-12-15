#!/usr/bin/env bash
# Compile every solution and check its output against tests/.
# Two test modes:
#   exact   - diff stdout against tests/<name>*.out (unique-answer problems)
#   checker - if tests/<name>.check.py exists, pipe stdout to it:
#             python3 tests/<name>.check.py <input-file> -
#             exit 0 = valid.  Used for problems whose judge accepts ANY
#             valid solution (CSES 2195: "you can print the points in any
#             order"), mirroring the official special judge.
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
    checker=""
    [ -f "tests/$name.check.py" ] && checker="tests/$name.check.py"
    for tin in tests/"$name"*.in; do
        [ -e "$tin" ] || continue
        found=1
        tout="${tin%.in}.out"
        if got=$("$BUILD/$name" < "$tin" 2>/dev/null); then
            if [ -n "$checker" ]; then
                if printf '%s\n' "$got" | python3 "$checker" "$tin" - >/dev/null 2>&1; then
                    echo "PASS  $name  < $(basename "$tin")  (checker)"
                    pass=$((pass + 1))
                else
                    echo "FAIL  $name  < $(basename "$tin")  (checker rejected)"
                    echo "  got:"; printf '%s\n' "$got" | sed 's/^/    /'
                    fail=$((fail + 1))
                fi
            elif [ -f "$tout" ] && [ "$got" = "$(cat "$tout")" ]; then
                echo "PASS  $name  < $(basename "$tin")"
                pass=$((pass + 1))
            else
                echo "FAIL  $name  < $(basename "$tin")"
                if [ -f "$tout" ]; then
                    echo "  expected:"; sed 's/^/    /' "$tout"
                fi
                echo "  got:"; echo "$got" | sed 's/^/    /'
                fail=$((fail + 1))
            fi
        else
            echo "FAIL  $name  < $(basename "$tin")  (nonzero exit)"
            fail=$((fail + 1))
        fi
    done
    if [ "$found" -eq 0 ]; then
        echo "NOTE  $name has no tests/*.in fixtures (skipped)"
    fi
done

echo "----------------------------------------"
echo "$pass passed, $fail failed"
[ "$fail" -eq 0 ]
