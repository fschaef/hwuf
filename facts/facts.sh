#!/bin/bash
cd "$GITHUB_WORKSPACE/tree/hwut"
export PYTHONPATH="$GITHUB_WORKSPACE/tree"
python3 -c "from hwut.auxiliary import directory_mutex as d; import os; print('FACT liveness', d.liveness_can_be_asked(), 'psutil', d.psutil is not None)"
pp=$(python3 -c "import os; print(os.getppid())")
echo "FACT bash \$\$=$$ winpid=$(cat /proc/$$/winpid) python-getppid=$pp"
python3 -c "import psutil,sys; p=int(sys.argv[1]); print('FACT getppid alive after python ended:', psutil.pid_exists(p), psutil.Process(p).name() if psutil.pid_exists(p) else '-')" $pp
python3 -c "import psutil,sys; p=int(sys.argv[1]); print('FACT winpid of \$\$ alive:', psutil.pid_exists(p), psutil.Process(p).name())" $(cat /proc/$$/winpid)
W=$(mktemp -d); cd $W; mkdir -p HWUT_ROOT TEST/GOOD
printf 'hwut {\n}\n' | python3 -m hwut.support.test_writing.python.fixture_root HWUT_ROOT/setup.conf
cd TEST
printf '# @hwut { title: "w" }\nsleep 8\necho w\necho "<hwut-end>"\n' > test-w.sh
printf 'w\n<hwut-end>\n' > GOOD/test-w.sh.txt
python3 -m hwut.services.run --plain > first.txt 2>&1 &
for i in $(seq 300); do grep -qs START first.txt && break; sleep 0.1; done
echo "FACT lock dir: $(ls TMP/lock 2>&1 | tr '\n' ' ')"
echo "FACT holder: $(cat TMP/lock/holder.json 2>&1)"
python3 -c "
import json, psutil
from hwut.auxiliary import directory_mutex as d
h = json.load(open('TMP/lock/holder.json'))
print('FACT holder alive', psutil.pid_exists(h['pid']), 'start now', d._process_start_time(h['pid']), 'recorded', h.get('started'))
" 2>&1 | tail -1
python3 -m hwut.services.run --plain 2>&1 | grep -a "Busy\|RESULTS\|ERROR\|NOTE" | sed 's/^/FACT second run: /'
wait
echo "FACT first: $(grep -a 'RESULTS\|Busy\|NOTE' first.txt | tr '\n' '|')"
