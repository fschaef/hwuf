"""Probe: when does a session choice's output become readable in its sink
FILE while the choice still runs -- per runner library, per operating system.
Each choice prints 'line 1', sleeps 2 s, prints 'line 2'."""
import os, sys, shutil, subprocess, tempfile, threading, time, platform

TW   = os.path.abspath(sys.argv[1])            # hwut/support/test_writing
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = tempfile.mkdtemp(prefix="probe-")
EXE  = ".exe" if os.name == "nt" else ""

def setup(lang, source, target):
    shutil.copy(os.path.join(HERE, source), os.path.join(TW, lang, target))
    return os.path.join(TW, lang, target)

def commands():
    yield "python", [sys.executable, setup("python", "app.py", "probe_app.py")]
    yield "bash",   ["bash", setup("bash", "app.sh", "probe_app.sh")]
    yield "node",   ["node", setup("node", "app.js", "probe_app.js")]
    yield "perl",   ["perl", setup("perl", "app.pl", "probe_app.pl")]
    yield "powershell", ["pwsh", "-NoProfile", "-File", setup("powershell", "app.ps1", "probe_app.ps1")]
    src = setup("c", "app.c", "probe_app.c"); exe = os.path.join(TW, "c", "probe_app" + EXE)
    cc  = shutil.which("cc") or shutil.which("gcc")
    built = cc and subprocess.run([cc, "-o", exe, src, os.path.join(TW, "c", "hwut_runner.c"),
                                   "-I", os.path.join(TW, "c")], capture_output=True, text=True)
    if built and built.returncode == 0: yield "c", [exe]
    else: yield "c", "build failed: " + ((built.stderr.strip().splitlines() or ["?"])[0][:90] if built else "no compiler")

def stamp(t0): return "%.2f" % (time.monotonic() - t0)

def session(lang, cmd):
    out = os.path.join(WORK, lang + "--a.out"); err = os.path.join(WORK, lang + "--a.err")
    if SLASH: out = out.replace("\\", "/"); err = err.replace("\\", "/")
    env = dict(os.environ); env["PYTHONPATH"] = os.path.join(TW, "python")
    p = subprocess.Popen(cmd + ["--interactive"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE, text=True, env=env, cwd=os.path.dirname(cmd[-1]))
    seen = {}; up = []
    def read_up():
        for line in p.stdout:
            up.append((line.strip(), stamp(t0)))
    t0 = time.monotonic()
    threading.Thread(target=read_up, daemon=True).start()
    wire = lambda path: path.replace("\\", "\\\\")      # the wire's escape (B-45)
    p.stdin.write("run a %s %s\n" % (wire(out), wire(err))); p.stdin.flush()
    open_error = None
    while time.monotonic() - t0 < 30:
        try:
            with open(out, "rb") as fh: text = fh.read().decode("utf-8", "replace")
            for n in (1, 2):
                if ("line %i\n" % n) in text.replace("\r\n", "\n") and n not in seen: seen[n] = stamp(t0)
        except FileNotFoundError: pass
        except OSError as x: open_error = open_error or ("%s: %s" % (type(x).__name__, x))[:70]
        if any(word.startswith(("done", "fail")) for word, _ in up) or p.poll() is not None: break
        time.sleep(0.02)
    done = next((w + " @" + t for w, t in up if w.startswith(("done", "fail"))), "no 'done'")
    try: p.stdin.write("quit\n"); p.stdin.flush()
    except Exception: pass
    try: p.wait(10)
    except Exception: p.kill()
    errtext = (p.stderr.read() or "").strip().splitlines()
    try: final = open(out, "rb").read().decode("utf-8", "replace").count("line ")
    except Exception as x: final = "unreadable"; errtext = [type(x).__name__ + " " + " ".join(os.listdir(WORK))[:60]] + errtext
    return seen.get(1, "-"), seen.get(2, "-"), done, open_error or "-", final, (" ~ ".join(e[-70:] for e in errtext[:2]) if errtext else "")

def plain(lang, cmd):
    env = dict(os.environ); env["PYTHONPATH"] = os.path.join(TW, "python")
    t0 = time.monotonic(); seen = {}
    p = subprocess.Popen(cmd + ["a"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
                         env=env, cwd=os.path.dirname(cmd[-1]))
    for line in p.stdout:
        for n in (1, 2):
            if line.strip() == "line %i" % n: seen[n] = stamp(t0)
    p.wait()
    return seen.get(1, "-"), seen.get(2, "-")

def fifo():
    if not hasattr(os, "mkfifo"): return "os.mkfifo absent"
    try: os.mkfifo(os.path.join(WORK, "x.fifo")); return "ok"
    except Exception as x: return "%s: %s" % (type(x).__name__, x)

print("SYSTEM %s %s | python %s | mkfifo: %s" % (platform.system(), platform.release(),
      platform.python_version(), fifo()))
print("ROW %-10s | %-21s | %-21s | %-14s | %-5s | %s" % ("runner", "sink file: l1 / l2 [s]", "plain pipe: l1 / l2", "up", "lines", "read error / note"))
SLASH = False
for SLASH in ((False, True) if os.name == "nt" else (False,)):
  print("PATHS with %s" % ("/" if SLASH else "native separator, escaped for the wire"))
  for lang, cmd in commands():
    if isinstance(cmd, str) or not shutil.which(cmd[0]):
        print("ROW %-10s | not run: %s" % (lang, cmd if isinstance(cmd, str) else cmd[0] + " absent")); continue
    try:
        s1, s2, done, oerr, final, note = session(lang, cmd)
        p1, p2 = plain(lang, cmd)
        print("ROW %-10s | %-21s | %-21s | %-14s | %-5s | %s %s" % (lang, s1 + " / " + s2, p1 + " / " + p2, done, final, oerr, note))
    except Exception as x:
        print("ROW %-10s | probe error: %s: %s" % (lang, type(x).__name__, str(x)[:90]))
  if SLASH is False and os.name == "nt": continue
raise SystemExit(0)
