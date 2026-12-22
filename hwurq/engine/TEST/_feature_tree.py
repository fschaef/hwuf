"""SPDX-License: MIT; Project HWURQ; (C) Frank-Rene Schaefer
______________________________________________________________________________

PURPOSE: A SCRATCH TREE OF REQUIREMENTS for the pages of the requirement view and
         the detector: 'HWUT_ROOT/REQUIREMENTS/' as given, tests linking ids,
         the book verdicts written by the bookkeeper. Not a test
         application ('hwut-info.dat' says so).

    tree(file_db, test_db=None, verdict_db=None)  -> root
    removed()                                   every tree made, gone
______________________________________________________________________________
"""
import os
import shutil
import tempfile

_ROOT_LIST = []


def write(root, path, text):
    """RETURN: None. Writes 'text' to 'root/path', directories made."""
    full = os.path.join(root, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as handle:
        handle.write(text)


def test(root, path, body):
    """RETURN: None. A shell test at 'root/path' whose block holds the
    lines of 'body'."""
    write(root, path, "#! /bin/sh\n# @hwut {\n%s\n# }\necho x\n"
          % "\n".join("#     " + line for line in body))
    os.chmod(os.path.join(root, path), 0o755)


def tree(file_db=None, test_db=None, verdict_db=None):
    """
    RETURN: str, the root of a new scratch tree: 'HWUT_ROOT/setup.conf', the
            files of 'file_db' (path below 'HWUT_ROOT/' -> text; a path
            ending in '/' an empty directory), the tests of 'test_db' (path
            -> lines of its block), and the verdicts of 'verdict_db' ((TEST
            directory, test, choice) -> True pass, False fail, None
            aspirant) written by the book.
    """
    from hwut.engine.bookkeeper.api import Bookkeeper
    root = tempfile.mkdtemp(prefix="hwurq-test-", dir="/tmp")
    _ROOT_LIST.append(root)
    write(root, "HWUT_ROOT/setup.conf",
          "hwut {\n    get_data { revision:             \"fixture\"\n"
          "               local_changes_detect: \"\"\n"
          "               local_changes_hint:   \"commit\" }\n"
          "    language-setup { shell { extensions:  [\".sh\"]\n"
          "                             interpreter: \"$( sh )\" } }\n}\n")
    for path, text in sorted((file_db or {}).items()):
        if path.endswith("/"):
            os.makedirs(os.path.join(root, "HWUT_ROOT", path), exist_ok=True)
        else:
            write(root, "HWUT_ROOT/" + path, text)
    for path, body in (test_db or {}).items():
        test(root, path, body)
    for (directory, name, choice), verdict in (verdict_db or {}).items():
        book = Bookkeeper(os.path.join(root, directory))
        if verdict is None:
            book.note_accept(name, choice, aspirant_f=True)
        else:
            book.note_accept(name, choice, equivalent_f=verdict)
    return root


def masked(text):
    """RETURN: str, 'text' with every scratch root written '<root>'."""
    for root in _ROOT_LIST:
        text = text.replace(os.path.realpath(root), "<root>") \
                   .replace(root, "<root>")
    return text


def removed():
    """RETURN: None. Every tree made here, gone."""
    for root in _ROOT_LIST:
        shutil.rmtree(root, ignore_errors=True)
    del _ROOT_LIST[:]


#  THE GATEWAY: a root with an aggregate below it, a directory without
#  description ('buses'), a requirement nobody links ('encode'), a root
#  singleton ('lonely'), a retired requirement ('old').
FEATURE_DB = {
    "REQUIREMENTS/gateway/this.txt":             "The gateway forwards what "
                                             "reaches it.\n",
    "REQUIREMENTS/gateway/forwarding/this.txt":  "Frames reach their "
                                             "destination.\n",
    "REQUIREMENTS/gateway/forwarding/fwd.txt":   "A frame is forwarded.\n",
    "REQUIREMENTS/gateway/forwarding/keeporder.txt": "Order is kept per "
                                                 "sender.\n",
    "REQUIREMENTS/gateway/buses/decode.txt":     "A frame is decoded.\n",
    "REQUIREMENTS/gateway/buses/encode.txt":     "A frame is encoded.\n",
    "REQUIREMENTS/lonely.txt":                   "A promise nobody links.\n",
    "RETIRED_REQUIREMENTS/old.txt":              "What was once claimed.\n",
}

TEST_DB = {
    "gw/TEST/test-fwd.sh":    ['requirements: ["gateway.forwarding.fwd"]',
                               'choices: ["one", "two"]'],
    "gw/TEST/test-order.sh":  ['requirements: ["gateway.forwarding.keeporder", '
                               '"gateway.forwarding"]'],
    "gw/TEST/test-plain.sh":  ['choices: ["x"]'],
    "bus/TEST/test-bus.sh":   ['requirements: ["gateway.buses.decode", '
                               '"lonely"]'],
    "bus/TEST/test-typo.sh":  ['requirements: ["gateway.buses.decod", "old", '
                               '"+show.greet", "$p.fwd"]'],
}

VERDICT_DB = {
    ("gw/TEST", "test-fwd.sh", "one"):   True,
    ("gw/TEST", "test-fwd.sh", "two"):   False,
    ("gw/TEST", "test-order.sh", None):  True,
    ("bus/TEST", "test-bus.sh", None):   True,
}


def gateway(reqif_db=None):
    """RETURN: str, the root of the gateway tree: the requirements and the
    tests above; 'reqif_db' (requirement id -> ReqIF id) written as
    'HWUT_ROOT/requirement_db.csv' before the view writes it -- the ids it
    carries are kept, the rest numbered after them."""
    file_db = dict(FEATURE_DB)
    if reqif_db:
        top = max(int(each.split("-")[-1]) for each in reqif_db.values())
        file_db["requirement_db.csv"] = (
            "# hwurq: written from HWUT_ROOT/REQUIREMENTS/ -- next ReqIF id: "
            "REQ-%04i\nreqif_id ; (requirement)\n" % (top + 1)
            + "".join("%s ; %s\n" % (reqif, feature) for feature, reqif
                      in sorted(reqif_db.items(), key=lambda p: p[1])))
    return tree(file_db, TEST_DB, VERDICT_DB)
