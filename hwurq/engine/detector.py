"""SPDX-License: MIT; Project HWURQ; (C) Frank-Rene Schaefer
______________________________________________________________________________

PURPOSE: THE ONE DETECTOR, for 'hwurq.sanitize.propose' and 'hwurq.report':
         what the requirement tree and the test headers disagree about. It
         detects; it never writes.

    detect(view)                -> tuple of CNote   (the view's, complete)
    detect_of_tree(directory)   -> tuple of CNote   (raises as 'view_of')
    past_file_list(top)         -> list of str      the files of the past

KINDS, every one a NOTE -- none is a failure of the product:

    undescribed     a requirement directory without 'this.txt' or 'this-is-'
                    (spec/46 1.3): a promise nobody explained
    outside         a test run's link that names no row of requirement_db.csv,
                    as hwut reports it ('hwut.requirements.report --format json')
    moved           a requirement a run links, gone from the tree -- moved or
                    deleted by hand: requirement_db.csv keeps its row, and its
                    ReqIF id, until 'hwurq.sanitize.propose' pairs it
    generic         a generic requirement no requirement derives from
    project         a project of its own below the top, not walked: its
                    links are its own tree's (book D-76, E-200)
    past-file       a file of the past -- the forest, the doc file and the
                    map of before spec/46 in 'HWUT_ROOT/', a TEST
                    directory's 'hwut-features.conf' and its kin -- read by
                    nothing

A fault of the tree (spec/46 section 6) stops the view before any note.
______________________________________________________________________________
"""
import os
from   dataclasses import dataclass

from .project import (PAST_FILE_TUPLE, FOREST_FILE_NAME, DOC_FILE_NAME,
                      EXTERNAL_FILE_NAME, forest_owner_f, forest_note_tuple)

UNDESCRIBED   = "undescribed"
OUTSIDE       = "outside"
GENERIC       = "generic"
PROJECT       = "project"
PAST_FILE     = "past-file"
MOVED         = "moved"
KIND_TUPLE    = (UNDESCRIBED, MOVED, OUTSIDE, GENERIC, PROJECT, PAST_FILE)

#  What a walk does not enter: the volatile directories of a run and of a
#  checkout (the same the census strips), and every hidden one.
PRUNE_NAME_TUPLE = ("TMP", "OUT", "__pycache__", "htmlcov", "node_modules")


@dataclass(frozen=True)
class CNote:
    """One disagreement: its kind, the id or file it is about, and the
    note as it is printed -- 'NOTE  ...', the remedy after '=>'."""
    kind:    str
    subject: str
    text:    str


def detect(view):
    """RETURN: tuple of CNote, what the tree and the links of 'view'
    (view.CView, asked anywhere) disagree about, in this order:
    the undescribed, the linked requirements gone, the links outside, the
    generic requirements nobody
    derives from, the projects of their own below, the files of the
    past."""
    tree      = view.features
    note_list = []
    for each in tree.note_tuple:
        note_list.append(CNote(UNDESCRIBED, each, each))
    for feature, reqif in view.vanished_tuple:
        note_list.append(CNote(MOVED, feature,
            "NOTE  '%s' (%s) is linked and stands no longer in the tree: "
            "requirement_db.csv is kept as it is => hwurq.sanitize.propose"
            % (feature, reqif)))
    seen = set()
    for run, link, why in view.outside_tuple:
        if link in seen: continue
        seen.add(link)
        note_list.append(CNote(OUTSIDE, link,
            "NOTE  '%s' is linked by %s: %s" % (link, run, why)))
    used = set()
    for entry in tree.entry_db.values():
        used.update(entry.generic_tuple)
    for generic in tree.generic_db.values():
        used.update(generic.base_tuple)
    for name in sorted(tree.generic_db):
        if name in used: continue
        note_list.append(CNote(GENERIC, "+" + name,
            "NOTE  no requirement derives from '+%s' => write "
            "'this-is-%s.txt' into a requirement's directory" % (name, name)))
    for each in forest_note_tuple(view.top):
        note_list.append(CNote(PROJECT, each, each))
    for each in past_file_list(view.top):
        note_list.append(CNote(PAST_FILE, each,
            "NOTE  '%s' is a file of the past, read by nothing => its "
            "content belongs in 'HWUT_ROOT/REQUIREMENTS/'" % each))
    return tuple(note_list)


def detect_of_tree(directory):
    """RETURN: tuple of CNote, 'detect' of the view of the tree
    'directory' stands in. Raises as 'view.view_of'."""
    from .view import view_of
    return detect(view_of(directory))


_PAST_ROOT_TUPLE = (FOREST_FILE_NAME, DOC_FILE_NAME, EXTERNAL_FILE_NAME)


def past_file_list(top):
    """RETURN: list of str, every file of the past below 'top', relative
    to it, sorted: the forest, doc file and map of before in 'top's
    'HWUT_ROOT/', every 'PAST_FILE_TUPLE' file below -- a bubble with a
    tree of its own not entered, the volatile and hidden directories
    pruned."""
    result = [each for each in _PAST_ROOT_TUPLE
              if os.path.isfile(os.path.join(top, each))]
    for here, directory_list, file_list in os.walk(top):
        directory_list[:] = sorted(
            each for each in directory_list
            if not each.startswith(".") and each not in PRUNE_NAME_TUPLE
            and not forest_owner_f(os.path.join(here, each)))
        for name in file_list:
            if name in PAST_FILE_TUPLE:
                result.append(os.path.relpath(os.path.join(here, name), top)
                              .replace(os.sep, "/"))
    return sorted(result)
