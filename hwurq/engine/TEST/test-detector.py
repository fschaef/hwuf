#! /usr/bin/env python3
#
# @hwut {
#     title:      "The one detector: what the requirement tree and the links disagree about"
#     choices:    ["notes", "clean", "past", "generic"]
# }
#
"""SPDX-License: MIT; Project HWURQ; (C) Frank-Rene Schaefer
______________________________________________________________________________

PURPOSE: THE ONE DETECTOR ('feature_detector', spec/46 4.3): notes, never
         faults, in one vocabulary for 'hwurq.report' and
         'hwurq.sanitize.propose --relations'.

CHOICES: notes, clean, past, generic;

notes   a requirement directory without description; links outside the
        relation -- no implementation id (with 'did you mean'), a
        definition, an unknown '$name' -- each link once; a link to a
        retired id is none.

clean   a tree whose files and links agree: no note.

past    the files of the past -- the forest of before in 'HWUT_ROOT/', a
        TEST directory's 'hwut-features.conf', 'hwut-root-features.conf',
        'hwut-feature-map.conf' -- named; one in a bubble of its own is
        not this tree's.

generic a generic requirement no requirement derives from; one derived from, and
        a base of another, are silent.
______________________________________________________________________________
"""
import sys

import config                                                    # noqa F401
from   config import HwutRunner                                  # noqa F401,E402

import _feature_tree as ft                                       # noqa E402
from hwurq.engine.detector \
    import detect_of_tree, past_file_list                          # noqa E402


def _notes(root):
    """RETURN: None. The detector's notes of the tree at 'root'."""
    found = detect_of_tree(root)
    for each in found:
        print("%-13s %s" % (each.kind, ft.masked(each.text)))
    if not found: print("no note")


def notes():
    """RETURN: None. A directory without description, links outside."""
    root = ft.tree({"REQUIREMENTS/gateway/forwarding/this.txt": "Frames reach.\n",
                    "REQUIREMENTS/gateway/forwarding/fwd.txt": "Forwarded.\n",
                    "RETIRED_REQUIREMENTS/gone.txt": "Once.\n"},
                   test_db={"a/TEST/test-a.sh": [
                                'requirements: ["gateway.forwarding.fwd", '
                                '"gateway.forwarding.fwdd", "gone", '
                                '"+g.m", "$p.x"]',
                                'choices: ["one", "two"]'],
                            "b/TEST/test-b.sh": [
                                'requirements: ["gateway.forwarding.fwdd"]']})
    _notes(root)


def clean():
    """RETURN: None. A tree that agrees with itself."""
    _notes(ft.tree({"REQUIREMENTS/gateway/this.txt": "The gateway.\n",
                    "REQUIREMENTS/gateway/fwd.txt": "Forwarded.\n"},
                   test_db={"a/TEST/test-a.sh": [
                       'requirements: ["gateway.fwd"]']}))


def generic():
    """RETURN: None. Generic requirements, derived from and not."""
    g = "REQUIREMENTS/GENERIC_REQUIREMENTS/"
    _notes(ft.tree({g + "show/this.txt": "Shows.\n",
                    g + "show/greet.txt": "Greets.\n",
                    g + "base/this.txt": "A base.\n",
                    g + "talk/this.txt": "Talks.\n",
                    g + "talk/this-is-base.txt": "Talk is a base.\n",
                    g + "lone/this.txt": "Alone.\n",
                    "REQUIREMENTS/port/this-is-show.txt": "A port.\n",
                    "REQUIREMENTS/port/extra.txt": "Its own.\n"},
                   test_db={"a/TEST/test-a.sh": [
                       'requirements: ["port.greet"]']}))


def past():
    """RETURN: None. Files of the past, in the tree and in bubbles."""
    root = ft.tree({"REQUIREMENTS/gateway/this.txt": "The gateway.\n"})
    ft.write(root, "gw/TEST/hwut-features.conf", "requirements { }\n")
    ft.write(root, "gw/hwut-feature-map.conf", "map { }\n")
    ft.write(root, "inner/HWUT_ROOT/setup.conf",
          "hwut {\n    get_data { revision:             \"fixture\"\n"
          "               local_changes_detect: \"\"\n"
          "               local_changes_hint:   \"commit\" }\n}\n")
    ft.write(root, "inner/x/TEST/hwut-features.conf", "requirements { }\n")
    ft.write(root, "gw/TMP/hwut-features.conf", "requirements { }\n")
    _notes(root)
    print("--- the forest of before at the top: the view refuses, the "
          "list names it")
    ft.write(root, "HWUT_ROOT/feature-doc.txt", "[[a]]\nA.\n")
    for each in past_file_list(root):
        print(each)


if __name__ == "__main__":
    try:
        HwutRunner(
            argv       = sys.argv,
            title      = "The one detector: what the requirement tree and "
                         "the links disagree about",
            choice_map = {"notes": notes, "clean": clean, "past": past,
                          "generic": generic},
        ).run()
    finally:
        ft.removed()
