"""SPDX-License: MIT; Project HWUF; (C) Frank-Rene Schaefer
______________________________________________________________________________

PURPOSE: 'hwuf.sanitize.feature' -- an empty feature file written that a new link names.

    hwuf.sanitize.feature <concerned entity> [--directory=<path>]

    HWUT_ROOT/FEATURES/<path>.txt   the id is new below a feature that
                                    stands

TOUCHES the one file, written empty: describe it.

ONE LINE OF A PROPOSAL: what 'hwuf.sanitize.propose' writes as
'feature ...', this face does once and 'hwuf.sanitize.apply' does for every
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

NAME = "hwuf.sanitize.feature"
HELP = __doc__.split("\n", 2)[2].rsplit("_" * 10, 1)[0].rstrip()


def main(argv=None, write=None):
    """RETURN: E_ExitCode, the status of the one 'feature' command done."""
    return _command.command_main("feature", argv, write, HELP)


if __name__ == "__main__":
    _command.face_main("feature")
