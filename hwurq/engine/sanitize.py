"""SPDX-License: MIT; Project HWURQ; (C) Frank-Rene Schaefer
______________________________________________________________________________

PURPOSE: WHAT A HAND EDIT OF THE REQUIREMENT TREE LEFT BEHIND, as proposals
         (spec/46-feature-tree-stage-2, section 5): 'hwurq.sanitize.propose'
         writes them, 'hwurq.sanitize.apply' does what the author kept.

    proposal_list(top)   -> (list of CProposal, list of str)

WHAT IS READ: the tree, and hwut's links ('hwut.requirements.report --format json')
against a requirement_db.csv NOT YET WRITTEN ANEW -- so a requirement moved by
hand still has its row, its ReqIF id and its runs, and is seen as gone.

A PROPOSAL, by verb:

    requirement <id>             a link names no row, and the id is new below
                             a requirement that stands: the file to write
    rename <old> <new>       a linked id vanished and one appeared --
                             PAIRED where the file name is the same or the
                             content identical (git's last text of the old
                             file), and one candidate stands: its ReqIF
                             id, the rows of MATRIX.csv and the links
                             follow; the file has moved already
    retire <id>:<label>      a linked detail is gone: its label into
    unlink_requirement <run> <link>  RETIRED_REQUIREMENTS/, or the link out of the
                             header (hwut's: 'hwut.sanitize.unlink_requirement')
                             -- the author keeps one
    matrix_forget <id>       a row of MATRIX.csv naming no requirement

Where pairing fails, SIMILAR candidates by Levenshtein -- a distance of
at most a third of the longer name, three at most -- stand as COMMENTED
proposals, so an unedited proposal applies only sure pairs. The faults of
the tree are named as notes; nothing is proposed for them.
______________________________________________________________________________
"""
import os
import re
import subprocess
from   dataclasses import dataclass

from .tree      import read_tree, TreeFault, FEATURES_NAME, DETAIL
from .attribute import MATRIX_NAME


@dataclass(frozen=True)
class CProposal:
    """One proposal: its verb, its words, whether it stands commented (an
    alternative, not done unless uncommented), and a note for its line."""
    verb:        str
    word_tuple:  tuple
    commented_f: bool = False
    note:        str = ""


def _distance(a, b):
    """RETURN: int, the Levenshtein distance of 'a' and 'b'."""
    previous = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        current = [i]
        for j, y in enumerate(b, 1):
            current.append(min(previous[j] + 1, current[j - 1] + 1,
                               previous[j - 1] + (x != y)))
        previous = current
    return previous[-1]


def similar_tuple(word, candidate_list):
    """RETURN: tuple of (candidate, distance), at most three, nearest
    first: those within a third of the longer name."""
    scored = []
    for each in candidate_list:
        gap = _distance(word, each)
        if gap <= max(len(word), len(each)) // 3:
            scored.append((gap, each))
    return tuple((each, gap) for gap, each in sorted(scored)[:3])


def _old_text(top, record, feature_id):
    """RETURN: str, the last text git holds of the file of 'feature_id'
    ('<id>.txt' or '<id>/this.txt'); None where git holds none."""
    base = os.path.join(record, FEATURES_NAME, feature_id.replace(".", "/"))
    for path in (base + ".txt", base + "/this.txt"):
        relative = os.path.relpath(path, top).replace(os.sep, "/")
        try:
            done = subprocess.run(["git", "-C", top, "show",
                                   "HEAD:" + relative],
                                  capture_output=True, text=True, timeout=30)
        except (OSError, subprocess.SubprocessError):
            return None
        if done.returncode == 0: return done.stdout
    return None


def _paired(top, tree, old, candidate_list):
    """RETURN: str, the one candidate 'old' pairs with: the same last step
    (file name), else the same text; None where none or several do."""
    if ":" in old:
        #  A DETAIL pairs as its requirement does, its label kept.
        base, _, label = old.partition(":")
        partner = _paired(top, tree, base, sorted(
            each for each in tree.entry_db if ":" not in each))
        found = None if partner is None else partner + ":" + label
        return found if found in tree.entry_db else None
    step = old.rpartition(".")[2]
    same = [each for each in candidate_list
            if ":" not in each and each.rpartition(".")[2] == step]
    if len(same) == 1: return same[0]
    if same: return None
    text = _old_text(top, tree.top, old)
    if text is None: return None
    same = [each for each in candidate_list
            if ":" not in each and tree.entry_db[each].kind != DETAIL
            and tree.entry_db[each].file
            and _file_text(tree, each) == text]
    return same[0] if len(same) == 1 else None


def _file_text(tree, feature_id):
    """RETURN: str, the text of the file 'feature_id' is written in."""
    try:
        with open(os.path.join(tree.top, tree.entry_db[feature_id].file),
                  encoding="utf-8") as handle:
            return handle.read()
    except OSError:
        return ""


def run_words(run_text):
    """RETURN: tuple of str, a run as hwut writes it ('a/TEST/test-x.sh
    [one]') as the words of a command: ('a/TEST/test-x.sh', 'one')."""
    if run_text.endswith("]") and " [" in run_text:
        where, _, choice = run_text[:-1].rpartition(" [")
        return (where, choice)
    return (run_text,)


def proposal_list(top):
    """
    RETURN: [0] list of CProposal, what the tree at 'top' (the directory
                holding 'HWUT_ROOT/') and the links of its runs need, in
                the order of section 5
            [1] list of str, notes: the faults of the tree, hwut refusing
            Both empty where no REQUIREMENTS/ stands.
    """
    from .project import RECORD_DIRECTORY_NAME
    from .bridge  import links_of, HwutRefused
    from .sync    import source_standing
    record   = os.path.join(top, RECORD_DIRECTORY_NAME)
    dangling = []
    try:
        tree = read_tree(record, dangling)
    except TreeFault as fault:
        return [], ["requirements: the tree states faults -- nothing is "
                    "proposed for them:\n%s" % fault]
    if tree is None: return [], []
    try:
        source_standing(tree)
        links = links_of(top)
    except HwutRefused as refusal:
        return [], ["requirements: hwut cannot be asked for the links -- %s"
                    % refusal]
    run_db = links.run_db()
    linked = set(run_db)
    free   = sorted(each for each in tree.entry_db if each not in linked)
    #  WHAT A RUN LINKS AND THE TREE DOES NOT HOLD: the rows of requirements
    #  gone (their runs), then the links that name no row at all.
    gone_list = [(feature, tuple(run_words("%s/%s%s" % (
                     run.path, run.test, "" if run.choice is None
                     else " [%s]" % run.choice)) for run in run_tuple))
                 for feature, run_tuple in sorted(run_db.items())
                 if feature not in tree.entry_db]
    unknown_db = {}
    for run, link, _why in links.outside_tuple:
        unknown_db.setdefault(link.lstrip("~"), []).append(run_words(run))
    gone_list += sorted((link, tuple(run_list))
                        for link, run_list in unknown_db.items())
    note_list, seen = [], set()
    feature_list, rename_list, detail_list = [], [], []
    partner_db = {}                              # vanished id -> its pair
    for link, run_tuple in gone_list:
        if link.startswith("+") or link.startswith("$"): continue
        base, colon, label = link.partition(":")
        if colon and base in tree.entry_db:
            detail_list.append(CProposal("retire", (link,)))
            detail_list += [CProposal("unlink_requirement", each + (link,))
                            for each in run_tuple]
            continue
        if link in seen: continue
        seen.add(link)
        #  A RETIRED REQUIREMENT has no row: its links go.
        if link in tree.retired_set:
            detail_list += [CProposal("unlink_requirement", each + (link,), False,
                                      "retired")
                            for each in run_tuple]
            continue
        #  A DETAIL OF A REQUIREMENT THAT VANISHED follows its requirement -- where
        #  the moved requirement still holds it. One it lost is retired, and
        #  the link to it goes (hwut renames onto rows only).
        if colon and base in partner_db:
            moved = partner_db[base] + colon + label
            if moved not in tree.entry_db:
                if moved not in tree.retired_set:
                    detail_list.append(CProposal("retire", (moved,)))
                detail_list += [CProposal("unlink_requirement", each + (link,))
                                for each in run_tuple]
            continue
        partner = _paired(top, tree, link, free)
        if partner is not None and partner != link:
            partner_db[link] = partner
            rename_list.append(CProposal("rename", (link, partner)))
            continue
        #  NEW, not vanished: git holds no text of it.
        above = base.rpartition(".")[0]
        proposed = len(feature_list) + len(rename_list)
        if not colon and above in tree.entry_db \
           and _old_text(top, tree.top, link) is None:
            feature_list.append(CProposal("requirement", (link,)))
        for each, gap in similar_tuple(link, free):
            rename_list.append(CProposal("rename", (link, each), True,
                                         "similar, d=%i" % gap))
        #  NOTHING TO OFFER: the link names nothing hwurq can pair.
        if proposed == len(feature_list) + len(rename_list):
            detail_list += [CProposal("unlink_requirement", each + (link,), True,
                                      "names nothing")
                            for each in run_tuple]
    matrix_list = []
    for name, feature_id in dangling:
        if name != MATRIX_NAME: continue
        partner = _paired(top, tree, feature_id, sorted(tree.entry_db))
        if partner is not None and (feature_id, partner) not in [
                p.word_tuple for p in rename_list]:
            rename_list.append(CProposal("rename", (feature_id, partner)))
        elif partner is None:
            matrix_list.append(CProposal("matrix_forget", (feature_id,)))
    return feature_list + rename_list + detail_list + matrix_list, note_list
