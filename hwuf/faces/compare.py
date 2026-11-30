"""SPDX-License: MIT; Project HWUF; (C) Frank-Rene Schaefer
______________________________________________________________________________

PURPOSE: 'hwuf.compare' -- a shorthand face: one call, '_shorthand.py'.
______________________________________________________________________________
"""
import sys

from ._shorthand import shorthand_main

NAME = "hwuf.compare"


def main(argv=None, write=None):
    """RETURN: E_ExitCode, what the call it makes answers."""
    return shorthand_main(NAME, argv, write)


if __name__ == "__main__":
    #  A TERMINAL SIGNAL IS AN ENDING, NOT A CRASH (E-55).
    from .._exit import guarded
    sys.exit(guarded(NAME, main))
