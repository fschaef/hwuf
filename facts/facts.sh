#!/bin/bash
# What Windows says to questions a page asks. One line per FACT.
cd "$GITHUB_WORKSPACE/tree/hwut"
export PYTHONPATH="$GITHUB_WORKSPACE/tree"
echo "FACT which python3: $(command -v python3) | python: $(command -v python)"
python3 -c "import sys; print('FACT python3 exe', sys.executable, sys.version.split()[0])"
python3 -c "import psutil; print('FACT python3 psutil', psutil.__version__)" 2>&1 | tail -1
python -c "import sys; print('FACT python exe', sys.executable)"
head -1 bin/hwut.run | sed 's/^/FACT shim line1: /'
sleep 3 & p=$!; echo "FACT bash \$! = $p, /proc/$p/winpid = $(cat /proc/$p/winpid 2>&1)"
python3 -c "import os,psutil; pp=os.getppid(); print('FACT python getppid', pp, 'exists', psutil.pid_exists(pp), 'name', psutil.Process(pp).name() if psutil.pid_exists(pp) else '-')"
python3 -c "import os,sys; print('FACT isatty(0) </dev/null:', os.isatty(0), sys.stdin.isatty())" < /dev/null
python3 -c "import os,sys; print('FACT isatty(0) from pipe:', os.isatty(0))" < <(echo x)
echo | python3 -c "import os,sys; print('FACT isatty(0) | pipe:', os.isatty(0))"
python3 -c "
import msvcrt, ctypes, os
from ctypes import wintypes
h = msvcrt.get_osfhandle(0)
mode = wintypes.DWORD()
ok = ctypes.windll.kernel32.GetConsoleMode(h, ctypes.byref(mode))
print('FACT GetConsoleMode(stdin </dev/null):', ok, 'filetype', ctypes.windll.kernel32.GetFileType(h))
" < /dev/null
python3 -c "import sys; sys.stdout.write('a\n')" | od -c | head -1 | sed 's/^/FACT python print a -> /'
python3 -c "import subprocess,sys; r=subprocess.run(['python3','-c','print(1)'],capture_output=True); print('FACT subprocess python3:', r.returncode, r.stdout)" 2>&1 | tail -1
mkdir -p /tmp/f/bin; printf '@echo witness here\r\n@exit /b 3\r\n' > /tmp/f/bin/witness.cmd
PATH="/tmp/f/bin:$PATH" python3 -c "
import shutil, subprocess
w = shutil.which('witness'); print('FACT which(witness) with .cmd:', w)
r = subprocess.run([w], capture_output=True, text=True); print('FACT run .cmd by path:', r.returncode, repr(r.stdout))
try:
    r = subprocess.run(['witness'], capture_output=True, text=True); print('FACT run .cmd by name:', r.returncode)
except Exception as e: print('FACT run .cmd by name: raises', type(e).__name__)
"
python3 -c "
import sys; sys.path.insert(0, r'$GITHUB_WORKSPACE/tree')
from hwut.auxiliary import command
import os
os.environ['PATH'] = r'$(cygpath -w /tmp/f/bin)' + os.pathsep + os.environ['PATH']
try: print('FACT hwut command.argv witness:', command.argv('witness a', '.', {}, {}))
except Exception as e: print('FACT hwut command.argv witness raises', type(e).__name__, str(e)[:200])
" 2>&1 | tail -1
python3 -c "import os; print('FACT os.sep', repr(os.sep), 'cwd', os.getcwd())"
echo "FACT stty: $(stty size 2>&1 </dev/null)"
python3 - <<'PY'
import subprocess, sys, time, os
p = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)'])
time.sleep(0.5); p.terminate(); p.wait()
print('FACT terminate() exit:', p.returncode)
PY
