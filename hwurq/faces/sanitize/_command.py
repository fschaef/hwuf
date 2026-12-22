"""SPDX-License: MIT; Project HWURQ; (C) Frank-Rene Schaefer
______________________________________________________________________________

PURPOSE: WHAT hwurq's SANITIZE FACES SHARE -- one command of a proposal,
         done once ('hwurq.sanitize.<command>') or for every line of a
         proposal ('hwurq.sanitize.apply'), on the pattern of hwut's
         sanitize (hwut E-125, E-239: one face per command).

    command_main(verb, argv, write, help_text)  -> E_ExitCode
    command_done(root, verb, word_tuple)        -> (status, text)
    line_of_text(text)                          -> (verb, words) | None | str

THE COMMANDS (spec/47 3.4: the requirement tree's, gone from hwut's sanitize):

    requirement <HWUT_ROOT/REQUIREMENTS/<path>.txt>   the empty file a new link names
    rename <old id> <new id>    where the old id stands, the whole rename
                                ('hwurq.rename'); where it was moved by hand
                                already, what names it follows: its ReqIF
                                id, MATRIX.csv, the links (hwut's)
    retire <id>:<label>         a detail deleted by hand: its label into
                                RETIRED_REQUIREMENTS/; one that stands, retired
                                with its paragraph
    matrix_forget <id>          the row of MATRIX.csv gone

and, in a proposal only, hwut's own command, done by hwut's face:

    unlink_requirement <dir>/<test> [<choice>] <link>
                                'hwut.sanitize.unlink_requirement'

THE ENTITIES ARE WRITTEN FROM THE ROOT (the directory holding
'HWUT_ROOT/'). An id holding a blank is quoted. Each command JUDGES AGAIN
before it acts: what cannot be done now is REFUSED, by name and reason;
what is done already is NOTHING TO DO.
______________________________________________________________________________
"""
import os
import re
import sys

from ..._exit import E_ExitCode

#  THE COMMANDS: least and most words, and the form a refusal names.
ARITY_DB = {
    "requirement":        (1, 1, "HWUT_ROOT/REQUIREMENTS/<path>.txt"),
    "rename":         (2, 2, "<old id> <new id>"),
    "retire":         (1, 1, "<id>:<label>"),
    "matrix_forget":  (1, 1, "<id>"),
    "unlink_requirement": (2, 3, "<dir>/<test> [<choice>] <requirement link>"),
}
#  WHAT hwut DOES: a proposal's line handed to hwut's face of that name.
HWUT_VERB_SET = frozenset(("unlink_requirement",))

DONE, NOTHING, REFUSED = "done", "nothing to do", "REFUSED"

_WORD_RE = re.compile(r'"[^"]*"|\S+')
_NOTE_RE = re.compile(r"\s+#\s.*$")


def words_of(text):
    """RETURN: list of str, the words of a line, a word in double quotes
    one word, the quotes taken away."""
    return [each[1:-1] if len(each) >= 2 and each[0] == each[-1] == '"'
            else each for each in _WORD_RE.findall(text)]


def word_text(word):
    """RETURN: str, 'word' as a line writes it: quoted where it holds a
    blank."""
    return '"%s"' % word if any(each.isspace() for each in word) else word


def line_of_text(text):
    """
    RETURN: (str, tuple), the command one line of a proposal holds;
            None, the line is a comment or blank -- THE VETO: a line
                  that starts '#' is not done;
            str, why the line spells no command.
    A note after the command -- from ' # ' to the line's end -- is not
    read.
    """
    stripped = text.strip()
    if not stripped or stripped.startswith("#"): return None
    word_list = words_of(_NOTE_RE.sub("", stripped))
    verb, entity = word_list[0], tuple(word_list[1:])
    if verb in ("feature", "unlink_feature"):
        from ...engine.spelling import refusal_text
        return refusal_text(verb)
    if verb not in ARITY_DB:
        from ...engine.suggestion import did_you_mean
        return "unknown command '%s'%s" % (verb,
                                           did_you_mean(verb, sorted(ARITY_DB)))
    least_n, most_n, form = ARITY_DB[verb]
    if not least_n <= len(entity) <= most_n:
        return "'%s' takes %s" % (verb, form)
    return verb, entity


def _tree_of(root):
    """RETURN: tree.CTree of the root, read past the rows a hand edit
    left behind; raises ValueError naming why it cannot be read."""
    from ...engine.tree import read_tree, TreeFault
    try:
        tree = read_tree(os.path.join(root, "HWUT_ROOT"), [])
    except TreeFault as fault:
        raise ValueError("the tree states faults:\n%s" % fault) from None
    if tree is None:
        raise ValueError("no HWUT_ROOT/REQUIREMENTS/ => hwurq.init")
    return tree


def _plan_done(root, plan_of):
    """RETURN: (status, text), the plan 'plan_of(tree)' done: DONE, its
    lines; REFUSED where the tree or the plan is refused; NOTHING where it
    changes nothing."""
    from ...engine.edit import EditRefused, plan_done
    try:
        plan = plan_of(_tree_of(root))
    except (EditRefused, ValueError) as error:
        return REFUSED, str(error)
    if not plan.move_list and not plan.write_db and not plan.follow \
       and not plan.rename_db and not plan.remove_list:
        return NOTHING, ""
    return DONE, "\n".join("    " + each for each in plan_done(plan))


def command_done(root, verb, word_tuple):
    """
    RETURN: (status, text) -- DONE, NOTHING or REFUSED, and what is said
            -- of the command 'verb' with 'word_tuple' (entities from
            'root') done once.
    """
    from ...engine import edit
    if verb == "requirement":
        path = os.path.normpath(os.path.join(root, word_tuple[0]))
        part = path.replace(os.sep, "/").partition("/HWUT_ROOT/REQUIREMENTS/")
        if not part[1] or not path.endswith(".txt"):
            return REFUSED, "'requirement' takes %s" % ARITY_DB["requirement"][2]
        if os.path.exists(path):
            return NOTHING, "it stands"
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8"):
            pass
        return DONE, ""
    if verb == "rename":
        old, new = word_tuple
        return _plan_done(root, lambda tree: edit.rename_planned(tree, old, new)
                          if old in tree.entry_db
                          else edit.follow_planned(tree, old, new))
    if verb == "retire":
        detail = word_tuple[0]
        return _plan_done(root, lambda tree: edit.retire_planned(tree, detail)
                          if detail in tree.entry_db
                          else edit.gone_detail_retired_planned(tree, detail))
    if verb == "matrix_forget":
        return _plan_done(root, lambda tree: edit.matrix_forget_planned(
            tree, word_tuple[0]))
    if verb in HWUT_VERB_SET:
        from ...engine.bridge import called, HwutRefused
        try:
            done = called("hwut.sanitize." + verb, list(word_tuple), root)
        except HwutRefused as refusal:
            return REFUSED, str(refusal)
        said = (done.stdout + done.stderr).strip()
        return (DONE if done.returncode == 0 else REFUSED), \
               "\n".join("    " + each for each in said.splitlines())
    return REFUSED, "unknown command '%s'" % verb


def command_main(verb, argv, write, help_text):
    """
    RETURN: E_ExitCode, the status of 'hwurq.sanitize.<verb> <words>':
            OK where done or nothing to do, FAULT where refused, REFUSED
            where the command line cannot be read or no root stands.
    """
    from .. import _common
    try:
        write, directory, rest = _common.opened("hwurq.sanitize." + verb,
                                                argv, write, help_text)
        root = _common.root_of(directory, write)
    except _common.Refused as refusal:
        return refusal.exit_code
    least_n, most_n, form = ARITY_DB[verb]
    if any(each.startswith("--") for each in rest) \
       or not least_n <= len(rest) <= most_n:
        write("REFUSED: 'hwurq.sanitize.%s' takes %s" % (verb, form))
        write("usage: hwurq.sanitize.%s %s [--directory=<path>]"
              % (verb, form))
        return E_ExitCode.REFUSED
    line = "%s %s" % (verb, " ".join(word_text(each) for each in rest))
    status, text = command_done(root, verb, tuple(rest))
    write("%s: %s%s" % (status, line, " -- " + text
                        if text and "\n" not in text else ""))
    if text and "\n" in text: write(text)
    return E_ExitCode.FAULT if status == REFUSED else E_ExitCode.OK


def face_main(verb):
    """RETURN: never; the face 'hwurq.sanitize.<verb>' run from the
    command line."""
    from ..._exit import guarded
    module = sys.modules["hwurq.faces.sanitize." + verb]
    sys.exit(guarded("hwurq.sanitize." + verb, module.main))
