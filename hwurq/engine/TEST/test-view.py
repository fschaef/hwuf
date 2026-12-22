#! /usr/bin/env python3
#
# @hwut {
#     title:      "The view of the requirements: the tree joined with the links"
#     choices:    ["states", "cut", "refused", "generic"]
# }
#
"""SPDX-License: MIT; Project HWURQ; (C) Frank-Rene Schaefer
______________________________________________________________________________

PURPOSE: 'feature_view': 'HWUT_ROOT/REQUIREMENTS/' joined with the links of the
         tree's test runs (spec/46 sections 4, 5).

CHOICES: states, cut, refused, generic;

states   every requirement folds its own runs and its children's: a requirement
         with runs and children, one with children only, one with neither
         (OPEN untested), the worst verdict; the counts of the childless;
         the retired; the links outside (no implementation id, with 'did
         you mean'; a definition; an unknown '$name') -- a retired link is
         none of them; the ReqIF ids of requirement_db.csv, the ones it held
         kept; asked below the top, the same view, its paths written from
         there.

cut      the view kept to the subtree of an id, the ids above it as
         headers, folded and counted anew; two ids a union.

refused  no REQUIREMENTS/ ('=> hwurq.init'); a forest of before;
         a fault of the tree stops the view, named.

generic  two ports derive from '+show': the members stand in the view and
         fold their runs like any requirement, details included; '$p' through
         the ports' 'hwut.conf'; a retired member retired in every port.

'rq/<id>' labels and what a removal leaves unproven are hwut's
(intend/47): hwurq.engine.view holds neither.
______________________________________________________________________________
"""
import os
import sys

import config                                                    # noqa F401
from   config import HwutRunner                                  # noqa F401,E402

import _feature_tree as ft                                       # noqa E402
from hwurq.engine.view import view_of, view_kept, ViewRefused     # noqa E402
from hwurq.faces.report \
    import view_state_text                                         # noqa E402


def _printed(view):
    """RETURN: None. Every requirement of 'view', indented, with its state,
    its own runs, its counts where it has children, its ReqIF id;
    then the retired, the outside."""
    def walk(node, depth):
        print("%s%-28s %-22s runs=%i%s%s" % (
            "  " * depth, node.id, view_state_text(node.state),
            len(node.run_tuple),
            "  counts=%s" % ",".join("%s:%i" % pair for pair
                                     in sorted(node.count_db.items()))
            if node.child_tuple else "",
            "  reqif=%s" % node.reqif if node.reqif else ""))
        for child in node.child_tuple: walk(child, depth + 1)

    for each in view.root_tuple: walk(each, 0)
    for each in view.retired_tuple:
        print("retired   %s" % each)
    for run, link, why in view.outside_tuple:
        print("outside   %s '%s': %s" % (run, link, why))
    print("count     %s" % ",".join("%s:%i" % pair for pair
                                    in sorted(view.count_db().items())))


def states():
    """RETURN: None. The view of the gateway tree, at the top and below."""
    root = ft.gateway({"gateway": "REQ-0007",
                       "gateway.forwarding.keeporder": "REQ-4711"})
    _printed(view_of(root))
    print("--- asked in bus/TEST: the same requirements, paths from there")
    view = view_of(os.path.join(root, "bus/TEST"))
    print(" ".join("%s/%s" % (view.run_path(run), run.test)
                   for run in view.node_of("gateway.buses.decode").run_tuple))
    print("whole view: %s" % (len(view.node_list())
                              == len(view_of(root).node_list())))


def cut():
    """RETURN: None. The view cut by ids."""
    root = ft.gateway()
    view = view_of(root)
    for id_set in ({"gateway.forwarding"},
                   {"gateway.forwarding.fwd", "gateway.buses.decode"},
                   {"lonely"}, {"gateway"}):
        print("--- %s" % ", ".join(sorted(id_set)))
        _printed(view_kept(view, id_set))


def refused():
    """RETURN: None. A view that cannot be had."""
    for label, file_db in (
            ("no tree", {}),
            ("of before", {"REQUIREMENTS/a.txt": "A.\n",
                           "feature-forest.csv": "a : b\n"}),
            ("faults", {"REQUIREMENTS/a/this.txt": "A.\n",
                        "REQUIREMENTS/a/this-is-nope.txt": "\n",
                        "REQUIREMENTS/a/b-c.txt": "\n"})):
        try:
            view_of(ft.tree(file_db))
            print("%-9s viewed" % label)
        except ViewRefused as error:
            print("%-9s %s" % (label, ft.masked(str(error))))


GENERIC_DB = {
    "REQUIREMENTS/GENERIC_REQUIREMENTS/show/this.txt":   "What every port shows.\n",
    "REQUIREMENTS/GENERIC_REQUIREMENTS/show/greet.txt":  "It greets.\n[loud] loudly\n",
    "REQUIREMENTS/GENERIC_REQUIREMENTS/show/talk/this-is-talk.txt": "It talks.\n",
    "REQUIREMENTS/GENERIC_REQUIREMENTS/talk/this.txt":   "A talk.\n",
    "REQUIREMENTS/GENERIC_REQUIREMENTS/talk/ask.txt":    "It asks.\n",
    "REQUIREMENTS/port_a/this-is-show.txt":          "Port a.\n",
    "REQUIREMENTS/port_a/own.txt":                   "Port a's own.\n",
    "REQUIREMENTS/port_b/this-is-show.txt":          "Port b.\n",
    "RETIRED_REQUIREMENTS/GENERIC_REQUIREMENTS/show/bye.txt": "Once it said "
                                                      "goodbye.\n",
}

GENERIC_TEST_DB = {
    "a/TEST/test-a.sh": ['requirements: ["$p.greet", "$p.greet:loud", '
                         '"$p.talk.ask"]'],
    "b/TEST/test-b.sh": ['requirements: ["$p.greet", "+show.greet"]'],
    "b/TEST/test-c.sh": ['requirements: ["$p.bye"]'],
}


def generic():
    """RETURN: None. A generic requirement two ports derive from: the view,
    the outside."""
    root = ft.tree(GENERIC_DB, GENERIC_TEST_DB,
                   {("a/TEST", "test-a.sh", None): True,
                    ("b/TEST", "test-b.sh", None): False})
    for port in ("a", "b"):
        ft.write(root, "%s/hwut.conf" % port,
                 'hwut {\n    requirements { names: { p: "port_%s" } }\n}\n'
                 % port)
    _printed(view_of(root))


if __name__ == "__main__":
    try:
        HwutRunner(
            argv       = sys.argv,
            title      = "The view of the requirements: the tree joined "
                         "with the links",
            choice_map = {"states": states, "cut": cut,
                          "refused": refused, "generic": generic},
        ).run()
    finally:
        ft.removed()
