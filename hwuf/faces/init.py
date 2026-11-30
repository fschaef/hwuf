"""SPDX-License: MIT; Project HWUF; (C) Frank-Rene Schaefer
______________________________________________________________________________

PURPOSE: THE 'hwuf.init' COMMAND LINE -- begin the feature tree
         of a tree (spec/46 7.1).

    hwuf.init [--directory=<path>]

writes, in the nearest root's 'HWUT_ROOT/':

    FEATURES/                     one file per feature
    FEATURES/GENERIC_FEATURES/    one directory per generic feature
    FEATURES/DOCUMENTS.conf       '@<name>' -> external document
    FEATURES/ATTRIBUTES.conf      the axes of the declared state
    RETIRED_FEATURES/             the retired, same structure

the two files empty, with a comment saying what stands there; then
'HWUT_ROOT/feature_db.csv', the file hwut reads, with its header and no
row. A feature is begun by writing its file:
'HWUT_ROOT/FEATURES/<path>.txt', and 'hwuf.sync'.

EXIT STATUS (E-1, hwuf/_exit.py):
    0  OK       written
    2  REFUSED  no 'HWUT_ROOT/setup.conf', FEATURES/ stands already, or the
                command line cannot be read
______________________________________________________________________________
"""
import os
import sys

from ..engine.act import init
from .._core                            import usage_line
from .                                   import _common

NAME  = "hwuf.init"
USAGE = usage_line("usage: %s" % NAME, ("[--directory=<path>]",))
HELP  = __doc__.split("\n", 2)[2].rsplit("_" * 10, 1)[0].rstrip() \
        + "\n" + USAGE


def main(argv=None, write=None):
    """
    RETURN: E_ExitCode, the exit status (see the module purpose).
    """
    return _common.act_main(NAME, HELP, USAGE, argv, write, 0,
                            lambda root, directory, write: begun(root),
                            nearest_f=True)


def begun(root):
    """RETURN: list of str, what 'init' wrote, then the feature_db.csv
    written (or the NOTE why not: hwut cannot be asked for its place)."""
    from ..engine.bridge import HwutRefused
    from ..engine.sync   import synced
    from ..engine.view   import features_of
    line_list = init(root)
    try:
        written = synced(features_of(root))
    except HwutRefused as refusal:
        return line_list + ["NOTE  feature_db.csv is not written: %s"
                            % refusal]
    if written:
        line_list.append("'%s' written" % os.path.relpath(written, root)
                         .replace(os.sep, "/"))
    return line_list


if __name__ == "__main__":
    #  A TERMINAL SIGNAL IS AN ENDING, NOT A CRASH (E-55).
    from .._exit import guarded
    sys.exit(guarded(NAME, main))
