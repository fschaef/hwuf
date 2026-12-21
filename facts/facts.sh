#!/bin/bash
cd "$GITHUB_WORKSPACE/tree/hwut"
export PYTHONPATH="$(cygpath -u "$GITHUB_WORKSPACE/tree")"
T=$(cygpath -u "$GITHUB_WORKSPACE/tree")
echo "FACT tools: gcc=$(command -v gcc) g++=$(command -v g++) cc=$(command -v cc) go=$(command -v go) rustc=$(command -v rustc) make=$(command -v make) sqlite3h=$(ls /c/msys64/mingw64/include/sqlite3.h /mingw64/include/sqlite3.h 2>&1|tr '\n' ' ')"
W=$(mktemp -d)
for l in c cpp go rust; do
  python3 -m hwut.services._launch hwut.support $l "$W/$l" >/dev/null 2>&1
  cd "$W/$l/TEST"
  case $l in
    c)    tl="shop.exe garage.exe fixture.exe" ;;
    cpp)  tl="shop.exe garage.exe protocol.exe fixture.exe" ;;
    go)   tl="shop.exe garage.exe" ;;
    rust) tl="chamber.exe shop.exe garage.exe" ;;
  esac
  for t in $tl; do
    echo "FACT ==== $l make $t"
    make $t 2>&1 | grep -av "^\s*$" | head -25 | sed "s/^/FACT $l $t: /"
  done
  cd "$T/hwut"
done
