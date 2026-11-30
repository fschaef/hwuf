"""SPDX-License: MIT; Project HWUF; (C) Frank-Rene Schaefer
______________________________________________________________________________

PURPOSE: 'hwuf.sanitize.matrix_forget' -- a row of MATRIX.csv that names no feature taken out.

    hwuf.sanitize.matrix_forget <concerned entity> [--directory=<path>]

    <id>                 the feature id of the row

TOUCHES HWUT_ROOT/FEATURES/MATRIX.csv, one row.

ONE LINE OF A PROPOSAL: what 'hwuf.sanitize.propose' writes as
'matrix_forget ...', this face does once and 'hwuf.sanitize.apply' does for every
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

NAME = "hwuf.sanitize.matrix_forget"
HELP = __doc__.split("\n", 2)[2].rsplit("_" * 10, 1)[0].rstrip()


def main(argv=None, write=None):
    """RETURN: E_ExitCode, the status of the one 'matrix_forget' command done."""
    return _command.command_main("matrix_forget", argv, write, HELP)


if __name__ == "__main__":
    _command.face_main("matrix_forget")
