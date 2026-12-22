"""SPDX-License: MIT; Project HWURQ; (C) Frank-Rene Schaefer
______________________________________________________________________________

PURPOSE: THE 'hwurq.rename' COMMAND LINE -- a requirement renamed or
         moved, and everything that names it, in one act.

    hwurq.rename <old id> <new id> [--dry-run]
                         [--directory=<path>]

moves the file or directory below 'HWUT_ROOT/REQUIREMENTS/' ('git mv' where
git keeps it) and rewrites, in one act:

    every link of a test header, written out or through '$name'; a
        'names' entry of a 'hwut.conf' where the prefix it names moves
    the keys of REQUIREMENTS/MATRIX.csv and the left side of
        REQUIREMENTS/PUBLISHED.csv -- the published id is never touched
    '[[id]]' references in the requirement texts
    'rq/<query>' in the '[derived]' section of HWUT_ROOT/labels.txt, where
        the query begins with the moved id

    <id>:<label>  a detail: its label inside its file, and the links
                  naming it
    +G            a generic requirement: its directory, every 'this-is-G.txt'
                  and every member named after it
    +G.m          a member of a generic requirement: its file and every
                  'm-in-this.txt' -- one call, every instance

NO ACTION AT ALL IN CASE OF AN ERROR: every change is checked before the
first file is touched. Refused where the new id stands, in REQUIREMENTS/ or in
RETIRED_REQUIREMENTS/.

    --dry-run   print every file and line it would change, write nothing

EXIT STATUS (E-1, hwurq/_exit.py):
    0  OK       renamed (or, '--dry-run', printed)
    2  REFUSED  no root, no readable REQUIREMENTS/, an id that names nothing
                that may be renamed, a new id that stands, the command line
______________________________________________________________________________
"""
import sys

from .._core  import usage_line
from .._exit  import E_ExitCode
from .         import _common
from ._query   import tree_of

NAME  = "hwurq.rename"
USAGE = usage_line("usage: %s" % NAME, ("<old id>", "<new id>",
                                        "[--dry-run]",
                                        "[--directory=<path>]"))
HELP  = __doc__.split("\n", 2)[2].rsplit("_" * 10, 1)[0].rstrip() \
        + "\n" + USAGE


def main(argv=None, write=None):
    """
    RETURN: E_ExitCode, the exit status (see the module purpose).
    """
    from ..engine.edit \
        import rename_planned
    try:
        write, directory, rest = _common.opened(NAME, argv, write, HELP)
        option_set = set(each for each in rest if each.startswith("--"))
        word_list  = [each for each in rest if not each.startswith("--")]
        unknown    = sorted(option_set - {"--dry-run"})
        if unknown or len(word_list) != 2:
            write("REFUSED: '%s' %s" % (NAME,
                  "does not take: %s" % ", ".join(unknown) if unknown
                  else "takes two ids, the old and the new: %s"
                  % (", ".join(word_list) or "none given")))
            write(USAGE)
            return E_ExitCode.REFUSED
        root = _common.root_of(directory, write)
        tree = tree_of(root, write)
    except _common.Refused as refusal:
        return refusal.exit_code
    return _common.edit_done(lambda: rename_planned(tree, *word_list),
                             write, "--dry-run" in option_set)


if __name__ == "__main__":
    #  A TERMINAL SIGNAL IS AN ENDING, NOT A CRASH (E-55).
    from .._exit import guarded
    sys.exit(guarded(NAME, main))
