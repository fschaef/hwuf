"""SPDX-License: MIT; Project HWURQ; (C) Frank-Rene Schaefer
______________________________________________________________________________

PURPOSE: THE SHORTHAND FACES (spec/46 stage 2, 3.5): each is EXACTLY ONE
         CALL of 'hwurq.report' or 'hwurq.find', its words
         filled in; its '--help' prints that call. No logic of its own.

    hwurq.matrix          hwurq.report --ods=requirement-matrix.ods
    hwurq.open [X]        hwurq.find 'X.**[open]'  ('**[open]')
    hwurq.proof X         hwurq.report --requirement-to-test X
    hwurq.links           hwut.requirements.report --test-to-requirement --directory=.
                         -- hwut's face: the links per TEST directory
    hwurq.compare G       hwurq.report +G

A generic requirement is named without '+'. Every further word is handed on
behind the call ('--directory=<path>' among them).
______________________________________________________________________________
"""
import sys

from .._exit import E_ExitCode

#  name -> (the face called, the call's words with '{X}' for the one
#  word taken, whether that word is required, the wish in one line).
SHORTHAND_DB = {
    "hwurq.matrix":  ("report", ["--ods=requirement-matrix.ods"], None,
                              "the requirement matrix for the manager"),
    "hwurq.open":    ("find", ["{X}.**[open]"], False,
                              "what is open"),
    "hwurq.proof":   ("report", ["--requirement-to-test", "{X}"], True,
                              "which tests prove X"),
    "hwurq.links":   ("hwut.requirements.report", ["--test-to-requirement",
                                         "--directory=."], None,
                              "what this directory's runs prove"),
    "hwurq.compare": ("report", ["+{X}"], True,
                              "do all ports show the same"),
}


def call_text(name):
    """RETURN: str, the call the shorthand 'name' makes, as a person
    types it."""
    face, word_list, taken, _ = SHORTHAND_DB[name]
    shown = []
    for each in word_list:
        if "{X}" not in each:
            shown.append(each)
        elif taken is False:
            shown.append("'%s'" % each.replace("{X}.", "[X.]"))
        else:
            shown.append(each.replace("{X}", "X"))
    return "%s %s" % (face if face.startswith("hwut.") else "hwurq." + face,
                      " ".join(shown))


def argv_of(name, argv):
    """RETURN: list of str, the words of the call 'name' makes for the
    words 'argv'; None where the one word it takes is missing."""
    face, word_list, taken, _ = SHORTHAND_DB[name]
    word = [each for each in argv if not each.startswith("-")]
    rest = [each for each in argv if each.startswith("-")]
    if taken is None:
        return word_list + argv
    if not word and taken:
        return None
    x = word[0] if word else ""
    result = []
    for each in word_list:
        if "{X}" not in each:          result.append(each)
        elif x:                        result.append(each.replace("{X}", x))
        else:                          result.append(each.replace("{X}.", ""))
    return result + word[1:] + rest


def shorthand_main(name, argv=None, write=None):
    """
    RETURN: E_ExitCode, what the call answers; for '--help' OK, the page
            naming the call.
    """
    import importlib
    if write is None: write = print
    if argv  is None: argv  = sys.argv[1:]
    face, _, taken, wish = SHORTHAND_DB[name]
    if "--help" in argv:
        from .._core import man_page
        write(man_page(name, "%s -- %s.\n\n    %s\n\nexactly this call; "
                       "every further word is handed on behind it."
                       % (name, wish, call_text(name)),
                       usage="usage: %s%s [...]" % (
                           name, "" if taken is None else
                           " X" if taken else " [X]")))
        return E_ExitCode.OK
    call = argv_of(name, argv)
    if call is None:
        write("REFUSED: '%s' takes one word: X => %s" % (name,
                                                         call_text(name)))
        return E_ExitCode.REFUSED
    if face.startswith("hwut."):
        #  hwut's FACE, called as a person calls it (intend/47 S-ax).
        import os
        from ..engine.bridge import called, HwutRefused
        try:
            done = called(face, call, os.getcwd())
        except HwutRefused as refusal:
            write("REFUSED: %s" % refusal)
            return E_ExitCode.REFUSED
        for line in (done.stdout + done.stderr).rstrip("\n").split("\n"):
            write(line)
        return done.returncode
    module = importlib.import_module("hwurq.faces." + face)
    return module.main(call, write)
