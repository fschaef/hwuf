#!/bin/bash
cd "$GITHUB_WORKSPACE/tree" && git apply --whitespace=nowarn "$GITHUB_WORKSPACE/probe-repo/probe/probe-b.patch"; echo "FACT patch rc=$?"
cd "$GITHUB_WORKSPACE/tree/hwut"
export PYTHONPATH="$(cygpath -u "$GITHUB_WORKSPACE/tree")"
W=$(mktemp -d)
python3 -m hwut.services._launch hwut.support cpp "$W/cpp" >/dev/null 2>&1
cd "$W/cpp/TEST" && make garage.exe 2>&1 | grep -av "^\s*$" | head -40 | sed "s/^/FACT cpp garage: /"
