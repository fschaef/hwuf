"""SPDX-License: MIT; Project HWURQ; (C) Frank-Rene Schaefer
______________________________________________________________________________

PURPOSE: 'hwurq.sanitize.propose' -- what a hand edit of the requirement tree
         left behind, as a proposal to read, edit and apply.

    hwurq.sanitize.propose [-o <file>] [--directory=<path>]

READS the tree and hwut's links ('hwut.requirements.report --format json') against a
'requirement_db.csv' NOT YET WRITTEN ANEW: a linked requirement moved by hand
still has its row and its ReqIF id, so it is seen as gone, and 'rename'
carries its id to where it went.

PROPOSES, one command per line, the entities from the root:

    requirement HWUT_ROOT/REQUIREMENTS/<path>.txt   a link names an id new below a
                                            requirement that stands
    rename <old> <new>                      a linked id vanished and one
                                            appeared, paired by file name
                                            or by content (git); SIMILAR
                                            ids stand commented
    retire <id>:<label>                     a linked detail is gone -- or
    unlink_requirement <dir>/<test> [<choice>] <link>
                                            the link out (hwut's command)
    matrix_forget <id>                      a row of MATRIX.csv naming no
                                            requirement

An unedited proposal applies only sure lines: put '#' before a line, or
delete it, to leave it undone; then 'hwurq.sanitize.apply <file>'. Notes
-- a tree with faults, hwut not to be asked -- go to stderr; nothing is
proposed for them.

    -o <file>   the proposal into <file>; stdout else

EXIT STATUS (hwurq/_exit.py):
    0  OK       written (a proposal with no line: nothing left behind)
    2  REFUSED  no root, the command line cannot be read
______________________________________________________________________________
"""
import os
import sys

from ..._exit import E_ExitCode
from .         import _command

NAME  = "hwurq.sanitize.propose"
USAGE = "usage: hwurq.sanitize.propose [-o <file>] [--directory=<path>]"
HELP  = __doc__.split("\n", 2)[2].rsplit("_" * 10, 1)[0].rstrip() \
        + "\n" + USAGE

#  WHAT EACH COMMAND OF A PROPOSAL IS FOR, said above its lines.
_HEAD_DB = {
    "requirement": "A LINK NAMES A NEW REQUIREMENT below one that stands: its "
               "file, empty -- describe it.",
    "rename": "A LINKED REQUIREMENT VANISHED AND ONE APPEARED: its ReqIF id, "
              "MATRIX.csv and the links follow. A commented line is only "
              "SIMILAR: uncomment it where it is the one meant.",
    "retire": "A LINKED DETAIL IS GONE: its label into RETIRED_REQUIREMENTS/ "
              "('retire'), or the link out of the header "
              "('unlink_requirement') -- keep one.",
    "matrix_forget": "A ROW OF MATRIX.csv NAMES NO REQUIREMENT: it goes.",
}


def proposal_text(root, proposal_list):
    """RETURN: str, the proposal file: a head saying how it is read, then
    per command a comment block and its lines, a commented line for an
    alternative, its note behind ' # '."""
    line_list = ["# hwurq.sanitize.propose -- the requirement tree at '%s'"
                 % os.path.basename(root) or ".",
                 "#",
                 "# One command per line, '<command> <entity>', the entity",
                 "# from the root. Put '#' before a line, or delete it, to",
                 "# leave it undone; then 'hwurq.sanitize.apply <this file>'.",
                 ""]
    said = set()
    for each in proposal_list:
        head = "retire" if each.verb == "unlink_requirement" else each.verb
        if head not in said:
            said.add(head)
            import textwrap
            line_list += ["# " + line for line in
                          textwrap.wrap(_HEAD_DB.get(head, head), 72)]
        text = "%s %s" % (each.verb, " ".join(_command.word_text(w)
                                              for w in each.word_tuple))
        if each.note: text += "  # " + each.note
        line_list.append(("# " if each.commented_f else "") + text)
        if each.verb == "requirement" or each.verb == "matrix_forget":
            pass
    line_list.append("")
    return "\n".join(line_list)


def main(argv=None, write=None):
    """RETURN: E_ExitCode, the exit status (see the module purpose)."""
    from .. import _common
    from ...engine.sanitize import proposal_list
    try:
        write, directory, rest = _common.opened(NAME, argv, write, HELP)
        root = _common.root_of(directory, write)
    except _common.Refused as refusal:
        return refusal.exit_code
    out = None
    if rest[:1] == ["-o"] and len(rest) == 2:
        out = rest[1]
    elif rest:
        write("REFUSED: '%s' does not take: %s" % (NAME, " ".join(rest)))
        write(USAGE)
        return E_ExitCode.REFUSED
    found, note_list = proposal_list(root)
    found = [_rooted(root, each) for each in found]
    for note in note_list:
        sys.stderr.write("NOTE: %s\n" % note)
    text = proposal_text(root, found)
    if out is None:
        write(text.rstrip("\n"))
    else:
        with open(out, "w", encoding="utf-8") as handle:
            handle.write(text)
        write("'%s' written -- %i command(s)" % (out, len(found)))
    return E_ExitCode.OK


def _rooted(root, proposal):
    """RETURN: CProposal, 'requirement <id>' written as the file the id
    names, from the root."""
    from dataclasses import replace
    if proposal.verb != "requirement": return proposal
    return replace(proposal, word_tuple=(
        "HWUT_ROOT/REQUIREMENTS/%s.txt" % proposal.word_tuple[0].replace(".", "/"),))


if __name__ == "__main__":
    _command.face_main("propose")
