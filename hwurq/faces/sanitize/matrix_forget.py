"""SPDX-License: MIT; Project HWURQ; (C) Frank-Rene Schaefer
______________________________________________________________________________

PURPOSE: 'hwurq.sanitize.matrix_forget' -- a row of MATRIX.csv that names no requirement taken out.

    hwurq.sanitize.matrix_forget <concerned entity> [--directory=<path>]

    <id>                 the requirement id of the row

TOUCHES HWUT_ROOT/REQUIREMENTS/MATRIX.csv, one row.

ONE LINE OF A PROPOSAL: what 'hwurq.sanitize.propose' writes as
'matrix_forget ...', this face does once and 'hwurq.sanitize.apply' does for every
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

NAME = "hwurq.sanitize.matrix_forget"
HELP = __doc__.split("\n", 2)[2].rsplit("_" * 10, 1)[0].rstrip()


def main(argv=None, write=None):
    """RETURN: E_ExitCode, the status of the one 'matrix_forget' command done."""
    return _command.command_main("matrix_forget", argv, write, HELP)


if __name__ == "__main__":
    _command.face_main("matrix_forget")
