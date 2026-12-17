#!/usr/bin/env bash
source "${BASH_SOURCE[0]%/*}/hwut_runner.sh"
a() { echo "line 1"; sleep 2; echo "line 2"; }
declare -A choice_map=([a]=a)
hwut_runner_new runner "probe;" choice_map
hwut_runner_run runner "$@"
