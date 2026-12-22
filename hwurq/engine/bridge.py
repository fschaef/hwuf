"""SPDX-License: MIT; Project HWURQ; (C) Frank-Rene Schaefer
______________________________________________________________________________

PURPOSE: hwut, AS hwurq SEES IT -- through its faces only, never its
         modules (intend/47 S-ax; spec/47 4.4). Every call is a
         subprocess of a face found on PATH, or in '$HWUT_BIN'.

    source_of(root)            hwut.config.show --get requirements.source
    links_of(root)             hwut.requirements.report --format json   (format 2)
    links_renamed(root, pairs) hwut.requirements.rename --list
    run_list_text(...)         a wishlist 'hwut.run --wishlist' reads

THE JSON IS VERSIONED: "format" is checked, and one this hwurq does not
know is refused naming both (spec/47 4.4).
______________________________________________________________________________
"""
import json
import os
import shutil
import subprocess
import tempfile
from   dataclasses import dataclass

#  THE FORMATS OF 'hwut.requirements.report --format json' THIS hwurq READS.
JSON_FORMAT_SET = frozenset((2,))

#  WHAT hwut IS ASKED FOR, AT LEAST: the version that carries spec/47.
HWUT_REQUIRED = "hwut 2.0 with the machine contract ('hwut.requirements.report --format json', " \
                "\"format\": 2)"


EXIT_EMPTY = 3                     # hwut's E-1: nothing to work on


class HwutRefused(Exception):
    """hwut cannot be asked: no face found, a face refused, or it answers
    in a form this hwurq does not read. The text says which."""


class HwutEmpty(HwutRefused):
    """hwut found nothing to report: no TEST directory (its status 3)."""


@dataclass(frozen=True)
class CRun:
    """One test run that links a row: its TEST directory from the root
    ('/' between), the test, the choice (None where none), its verdict as
    'GOOD/book.csv' says it ('PASS', 'FAIL', 'NO VERDICT', ...)."""
    path:    str
    test:    str
    choice:  str | None
    verdict: str


@dataclass(frozen=True)
class CLinks:
    """What hwut says of a project's links: per row of requirement_db.csv --
    ReqIF id -> (requirement id or '', state, verdict, runs) -- and the links
    that name no row: (run text, link, reason)."""
    row_db:        dict
    outside_tuple: tuple

    def run_db(self):
        """RETURN: dict, requirement id -> tuple of CRun, the runs that link
        each requirement id (by its requirement id or its ReqIF id) -- a row no
        run links is absent."""
        return {feature: run_tuple
                for _reqif, (feature, _s, _v, run_tuple) in self.row_db.items()
                if feature and run_tuple}


def face_path(face):
    """
    RETURN: str, the path of hwut's face 'face', if success: '$HWUT_BIN/
            <face>' where HWUT_BIN is set, else the one on PATH;
            raises HwutRefused, else.
    """
    directory = os.environ.get("HWUT_BIN")
    if directory:
        candidate = os.path.join(directory, face)
        if os.access(candidate, os.X_OK): return candidate
        raise HwutRefused("'%s' is not in HWUT_BIN='%s' => point HWUT_BIN "
                          "at hwut's 'bin/'" % (face, directory))
    found = shutil.which(face)
    if found is None:
        raise HwutRefused("hwurq works through hwut's faces and finds no "
                          "'%s' on PATH => install %s, or set HWUT_BIN"
                          % (face, HWUT_REQUIRED))
    return found


def called(face, argv, cwd):
    """RETURN: subprocess.CompletedProcess, hwut's face 'face' run with
    'argv' in 'cwd', its output captured as text. Raises HwutRefused
    where no face is found."""
    return subprocess.run([face_path(face)] + list(argv), cwd=cwd,
                          capture_output=True, text=True,
                          stdin=subprocess.DEVNULL)


def source_of(root):
    """
    RETURN: str, the ABSOLUTE path of the file of requirement ids governing the
            project at 'root', as hwut resolves it (spec/47 s47-4 (a)):
            'hwut.config.show --get requirements.source' -- if success;
            raises HwutRefused, else.
    """
    done = called("hwut.config.show", ["--get", "requirements.source",
                                       "--directory=" + root], root)
    text = done.stdout.strip()
    if done.returncode != 0 or not os.path.isabs(text):
        raise HwutRefused("'hwut.config.show --get requirements.source' "
                          "answers %s => %s" % (
                              (done.stdout + done.stderr).strip()
                              or "nothing", HWUT_REQUIRED))
    return text


def links_of(root):
    """
    RETURN: CLinks, the rows and links of the project at 'root', read from
            'hwut.requirements.report --format json' run at the root -- if success;
            raises HwutRefused, else: a face refused, a JSON it cannot be,
            a "format" this hwurq does not read.
    """
    with tempfile.TemporaryDirectory(prefix="hwurq-") as scratch:
        path = os.path.join(scratch, "requirements.json")
        #  hwut's machine contract (its intend/55 o-2): '--format json',
        #  into '--out=<file>'; '--json=<file>' is refused since.
        done = called("hwut.requirements.report",
                      ["--format", "json", "--out=" + path], root)
        if not os.path.isfile(path) and done.returncode == EXIT_EMPTY:
            raise HwutEmpty((done.stdout + done.stderr).strip())
        if not os.path.isfile(path):
            raise HwutRefused("'hwut.requirements.report --format json' wrote nothing "
                              "(exit %i): %s" % (done.returncode, (
                                  done.stdout + done.stderr).strip()))
        with open(path, encoding="utf-8") as handle:
            try:
                document = json.load(handle)
            except ValueError as error:
                raise HwutRefused("'hwut.requirements.report --format json' is no "
                                  "JSON (%s)" % error) from None
    found = document.get("format")
    if found not in JSON_FORMAT_SET:
        raise HwutRefused("'hwut.requirements.report --format json' speaks format %s; "
                          "this hwurq reads %s => install matching versions"
                          % (found, ", ".join(str(each) for each
                                              in sorted(JSON_FORMAT_SET))))
    row_db = {}
    for each in document.get("requirements", ()):
        run_tuple = tuple(CRun(run["directory"], run["test"], run["choice"],
                               run["verdict"])
                          for run in each.get("runs", ()))
        row_db[each["reqif_id"]] = (each.get("requirement") or "",
                                    each["state"], each["verdict"],
                                    run_tuple)
    outside = tuple((each["run"], each["link"], each["reason"])
                    for each in document.get("outside", ()))
    return CLinks(row_db, outside)


def links_renamed(root, pair_list, dry_run_f=False):
    """
    RETURN: [0] int, the exit status of 'hwut.requirements.rename --list'
            [1] list of str, what it said
            -- every link and 'names' entry of the project at 'root' that
            names an old id of 'pair_list' made to name the new one, all
            pairs at once (spec/47 2.4). 'requirement_db.csv' holds the new
            ids already. Raises HwutRefused where no face is found.
    """
    with tempfile.NamedTemporaryFile("w", suffix=".txt", prefix="hwurq-",
                                     delete=False, encoding="utf-8") as fh:
        for old, new in pair_list:
            fh.write("rename %s %s\n" % (_word(old), _word(new)))
        path = fh.name
    try:
        done = called("hwut.requirements.rename",
                      ["--list", path] + (["--dry-run"] if dry_run_f else []),
                      root)
    finally:
        os.unlink(path)
    return done.returncode, (done.stdout + done.stderr).splitlines()


def _word(text):
    """RETURN: str, 'text' as a list line writes it: quoted where it holds
    a blank."""
    return '"%s"' % text if any(each.isspace() for each in text) else text


def run_list_text(run_list):
    """RETURN: str, a wishlist 'hwut.run --wishlist' reads -- one line per
    run, './<path>/<test> [<choice>]' from the root (S-ax (a))."""
    return "".join("./%s/%s%s\n" % (run.path, run.test,
                                    "" if run.choice is None
                                    else " " + run.choice)
                   for run in run_list)
