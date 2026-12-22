#! /usr/bin/env python3
#  @hwut {
#    title:   "hwurq.report"
#    choices: ["tree", "test_directory", "feature_to_test", "generic", "document", "outside", "empty", "refused", "cut", "counts", "declared", "json", "width"]
#  }
"""SPDX-License: MIT; Project HWURQ; (C) Frank-Rene Schaefer
______________________________________________________________________________

PURPOSE: 'hwurq.report' -- the page of a tree as 'HWUT_ROOT/REQUIREMENTS/'
         groups it: requirements, test runs and their verdicts (spec/46 7.3).

CHOICES: tree, test_directory, feature_to_test, document, outside,
         empty, refused, cut, generic, counts, declared, json, width;

DESCRIPTION:

    tree            called at the root: every requirement with children with
                    its counts, state and doc, every requirement with its
                    state, its ReqIF id and its linked runs, a detail
                    as a requirement of its own; a requirement with neither
                    children nor runs OPEN; RETIRED; then what stands
                    outside -- a link that names no requirement (with 'did you
                    mean'), a definition, an unknown '$name', a run
                    linking nothing beside runs that link, a directory
                    without description. A link to a retired requirement is
                    none of these. Links outside: status FAULT.
    cut             a bare id cuts the page: 'engine.compare.core' the
                    subtree, one requirement, two ids a union -- the requirements
                    above as headers, counted over what is kept, no
                    RETIRED, no OUTSIDE; an unknown id refused with 'did
                    you mean', a retired one refused, '--matrix' refused
                    by its new name, a view beside an id refused.
    test_directory  called inside a TEST directory: the same requirements, the
                    paths written from there.
    feature_to_test '--requirement-to-test': per requirement, the runs that link
                    it; '(no run)' where none does.
    counts          a closed aggregate shows 'implemented a/b    ok c/a'
                    over the instances below it, details and generic
                    members counted; '--strict' its folded state in
                    their place; '--count <condition>' how many answer a
                    condition; a query cuts the page; one that finds
                    nothing, EMPTY.
    declared        the values of MATRIX.csv that deviate stand under the
                    requirement; ', text changed since' where git dates the
                    text after the row (two fixed commits); without git,
                    one NOTE; under git with MATRIX.csv not committed yet,
                    none (book D-95).
    json            '--json=<file>' twice: the same bytes; its requirements,
                    axes and runs.
    width           the '+G' matrix of eleven ports at COLUMNS 72 and 200;
                    '--columns <query>' keeps the ports named.
    document        '--html=<file>' and '--ods=<file>': the requirement
                    document, tab by tab; a requirement's '@name' documents
                    stand in 'Requirements' with the title and the link of
                    DOCUMENTS.conf, its keys and its ReqIF id beside.
                    Written twice, the bytes are the same.
    outside         a tree whose REQUIREMENTS/ is empty: its links stand
                    outside; then a file of the past beside them: named as
                    what it is.
    empty           a tree without a TEST directory: said as EMPTY,
                    status 3.
    refused         a directory that does not stand, an unknown word,
                    '--test-to-requirement' (hwut's), '--code' (gone), no
                    REQUIREMENTS/ at the top (=> hwurq.init), the
                    forest of before, a tree that states faults, and a
                    tree no root bounds.
    generic         two ports deriving from one generic requirement: collapsed,
                    each one line '(+)' with its generic, its override and
                    its own requirement below; '+port' the matrix, members x
                    ports, '*' an override; an id inside the generic
                    requirement expanded, the override with its promise; an
                    unknown generic refused.

NOTHING IS RUN. The fixture's verdicts are written by the bookkeeper,
so the page measures the reading of 'GOOD/book.csv' and nothing about
the machine.
______________________________________________________________________________
"""
import os
import re
import sys
import shutil
import subprocess
import tempfile
import zipfile
from   xml.dom import minidom

import config                                                       # noqa: F401

from hwut.engine.bookkeeper.api import Bookkeeper
from hwurq.faces import report as features
from hwurq._face import record_check
from   config import HwutRunner


def banner(label):
    """RETURN: None. Section heading."""
    print()
    print("--- %s ---" % label)


def _write(root, path, text):
    """RETURN: None. Writes 'text' to 'root/path', directories made."""
    full = os.path.join(root, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as handle:
        handle.write(text)


def _test(root, path, body):
    """RETURN: None. Writes a shell test at 'root/path' whose block
    holds the lines of 'body'."""
    _write(root, path, "#! /bin/sh\n# @hwut {\n%s\n# }\necho x\n"
           % "\n".join("#     " + line for line in body))
    os.chmod(os.path.join(root, path), 0o755)


#  THE REQUIREMENTS OF THE FIXTURE: a tree mirroring the directories, a
#  detail, an external document and a key, one retired,
#  one root that is a requirement with neither children nor runs.
FEATURE_DB = {
    "REQUIREMENTS/engine/this.txt":        "Engine\nRuns tests and judges them.\n",
    "REQUIREMENTS/engine/compare/this.txt": "Compare\nDecides whether an output "
                                        "is equivalent to its nominal.\n",
    "REQUIREMENTS/engine/compare/core/this.txt": "Core\nPairs lines.\n",
    "REQUIREMENTS/engine/compare/core/line_pairing.txt":
        "Two streams are aligned line by line, see @pairing. #core\n",
    "REQUIREMENTS/engine/compare/core/missing_side.txt":
        "A line present on one side only is shown whole.\n"
        "[mark] it is marked\n",
    "REQUIREMENTS/engine/compare/core/untested.txt": "Nobody tests it.\n",
    "REQUIREMENTS/engine/compare/whole_page.txt": "A whole page is judged.\n",
    "REQUIREMENTS/engine/compare/never_run.txt": "Linked, and not in the "
                                             "book.\n",
    "REQUIREMENTS/engine/plain.txt":       "Plain\n",
    "REQUIREMENTS/DOCUMENTS.conf":
        'documents {\n    pairing { title = "Pairing notes"  '
        'where = "https://example.org/pairing" }\n}\n',
    "RETIRED_REQUIREMENTS/old_pairing.txt": "Gone: nobody pairs that way.\n",
}


def fixture(root):
    """RETURN: None. A tree of four TEST directories, one whose runs link
    nothing, the requirement tree at the top, and the verdicts of their
    runs."""
    _write(root, "HWUT_ROOT/setup.conf",
          "hwut {\n    get_data { revision:             \"fixture\"\n"
          "               local_changes_detect: \"\"\n"
          "               local_changes_hint:   \"commit\" }\n"
          "    language-setup { shell { extensions:  [\".sh\"]\n"
          "                             interpreter: \"$( sh )\" } }\n}\n")
    for path, text in FEATURE_DB.items():
        _write(root, "HWUT_ROOT/" + path, text)
    _write(root, "engine/compare/core/README.txt", "Pairing.\n")
    _write(root, "engine/compare/hwut.conf",
           'hwut {\n    requirements { names: { c: "engine.compare" } }\n}\n')
    _test(root, "engine/compare/core/TEST/test-pair.sh",
          ['title:    "Pairing"',
           'requirements: ["$c.core.line_pairing"]',
           'choices {', '    plain { }',
           '    gap   { requirements: ["$c.core.line_pairing", '
           '"$c.core.missing_side", "$c.core.missing_side:mark"] }',
           '    odd   { requirements: [] }', '}'])
    _test(root, "engine/compare/core/TEST/test-stray.sh",
          ['title:    "Stray"',
           'requirements: ["engine.compare.core.line_pairng", "old_pairing", '
           '"+port.send", "$x.core"]'])
    _test(root, "engine/compare/TEST/test-pages.sh",
          ['title:    "Pages"',
           'doc:      """',
           '    Judges whole pages, a small one and a large one.',
           '',
           '      "large" holds a thousand lines.',
           '    """',
           'requirements: ["engine.compare.whole_page"]',
           'choices: ["small", "large"]'])
    _test(root, "engine/compare/TEST/test-fresh.sh",
          ['title:    "Fresh"', 'requirements: ["engine.compare.never_run"]'])
    _test(root, "engine/plain/TEST/test-plain.sh", ['title: "Plain"'])

    core = Bookkeeper(os.path.join(root, "engine/compare/core/TEST"))
    core.note_accept("test-pair.sh", "plain")
    core.note_accept("test-pair.sh", "gap", equivalent_f=False)
    page = Bookkeeper(os.path.join(root, "engine/compare/TEST"))
    page.note_accept("test-pages.sh", "small")
    page.note_accept("test-pages.sh", "large")


def _in_tree(build, function):
    """RETURN: None. Calls 'function()' with the cwd at the root of a
    fresh tree that 'build(root)' filled; removes the tree afterwards."""
    ground = tempfile.mkdtemp(prefix="hwurq-test-")
    root   = os.path.join(ground, "tree")
    here   = os.getcwd()
    #  NO REPOSITORY ABOVE: hwut's TMP may stand inside one, and git would
    #  find it -- the tree is under git only where the page makes it so.
    os.environ["GIT_CEILING_DIRECTORIES"] = ground
    try:
        os.makedirs(root)
        build(root)
        os.chdir(root)
        function()
    finally:
        os.chdir(here)
        shutil.rmtree(ground, ignore_errors=True)


def _page(argv):
    """RETURN: None. Prints the face's page for 'argv', and its
    status."""
    status = features.main(argv, write=lambda text: print("    %s" % text))
    print("status: %s" % status.name)


def run_tree():
    """RETURN: None. The page of the whole tree, and its record."""
    def body():
        banner("hwurq.report")
        _page([])
        banner("the same tree, as a record")
        result = features.do(features.Request("."))
        print("    counts: %s" % ", ".join("%s=%i" % pair
                                         for pair in result.count_tuple))
        print("    not plain: %s" % (record_check(result) or "nothing"))
        banner("--directory=engine/compare: paths from there")
        _page(["--directory=engine/compare"])
    _in_tree(fixture, body)


def run_cut():
    """RETURN: None. The page cut by bare ids."""
    def body():
        for argv in (["engine.compare.core"], ["engine.compare.whole_page"],
                     ["engine.compare.core.line_pairing",
                      "engine.compare.whole_page"],
                     ["engine.compare.core.**"],
                     ["engine.compare.core.line_pairng"], ["old_pairing"],
                     ["--matrix"],
                     ["engine.compare.core", "--test-to-requirement"]):
            banner("hwurq.report %s" % " ".join(argv))
            _page(argv)
    _in_tree(fixture, body)


def run_test_directory():
    """RETURN: None. The page asked inside one TEST directory."""
    def body():
        os.chdir("engine/compare/core/TEST")
        banner("called inside engine/compare/core/TEST")
        _page([])
    _in_tree(fixture, body)


def run_feature_to_test():
    """RETURN: None. The runs per requirement."""
    def body():
        banner("hwurq.report --requirement-to-test")
        _page(["--requirement-to-test"])
        banner("beside '--test-to-requirement': one view at a time")
        _page(["--requirement-to-test", "--test-to-requirement"])
    _in_tree(fixture, body)


GENERIC_DB = {
    "REQUIREMENTS/GENERIC_REQUIREMENTS/port/this.txt":    "What every port does.\n",
    "REQUIREMENTS/GENERIC_REQUIREMENTS/port/receive.txt": "A frame is received.\n",
    "REQUIREMENTS/GENERIC_REQUIREMENTS/port/send.txt":    "A frame is sent.\n",
    "REQUIREMENTS/gateway/this.txt":                  "The gateway.\n",
    "REQUIREMENTS/gateway/can/this-is-port.txt":      "The CAN port.\n",
    "REQUIREMENTS/gateway/most/this-is-port.txt":     "The MOST port.\n",
    "REQUIREMENTS/gateway/most/receive-in-this.txt":  "A MOST frame is received "
                                                  "in its slot.\n",
    "REQUIREMENTS/gateway/most/ring.txt":             "The ring closes.\n",
}


def generic_fixture(root):
    """RETURN: None. Two ports deriving from '+port', their tests and
    verdicts."""
    _write(root, "HWUT_ROOT/setup.conf",
          "hwut {\n    get_data { revision:             \"fixture\"\n"
          "               local_changes_detect: \"\"\n"
          "               local_changes_hint:   \"commit\" }\n"
          "    language-setup { shell { extensions:  [\".sh\"]\n"
          "                             interpreter: \"$( sh )\" } }\n}\n")
    for path, text in GENERIC_DB.items():
        _write(root, "HWUT_ROOT/" + path, text)
    for port in ("can", "most"):
        _write(root, "%s/hwut.conf" % port,
               'hwut {\n    requirements { names: { p: "gateway.%s" } }\n}\n'
               % port)
        _test(root, "%s/TEST/test-io.sh" % port,
              ['title:    "IO"', 'choices {',
               '    rx { requirements: ["$p.receive"] }',
               '    tx { requirements: ["$p.send"] }', '}'])
        book = Bookkeeper(os.path.join(root, "%s/TEST" % port))
        book.note_accept("test-io.sh", "rx")
        book.note_accept("test-io.sh", "tx", equivalent_f=port == "can")


def run_generic():
    """RETURN: None. A generic requirement, collapsed, as a matrix, expanded."""
    def body():
        for argv in ([], ["+port"], ["gateway.most.receive"],
                     ["gateway.most"], ["+nope"], ["+port", "gateway"]):
            banner("hwurq.report %s" % " ".join(argv))
            _page(argv)
    _in_tree(generic_fixture, body)


#  WHAT EACH MEASURED RUN EXECUTED: (directory, test, choice,
#  {source as the run names it: covered ranges}). 'test-pages.sh large'
#  and 'test-fresh.sh' are linked and NOT measured.
CORE_TEST = "engine/compare/core/TEST"
PAGE_TEST = "engine/compare/TEST"
MEASURED  = (
    (CORE_TEST, "test-pair.sh",  "plain", {"../pair.c": ((1, 5),),
                                           "helper.c":  ((1, 4),)}),
    (CORE_TEST, "test-pair.sh",  "gap",   {"../pair.c": ((1, 5), (10, 14))}),
    (CORE_TEST, "test-pair.sh",  "odd",   {"../pair.c": ((1, 3), (20, 22))}),
    (CORE_TEST, "test-stray.sh", None,    {"../pair.c": ((1, 3),)}),
    (PAGE_TEST, "test-pages.sh", "small", {"../page.c":      ((1, 8),),
                                           "../core/pair.c": ((1, 3),)}),
)


def _sheet_shown(content, name):
    """RETURN: None. Prints one sheet of a spreadsheet's 'content.xml':
    a row per line, cells between '|', a link as 'text -> target'."""
    for table in content.getElementsByTagName("table:table"):
        if table.getAttribute("table:name") != name: continue
        print("    [%s]" % name)
        for row in table.getElementsByTagName("table:table-row"):
            cell_list = []
            for cell in row.getElementsByTagName("table:table-cell"):
                piece_list = []
                for paragraph in cell.getElementsByTagName("text:p"):
                    text = "".join(node.data for node
                                   in _text_nodes(paragraph))
                    link = paragraph.getElementsByTagName("text:a")
                    if link:
                        text += " -> %s" % link[0].getAttribute("xlink:href")
                    piece_list.append(text)
                cell_list.append(" / ".join(piece_list))
            print("    %s" % " | ".join(cell_list))


def _text_nodes(node):
    """RETURN: list, every text node below 'node', document order."""
    found = []
    for child in node.childNodes:
        if child.nodeType == child.TEXT_NODE: found.append(child)
        else:                                 found += _text_nodes(child)
    return found


def run_document():
    """RETURN: None. The requirement document, as a page and as a
    spreadsheet."""
    def body():
        banner("--html=requirements.html --ods=requirements.ods")
        _page(["--html=requirements.html", "--ods=requirements.ods"])
        with open("requirements.html", encoding="utf-8") as handle:
            page = handle.read()
        banner("the page: tabs, and the rows of each")
        print("    %s" % re.search(r"<nav>.*?</nav>", page).group(0))
        print("    %s" % re.search(r'<p class="count">.*?</p>',
                                   page).group(0))
        section = re.search(r'<section id="tree">(.*?)</section>',
                            page, re.S).group(1)
        print("    [tree]")
        for line in section.split("\n")[1:]:
            if line.startswith('<div id="tree-bar"'):
                print("    controls: %s" % ", ".join(
                    re.findall(r'id="(tree-[a-z]+)"', line)
                    + re.findall(r'class="tree-state" value="([\w-]+)"', line)))
                continue
            if line: print("    %s" % line)
        for name in ("matrix", "requirements", "tests"):
            section = re.search(r'<section id="%s">(.*?)</section>' % name,
                                page, re.S).group(1)
            print("    [%s] %s" % (name, " | ".join(
                re.findall(r"<th>(.*?)</th>", section))))
            for row in re.findall(r"<tr id=.*?</tr>", section, re.S):
                print("    %s" % row.replace("\n", "\\n"))
        banner("the spreadsheet: three sheets, cell by cell")
        with zipfile.ZipFile("requirements.ods") as archive:
            print("    %s; mimetype: %s"
                  % (", ".join(archive.namelist()),
                     archive.read("mimetype").decode()))
            content = minidom.parseString(archive.read("content.xml"))
        for name in ("Matrix", "Tree", "Requirements", "Tests"):
            _sheet_shown(content, name)
        print("    row groups in 'Tree': %i"
              % len(content.getElementsByTagName("table:table-row-group")))
        banner("written twice: the same bytes")
        before = [open(name, "rb").read()
                  for name in ("requirements.html", "requirements.ods")]
        features.main(["--html=requirements.html", "--ods=requirements.ods"],
                      write=lambda text: None)
        after  = [open(name, "rb").read()
                  for name in ("requirements.html", "requirements.ods")]
        print("    page: %s   spreadsheet: %s"
              % tuple("same" if a == b else "DIFFERS"
                      for a, b in zip(before, after)))
        banner("inside a TEST directory; a file that cannot be written")
        os.chdir("engine/compare/TEST")
        _page(["--html=own.html"])
        _page(["--html=no/such/directory/x.html"])
        banner("'--html=' names no file")
        _page(["--html="])
    _in_tree(fixture, body)


def run_outside():
    """RETURN: None. A tree with tests and an empty REQUIREMENTS/."""
    def build(root):
        _write(root, "HWUT_ROOT/setup.conf",
          "hwut {\n    get_data { revision:             \"fixture\"\n"
          "               local_changes_detect: \"\"\n"
          "               local_changes_hint:   \"commit\" }\n"
          "    language-setup { shell { extensions:  [\".sh\"]\n"
          "                             interpreter: \"$( sh )\" } }\n}\n")
        os.makedirs(os.path.join(root, "HWUT_ROOT/REQUIREMENTS"))
        _test(root, "a/TEST/test-a.sh", ['title: "A"'])
        _test(root, "a/b/TEST/test-b.sh",
              ['title: "B"', 'requirements: ["wanted"]'])
    def body():
        banner("an empty REQUIREMENTS/: the links stand outside")
        _page([])
        banner("a file of the past beside them: named")
        _write(".", "a/b/TEST/hwut-features.conf",
               'requirements {\n    childs { wanted { } }\n}\n')
        _page([])
    _in_tree(build, body)


def run_empty():
    """RETURN: None. A tree that holds no TEST directory."""
    def build(root):
        _write(root, "HWUT_ROOT/setup.conf",
          "hwut {\n    get_data { revision:             \"fixture\"\n"
          "               local_changes_detect: \"\"\n"
          "               local_changes_hint:   \"commit\" }\n"
          "    language-setup { shell { extensions:  [\".sh\"]\n"
          "                             interpreter: \"$( sh )\" } }\n}\n")
        _write(root, "HWUT_ROOT/REQUIREMENTS/a.txt", "A.\n")
    def body():
        banner("no TEST directory below")
        _page([])
    _in_tree(build, body)


def run_refused():
    """RETURN: None. What the face does not take."""
    def body():
        banner("a directory that does not stand")
        _page(["--directory=nowhere"])
        banner("an unknown word")
        _page(["--verbose"])
        banner("'--test-to-requirement' is hwut's; '--code' is gone")
        _page(["--test-to-requirement"])
        _page(["--code"])
        banner("the forest of before at the top")
        _write(".", "HWUT_ROOT/feature-forest.csv", "a : b\n")
        status = features.main([], write=lambda text: print(
            "    %s" % text.replace(os.getcwd(), "<tree>")))
        print("status: %s" % status.name)
        os.remove("HWUT_ROOT/feature-forest.csv")
        banner("a tree that states faults")
        _write(".", "HWUT_ROOT/REQUIREMENTS/engine/bad-name.txt", "\n")
        _write(".", "HWUT_ROOT/REQUIREMENTS/engine/this-is-nope.txt", "\n")
        _page([])
        banner("no REQUIREMENTS/ at the top")
        shutil.rmtree("HWUT_ROOT/REQUIREMENTS")
        status = features.main([], write=lambda text: print(
            "    %s" % text.replace(os.getcwd(), "<tree>")))
        print("status: %s" % status.name)
    _in_tree(fixture, body)
    def rootless(root):
        _test(root, "a/TEST/test-a.sh", ['title: "A"'])
    def unbounded():
        banner("a tree no 'HWUT_ROOT/setup.conf' bounds")
        status = features.main([], write=lambda text: print(
            "    %s" % text.replace(os.getcwd(), "<tree>")))
        print("status: %s" % status.name)
    _in_tree(rootless, unbounded)


AXES = ('requirement_attributes {\n'
        '    review   { values = ["open", "reviewed", "approved"]'
        '  default = "open" }\n'
        '    progress { number = { start = 0  end = 100 }  default = 0 }\n'
        '}\n')


def run_counts():
    """RETURN: None. What a closed aggregate shows, three ways."""
    def build(root):
        generic_fixture(root)
        _write(root, "HWUT_ROOT/REQUIREMENTS/ATTRIBUTES.conf", AXES)
        _write(root, "HWUT_ROOT/REQUIREMENTS/MATRIX.csv",
               "requirement ; review\ngateway.can.receive ; approved\n"
               "gateway.most.receive ; approved\n"
               "gateway.most.ring ; reviewed\n")

    def body():
        for argv in ([], ["--strict"], ["--count", "review==approved"],
                     ["--count=implemented AND NOT ok"],
                     ["**[review==approved]"], ["gateway.*[fail]"],
                     ["**[review==reviewed AND ok]"],
                     ["--count", "review>open"]):
            banner("hwurq.report %s" % " ".join(argv))
            _page(argv)
    _in_tree(build, body)


def _git(root, *argument_tuple, stamp=None):
    """RETURN: None. git in 'root', the dates fixed where 'stamp'."""
    environment = dict(os.environ, GIT_AUTHOR_NAME="hwut",
                       GIT_AUTHOR_EMAIL="h@w", GIT_COMMITTER_NAME="hwut",
                       GIT_COMMITTER_EMAIL="h@w")
    if stamp:
        environment.update(GIT_AUTHOR_DATE=stamp, GIT_COMMITTER_DATE=stamp)
    subprocess.run(["git", "-C", root] + list(argument_tuple),
                   check=True, capture_output=True, env=environment)


def run_declared():
    """RETURN: None. Declared values; 'text changed since' by git."""
    def build(root):
        fixture(root)
        _write(root, "HWUT_ROOT/REQUIREMENTS/ATTRIBUTES.conf", AXES)
        _write(root, "HWUT_ROOT/REQUIREMENTS/MATRIX.csv",
               "requirement ; review ; progress\n"
               "engine.compare.core.line_pairing ; approved ; 60\n"
               "engine.compare.whole_page ; reviewed ;\n")

    def body():
        banner("no git: one NOTE")
        _page(["engine.compare.core"])
        _git(".", "init", "-q", ".")
        #  BOOK D-95 (2026-11-30): under git, MATRIX.csv and ATTRIBUTES.conf
        #  not committed yet. MEASURED before: "not under git".
        _git(".", "add", "-A", "--", ".", ":!HWUT_ROOT/REQUIREMENTS/MATRIX.csv",
             ":!HWUT_ROOT/REQUIREMENTS/ATTRIBUTES.conf")
        _git(".", "commit", "-qm", "zero", stamp="2025-12-31T10:00:00 +0000")
        banner("under git, MATRIX.csv not committed: no NOTE, nothing changed since")
        _page(["engine.compare.core"])
        _git(".", "add", "-A")
        _git(".", "commit", "-qm", "one", stamp="2026-01-01T10:00:00 +0000")
        _write(".", "HWUT_ROOT/REQUIREMENTS/engine/compare/core/line_pairing.txt",
               "Two streams are aligned line by line, see @pairing; "
               "blank lines too. #core\n")
        _git(".", "commit", "-qam", "two", stamp="2026-01-02T10:00:00 +0000")
        banner("the text changed after its row")
        _page(["engine.compare.core", "engine.compare.whole_page"])
        _write(".", "HWUT_ROOT/REQUIREMENTS/engine/compare/whole_page.txt",
               "A whole page is judged, at once.\n")
        banner("a text changed and not committed")
        _page(["engine.compare.whole_page"])
    _in_tree(build, body)


def run_json():
    """RETURN: None. The JSON, twice."""
    def build(root):
        fixture(root)
        _write(root, "HWUT_ROOT/REQUIREMENTS/ATTRIBUTES.conf", AXES)
        _write(root, "HWUT_ROOT/REQUIREMENTS/MATRIX.csv",
               "requirement ; review\nengine.compare.whole_page ; approved\n")

    def body():
        import json
        _page(["--json=a.json"])
        _page(["--json=b.json"])
        with open("a.json", "rb") as one, open("b.json", "rb") as two:
            print("same bytes: %s" % (one.read() == two.read()))
        with open("a.json", encoding="utf-8") as handle:
            document = json.load(handle)
        print("keys: %s" % ", ".join(document))
        print("axes: %s" % document["axes"])
        for feature in document["requirements"]:
            if feature["id"] in ("engine.compare.whole_page",
                                 "engine.compare.core.missing_side:mark",
                                 "old_pairing"):
                print(json.dumps(feature, sort_keys=True))
        print("outside: %s" % [each["link"] for each in document["outside"]])
    _in_tree(build, body)


def run_width():
    """RETURN: None. The matrix of a generic requirement fits the page."""
    def build(root):
        _write(root, "HWUT_ROOT/setup.conf",
          "hwut {\n    get_data { revision:             \"fixture\"\n"
          "               local_changes_detect: \"\"\n"
          "               local_changes_hint:   \"commit\" }\n"
          "    language-setup { shell { extensions:  [\".sh\"]\n"
          "                             interpreter: \"$( sh )\" } }\n}\n")
        _write(root, "HWUT_ROOT/REQUIREMENTS/GENERIC_REQUIREMENTS/port/this.txt",
               "A port.\n")
        for member in ("receive", "send", "errors"):
            _write(root, "HWUT_ROOT/REQUIREMENTS/GENERIC_REQUIREMENTS/port/%s.txt"
                   % member, "%s.\n" % member.title())
        for n in range(11):
            name = "port_%02i" % n
            _write(root, "HWUT_ROOT/REQUIREMENTS/bus/%s/this-is-port.txt" % name,
                   "Port %i.\n" % n)
            _test(root, "bus/%s/TEST/test-io.sh" % name,
                  ['requirements: ["bus.%s.receive"]' % name])
        _write(root, "HWUT_ROOT/REQUIREMENTS/bus/this.txt", "The bus.\n")

    def body():
        for columns, argv in (("72", ["+port"]), ("200", ["+port"]),
                              ("72", ["+port", "--columns",
                                      "bus.port_1*"]),
                              ("72", ["+port", "--columns", "bus.port_0?"])):
            os.environ["COLUMNS"] = columns
            banner("COLUMNS=%s hwurq.report %s"
                   % (columns, " ".join(argv)))
            _page(argv)
        del os.environ["COLUMNS"]
    _in_tree(build, body)


if __name__ == "__main__":
    HwutRunner(
        argv       = sys.argv,
        title      = "hwurq.report",
        choice_map = {
            "tree":            run_tree,
            "test_directory":  run_test_directory,
            "feature_to_test": run_feature_to_test,
            "generic":         run_generic,
            "document":       run_document,
            "outside":        run_outside,
            "empty":          run_empty,
            "refused":        run_refused,
            "cut":            run_cut,
            "counts":         run_counts,
            "declared":       run_declared,
            "json":           run_json,
            "width":          run_width,
        },
    ).run()
