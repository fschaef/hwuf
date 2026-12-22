"""SPDX-License: MIT; Project HWURQ; (C) Frank-Rene Schaefer
______________________________________________________________________________

PURPOSE: 'hwurq.sanitize.requirement' -- an empty requirement file written that a new link names.

    hwurq.sanitize.requirement <concerned entity> [--directory=<path>]

    HWUT_ROOT/REQUIREMENTS/<path>.txt   the id is new below a requirement that
                                    stands

TOUCHES the one file, written empty: describe it.

ONE LINE OF A PROPOSAL: what 'hwurq.sanitize.propose' writes as
'requirement ...', this face does once and 'hwurq.sanitize.apply' does for every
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

NAME = "hwurq.sanitize.requirement"
HELP = __doc__.split("\n", 2)[2].rsplit("_" * 10, 1)[0].rstrip()


def main(argv=None, write=None):
    """RETURN: E_ExitCode, the status of the one 'requirement' command done."""
    return _command.command_main("requirement", argv, write, HELP)


if __name__ == "__main__":
    _command.face_main("requirement")
