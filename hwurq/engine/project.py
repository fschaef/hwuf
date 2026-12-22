"""SPDX-License: MIT; Project HWURQ; (C) Frank-Rene Schaefer
______________________________________________________________________________

PURPOSE: WHERE A PROJECT STANDS -- the nearest 'HWUT_ROOT/setup.conf' above
         a directory, and the names of the files hwurq keeps beside it.
         hwurq imports no module of hwut; these are facts of the layout
         both know (spec/47 4.2).

    root_of(directory)          -> str     the project's directory
    inner_root_tuple(root)      -> tuple   projects of their own below
    inner_note_tuple(root)      -> tuple   one NOTE each

THE NEAREST ROOT IS THE PROJECT (intend/45 R-2): its 'HWUT_ROOT/REQUIREMENTS/'
and its 'requirement_db.csv', or none; a root above it is beyond the radar,
and a root below it is a project of its own (R-3), not walked.
______________________________________________________________________________
"""
import os

from .spelling import old_name_tuple, refusal_text

RECORD_DIRECTORY_NAME = "HWUT_ROOT"
ROOT_CONF_NAME        = RECORD_DIRECTORY_NAME + "/setup.conf"

#  THE FILES OF BEFORE, read by nothing: a detector names them.
FOREST_FILE_NAME      = RECORD_DIRECTORY_NAME + "/feature-forest.csv"
DOC_FILE_NAME         = RECORD_DIRECTORY_NAME + "/feature-doc.txt"
EXTERNAL_FILE_NAME    = RECORD_DIRECTORY_NAME + "/feature-external-map.csv"
PAST_FILE_TUPLE       = ("hwut-features.conf", "hwut-feature-map.conf",
                         "hwut-root-features.conf")

#  WHAT A WALK NEVER ENTERS.
_SKIP_SET = {".git", "OUT", "TMP", "__pycache__", "node_modules"}


class RootConfMissing(Exception):
    """No 'HWUT_ROOT/setup.conf' bounds the directory; the text says
    where it was sought and what to do."""


def root_conf_f(path):
    """RETURN: True, the directory 'path' holds a 'HWUT_ROOT/setup.conf';
    False else."""
    return os.path.isfile(os.path.join(path, ROOT_CONF_NAME))


class OldSpelling(RootConfMissing):
    """The project keeps its requirements under names of before (hwut's
    intend/64 T-2); the text names each and its successor."""


TRANSIENT_NAME = "TMP"


def root_of(directory):
    """
    RETURN: str, the ABSOLUTE directory of the nearest 'HWUT_ROOT/setup.conf'
            at or above 'directory' -- the project, if success;
            raises OldSpelling, it keeps files of the old names;
            raises RootConfMissing, else.
    """
    start = here = os.path.abspath(directory)
    while True:
        if root_conf_f(here):
            old_tuple = old_name_tuple(os.path.join(here,
                                                    RECORD_DIRECTORY_NAME))
            if old_tuple:
                raise OldSpelling("'%s/': %s => rename them" % (
                    RECORD_DIRECTORY_NAME,
                    "; ".join(refusal_text(each) for each in old_tuple)))
            return here
        parent = os.path.dirname(here)
        if parent == here or transient_ground_f(here):
            raise RootConfMissing(
                "no '%s' at or above '%s'%s => 'hwut.sanitize.root <dir>' "
                "makes the directory a project"
                % (ROOT_CONF_NAME, start, "" if parent == here else
                   " (the climb ends at the transient ground 'TMP/', "
                   "hwut's E-24)"))
        here = parent


def transient_ground_f(path):
    """RETURN: bool, True where 'path' is a test directory's transient
    ground 'TEST/TMP' -- named 'TMP', a 'GOOD/' beside it (hwut's E-24):
    a fixture a test run builds there stands in no project above."""
    return os.path.basename(path) == TRANSIENT_NAME \
           and os.path.isdir(os.path.join(os.path.dirname(path), "GOOD"))


forest_top = root_of


def inner_root_tuple(root):
    """RETURN: tuple of str, the OUTERMOST directories below 'root' that
    hold a 'HWUT_ROOT/setup.conf' of their own -- projects of their own,
    absolute, sorted."""
    root  = os.path.abspath(root)
    found = []
    for here, directory_list, _ in os.walk(root):
        directory_list[:] = sorted(each for each in directory_list
                                   if each not in _SKIP_SET
                                   and each != RECORD_DIRECTORY_NAME)
        if here != root and root_conf_f(here):
            found.append(here)
            directory_list[:] = []
    return tuple(found)


def forest_owner_f(path):
    """RETURN: True, 'path' is a project of its own (a walk of the
    requirements from above stops there); False else."""
    return root_conf_f(path)


def inner_note_tuple(root):
    """RETURN: tuple of str, one NOTE per outermost project of its own
    below 'root': '<path>/: a project of its own (HWUT_ROOT/setup.conf)
    => run hwurq inside it', the path from 'root'."""
    return tuple("NOTE  %s/: a project of its own (%s) => run hwurq inside "
                 "it" % (os.path.relpath(each, root).replace(os.sep, "/"),
                         ROOT_CONF_NAME)
                 for each in inner_root_tuple(root))


forest_note_tuple = inner_note_tuple
