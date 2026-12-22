"""SPDX-License: MIT; Project HWURQ; (C) Frank-Rene Schaefer
______________________________________________________________________________

PURPOSE: Bootstrap module for the tests in this directory.

    - the repository holding the package 'hwurq' goes first on sys.path
    - hwut -- which RUNS these tests -- is found by its face 'hwut.run'
      ('$HWUT_BIN', else PATH), and its package root goes on sys.path too:
      the TESTS write verdicts with hwut's bookkeeper and speak hwut's
      test protocol (HwutRunner). hwurq's own modules never import hwut
      (intend/47 S-ax); its tests stand inside hwut, as every test does.

After 'import config': HWURQ_DIRECTORY, HWUT_DIRECTORY, HwutRunner.
______________________________________________________________________________
"""
import os
import shutil
import sys

_cur = os.path.abspath(os.path.dirname(__file__))
while not os.path.isfile(os.path.join(_cur, "hwurq", "__init__.py")):
    _parent = os.path.dirname(_cur)
    if _parent == _cur:
        raise RuntimeError("config.py: no package 'hwurq' above '%s'"
                           % os.path.dirname(__file__))
    _cur = _parent
HWURQ_DIRECTORY = _cur
sys.path.insert(0, HWURQ_DIRECTORY)

_run = os.path.join(os.environ["HWUT_BIN"], "hwut.run") \
       if os.environ.get("HWUT_BIN") else shutil.which("hwut.run")
if _run is None:
    raise RuntimeError("config.py: hwut runs these tests -- no 'hwut.run' "
                       "in HWUT_BIN or on PATH")
HWUT_DIRECTORY = os.path.dirname(os.path.dirname(os.path.realpath(_run)))
sys.path.insert(1, os.path.dirname(HWUT_DIRECTORY))
#  THE FACES hwurq CALLS are hwut's of the same installation.
os.environ.setdefault("HWUT_BIN", os.path.dirname(os.path.realpath(_run)))

from hwut.support.test_writing.python.hwut_runner import HwutRunner  # noqa
