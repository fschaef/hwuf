"""SPDX-License: MIT; Project HWURQ; (C) Frank-Rene Schaefer
______________________________________________________________________________

PURPOSE: 'hwurq.sanitize.apply' -- a proposal done, line by line, as the
         reader kept it.

    hwurq.sanitize.apply <file> [--directory=<path>]

Every line not commented is one command ('hwurq.sanitize.propose --help'
names them), done in the order it stands, each JUDGED AGAIN before it
acts; 'unlink_requirement' is done by hwut's face
'hwut.sanitize.unlink_requirement'. One line per command says what happened:
'done', 'nothing to do', or 'REFUSED' with the reason. A line that spells
no command is REFUSED and nothing else is done.

EXIT STATUS (hwurq/_exit.py):
    0  OK       every command done, or nothing to do
    1  FAULT    a command was refused
    2  REFUSED  no root, the file cannot be read, a line spells no
                command, the command line cannot be read
______________________________________________________________________________
"""
import sys

from ..._exit import E_ExitCode
from .         import _command

NAME  = "hwurq.sanitize.apply"
USAGE = "usage: hwurq.sanitize.apply <file> [--directory=<path>]"
HELP  = __doc__.split("\n", 2)[2].rsplit("_" * 10, 1)[0].rstrip() \
        + "\n" + USAGE


def main(argv=None, write=None):
    """RETURN: E_ExitCode, the exit status (see the module purpose)."""
    from .. import _common
    try:
        write, directory, rest = _common.opened(NAME, argv, write, HELP)
        root = _common.root_of(directory, write)
    except _common.Refused as refusal:
        return refusal.exit_code
    if len(rest) != 1 or rest[0].startswith("-"):
        write("REFUSED: '%s' takes one file" % NAME)
        write(USAGE)
        return E_ExitCode.REFUSED
    try:
        with open(rest[0], encoding="utf-8") as handle:
            text = handle.read()
    except OSError as error:
        write("REFUSED: '%s' cannot be read -- %s" % (rest[0], error.strerror))
        return E_ExitCode.REFUSED
    command_list = []
    for number, line in enumerate(text.splitlines(), 1):
        found = _command.line_of_text(line)
        if found is None: continue
        if isinstance(found, str):
            write("REFUSED: %s:%i: %s -- nothing is done"
                  % (rest[0], number, found))
            return E_ExitCode.REFUSED
        command_list.append(found)
    refused_f = False
    for verb, word_tuple in command_list:
        line = "%s %s" % (verb, " ".join(_command.word_text(w)
                                         for w in word_tuple))
        status, said = _command.command_done(root, verb, word_tuple)
        write("%s: %s%s" % (status, line, " -- " + said
                            if said and "\n" not in said else ""))
        if said and "\n" in said: write(said)
        refused_f = refused_f or status == _command.REFUSED
    return E_ExitCode.FAULT if refused_f else E_ExitCode.OK


if __name__ == "__main__":
    _command.face_main("apply")
