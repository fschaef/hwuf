import sys, time
from hwut_runner import HwutRunner
def a():
    print("line 1"); time.sleep(2); print("line 2")
HwutRunner(sys.argv, "probe;", {"a": a}).run()
