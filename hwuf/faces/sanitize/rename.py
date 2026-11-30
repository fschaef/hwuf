"""SPDX-License: MIT; Project HWUF; (C) Frank-Rene Schaefer
______________________________________________________________________________

PURPOSE: 'hwuf.sanitize.rename' -- a feature renamed, or what names a feature moved by hand made to follow it.

    hwuf.sanitize.rename <concerned entity> [--directory=<path>]

    <old id> <new id>    where the old id stands, the whole 'hwuf.rename';
                         where it was moved by hand already, its ReqIF
                         id, its rows of MATRIX.csv and the links follow

TOUCHES HWUT_ROOT/FEATURES/ (a whole rename), MATRIX.csv,
HWUT_ROOT/feature_db.csv (the ReqIF id kept), and -- through
'hwut.features.rename --list' -- the links of the test headers.

ONE LINE OF A PROPOSAL: what 'hwuf.sanitize.propose' writes as
'rename ...', this face does once and 'hwuf.sanitize.apply' does for every
such line. IT JUDGES AGAIN BEFORE IT ACTS: what cannot be done now is
REFUSED, by name and reason; what is done already is NOTHING TO DO.

EXIT STATUS (hwuf/_exit.py):
    0  done, or nothing to do
    1  the command was refused, or failed while acting
    2  the command line cannot be read, or no root stands
______________________________________________________________________________
"""
import sys

from . import _command

NAME = "hwuf.sanitize.rename"
HELP = __doc__.split("\n", 2)[2].rsplit("_" * 10, 1)[0].rstrip()


def main(argv=None, write=None):
    """RETURN: E_ExitCode, the status of the one 'rename' command done."""
    return _command.command_main("rename", argv, write, HELP)


if __name__ == "__main__":
    _command.face_main("rename")
