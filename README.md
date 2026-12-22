# hwurq

Requirement management -- the side-kick to [HWUT](https://github.com/fschaef/hwut)
("ürk" in French, "herk" in English, "hörk" in German).

hwurq keeps the requirement tree `HWUT_ROOT/REQUIREMENTS/` of a project:
what the project promises, one text file per requirement, generic
requirements, details, attributes (`ATTRIBUTES.conf`, `MATRIX.csv`), retired
requirements. From the tree it writes `HWUT_ROOT/requirement_db.csv` -- the
ReqIF id of every requirement, kept across moves and renames, never reused
-- and joins the tree with the verdicts of the test runs that link the
requirements.

hwut runs the tests and checks the links against `requirement_db.csv`. hwurq
imports no hwut module; it asks hwut through its faces only:

| hwurq needs | hwut's face |
|---|---|
| the links and their verdicts | `hwut.requirements.report --format json` (`"format": 2`) |
| the file of ids | `hwut.config.show --get requirements.source` |
| links renamed after a move | `hwut.requirements.rename --list` |
| a link removed | `hwut.sanitize.unlink_requirement` |

hwut's faces are found in `$HWUT_BIN`, else on `PATH`.

## Faces

    hwurq.init       REQUIREMENTS/ and its files begun
    hwurq.tree       the tree, a subtree, '--list', '--doc', '--generic'
    hwurq.find       a query over the tree
    hwurq.set        attributes written to MATRIX.csv
    hwurq.rename     a requirement moved; requirement_db.csv and the links follow
    hwurq.retire     a requirement withdrawn into RETIRED_REQUIREMENTS/
    hwurq.matrix     the attributes as a table
    hwurq.report     the tree with the verdicts; '--json', '--html', '--ods'
    hwurq.compare    do all ports of a generic requirement show the same
    hwurq.proof      the runs that prove one requirement
    hwurq.open       a requirement's file in the editor
    hwurq.links      the links of the TEST directory here (hwut's table)
    hwurq.sync       requirement_db.csv written from the tree ('--force')

    hwurq.sanitize.propose / .apply      what hand edits left behind
    hwurq.sanitize.requirement / .rename / .retire / .matrix_forget

Every face takes `--help`. Put `bin/` on `PATH`.

## A move by hand

`requirement_db.csv` is written anew whenever the tree changed -- except while
a requirement that a test links has vanished from the tree (moved or deleted
by hand). Then its row, and its ReqIF id, wait for
`hwurq.sanitize.propose`, whose `rename` carries the id to the new place.
`hwurq.sync --force` writes the file anyway; the id is then lost.

## The names of before

hwurq was `hwuf`, and a requirement a `feature`. The old names -- `FEATURES/`,
`feature_db.csv`, `--feature-to-test`, a proposal's `feature` -- are refused,
each naming its successor.

## Tests

The tests are hwut tests: `hwut.run` in this repository. They need a hwut
2.0 whose `hwut.run` is in `$HWUT_BIN` or on `PATH`.

## Licence

MIT, (C) Frank-Rene Schaefer.
