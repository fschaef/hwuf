# staged/ -- the feature tree as it left hwut

These are the files that spec/47 (the hwuf split) takes out of hwut. They
come unchanged from `fschaef/hwut`, branch
`26y11m14d-error-fixes-for-first-release-of-hwut-2.0`, commit `1eee827`.
Bundle 5 deletes them there. Paths are hwut's, with the leading `hwut/`
dropped.

**This is raw material. It does not run standalone.** The code imports
hwut's modules at about 60 places: exploration, bookkeeper, conf reader,
coverage, `_core`, `_exit`. hwuf may call hwut only through its faces
(intend/47 S-ax). Turning this into the `hwuf.*` package means rewriting
it against:

- `hwut.features.report --json` (`"format": 1`)
- `hwut.report --format=json`
- `hwut.features.rename --list`
- `hwut.run --wishlist`
- `hwut.config.show --get features.source`

| What | Where |
|---|---|
| tree, query, attributes, edit, history, sanitize, view, code, detector, act | `engine/orchestrator/exploration/feature_*.py` |
| the faces (tree, find, set, retire, init, matrix, open, proof, links, compare, report with document, rename of the tree) | `services/lib/features/`, `bin/hwut.features.*` |
| sanitize's tree commands | `services/lib/sanitize/{feature,retire,matrix_forget}.py`, `bin/hwut.sanitize.*` |
| tests and their GOODs | `engine/orchestrator/exploration/TEST/`, `services/TEST/`, `services/lib/features/TEST/` |
| the user guide of the tree | `doc/HOWTO-FEATURES.txt` |
| `PUBLISHED.csv` (goes, o-2; kept here for reference only) | `HWUT_ROOT/FEATURES/` |

`feature_relation.py` stays in hwut as well. It is copied here only
because the moved code reads it.
