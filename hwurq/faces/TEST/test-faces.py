#! /usr/bin/env python3
#
# @hwut {
#     title:      "hwurq.init, tree, find, set, rename, retire on scratch trees"
#     choices:    ["init", "tree", "bubbles", "generic", "find", "edit", "old"]
# }
#
"""SPDX-License: MIT; Project HWURQ; (C) Frank-Rene Schaefer
______________________________________________________________________________

PURPOSE: THE REQUIREMENT FACES that begin, print, ask and edit the tree, each
         called as a person calls it, on a scratch tree.

CHOICES: init, tree, bubbles, generic, find, edit, old;

init      REQUIREMENTS/, GENERIC_REQUIREMENTS/, RETIRED_REQUIREMENTS/ and the two files
          written, each file with its comment; refused where REQUIREMENTS/
          stands, where no 'HWUT_ROOT/setup.conf' stands, and for a word it
          does not take.

tree      the tree with titles, sorted by name, children indented, details
          as '<id>:<label>'; '--doc' with the texts; '--list' one id per
          line, sorted; a subtree; an id that stands nowhere, refused with
          'did you mean', and with the new id where the migration's table
          knows the old one; a word it does not take; a tree with faults,
          FAULT, every fault named.

bubbles   a 'HWUT_ROOT/setup.conf' below the root is another project
          (intend/45 R-1, R-3): inside one without REQUIREMENTS/ the face
          refuses, naming 'hwurq.init'; one with its own tree
          answers for itself.

generic   collapsed by default: a deriving requirement one line, '(+)', its
          generic behind, its overrides and own requirements below; '--expand'
          every member; a query that reaches inside a generic requirement
          expands that far, '<id>.**' expands; '--doc' with the promise of
          an override; '--generic' the generic requirements with their bases
          and members; '--list' the implementation ids.

find      'hwurq.find': hits sorted, '--count' per top-level
          requirement, several queries a union, an empty answer exit 0, a
          plain id that names nothing refused, no query refused with the
          word on quoting; 'hwurq.tree <query>'; the shorthand
          faces: '--help' prints their one call, a missing word refused.
edit      'hwurq.set' with '--dry-run', then written; a refused
          value; 'hwurq.rename --dry-run' naming every file and
          line of the tree, the links as pairs, then done -- the header link, the application's link in
          'hwut.conf' (hwut's 'hwut.requirements.rename'), requirement_db.csv
          keeping the ReqIF id; 'hwurq.retire
          --because=...' of a detail and of a requirement.

old       the names of before (hwut's intend/64 T-2), each refused naming
          its successor: the files in 'HWUT_ROOT/', the options, the
          commands of a proposal.
______________________________________________________________________________
"""
import os
import sys

import config                                                    # noqa F401
from   config import HwutRunner                                  # noqa F401,E402

import _fixture as fx                                            # noqa E402
from hwurq.faces import (init, tree, rename, retire, find,
                                        set as set_face, compare, proof,
                                        open as open_face, report)  # noqa E402
from hwurq.faces.sanitize import apply                           # noqa E402


def run_init():
    """RETURN: None. 'hwurq.init'."""
    root = fx.tree()
    fx.call("hwurq.init", init, [], root)
    for here, dir_list, file_list in sorted(os.walk(
            os.path.join(root, "HWUT_ROOT"))):
        dir_list.sort()
        relative = os.path.relpath(here, root)
        print("    %s/" % relative)
        for name in sorted(file_list):
            if name == "setup.conf": continue
            fx.shown(root, os.path.join(relative, name))
    fx.call("again: REQUIREMENTS/ stands", init, [], root)
    fx.call("a word it does not take", init, ["gw"], root)
    fx.call("no HWUT_ROOT/setup.conf", init, [], "/")


def run_tree():
    """RETURN: None. 'hwurq.tree'."""
    root = fx.gateway()
    fx.write(root, "HWUT_ROOT/requirement-old-to-new.csv",
             "keep-order ; gateway.forwarding.keep_order\n")
    fx.call("hwurq.tree", tree, [], root)
    fx.call("--doc", tree, ["--doc"], root)
    fx.call("--list", tree, ["--list"], root)
    fx.call("a subtree", tree, ["gateway.forwarding"], root)
    fx.call("a subtree, --list", tree, ["gateway.forwarding", "--list"],
            root)
    fx.call("an id that stands nowhere", tree, ["gateway.forwardng"], root)
    fx.call("an old id", tree, ["keep-order"], root)
    fx.call("a word it does not take", tree, ["-b"], root)
    fx.write(root, "HWUT_ROOT/REQUIREMENTS/gateway/bad-name.txt", "\n")
    fx.call("a tree with faults", tree, [], root)


def run_bubbles():
    """RETURN: None. The tree and the bubbles below its root."""
    root = fx.gateway()
    fx.write(root, "inner/HWUT_ROOT/setup.conf",
          "hwut {\n    get_data { revision:             \"fixture\"\n"
          "               local_changes_detect: \"\"\n"
          "               local_changes_hint:   \"commit\" }\n}\n")
    fx.write(root, "own/HWUT_ROOT/setup.conf",
          "hwut {\n    get_data { revision:             \"fixture\"\n"
          "               local_changes_detect: \"\"\n"
          "               local_changes_hint:   \"commit\" }\n}\n")
    fx.write(root, "own/HWUT_ROOT/REQUIREMENTS/show/this.txt", "The showcase.\n")
    fx.write(root, "own/HWUT_ROOT/REQUIREMENTS/show/case.txt", "A case.\n")
    fx.call("from the top", tree, [], root)
    fx.call("inside the bubble without a tree", tree, [],
            os.path.join(root, "inner"))
    fx.call("inside the bubble with one", tree, [],
            os.path.join(root, "own"))


GENERIC_DB = {
    "HWUT_ROOT/REQUIREMENTS/GENERIC_REQUIREMENTS/port/this.txt":
        "What every port does.\n",
    "HWUT_ROOT/REQUIREMENTS/GENERIC_REQUIREMENTS/port/receive.txt":
        "A frame is received.\n[slot] in its slot\n",
    "HWUT_ROOT/REQUIREMENTS/GENERIC_REQUIREMENTS/port/send.txt": "A frame is sent.\n",
    "HWUT_ROOT/REQUIREMENTS/GENERIC_REQUIREMENTS/port/errors/this-is-errors.txt":
        "Its errors.\n",
    "HWUT_ROOT/REQUIREMENTS/GENERIC_REQUIREMENTS/errors/this.txt": "Bus errors.\n",
    "HWUT_ROOT/REQUIREMENTS/GENERIC_REQUIREMENTS/errors/bus_off.txt": "Bus off.\n",
    "HWUT_ROOT/REQUIREMENTS/GENERIC_REQUIREMENTS/errors/overrun.txt": "Overrun.\n",
    "HWUT_ROOT/REQUIREMENTS/GENERIC_REQUIREMENTS/fast/this.txt": "A fast port.\n",
    "HWUT_ROOT/REQUIREMENTS/GENERIC_REQUIREMENTS/fast/this-is-port.txt": "\n",
    "HWUT_ROOT/REQUIREMENTS/GENERIC_REQUIREMENTS/fast/burst.txt": "Bursts.\n",
    "HWUT_ROOT/REQUIREMENTS/gateway/this.txt": "The gateway.\n",
    "HWUT_ROOT/REQUIREMENTS/gateway/port/this-is-port.txt": "The CAN port, 'port' by the name rule.\n",
    "HWUT_ROOT/REQUIREMENTS/gateway/most/this-is-fast.txt": "The MOST port.\n",
    "HWUT_ROOT/REQUIREMENTS/gateway/most/receive-in-this.txt":
        "A MOST frame is received.\n[slot] in its MOST slot\n",
    "HWUT_ROOT/REQUIREMENTS/gateway/most/ring.txt": "The ring closes.\n",
}


def run_generic():
    """RETURN: None. Two ports deriving from one generic requirement."""
    root = fx.tree(GENERIC_DB)
    fx.call("hwurq.tree", tree, [], root)
    fx.call("--expand", tree, ["--expand"], root)
    fx.call("a member reached: expanded that far", tree,
            ["gateway.most.receive"], root)
    fx.call("'.**': expanded", tree, ["gateway.port.**"], root)
    fx.call("--doc, an override with its promise", tree,
            ["gateway.most.receive", "--doc"], root)
    fx.call("--generic", tree, ["--generic"], root)
    fx.call("--list", tree, ["--list"], root)


AXES = ('requirement_attributes {\n'
        '    review { values = ["open", "reviewed", "approved"]'
        '  default = "open" }\n'
        '}\n')


def run_find():
    """RETURN: None. 'hwurq.find', a query to the tree, the
    shorthand faces."""
    root = fx.gateway()
    fx.write(root, "HWUT_ROOT/REQUIREMENTS/ATTRIBUTES.conf", AXES)
    fx.write(root, "HWUT_ROOT/REQUIREMENTS/MATRIX.csv",
             "requirement ; review\ngateway.forwarding.fwd ; approved\n")
    fx.call("gateway.**", find, ["gateway.**"], root)
    fx.call("--count", find, ["**", "--count"], root)
    fx.call("two queries, a union", find,
            ["**[review==approved]", "**:*"], root)
    fx.call("a query that finds none", find, ["gateway.*[review==reviewed]"],
            root)
    fx.call("a plain id that names nothing", find, ["gateway.forwardng"],
            root)
    fx.call("no query", find, [], root)
    fx.call("a filter that does not fit", find, ["**[review>open]"], root)
    fx.call("hwurq.tree <query>", tree, ["**[review==approved]"],
            root)
    fx.call("hwurq.compare --help", compare, ["--help"], root)
    fx.call("hwurq.proof, no word", proof, [], root)
    fx.call("hwurq.open gateway", open_face, ["gateway"], root)


def run_edit():
    """RETURN: None. 'set', 'rename', 'retire' as a person calls them."""
    root = fx.gateway()
    fx.write(root, "HWUT_ROOT/REQUIREMENTS/ATTRIBUTES.conf", AXES)
    fx.call("set --dry-run", set_face,
            ["gateway.forwarding.*", "review=reviewed", "--dry-run"], root)
    fx.shown(root, "HWUT_ROOT/REQUIREMENTS/MATRIX.csv")
    fx.call("set", set_face, ["gateway.forwarding.*", "review=reviewed"],
            root)
    fx.shown(root, "HWUT_ROOT/REQUIREMENTS/MATRIX.csv")
    fx.call("set, a refused value", set_face,
            ["gateway", "review=done"], root)
    fx.call("set, no assignment", set_face, ["gateway"], root)
    fx.call("rename --dry-run", rename,
            ["gateway.forwarding.keep_order", "gateway.forwarding.order",
             "--dry-run"], root)
    fx.call("rename", rename,
            ["gateway.forwarding.keep_order", "gateway.forwarding.order"],
            root)
    fx.shown(root, "gw/TEST/hwut.conf")
    with open(os.path.join(root, "gw/TEST/test-fwd.sh")) as handle:
        print("    [gw/TEST/test-fwd.sh]")
        print("".join("    | " + line for line in handle if "requirements" in line),
              end="")
    fx.shown(root, "HWUT_ROOT/requirement_db.csv")
    fx.call("rename, the new id stands", rename,
            ["gateway.forwarding.fwd", "gateway"], root)
    fx.call("retire a detail", retire,
            ["gateway.forwarding.order:bus", "--because=one bus only"], root)
    fx.call("retire a requirement", retire, ["gateway.forwarding.fwd"], root)
    fx.shown(root, "HWUT_ROOT/RETIRED_REQUIREMENTS/gateway/forwarding/fwd.txt")
    fx.shown(root, "HWUT_ROOT/REQUIREMENTS/MATRIX.csv")
    fx.call("retire, no id", retire, [], root)


def run_old():
    """RETURN: None. Every old spelling refused, naming the new one."""
    for label, path in (
            ("the tree", "HWUT_ROOT/FEATURES/a.txt"),
            ("its generic part", "HWUT_ROOT/REQUIREMENTS/GENERIC_FEATURES/g/x.txt"),
            ("the retired", "HWUT_ROOT/RETIRED_FEATURES/a.txt"),
            ("the file of ids", "HWUT_ROOT/feature_db.csv")):
        fx.call(label, tree, [], fx.tree({path: "x\n"}))
    root = fx.gateway()
    for option in ("--feature-to-test", "--test-to-feature"):
        fx.call(option, report, [option], root)
    fx.write(root, "proposal.txt",
             "feature HWUT_ROOT/FEATURES/a.txt\n"
             "unlink_feature gw/TEST/test-fwd.sh one x\n")
    fx.call("a proposal of before", apply, ["proposal.txt"], root)


if __name__ == "__main__":
    try:
        HwutRunner(
            argv       = sys.argv,
            title      = "hwurq.init, tree, find, set, rename, "
                         "retire on scratch trees",
            choice_map = {"init": run_init, "tree": run_tree,
                          "bubbles": run_bubbles, "generic": run_generic,
                          "find": run_find, "edit": run_edit,
                          "old": run_old},
        ).run()
    finally:
        fx.removed()
