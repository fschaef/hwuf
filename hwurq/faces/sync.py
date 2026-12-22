"""SPDX-License: MIT; Project HWURQ; (C) Frank-Rene Schaefer
______________________________________________________________________________

PURPOSE: THE 'hwurq.sync' COMMAND LINE -- 'HWUT_ROOT/requirement_db.csv' written
         anew from the tree, after it was edited by hand (spec/47 4.3).

    hwurq.sync [--force] [--directory=<path>]

writes the file hwut reads -- the one 'hwut.config.show --get
requirements.source' names -- one row per implementation id of
'HWUT_ROOT/REQUIREMENTS/', 'reqif_id ; (requirement)'. A requirement keeps the ReqIF
id the file gave it; a new one gets the next number, which the file's
first line keeps, so no number is given twice. It does nothing else. A
projection that would not change is not written.

A LINKED REQUIREMENT GONE FROM THE TREE -- moved or deleted by hand -- stops
it: its row would go, and its ReqIF id with it. 'hwurq.sanitize.propose'
pairs it with where it went ('rename' carries the id), or retires it.

    --force     write it all the same: the rows of the requirements gone go,
                their ReqIF ids are not given again, and their links are
                hwut's LINK ERRORs

Every hwurq face that changes the tree writes the file at its end; the
faces that read the tree write it before they read the links.

EXIT STATUS (hwurq/_exit.py):
    0  OK       written, or as the tree projects it already
    1  FAULT    a linked requirement is gone from the tree (no '--force')
    2  REFUSED  no root, no readable REQUIREMENTS/, hwut cannot be asked, the
                command line cannot be read
______________________________________________________________________________
"""
import os
import sys

from .._core import usage_line
from .._exit import E_ExitCode
from .       import _common

NAME  = "hwurq.sync"
USAGE = usage_line("usage: %s" % NAME, ("[--force]", "[--directory=<path>]"))
HELP  = __doc__.split("\n", 2)[2].rsplit("_" * 10, 1)[0].rstrip() \
        + "\n" + USAGE


def main(argv=None, write=None):
    """RETURN: E_ExitCode, the exit status (see the module purpose)."""
    from ..engine.view   import features_of, vanished_tuple, ViewRefused
    from ..engine.bridge import links_of, source_of, HwutRefused
    from ..engine.sync   import synced
    from ..engine.project import RootConfMissing
    try:
        write, directory, rest = _common.opened(NAME, argv, write, HELP)
        if set(rest) - {"--force"}:
            write("REFUSED: '%s' does not take: %s"
                  % (NAME, " ".join(sorted(set(rest) - {"--force"}))))
            write(USAGE)
            return E_ExitCode.REFUSED
        root = _common.root_of(directory, write)
    except _common.Refused as refusal:
        return refusal.exit_code
    try:
        tree = features_of(root)
        path = source_of(root)
        if os.path.isfile(path) and "--force" not in rest:
            vanished = vanished_tuple(tree, links_of(root))
            if vanished:
                for feature, reqif in vanished:
                    write("NOTE  '%s' (%s) is linked and stands no longer "
                          "in the tree" % (feature, reqif))
                write("FAULT: '%s' is not written: its rows would go, and "
                      "their ReqIF ids with them => hwurq.sanitize.propose, "
                      "or '--force'" % os.path.relpath(path, root))
                return E_ExitCode.FAULT
        written = synced(tree, path=path)
    except (RootConfMissing, ViewRefused, HwutRefused) as error:
        write("REFUSED: %s" % error)
        return E_ExitCode.REFUSED
    shown = os.path.relpath(path, root).replace(os.sep, "/")
    write("'%s' written" % shown if written
          else "'%s' stands as the tree projects it" % shown)
    return E_ExitCode.OK


if __name__ == "__main__":
    from .._exit import guarded
    sys.exit(guarded(NAME, main))
