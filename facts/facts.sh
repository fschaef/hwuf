#!/bin/bash
cd "$GITHUB_WORKSPACE/tree/hwut"
export PYTHONPATH="$(cygpath -u "$GITHUB_WORKSPACE/tree")"
python3 -c "from hwut.auxiliary import directory_mutex as d; import os; print('FACT liveness', d.liveness_can_be_asked(), 'psutil', d.psutil is not None)"
pp=$(python3 -c "import os; print(os.getppid())")
echo "FACT bash \$\$=$$ winpid=$(cat /proc/$$/winpid) python-getppid=$pp"
python3 -c "import psutil,sys; p=int(sys.argv[1]); print('FACT getppid alive after python ended:', psutil.pid_exists(p), psutil.Process(p).name() if psutil.pid_exists(p) else '-')" $pp
python3 -c "import psutil,sys; p=int(sys.argv[1]); print('FACT winpid of \$\$ alive:', psutil.pid_exists(p), psutil.Process(p).name())" $(cat /proc/$$/winpid)
T=$(cygpath -u "$GITHUB_WORKSPACE/tree")
for v in "$T" "$T/hwut/bin/../.." "$T/hwut/bin/../..:$T" "$T:$T" "$T/hwut/..:/nonexist"; do
  r=$(PYTHONPATH="$v" python3 -c "import hwut, os; print('ok', os.environ['PYTHONPATH'])" 2>&1 | tail -1)
  echo "FACT PYTHONPATH=[$v] -> $r"
done
echo "FACT readlink: $(readlink -f "$GITHUB_WORKSPACE/tree/hwut/bin/hwut.run")"
W=$(mktemp -d); cd $W; mkdir -p HWUT_ROOT TEST/GOOD
printf 'hwut {\n}\n' | python3 -m hwut.support.test_writing.python.fixture_root HWUT_ROOT/setup.conf
cd TEST
printf '# @hwut { title: "w" }\nsleep 20\necho w\necho "<hwut-end>"\n' > test-w.sh
printf 'w\n<hwut-end>\n' > GOOD/test-w.sh.txt
"$GITHUB_WORKSPACE/tree/hwut/bin/hwut.run" --plain > first.txt 2>&1 &
first=$!
for t in 1 2 3 4 6 8; do sleep 1; echo "FACT t~$t first.txt: $(tr '\n' '|' < first.txt | cut -c1-200) | TMP: $(ls TMP 2>&1 | tr '\n' ' ') | lock: $(ls TMP/lock 2>&1 | tr '\n' ' ')"; done
echo "FACT holder: $(cat TMP/lock/holder.json 2>&1)"
python3 -c "
import json, psutil
from hwut.auxiliary import directory_mutex as d
h = json.load(open('TMP/lock/holder.json'))
print('FACT holder alive', psutil.pid_exists(h['pid']), psutil.Process(h['pid']).name(), 'start now', d._process_start_time(h['pid']), 'recorded', h.get('started'))
" 2>&1 | tail -1
python3 -m hwut.services.run --plain 2>&1 | grep -a "Busy\|RESULTS\|ERROR" | sed 's/^/FACT second run: /'
wait
