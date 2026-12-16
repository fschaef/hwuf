# hwuf

Feature management -- the side-kick to [HWUT](https://github.com/fschaef/hwut)
("ouf", as hwut is "out").

hwuf keeps the feature tree `HWUT_ROOT/FEATURES/` of a project: what the
project promises, one text file per feature, generic features, details,
attributes (`ATTRIBUTES.conf`, `MATRIX.csv`), retired features. From the
tree it writes `HWUT_ROOT/feature_db.csv` -- the ReqIF id of every feature,
kept across moves and renames, never reused -- and joins the tree with the
verdicts of the test runs that link the features.

hwut runs the tests and checks the links against `feature_db.csv`. hwuf
imports no hwut module; it asks hwut through its faces only:

| hwuf needs | hwut's face |
|---|---|
| the links and their verdicts | `hwut.features.report --format json` (`"format": 1`) |
| the file of ids | `hwut.config.show --get features.source` |
| links renamed after a move | `hwut.features.rename --list` |
| a link removed | `hwut.sanitize.unlink_feature` |

hwut's faces are found in `$HWUT_BIN`, else on `PATH`.

## Faces

    hwuf.init       FEATURES/ and its files begun
    hwuf.tree       the tree, a subtree, '--list', '--doc', '--generic'
    hwuf.find       a query over the tree
    hwuf.set        attributes written to MATRIX.csv
    hwuf.rename     a feature moved; feature_db.csv and the links follow
    hwuf.retire     a feature withdrawn into RETIRED_FEATURES/
    hwuf.matrix     the attributes as a table
    hwuf.report     the tree with the verdicts; '--json', '--html', '--ods'
    hwuf.compare    do all ports of a generic feature show the same
    hwuf.proof      the runs that prove one feature
    hwuf.open       a feature's file in the editor
    hwuf.links      the links of the TEST directory here (hwut's table)
    hwuf.sync       feature_db.csv written from the tree ('--force')

    hwuf.sanitize.propose / .apply      what hand edits left behind
    hwuf.sanitize.feature / .rename / .retire / .matrix_forget

Every face takes `--help`. Put `bin/` on `PATH`.

## A move by hand

`feature_db.csv` is written anew whenever the tree changed -- except while
a feature that a test links has vanished from the tree (moved or deleted
by hand). Then its row, and its ReqIF id, wait for
`hwuf.sanitize.propose`, whose `rename` carries the id to the new place.
`hwuf.sync --force` writes the file anyway; the id is then lost.

## Tests

The tests are hwut tests: `hwut.run` in this repository. They need a hwut
2.0 whose `hwut.run` is in `$HWUT_BIN` or on `PATH`.

## Licence

MIT, (C) Frank-Rene Schaefer.
