"""SPDX-License: MIT; Project HWURQ; (C) Frank-Rene Schaefer
______________________________________________________________________________

PURPOSE: THE 'hwurq.report' COMMAND LINE -- print what the tree
         claims to do, and which test runs prove it.

    hwurq.report [<query> | +<G>]... [--strict]
                [--count <condition>] [--columns <query>]
                [--requirement-to-test] [--html=<file>] [--ods=<file>]
                [--json=<file>] [--directory=<path>]

WHAT IS READ, at the nearest root ('HWUT_ROOT/setup.conf'):

    HWUT_ROOT/REQUIREMENTS/                  the requirements, one file each
    HWUT_ROOT/REQUIREMENTS/GENERIC_REQUIREMENTS/ the generic requirements
    HWUT_ROOT/REQUIREMENTS/ATTRIBUTES.conf   the axes of the declared state
    HWUT_ROOT/REQUIREMENTS/MATRIX.csv        the values deviating from defaults
    HWUT_ROOT/RETIRED_REQUIREMENTS/          the retired
    HWUT_ROOT/requirement_db.csv             the ReqIF id of each requirement
    hwut.requirements.report --format json          which runs link which requirement,
                                         and their verdicts -- hwut's

    Where no REQUIREMENTS/ stands, nothing is reported => hwurq.init. Before
    the links are read, requirement_db.csv is written anew where the tree
    moved -- not while a linked requirement is gone from it (a hand move):
    then a NOTE says 'hwurq.sanitize.propose'.

THE PAGE -- COLLAPSED: a requirement deriving from a generic requirement is ONE
line, its generic behind; below it only what it says itself, its
overrides and its own requirements:

    AGGREGATE <path> -- <title>   <n> implemented, <n> open; <n> ok, ...
        state      IMPLEMENTED ok | ... | OPEN untested
        doc        <the rest of its text>
        [IMPLEMENTED ok]   <id> -- <title>
            reqif       <its ReqIF id>
            [PASS] <path>/TEST/<test> [<choice>]
        (+) <id> -- <title>  +<G>      implemented 5/6    ok 4/5
            override [IMPLEMENTED ok]   <id> -- <title>
            own      [OPEN untested]    <id> -- <title>
    RETIRED         the retired ids

    A CLOSED AGGREGATE -- a '(+)' line -- shows two counts over the
    implementation ids below it, details and generic members included:
    'implemented a/b', a of b implemented; 'ok c/a', of the implemented
    c with every linked run passing. '--strict' prints its folded state
    in their place ('OPEN fail'). '--count <condition>' (a filter of
    'hwurq.find --help', 'review==approved') adds 'count
    <condition> n/b' under every closed aggregate.

    DECLARED VALUES stand under a requirement's state, one line per axis of
    ATTRIBUTES.conf whose value deviates from its default ('review
    approved'); ', text changed since' behind it where the requirement's text
    file changed after its row of MATRIX.csv, by git's dates -- a NOTE
    says where git cannot tell. A declaration never overrides a computed
    state: both stand.

    A requirement with children or details is an AGGREGATE line; it folds ITS
    OWN RUNS AND ITS CHILDREN'S: IMPLEMENTED where no child
    is OPEN, else OPEN; its verdict the worst below it -- fail, then
    untested, then ok. A leaf -- no children, no details, or a detail --
    is IMPLEMENTED where a run links it. RETIRED has no verdict. The
    counts are those of the requirements with no children. The whole tree
    below the top is read whichever directory the face is called in;
    every path is written from there.

<query>: THE SUBTREE OF EACH REQUIREMENT IT FINDS, EXPANDED -- generic
members included ('hwurq.find --help' says the query) -- the
requirements above it as headers, folded and counted over what is kept;
several queries are a union; no RETIRED, no OUTSIDE THE RELATION. Under
an overridden member, its 'promise' (the generic text) stands beside its
own. A plain id the tree does not hold is refused by name, with 'did you
mean'; a retired one likewise. A query that finds nothing: EMPTY.

+<G>: THE MATRIX OF A GENERIC REQUIREMENT, members x deriving requirements: a
row per member of G (leaves and details), a column per requirement deriving
from G ('#<n>', named below the table), the member's state in the cell:
'ok', 'fail', 'untested', or 'open'; '*' marks an override. The columns
fold into blocks as wide as the page ('COLUMNS', else the terminal),
the members repeated per block; '--columns <query>' keeps the deriving
requirements the query finds.

--test-to-requirement: hwut's -- 'hwut.requirements.report --test-to-requirement'.

--requirement-to-test: PER REQUIREMENT, THE RUNS THAT LINK IT, a line per leaf
and per requirement with runs of its own; '(no run)' where none links it.

--html=<file>, --ods=<file>: THE REQUIREMENT DOCUMENT, for somebody else to
open -- one self-contained HTML page, or an OpenDocument spreadsheet:
tabs Matrix, Tree, Requirements, Tests. The file is written, one line says
so, and the tree is not printed; both may be asked at once.

--json=<file>: ONE OBJECT for scripts and CI -- "format" (2), hwurq's
version, the root, the axes, every requirement sorted by id (ReqIF id,
definition, title, state, verdict, override, attributes, runs), the
links outside. The same tree gives the same bytes.

OUTSIDE, named below the tree:

    a link that names no row of requirement_db.csv, as hwut says it -- the
        nearest ids, the new id of an old spelling; a link to a RETIRED
        requirement is one of these (it is no row)
    a linked requirement gone from the tree: moved or deleted by hand
    what the tree disagrees on otherwise (a requirement without description,
        a generic requirement nobody derives from, a file of the past)

    A run that links nothing beside runs that do is hwut's:
    'hwut.requirements.report'. The test runs never depend on their links.

The verdicts are those of 'GOOD/book.csv': nothing is run.

EXIT STATUS
    0    the page was printed, every link names a requirement
    1    the page was printed, and links name no requirement
    2    the command line cannot be read, no root bounds the tree, no
         readable REQUIREMENTS/ stands at its top, hwut cannot be asked, or a
         query cannot be meant
    3    the queries find nothing
______________________________________________________________________________
"""
import os
import re
import sys
from   dataclasses import dataclass

from .._exit import E_ExitCode
from .._face import Refused, Empty, answered, write_refusal
from   ..engine.project \
                                 import RootConfMissing
from   ..engine.tree \
                                 import OVERRIDE, INHERITED, WRITTEN, DETAIL
from   ..engine.view \
                                 import (view_of, view_kept, ViewRefused,
                                         ViewEmpty, old_table_of, IMPLEMENTED, OPEN,
                                         OK, FAIL, UNTESTED)
from   ..engine.suggestion import did_you_mean

FACE  = "hwurq.report"
USAGE = ("usage: hwurq.report [<query> | +<G>]... "
         "[--strict] [--count <condition>] [--columns <query>] "
         "[--requirement-to-test] [--html=<file>] [--ods=<file>] "
         "[--json=<file>] [--directory=<path>] [--help]")

#  THE FORMAT OF THE JSON: raised on every change a reader must know of.
JSON_FORMAT = 2

_INDENT = "    "
_WIDTH  = 78


@dataclass(frozen=True)
class Request:
    """WHAT WAS ASKED of 'hwurq.report': the directory the tree is
    read from; 'id_tuple' the ids whose subtrees cut the page, expanded,
    empty: all, collapsed; 'generic_tuple' the generic requirements whose
    matrices are asked; 'feature_to_test_f' the runs per requirement, in
    place of the tree; 'html_path' and
    'ods_path' the files the requirement document is written to; 'id_tuple'
    holds QUERIES (feature_query), each hit cutting the page; 'strict_f'
    the folded verdict on a closed aggregate in place of its counts;
    'count_condition' a condition every closed aggregate counts;
    'json_path' the file the JSON is written to; 'column_query' the
    deriving requirements a '+G' matrix shows."""
    directory:         str        = "."
    html_path:         str | None = None
    ods_path:          str | None = None
    id_tuple:          tuple      = ()
    generic_tuple:     tuple      = ()
    feature_to_test_f: bool       = False
    strict_f:          bool       = False
    count_condition:   str | None = None
    json_path:         str | None = None
    column_query:      str | None = None


@dataclass(frozen=True)
class Result:
    """WHAT HAPPENED: the page's lines, how many leaves stand in each
    state -- (state, n): IMPLEMENTED, OPEN, OK, FAIL, UNTESTED -- and how
    many links stand outside the relation."""
    line_tuple:  tuple = ()
    count_tuple: tuple = ()
    outside_n:   int   = 0


def run_text(path, test, choice):
    """RETURN: str, a test run as the page addresses it:
    '<path>/<test>' or '<path>/<test> [<choice>]'."""
    where = test if path == "." else "%s/%s" % (path, test)
    return where if choice is None else "%s [%s]" % (where, choice)


def _headed(head, tail, depth):
    """RETURN: str, 'head' at 'depth' and 'tail' flush right at the
    page's width; one blank between them at least."""
    left = _INDENT * depth + head
    return "%s %s" % (left, tail.rjust(max(_WIDTH - len(left) - 1,
                                           len(tail))))


def _statement_line_list(depth, doc=None, key_tuple=(), document_tuple=()):
    """RETURN: list[str], the sentences that stand for an aggregate: its
    'doc' (each of its lines), the 'keys' it states itself, and 'see' for
    each document it names."""
    line_list = []
    for label, text in (("doc", doc),
                        ("keys", ", ".join(key_tuple))):
        if not text: continue
        for i, line in enumerate(text.split("\n")):
            line_list.append(("%s%-10s %s" % (_INDENT * depth,
                                              label if i == 0 else "",
                                              line)).rstrip())
    line_list += ["%ssee        %s" % (_INDENT * depth, document)
                  for document in document_tuple]
    return line_list


def _view_count_text(count_db):
    """RETURN: str, '<n> implemented, <n> open; <n> ok, <n> fail, <n>
    untested' -- the implementation axis, then the verdict axis."""
    return "%i implemented, %i open; %i ok, %i fail, %i untested" % (
        count_db[IMPLEMENTED], count_db[OPEN], count_db[OK], count_db[FAIL],
        count_db[UNTESTED])


def view_state_text(state):
    """RETURN: str, a claim's state on its two axes as the page writes it:
    '<IMPLEMENTED|OPEN> <ok|fail|untested>'; 'RETIRED' alone."""
    if state.verdict is None:
        return state.implementation
    return "%s %s" % (state.implementation, state.verdict)


def _title_text(node):
    """RETURN: str, ' -- <title>' of the node's text, '' where it has
    none."""
    title = node.entry.title() if node.entry is not None else ""
    return " -- %s" % title if title else ""


def _node_detail_line_list(view, node, depth, width=11):
    """RETURN: list[str], what stands under a requirement at 'depth': its
    ReqIF id, its declared values, its own linked runs."""
    lead      = _INDENT * depth
    line_list = []
    if node.reqif:
        line_list.append("%s%-*s %s" % (lead, width, "reqif", node.reqif))
    line_list += _declared_line_list(view, node, lead, width)
    line_list += ["%s[%s] %s" % (lead, run.verdict,
                                 run_text(view.run_path(run), run.test,
                                          run.choice))
                  for run in node.run_tuple]
    return line_list


#  WHAT A PAGE IS ASKED BEYOND THE TREE: set by '_view_do', read by the
#  lines of each requirement.
declared_changed_set = frozenset()
page_option = {"strict_f": False, "count": None}


def _declared_line_list(view, node, lead, width):
    """RETURN: list[str], one line per axis whose value for 'node'
    deviates from its default (spec/46 stage 2, 4.2): '<axis>  <value>',
    ', text changed since' behind where the text changed after its row."""
    from ..engine.attribute \
        import value_of
    tree = view.features
    if not tree.axis_db or tree.matrix is None \
       or node.id not in tree.matrix.row_db:
        return []
    line_list = []
    for axis in tree.axis_db.values():
        value = value_of(tree, node.id, axis)
        if value == axis.default: continue
        line_list.append("%s%-*s %s%s" % (lead, width, axis.name, value,
                                          ", text changed since"
                                          if node.id in declared_changed_set
                                          else ""))
    return line_list


def instance_count(node):
    """RETURN: [0] int, the implementation ids below 'node', details and
    generic members included; [1] int, of them implemented; [2] int, of
    the implemented, those whose every linked run passes."""
    below, implemented, ok = 0, 0, 0
    stack = list(node.child_tuple)
    while stack:
        each = stack.pop()
        below += 1
        if each.state.implementation == IMPLEMENTED:
            implemented += 1
            if each.state.verdict == OK: ok += 1
        stack.extend(each.child_tuple)
    return below, implemented, ok


def _closed_tail(node):
    """RETURN: str, what a closed aggregate shows behind its line: the two
    counts 'implemented a/b    ok c/a' (spec/46 stage 2, 4.3); '--strict'
    the folded verdict, 'OPEN fail'."""
    if page_option["strict_f"]:
        return view_state_text(node.state)
    below, implemented, ok = instance_count(node)
    return "implemented %i/%i    ok %i/%i" % (implemented, below, ok,
                                              implemented)


def _counted_line_list(node, depth):
    """RETURN: list[str], '--count <condition>': 'count  <condition> n/b',
    how many of the b requirements below the closed aggregate answer it."""
    condition = page_option["count"]
    if condition is None: return []
    text, hit_set = condition
    below, n = 0, 0
    stack = list(node.child_tuple)
    while stack:
        each = stack.pop()
        below += 1
        n += each.id in hit_set
        stack.extend(each.child_tuple)
    return ["%s%-10s %s %i/%i" % (_INDENT * depth, "count", text, n, below)]


def _promise_line_list(node, depth, expand_f):
    """RETURN: list[str], 'promise <title>' under an override on an
    expanded page; empty else."""
    if not expand_f or node.entry is None or node.entry.kind != OVERRIDE:
        return []
    promise = node.entry.promise.strip().splitlines()
    return ["%s%-11s %s" % (_INDENT * depth, "promise",
                            promise[0] if promise else "")]


def _leaf_line_list(view, node, depth, mark="", expand_f=False):
    """RETURN: list[str], one requirement with no children: 'mark' ('override
    ', 'own '), its state, id and title, then its details."""
    return ["%s%s%-18s %s%s" % (_INDENT * depth, mark,
                                "[%s]" % view_state_text(node.state),
                                node.id, _title_text(node))] \
           + _promise_line_list(node, depth + 1, expand_f) \
           + _node_detail_line_list(view, node, depth + 1)


def _deriving_f(node):
    """RETURN: True, 'node' is a directory that derives from a generic
    requirement: collapsed, it is one line."""
    return node.entry is not None and bool(node.entry.generic_tuple)


def _node_line_list(view, node, depth, expand_f, mark=""):
    """RETURN: list[str], 'node' and everything below it shown: collapsed
    ('expand_f' False) a deriving requirement as one line with what it says
    itself below; expanded every member."""
    if not node.child_tuple:
        return _leaf_line_list(view, node, depth, mark, expand_f)
    if _deriving_f(node) and not expand_f:
        return _collapsed_line_list(view, node, depth, mark)
    entry = node.entry
    line_list = [_headed("%sAGGREGATE %s%s" % (mark, node.tree_path,
                                               _title_text(node)),
                         _view_count_text(node.count_db), depth)]
    line_list.append("%s%-10s %s" % (_INDENT * (depth + 1), "state",
                                     view_state_text(node.state)))
    if entry is not None and entry.generic_tuple:
        line_list.append("%s%-10s %s" % (_INDENT * (depth + 1), "derives",
                                         ", ".join("+" + g for g in
                                                   entry.generic_tuple)))
    line_list += _statement_line_list(depth + 1,
                                      None if entry is None
                                      else entry.body())
    line_list += _promise_line_list(node, depth + 1, expand_f)
    line_list += _node_detail_line_list(view, node, depth + 1, 10)
    for each in node.child_tuple:
        line_list += _node_line_list(view, each, depth + 1, expand_f)
    return line_list


def _collapsed_line_list(view, node, depth, mark=""):
    """RETURN: list[str], a deriving requirement collapsed : '(+)
    <id> -- <title>  +<G>' with its counts, then what it says itself --
    its overrides marked 'override', its own requirements marked 'own'; the
    inherited members are counted, not shown."""
    generic = ", ".join("+" + g for g in node.entry.generic_tuple)
    line_list = [_headed("%s(+) %s%s  %s" % (mark, node.id,
                                             _title_text(node), generic),
                         _closed_tail(node), depth)]
    line_list += ["%s%-10s %s" % (_INDENT * (depth + 1), "state",
                                  view_state_text(node.state))]
    line_list += _counted_line_list(node, depth + 1)
    line_list += _node_detail_line_list(view, node, depth + 1, 10)
    for each in node.child_tuple:
        kind = each.entry.kind if each.entry is not None else ""
        if kind == OVERRIDE:
            line_list += _node_line_list(view, each, depth + 1, False,
                                         "override ")
        elif kind == WRITTEN:
            line_list += _node_line_list(view, each, depth + 1, False,
                                         "own ")
        elif kind == INHERITED and _has_own(each):
            line_list += _node_line_list(view, each, depth + 1, False)
    return line_list


def _has_own(node):
    """RETURN: True, below the inherited 'node' an override or an own
    requirement stands -- it is shown, collapsed."""
    for each in node.child_tuple:
        kind = each.entry.kind if each.entry is not None else ""
        if kind in (OVERRIDE, WRITTEN) or _has_own(each): return True
    return False


def _view_retired_line_list(view):
    """RETURN: list[str], the RETIRED block: every retired id; empty
    where none is."""
    if not view.retired_tuple: return []
    line_list = ["", _headed("RETIRED", "%i retired"
                             % len(view.retired_tuple), 0)]
    for each in view.retired_tuple:
        line_list.append("%s[RETIRED]  %s" % (_INDENT, each))
    return line_list


def _run_from(view, run_text_at_root):
    """RETURN: str, a run as hwut wrote it from the root ('a/TEST/x.sh
    [one]'), its path written from the caller's directory."""
    where, blank, choice = run_text_at_root.partition(" ")
    path, _, test = where.rpartition("/")
    shown = os.path.relpath(os.path.join(view.top, path or "."),
                            view.ground or view.asked).replace(os.sep, "/")
    return ("%s/%s" % (shown, test) if shown != "." else test) \
           + blank + choice


def _view_outside_line_list(view):
    """RETURN: list[str], the OUTSIDE block: the links that name no row,
    and what the detector finds otherwise (a linked requirement gone, ...)."""
    from ..engine.detector import detect, OUTSIDE
    outside = ["%s   '%s': %s" % (_run_from(view, run), link, why)
               for run, link, why in view.outside_tuple]
    finding = [each.text[len("NOTE  "):] if each.text.startswith("NOTE  ")
               else each.text[len("NOTE: "):]
               for each in detect(view) if each.kind != OUTSIDE]
    line_list = []
    for head, entry_list in (
            ("test run, link names no row of requirement_db.csv", outside),
            ("requirement tree, notes", finding)):
        if not entry_list: continue
        line_list.append("%s%s" % (_INDENT, head))
        line_list += ["%s%s" % (_INDENT * 2, entry) for entry in entry_list]
    if line_list:
        line_list = ["", "OUTSIDE"] + line_list
    return line_list


_CELL_DB = {OK: "ok", FAIL: "fail", UNTESTED: "untested"}


def page_width():
    """RETURN: int, the columns a page may fill: 'COLUMNS' where it says
    a number, the terminal's width else, 80 where neither is known."""
    import shutil
    return max(shutil.get_terminal_size((80, 24)).columns, 20)


def generic_matrix_line_list(view, generic, column_set=None, width_n=None):
    """RETURN: list[str], the matrix of 'generic' (spec/46 7.3): a row per
    member -- its path below a deriving requirement, leaves and details -- a
    column per requirement deriving from it ('#<n>', named below), the
    member's state in the cell ('*' an override); a line saying so where
    nothing derives from it. IT FITS THE PAGE (spec/46 stage 2, 4.4): the
    columns fold into blocks of as many as 'width_n' (the page's width)
    holds, the member names repeated per block; 'column_set' keeps the
    deriving requirements named, or standing below one named (None: all)."""
    tree = view.features
    column_list = [each for each in tree.deriving_tuple(generic)
                   if view.node_of(each) is not None
                   and (column_set is None or each in column_set
                        or column_set & set(tree.ancestor_tuple(each)))]
    if not column_list:
        return ["+%s: no requirement derives from it%s"
                % (generic, " among the columns asked"
                   if column_set is not None
                   and tree.deriving_tuple(generic) else "")]
    def member_f(feature_id):
        entry = tree.entry_db[feature_id]
        if entry.kind == DETAIL:
            entry = tree.entry_db[entry.parent]
        return entry.kind in (INHERITED, OVERRIDE)

    row_list = []
    for column in column_list:
        for each in tree.subtree_tuple(column)[1:]:
            if tree.children_of(each) or not member_f(each): continue
            member = each[len(column) + 1:]
            if member not in row_list: row_list.append(member)
    head_list = ["#%i" % (n + 1) for n in range(len(column_list))]

    def cell(column, member):
        node = view.node_of(column + "." + member) \
               or view.node_of(column + ":" + member)
        if node is None: return "-"
        text = "open" if node.state.implementation == OPEN \
               else _CELL_DB.get(node.state.verdict, node.state.verdict)
        return text + ("*" if node.entry is not None
                       and node.entry.kind == OVERRIDE else "")

    cell_db = {(c, m): cell(c, m) for c in column_list for m in row_list}
    width_0 = max([len(m) for m in row_list] + [len(generic) + 1])
    width   = max([len(h) for h in head_list]
                  + [len(v) for v in cell_db.values()])
    width_n   = width_n or page_width()
    per_block = max(1, (width_n - width_0 - 2 + 2) // (width + 2))
    line_list = []
    for begin in range(0, len(column_list), per_block):
        block = range(begin, min(begin + per_block, len(column_list)))
        if line_list: line_list.append("")
        line_list.append(("%-*s  %s" % (width_0, "+" + generic,
                                        "  ".join("%-*s" % (width,
                                                            head_list[i])
                                                  for i in block))).rstrip())
        for member in row_list:
            line_list.append(("%-*s  %s" % (width_0, member, "  ".join(
                "%-*s" % (width, cell_db[(column_list[i], member)])
                for i in block))).rstrip())
    head_width = max(len(h) for h in head_list)
    for head, column in zip(head_list, column_list):
        node = view.node_of(column)
        line_list.append("  %-*s %s   %s" % (head_width, head, column,
                                             view_state_text(node.state)))
    return line_list


def feature_to_test_line_list(view):
    """RETURN: list[str], per leaf and per requirement with runs of its own,
    its id and state, then the runs that link it; '(no run)' where none
    does."""
    line_list = []
    for node in view.node_list():
        if node.child_tuple and not node.run_tuple: continue
        line_list.append("%s   [%s]" % (node.id, view_state_text(node.state)))
        if not node.run_tuple:
            line_list.append("%s(no run)" % _INDENT)
        line_list += ["%s[%s] %s" % (_INDENT, run.verdict,
                                     run_text(view.run_path(run), run.test,
                                              run.choice))
                      for run in node.run_tuple]
    return line_list


def _view_do(view, request, root, expand_f):
    """RETURN: Result, the page of 'view' (see 'do')."""
    count_db    = view.count_db()
    count_tuple = tuple((state, count_db[state])
                        for state in (IMPLEMENTED, OPEN, OK, FAIL,
                                      UNTESTED))
    outside_n   = len(view.outside_tuple)
    global declared_changed_set
    from ..engine.history \
        import text_changed_of
    declared_changed_set, history_note = text_changed_of(view.features)
    if request.json_path:
        return Result(tuple(_json_written(view, request, root)),
                      count_tuple, outside_n)
    if request.html_path or request.ods_path:
        return Result(tuple(_document_written(request, root, view)),
                      count_tuple, outside_n)
    note_list   = [history_note] if history_note else []
    page_option["strict_f"] = request.strict_f
    page_option["count"]    = None if request.count_condition is None \
        else (request.count_condition,
              frozenset(_hits(view, "**[%s]" % request.count_condition)))
    if request.generic_tuple:
        line_list = []
        column_set = None if request.column_query is None \
                     else frozenset(_hits(view, request.column_query))
        for generic in request.generic_tuple:
            if line_list: line_list.append("")
            line_list += generic_matrix_line_list(view, generic, column_set)
    elif request.feature_to_test_f:
        line_list = feature_to_test_line_list(view)
    else:
        line_list = []
        for each in view.root_tuple:
            line_list += _node_line_list(view, each, 0, expand_f)
        line_list += _view_retired_line_list(view)
    #  A CUT SHOWS THE REQUIREMENTS ASKED FOR: what stands outside the
    #  relation is the whole tree's matter, not theirs.
    cut_f = bool(request.id_tuple or request.generic_tuple)
    line_list = note_list + line_list \
                + ([] if cut_f else _view_outside_line_list(view))
    page_option.update(strict_f=False, count=None)
    return Result(tuple(line_list), count_tuple, 0 if cut_f else outside_n)


def _hits(view, text):
    """
    RETURN: tuple of str, the ids the query 'text' finds in the view's
            tree, states from the view
    RAISES: Refused, the query cannot be meant or does not fit the tree.
    """
    from ..engine.query \
        import parse_query, hit_tuple, QueryError
    state_db = {each.id: each.state for each in view.node_list()}
    try:
        return hit_tuple(parse_query(text), view.features, state_db.get)
    except QueryError as error:
        raise Refused("REFUSED: %s" % error) from error


def json_text(view, root):
    """RETURN: str, the JSON of the view (spec/46 stage 2, 4.8): one
    object -- its format, hwurq's version, the root, the axes, every
    requirement sorted by id with its ReqIF id, state, verdict, attributes and
    runs, the retired, the links outside. The same tree gives the same
    bytes."""
    import json
    from ..engine.attribute import value_of
    from .. import __version__
    tree = view.features
    feature_list = []
    for node in sorted(view.node_list(), key=lambda n: n.id):
        entry = node.entry
        feature_list.append({
            "id":         node.id,
            "reqif_id":   node.reqif or None,
            "definition": entry.definition
                          if entry is not None
                          and entry.definition.startswith("+") else None,
            "title":      entry.title() if entry is not None else "",
            "state":      node.state.implementation.lower(),
            "verdict":    node.state.verdict,
            "override":   entry is not None and entry.kind == OVERRIDE,
            "attributes": {axis.name: value_of(tree, node.id, axis)
                           for axis in tree.axis_db.values()},
            "runs":       [{"directory": view.run_path(run),
                            "test":      run.test,
                            "choice":    run.choice,
                            "verdict":   run.verdict}
                           for run in node.run_tuple]})
    feature_list += [{"id": each, "reqif_id": None, "definition": None,
                      "title": "", "state": "retired", "verdict": None,
                      "override": False,
                      "attributes": {}, "runs": []}
                     for each in view.retired_tuple]
    feature_list.sort(key=lambda each: each["id"])
    document = {
        "format":   JSON_FORMAT,
        "hwurq":     __version__,
        "root":     os.path.relpath(view.top, root).replace(os.sep, "/"),
        "axes":     {axis.name: {"kind": axis.kind, "default": axis.default}
                     for axis in tree.axis_db.values()},
        "requirements": feature_list,
        "outside":  [{"run": _run_from(view, run), "link": link,
                      "reason": why}
                     for run, link, why in view.outside_tuple]}
    return json.dumps(document, indent=2, sort_keys=False,
                      ensure_ascii=False) + "\n"


def _json_written(view, request, root):
    """RETURN: list[str], "'<file>' written -- <n> requirement(s)". RAISES
    Refused where the file cannot be written."""
    text = json_text(view, root)
    try:
        with open(request.json_path, "w", encoding="utf-8") as handle:
            handle.write(text)
    except OSError as error:
        raise Refused("REFUSED: '%s' cannot be written (%s)"
                      % (request.json_path, error.strerror)) from error
    return ["'%s' written -- %i requirement(s)"
            % (request.json_path,
               len(view.node_list()) + len(view.retired_tuple))]


def do(request):
    """
    RETURN: Result, the page of the tree 'request.directory' stands in,
            the counts of its requirements by state, the number of links
            outside the relation.

    RAISES: Refused, where the directory does not stand, no root conf is
            above it, no readable REQUIREMENTS/ stands at its top, or an id or
            a generic requirement of the request names nothing; Empty, where
            no TEST directory stands below the top.

    IT NEVER PRINTS (E-101).
    """
    directory = request.directory or "."
    if not os.path.isdir(directory):
        raise Refused("REFUSED: the directory '%s' does not exist"
                      % directory)
    root = os.path.abspath(directory)
    try:
        view = view_of(root, os.getcwd())
    except ViewEmpty as empty:
        raise Empty(str(empty)) from empty
    except (RootConfMissing, ViewRefused) as error:
        raise Refused("REFUSED: %s" % error) from error
    tree = view.features
    for generic in request.generic_tuple:
        if generic not in tree.generic_db:
            raise Refused("REFUSED: '+%s' is no generic requirement%s"
                          % (generic, did_you_mean(generic,
                                                   sorted(tree.generic_db))))
    if request.id_tuple:
        old_db, hit_set = old_table_of(tree), set()
        for text in request.id_tuple:
            if tree.retired_f(text):
                raise Refused("REFUSED: '%s' is a RETIRED requirement: it "
                              "stands in RETIRED_REQUIREMENTS/" % text)
            if text in old_db and text not in tree.entry_db:
                raise Refused("REFUSED: '%s' is no implementation id -- "
                              "renamed '%s'" % (text, old_db[text]))
            hit_set |= set(_hits(view, text))
        if not hit_set:
            raise Empty("EMPTY: %s finds no requirement"
                        % " ".join("'%s'" % each
                                   for each in request.id_tuple))
        view = view_kept(view, hit_set)
    return _view_do(view, request, root, bool(request.id_tuple))


def _document_written(request, root, view):
    """
    RETURN: list[str], one line per file of the requirement document
            written: "'<file>' written -- <n> requirement(s), <m> test(s)"

    RAISES: Refused, where a file cannot be written.
    """
    from ._document import document_of_view, html_text, ods_bytes
    line_list = []
    for path, content in ((request.html_path, html_text),
                          (request.ods_path,  ods_bytes)):
        if not path: continue
        root_base = os.path.relpath(
            root, os.path.dirname(os.path.abspath(path))).replace(os.sep, "/")
        document = document_of_view(view, None, None,
                                    "" if root_base == "." else root_base + "/")
        found    = content(document)
        try:
            with open(path, "wb") as handle:
                handle.write(found if isinstance(found, bytes)
                             else found.encode("utf-8"))
        except OSError as error:
            raise Refused("REFUSED: '%s' cannot be written (%s)"
                          % (path, error.strerror)) from error
        line_list.append("'%s' written -- %i requirement(s), %i test(s)"
                         % (path, len(document.feature_tuple),
                            len(document.test_tuple)))
    return line_list


def printed(result, write):
    """RETURN: E_ExitCode, OK; FAULT where links stand outside the
    relation (spec/46 4.3). The page's lines, as 'do' answered them."""
    for line in result.line_tuple: write(line)
    return E_ExitCode.FAULT if result.outside_n else E_ExitCode.OK


def main(argv=None, write=None):
    """
    RETURN: E_ExitCode -- OK where TEST directories stand (the page
            printed) and every link names a requirement, FAULT where links
            stand outside the relation, EMPTY where no TEST directory
            stands, REFUSED where the command line cannot be read or no
            root bounds the tree.
    """
    if write is None: write = print
    if argv  is None: argv  = sys.argv[1:]
    directory = "."
    feature_to_test_f         = False
    html_path, ods_path       = None, None
    id_list, generic_list     = [], []
    strict_f, count_condition = False, None
    json_path, column_query   = None, None
    argv = list(argv)
    #  '--count <condition>', '--columns <query>': the word behind.
    for option in ("--count", "--columns"):
        while option in argv:
            i = argv.index(option)
            if i + 1 >= len(argv):
                write("REFUSED: '%s' takes a %s behind it" % (
                    option, "condition" if option == "--count" else "query"))
                write(USAGE)
                return E_ExitCode.REFUSED
            argv[i:i + 2] = ["%s=%s" % (option, argv[i + 1])]
    for word in argv:
        if word == "--help":
            from .._core import man_page
            write(man_page(FACE,
                           __doc__.split("PURPOSE:", 1)[1]
                           .rsplit("_" * 10, 1)[0].rstrip(),
                           usage=USAGE))
            return E_ExitCode.OK
        elif word.startswith("--directory="):
            directory = word[len("--directory="):]
        elif word in ("--test-to-requirement", "--matrix"):
            write_refusal(write, "REFUSED: '%s' is hwut's: the links per "
                          "TEST directory => hwut.requirements.report "
                          "--test-to-requirement" % word, USAGE)
            return E_ExitCode.REFUSED
        elif word.split("=", 1)[0] in ("--code", "--cov-dir", "--cov-html"):
            write_refusal(write, "REFUSED: '%s': the code of a requirement is "
                          "not reported by hwurq -- hwut offers no face for "
                          "it yet" % word.split("=", 1)[0], USAGE)
            return E_ExitCode.REFUSED
        elif word in ("--feature-to-test", "--test-to-feature"):
            from ..engine.spelling import refusal_text
            write_refusal(write, "REFUSED: " + refusal_text(word), USAGE)
            return E_ExitCode.REFUSED
        elif word == "--requirement-to-test":
            feature_to_test_f = True
        elif word == "--strict":
            strict_f = True
        elif word.startswith("--count="):
            count_condition = word[len("--count="):]
        elif word.startswith("--columns="):
            column_query = word[len("--columns="):]
        elif word.startswith("--json=") and word[len("--json="):]:
            json_path = word[len("--json="):]
        elif word.startswith("--html=") and word[len("--html="):]:
            html_path = word[len("--html="):]
        elif word.startswith("--ods=") and word[len("--ods="):]:
            ods_path = word[len("--ods="):]
        elif re.fullmatch(r"\+[A-Za-z0-9_]+", word):
            if word[1:] not in generic_list: generic_list.append(word[1:])
        elif not word.startswith("-"):
            if word not in id_list: id_list.append(word)
        else:
            write("REFUSED: '%s' does not take '%s'" % (FACE, word))
            write(USAGE)
            return E_ExitCode.REFUSED
    view_n = sum(bool(each) for each in (feature_to_test_f, generic_list))
    if view_n > 1 or (id_list and generic_list):
        write("REFUSED: one view at a time -- a query, '+<G>' or "
              "'--requirement-to-test' (which a query may cut)")
        write(USAGE)
        return E_ExitCode.REFUSED
    if column_query is not None and not generic_list:
        write("REFUSED: '--columns' names the columns of a '+<G>' matrix")
        write(USAGE)
        return E_ExitCode.REFUSED
    return answered(do, Request(directory, html_path, ods_path,
                                tuple(id_list), tuple(generic_list),
                                feature_to_test_f, strict_f,
                                count_condition, json_path, column_query),
                    write, printed, USAGE)


if __name__ == "__main__":
    #  A TERMINAL SIGNAL IS AN ENDING, NOT A CRASH (E-55).
    from .._exit import guarded
    sys.exit(guarded(FACE, main, sys.argv[1:]))
