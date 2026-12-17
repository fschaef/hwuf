"""Throwaway probe: copy OUT/ and GOOD/ of every failing case, and the
census, into <target> -- for reading off the runner.

    python collect.py <census output> <hwut directory> <target>
"""
import os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from failures import failing_case_list

def main(census_path, hwut_directory, target):
    """RETURN: int, 0; copies what each failing case left."""
    os.makedirs(target, exist_ok=True)
    shutil.copy(census_path, os.path.join(target, "census.txt"))
    n = 0
    for directory, test, choice, word in failing_case_list(census_path):
        stem = test if choice is None else "%s--%s" % (test, choice)
        for sub in ("OUT", "GOOD"):
            here = os.path.join(hwut_directory, directory, sub)
            if not os.path.isdir(here): continue
            for f in os.listdir(here):
                if f == stem + ".txt" or f.startswith(stem + "."):
                    to = os.path.join(target, directory, sub)
                    os.makedirs(to, exist_ok=True)
                    shutil.copy(os.path.join(here, f), os.path.join(to, f))
                    n += 1
    print("COLLECT files=%d" % n)
    return 0

if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:4]))
