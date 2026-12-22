"""SPDX-License: MIT; Project HWURQ; (C) Frank-Rene Schaefer
______________________________________________________________________________

PURPOSE: THE 'hwurq.set' COMMAND LINE -- declared values written
         into 'HWUT_ROOT/REQUIREMENTS/MATRIX.csv' for every requirement a query
         finds.

    hwurq.set <query> <axis>=<value>... [--dry-run]
                      [--directory=<path>]

For every hit of <query> ('hwurq.find --help' says the query),
each <axis> of 'REQUIREMENTS/ATTRIBUTES.conf' takes <value>; '<axis>=' with
nothing behind it sets the default back. Before it writes, it prints per
axis and change

    3 requirement(s): review open -> approved
        demo.rust.compare.exact_comparison
        ...

THE QUERY IS EXPANDED WHEN IT IS WRITTEN: a requirement added later below
the same path has no row -- one row per requirement, no inheritance. A value
an axis refuses writes nothing at all. The file is written once, its
rows sorted by id; a row that holds defaults only is dropped. '=' assigns
here; in a filter '==' compares.

    --dry-run   print what would change, write nothing

The approver runs this face and checks MATRIX.csv in: that commit is the
record of who approved.

EXIT STATUS (E-1, hwurq/_exit.py):
    0  OK       written (or, '--dry-run', printed)
    2  REFUSED  no root, no readable REQUIREMENTS/, no axis defined, an
                unknown axis, a value it refuses, a query that cannot
                be meant, the command line
______________________________________________________________________________
"""
import re
import sys

from .._core  import usage_line
from .._exit  import E_ExitCode
from .         import _common
from ._query   import hits_of, QUOTE_HINT

NAME  = "hwurq.set"
USAGE = usage_line("usage: %s" % NAME, ("<query>", "<axis>=<value>...",
                                        "[--dry-run]",
                                        "[--directory=<path>]"))
HELP  = __doc__.split("\n", 2)[2].rsplit("_" * 10, 1)[0].rstrip() \
        + "\n" + USAGE

_ASSIGNMENT_RE = re.compile(r"([A-Za-z_][A-Za-z0-9_]*)=(?!=)(.*)\Z", re.S)


def main(argv=None, write=None):
    """
    RETURN: E_ExitCode, the exit status (see the module purpose).
    """
    from ..engine.edit import set_planned
    try:
        write, directory, rest = _common.opened(NAME, argv, write, HELP)
        option_set = set(each for each in rest if each.startswith("--"))
        word_list  = [each for each in rest if not each.startswith("--")]
        unknown    = sorted(option_set - {"--dry-run"})
        query_list = [each for each in word_list
                      if not _ASSIGNMENT_RE.match(each)]
        assignment_list = [_ASSIGNMENT_RE.match(each).groups()
                           for each in word_list
                           if _ASSIGNMENT_RE.match(each)]
        if unknown or len(query_list) != 1 or not assignment_list:
            write("REFUSED: '%s' %s" % (NAME,
                  "does not take: %s" % ", ".join(unknown) if unknown
                  else "takes one query and at least one <axis>=<value>"
                  + (" -- " + QUOTE_HINT if not query_list else "")))
            write(USAGE)
            return E_ExitCode.REFUSED
        root = _common.root_of(directory, write)
        tree, hit_list, _ = hits_of(root, query_list, write)
    except _common.Refused as refusal:
        return refusal.exit_code
    if not hit_list:
        write("0 requirement(s): '%s' finds none; nothing written"
              % query_list[0])
        return E_ExitCode.OK
    return _common.edit_done(
        lambda: set_planned(tree, hit_list, [(a, v.strip())
                                             for a, v in assignment_list]),
        write, "--dry-run" in option_set)


if __name__ == "__main__":
    #  A TERMINAL SIGNAL IS AN ENDING, NOT A CRASH (E-55).
    from .._exit import guarded
    sys.exit(guarded(NAME, main))
