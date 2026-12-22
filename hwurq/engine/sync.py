"""SPDX-License: MIT; Project HWURQ; (C) Frank-Rene Schaefer
______________________________________________________________________________

PURPOSE: 'requirement_db.csv' WRITTEN FROM THE TREE -- the projection hwut
         reads (spec/47 1.2, 4.3; ruled 2026-11-30: the ReqIF id first and
         obligatory, the requirement id beside it).

    projection_text(tree, old_text, rename_db)  -> str
    synced(tree, rename_db)                     -> str | None

    # hwurq: written from HWUT_ROOT/REQUIREMENTS/ -- next ReqIF id: HWUT-2257
    reqif_id ; (requirement)
    HWUT-0001 ; adm
    HWUT-0002 ; adm.bundle_chmod_script

ONE ROW PER IMPLEMENTATION ID of the tree -- instances, details,
singletons; never a definition, never a retired requirement (s47-1).

A REQUIREMENT KEEPS ITS ReqIF ID: the number the file gave it stays, through a
rename too ('rename_db', old id -> new id, carries it). A new requirement gets
the NEXT number, which the first line keeps, so a number once given is
never given again -- not after its requirement retired either. The prefix and
width are the file's own ('HWUT-0001'); 'REQ-0001' where it states none.
A ReqIF IDENTIFIER is an XML NCName: it begins with a letter.

A row with a ReqIF id and no requirement id -- from a requirements tool -- is
kept as it stands. A projection that would not change is not written (no
empty commit).
______________________________________________________________________________
"""
import os
import re

HEADER_TEXT  = "reqif_id ; (requirement)"
NEXT_LINE    = "# hwurq: written from HWUT_ROOT/REQUIREMENTS/ -- next ReqIF id: %s"
_NEXT_RE     = re.compile(r"next ReqIF id:\s*(\S+)")
_NUMBERED_RE = re.compile(r"(.*?)(\d+)\Z")
DEFAULT_PREFIX, DEFAULT_WIDTH = "REQ-", 4


def _rows_of(text):
    """RETURN: [0] list of (reqif, requirement), the rows of a requirement_db.csv
               text (a faulty or foreign line skipped)
               [1] str, what its first line names as the next ReqIF id;
               None where it names none."""
    row_list, next_id, header_f = [], None, False
    for line in (text or "").splitlines():
        if line.lstrip().startswith("#"):
            found = _NEXT_RE.search(line)
            if found: next_id = found.group(1)
            continue
        if ";" not in line: continue
        cell_list = [each.strip() for each in line.split(";")]
        if not header_f:
            header_f = True
            continue
        if len(cell_list) == 2 and cell_list[0]:
            row_list.append(tuple(cell_list))
    return row_list, next_id


def _numbering(row_list, next_id):
    """RETURN: (prefix, width, next number) of the ReqIF ids hwurq gives:
    the first line's next id where it names one; else the prefix of the
    numbered ids the file holds, one past their highest; else 'REQ-',
    4 digits, 1."""
    if next_id:
        found = _NUMBERED_RE.match(next_id)
        if found and found.group(1):
            return found.group(1), len(found.group(2)), int(found.group(2))
    count_db, high_db = {}, {}
    for reqif, _ in row_list:
        found = _NUMBERED_RE.match(reqif)
        if not found or not found.group(1): continue
        key = (found.group(1), len(found.group(2)))
        count_db[key] = count_db.get(key, 0) + 1
        high_db[key]  = max(high_db.get(key, 0), int(found.group(2)))
    if not count_db:
        return DEFAULT_PREFIX, DEFAULT_WIDTH, 1
    key = max(count_db, key=lambda each: (count_db[each], each))
    return key[0], key[1], high_db[key] + 1


def projection_text(tree, old_text=None, rename_db=None):
    """
    RETURN: str, the requirement_db.csv of 'tree' (tree.CTree): every
            implementation id with its ReqIF id -- the one 'old_text' gave
            it (under its old name where 'rename_db' maps old -> new), a
            new number else -- the rows without requirement id of 'old_text'
            kept, sorted by ReqIF id; the first line naming the next id.
    """
    row_list, next_id = _rows_of(old_text)
    prefix, width, number = _numbering(row_list, next_id)
    reqif_db = {}
    for reqif, feature in row_list:
        if feature: reqif_db[(rename_db or {}).get(feature, feature)] = reqif
    kept = [(reqif, "") for reqif, feature in row_list if not feature]
    used = {reqif for reqif, _ in row_list}
    for feature in sorted(tree.entry_db):
        if feature in reqif_db: continue
        while True:
            candidate = "%s%0*d" % (prefix, width, number)
            number += 1
            if candidate not in used: break
        used.add(candidate)
        reqif_db[feature] = candidate
    row_list = sorted(kept + [(reqif_db[feature], feature)
                              for feature in tree.entry_db])
    return "\n".join([NEXT_LINE % ("%s%0*d" % (prefix, width, number)),
                      HEADER_TEXT]
                     + ["%s ; %s" % each for each in row_list]) + "\n"


def synced(tree, rename_db=None, path=None):
    """
    RETURN: str, the path of requirement_db.csv where it was written anew --
            the tree moved since it was written; None where it stood as
            the tree projects it. 'path' the file, else the one hwut
            names ('hwut.config.show --get requirements.source').

    Raises bridge.HwutRefused where hwut cannot name the file.
    """
    if path is None:
        from .bridge import source_of
        path = source_of(os.path.dirname(tree.top))
    try:
        with open(path, encoding="utf-8") as handle:
            old_text = handle.read()
    except OSError:
        old_text = None
    text = projection_text(tree, old_text, rename_db)
    if text == old_text: return None
    os.makedirs(os.path.dirname(path), exist_ok=True)
    temporary = path + ".tmp-%d" % os.getpid()
    with open(temporary, "w", encoding="utf-8") as handle:
        handle.write(text)
    os.replace(temporary, path)
    return path


def source_standing(tree):
    """
    RETURN: str, the path of requirement_db.csv, written from 'tree' first
            where no file stands yet -- nothing links a row then, so
            nothing can vanish; hwut reads links only beside a file.

    Raises bridge.HwutRefused where hwut cannot name the file.
    """
    from .bridge import source_of
    path = source_of(os.path.dirname(tree.top))
    if not os.path.isfile(path):
        synced(tree, path=path)
    return path
