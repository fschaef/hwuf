"""SPDX-License: MIT; Project HWURQ; (C) Frank-Rene Schaefer
______________________________________________________________________________

PURPOSE: 'hwurq.sanitize.rename' -- a requirement renamed, or what names a requirement moved by hand made to follow it.

    hwurq.sanitize.rename <concerned entity> [--directory=<path>]

    <old id> <new id>    where the old id stands, the whole 'hwurq.rename';
                         where it was moved by hand already, its ReqIF
                         id, its rows of MATRIX.csv and the links follow

TOUCHES HWUT_ROOT/REQUIREMENTS/ (a whole rename), MATRIX.csv,
HWUT_ROOT/requirement_db.csv (the ReqIF id kept), and -- through
'hwut.requirements.rename --list' -- the links of the test headers.

ONE LINE OF A PROPOSAL: what 'hwurq.sanitize.propose' writes as
'rename ...', this face does once and 'hwurq.sanitize.apply' does for every
such line. IT JUDGES AGAIN BEFORE IT ACTS: what cannot be done now is
REFUSED, by name and reason; what is done already is NOTHING TO DO.

EXIT STATUS (hwurq/_exit.py):
    0  done, or nothing to do
    1  the command was refused, or failed while acting
    2  the command line cannot be read, or no root stands
______________________________________________________________________________
"""
import sys

from . import _command

NAME = "hwurq.sanitize.rename"
HELP = __doc__.split("\n", 2)[2].rsplit("_" * 10, 1)[0].rstrip()


def main(argv=None, write=None):
    """RETURN: E_ExitCode, the status of the one 'rename' command done."""
    return _command.command_main("rename", argv, write, HELP)


if __name__ == "__main__":
    _command.face_main("rename")
