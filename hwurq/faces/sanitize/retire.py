"""SPDX-License: MIT; Project HWURQ; (C) Frank-Rene Schaefer
______________________________________________________________________________

PURPOSE: 'hwurq.sanitize.retire' -- a detail retired, or the label of one deleted by hand recorded.

    hwurq.sanitize.retire <concerned entity> [--directory=<path>]

    <id>:<label>         where it stands, retired with its paragraph;
                         deleted by hand, its label written into the file
                         of the same path below RETIRED_REQUIREMENTS/

TOUCHES HWUT_ROOT/REQUIREMENTS/, RETIRED_REQUIREMENTS/, MATRIX.csv and
requirement_db.csv (its row goes; links to it are hwut's LINK ERRORs).

ONE LINE OF A PROPOSAL: what 'hwurq.sanitize.propose' writes as
'retire ...', this face does once and 'hwurq.sanitize.apply' does for every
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

NAME = "hwurq.sanitize.retire"
HELP = __doc__.split("\n", 2)[2].rsplit("_" * 10, 1)[0].rstrip()


def main(argv=None, write=None):
    """RETURN: E_ExitCode, the status of the one 'retire' command done."""
    return _command.command_main("retire", argv, write, HELP)


if __name__ == "__main__":
    _command.face_main("retire")
