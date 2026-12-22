"""SPDX-License: MIT; Project HWURQ; (C) Frank-Rene Schaefer
______________________________________________________________________________

PURPOSE: THE REQUIREMENTS OF A TREE, joined with the test runs that prove them
         -- what 'hwurq.report', the requirement document and the faces of the
         requirements read.

    features_of(directory)   -> CTree   'HWUT_ROOT/REQUIREMENTS/', expanded
    view_of(directory)       -> CView   the tree joined with the links
    view_kept(view, id_set)  -> CView   cut to some requirements' subtrees

THE TREE is 'tree.read_tree' of the nearest project's 'HWUT_ROOT/': the
IMPLEMENTATION ids of spec/46 section 3, generic requirements expanded. THE
LINKS are hwut's, through its face ('bridge.links_of': 'hwut.requirements.
report --json'): the runs of each row of 'requirement_db.csv', by its
requirement id or its ReqIF id. Before they are read, 'requirement_db.csv' is
written anew where the tree moved (spec/47 4.3, 'sync'). Paths are
written from the caller's directory.

A LINK THAT NAMES NO ROW is hwut's OUTSIDE, said as hwut says it; a
retired requirement is no row, so a link to it is one of these (s47-1).

THE STATES (spec/46 section 5): a leaf -- a requirement without children and
details, or a detail -- is IMPLEMENTED when a run links it. A requirement
with children or details folds ITS OWN RUNS AND ITS CHILDREN'S:
IMPLEMENTED where no child is OPEN; OPEN else. Its verdict is the worst
below it: fail, then untested, then ok. RETIRED has no verdict. The
COUNTS are those of the requirements with no children.
______________________________________________________________________________
"""
import os
import re
from   dataclasses import dataclass, replace

from .tree       import read_tree, TreeFault, FEATURES_NAME, OLD_TABLE_NAME
from .project    import (FOREST_FILE_NAME, DOC_FILE_NAME, EXTERNAL_FILE_NAME,
                         RECORD_DIRECTORY_NAME, forest_top)
from .suggestion import did_you_mean

#  A RUN'S VERDICT as hwut's book says it ('hwut.requirements.report --format json').
PASS       = "PASS"
NO_VERDICT = "NO VERDICT"

#  THE IMPLEMENTATION AXIS and the verdict beside it.
IMPLEMENTED = "IMPLEMENTED"
OPEN        = "OPEN"
RETIRED     = "RETIRED"
OK          = "ok"
FAIL        = "fail"
UNTESTED    = "untested"          # no verdict measured (ruled 2026-10-17)

#  WHY A LINK STANDS OUTSIDE THE RELATION, as the page says it (spec/46
#  4.3). A link to a RETIRED requirement is none of these: no error, no link.
OUTSIDE_UNKNOWN    = "names no requirement"
OUTSIDE_DEFINITION = "a definition -- links name implementations"
OUTSIDE_RETIRED    = ("a RETIRED requirement -- no row in requirement_db.csv; "
                      "unlink it => hwurq.sanitize.propose")
FEATURE_MARK       = "~"
OUTSIDE_NAME       = "no 'hwut.conf' above names '$%s'"



class ViewRefused(Exception):
    """No requirements: no 'HWUT_ROOT/REQUIREMENTS/' stands at the top, or the tree
    states faults. The text says which, and what to do."""


class ViewEmpty(ViewRefused):
    """No test run to join: hwut found no TEST directory."""


@dataclass(frozen=True)
class CState:
    """A claim's state on the two axes. 'implementation' is IMPLEMENTED,
    OPEN or RETIRED; 'verdict' is OK, FAIL or UNTESTED, None where
    RETIRED. THE AXES ARE INDEPENDENT (ruled 2026-10-17): an open claim
    has no measured verdict -- it is UNTESTED, not FAIL."""
    implementation: str
    verdict:        str | None


def _verdict_folded(verdict_list):
    """RETURN: str, the worst of 'verdict_list': FAIL where one fails,
    else UNTESTED where one is untested, else OK."""
    if FAIL in verdict_list:     return FAIL
    if UNTESTED in verdict_list: return UNTESTED
    return OK


def feature_state(run_verdict_tuple, child_state_tuple):
    """RETURN: CState, the state of a requirement whose own linked runs have
    the verdicts 'run_verdict_tuple' (PASS, FAIL, NO_VERDICT, ...) and
    whose children stand in 'child_state_tuple': neither -- OPEN
    untested; else OPEN where a child is OPEN, IMPLEMENTED otherwise; the
    verdict the worst of the runs' and the children's."""
    if not run_verdict_tuple and not child_state_tuple:
        return CState(OPEN, UNTESTED)
    verdict_list = [OK if each == PASS else UNTESTED if each == NO_VERDICT
                    else FAIL for each in run_verdict_tuple] \
                   + [each.verdict for each in child_state_tuple]
    implementation = OPEN if any(each.implementation == OPEN
                                 for each in child_state_tuple) \
                     else IMPLEMENTED
    return CState(implementation, _verdict_folded(verdict_list))


def retired_state():
    """RETURN: CState, the state of a retired claim: RETIRED, no verdict."""
    return CState(RETIRED, None)


def features_of(directory):
    """
    RETURN: CTree, 'HWUT_ROOT/REQUIREMENTS/' of the tree 'directory' stands in,
            read and expanded ('feature_tree.read_tree').

    RAISES: RootConfMissing, where no root bounds the tree; ViewRefused,
            where no REQUIREMENTS/ stands at the top, where a file of the
            forest of before stands there, or where the tree states
            faults -- the text names each with its remedy.
    """
    top    = forest_top(os.path.abspath(directory))
    record = os.path.join(top, RECORD_DIRECTORY_NAME)
    for old in (FOREST_FILE_NAME, DOC_FILE_NAME, EXTERNAL_FILE_NAME):
        if os.path.isfile(os.path.join(top, old)):
            raise ViewRefused(
                "'%s' at '%s' belongs to the requirement forest of before: the "
                "requirements stand in '%s/%s/' now => move its "
                "blocks there, one file per requirement"
                % (old, top, RECORD_DIRECTORY_NAME, FEATURES_NAME))
    try:
        tree = read_tree(record)
    except TreeFault as fault:
        raise ViewRefused(str(fault)) from fault
    if tree is None:
        raise ViewRefused("no '%s/%s/' stands at '%s' => hwurq.init"
                          % (RECORD_DIRECTORY_NAME, FEATURES_NAME, top))
    return tree


def old_table_of(tree):
    """RETURN: dict, old id -> new id, what the migration's table beside
    the tree holds ('HWUT_ROOT/requirement-old-to-new.csv'); empty where none
    stands."""
    path = os.path.join(tree.top, OLD_TABLE_NAME)
    result = {}
    try:
        with open(path, encoding="utf-8") as handle:
            line_list = handle.read().splitlines()
    except OSError:
        return result
    for line in line_list:
        if not line.strip() or line.lstrip().startswith("#"): continue
        old, _, new = line.partition(";")
        if new.strip(): result[old.strip()] = new.strip()
    return result


def nearest_text(tree, word):
    """
    RETURN: str, ' -- did you mean ...?' for the implementation ids
            nearest 'word': THE SIBLINGS FIRST (book D-91) -- where the
            requirement above it stands and has children (a detail: details),
            those near it by the last step, else the three nearest of them
            (a requirement renamed, not misspelt); at the top, the ids near it
            among every id; '' where none is near.
    """
    from .suggestion import distance_of, _listed
    base, colon, label = word.partition(":")
    if colon:
        parent, step = base, label
        sibling_list = [each for each in tree.children_of(base)
                        if each.startswith(base + ":")] \
                       if base in tree.entry_db else []
    else:
        parent, _, step = base.rpartition(".")
        sibling_list = [each for each in (tree.children_of(parent)
                                          if parent else tree.root_tuple)
                        if ":" not in each[len(parent):]] \
                       if not parent or parent in tree.entry_db else []
    if sibling_list and (parent or colon):
        from .suggestion import nearest_tuple
        cut = ":" if colon else "."
        step_db = {each.rpartition(cut)[2]: each for each in sibling_list}
        near = nearest_tuple(step, sorted(step_db))
        if near:
            return " -- did you mean %s?" % _listed(tuple(step_db[each]
                                                          for each in near))
        #  NONE NEAR: a requirement renamed, not misspelt -- the siblings, the
        #  nearest first, before any ancestor (book D-91).
        ranked = sorted(sibling_list, key=lambda each: (
            distance_of(step, each.rpartition(cut)[2]), each))
        return " -- did you mean %s?" % _listed(tuple(ranked[:3]))
    return did_you_mean(word, sorted(tree.entry_db))


def outside_why(tree, link, old_db=None):
    """
    RETURN: str, why 'link' (resolved) stands outside the relation: a
            definition, or no implementation id -- the nearest id and
            the migration's new id named
            None, it names an implementation id or a retired one.
    """
    if link in tree.entry_db or link in tree.retired_set: return None
    if link.startswith("+"): return OUTSIDE_DEFINITION
    why = OUTSIDE_UNKNOWN
    new = (old_db or {}).get(link)
    if new is not None:
        why += " -- renamed '%s'" % new
    else:
        why += nearest_text(tree, link)
    return why


@dataclass(frozen=True)
class CNode:
    """One requirement of the view: its id, its CEntry, its own linked runs
    (bridge.CRun), its children in tree order, its state, the counts of
    the childless requirements at and below it, and its ReqIF id ('' where
    requirement_db.csv gives it none)."""
    id:             str
    entry:          object               # tree.CEntry
    run_tuple:      tuple                # of bridge.CRun, its own
    child_tuple:    tuple                # of CNode
    state:          CState
    count_db:       dict
    reqif:          str = ""

    @property
    def tree_path(self):
        """RETURN: str, the id with '/' between its steps."""
        return self.id.replace(".", "/")


@dataclass(frozen=True)
class CView:
    """The view of one tree: its roots (name order), the retired ids, the
    links that name no row (hwut's), what hwut said of the links, the
    tree, where the top stands and where the view was asked."""
    links:           object              # bridge.CLinks
    features:        object              # tree.CTree
    root_tuple:      tuple               # of CNode
    retired_tuple:   tuple               # of str, sorted
    outside_tuple:   tuple               # of (run text, link, why)
    top:             str
    asked:           str
    ground:          str = ""            # the caller's directory
    vanished_tuple:  tuple = ()          # linked rows the tree lost

    def node_list(self):
        """RETURN: list of CNode, every requirement of the view, the parent
        before its children."""
        result = []

        def walk(node_tuple):
            for each in node_tuple:
                result.append(each)
                walk(each.child_tuple)

        walk(self.root_tuple)
        return result

    def node_of(self, feature_id):
        """
        RETURN: CNode, the requirement 'feature_id' of the view
                None, the view holds none
        """
        for each in self.node_list():
            if each.id == feature_id: return each
        return None

    def count_db(self):
        """RETURN: dict, IMPLEMENTED, OPEN, OK, FAIL, UNTESTED -> how many
        childless requirements of the view stand so."""
        return _count_of([each for each in self.node_list()
                          if not each.child_tuple])

    def run_path(self, run):
        """RETURN: str, the TEST directory of 'run', addressed FROM THE
        CALLER'S DIRECTORY (ruled 2026-11-29: one rule for every face
        that prints paths of runs), '/' between, '.' itself."""
        return os.path.relpath(os.path.join(self.top, run.path),
                               self.ground or self.asked) \
                 .replace(os.sep, "/")


def _count_of(node_list):
    """RETURN: dict, IMPLEMENTED, OPEN, OK, FAIL, UNTESTED -> how many of
    the nodes stand so."""
    count_db = dict.fromkeys((IMPLEMENTED, OPEN, OK, FAIL, UNTESTED), 0)
    for each in node_list:
        count_db[each.state.implementation] += 1
        count_db[each.state.verdict] += 1
    return count_db


def view_of(directory, ground=None):
    """
    RETURN: CView, the requirements of the tree 'directory' stands in, joined
            with every link of the project as hwut reports it; paths
            written from 'ground' -- a face passes the caller's directory
            -- else from 'directory'. 'requirement_db.csv' is written anew
            first where the tree moved (spec/47 4.3).

    RAISES: RootConfMissing, where no root bounds the tree; ViewEmpty,
            where hwut finds no TEST directory; ViewRefused, as
            'features_of' says, or where hwut cannot be asked.
    """
    from .bridge import links_of, HwutRefused, HwutEmpty
    from .sync   import synced, source_standing
    asked = os.path.abspath(directory)
    tree  = features_of(asked)
    top   = os.path.dirname(tree.top)
    try:
        source   = source_standing(tree)
        links    = links_of(top)
        vanished = vanished_tuple(tree, links)
        #  A LINKED REQUIREMENT MOVED BY HAND keeps its row -- and its ReqIF id
        #  -- until sanitize pairs it ('rename' carries the id): the file
        #  is not written anew while one stands.
        if not vanished and synced(tree, path=source) is not None:
            links = links_of(top)
    except HwutEmpty as empty:
        raise ViewEmpty(str(empty)) from empty
    except HwutRefused as refusal:
        raise ViewRefused(str(refusal)) from refusal
    return replace(_view_joined(tree, links, asked,
                                os.path.abspath(ground) if ground else asked),
                   vanished_tuple=vanished)


def vanished_tuple(tree, links):
    """RETURN: tuple of (requirement id, ReqIF id), sorted: the rows of
    requirement_db.csv whose requirement the tree no longer holds -- moved or
    deleted by hand -- and that a run still links."""
    return tuple(sorted((feature, reqif)
                        for reqif, (feature, _s, _v, run_tuple)
                        in links.row_db.items()
                        if feature and run_tuple
                        and feature not in tree.entry_db))


def _view_joined(tree, links, asked, ground):
    """RETURN: CView, 'tree' joined with hwut's 'links', as asked from
    'asked'."""
    run_db   = links.run_db()
    reqif_db = {feature: reqif for reqif, (feature, _s, _v, _r)
                in links.row_db.items() if feature}

    def node(feature_id):
        child_list = [node(each) for each in tree.children_of(feature_id)]
        run_tuple  = run_db.get(feature_id, ())
        state      = feature_state(tuple(run.verdict for run in run_tuple),
                                   tuple(each.state for each in child_list))
        leaf_list  = []
        for each in child_list:
            leaf_list += _childless(each)
        count_db = _count_of(leaf_list) if child_list else _count_of(
            [CNode(feature_id, None, (), (), state, {})])
        return CNode(feature_id, tree.entry_db[feature_id], run_tuple,
                     tuple(child_list), state, count_db,
                     reqif_db.get(feature_id, ""))

    root_tuple = tuple(node(each) for each in tree.root_tuple)
    #  A LINK TO A RETIRED REQUIREMENT: requirement_db.csv holds no row for it, so
    #  hwut names it a link to nothing; the tree knows better.
    outside = tuple((run, link, OUTSIDE_RETIRED
                     if link.lstrip(FEATURE_MARK) in tree.retired_set
                     else why)
                    for run, link, why in links.outside_tuple)
    return CView(links, tree, root_tuple, tuple(sorted(tree.retired_set)),
                 outside, os.path.dirname(tree.top), asked, ground)


def _childless(node):
    """RETURN: list of CNode, the childless requirements at and below
    'node'."""
    if not node.child_tuple: return [node]
    result = []
    for each in node.child_tuple:
        result += _childless(each)
    return result


def view_kept(view, id_set):
    """
    RETURN: CView, 'view' cut to the subtrees of the ids 'id_set': each
            kept with everything below it, the requirements above it as
            headers -- folded and counted over what is kept -- several a
            union; no outside.
    """
    def kept(node_tuple):
        result = []
        for each in node_tuple:
            if each.id in id_set:
                result.append(each)
                continue
            child_list = kept(each.child_tuple)
            if not child_list: continue
            leaf_list = []
            for child in child_list: leaf_list += _childless(child)
            result.append(CNode(
                each.id, each.entry, (), tuple(child_list),
                feature_state((), tuple(c.state for c in child_list)),
                _count_of(leaf_list), each.reqif))
        return result

    return CView(view.links, view.features, tuple(kept(view.root_tuple)),
                 (), (), view.top, view.asked, view.ground)
