"""SPDX-License: MIT; Project HWURQ; (C) Frank-Rene Schaefer
______________________________________________________________________________

THE REQUIREMENT FACES -- 'hwut.requirements.<verb>' <=> 'services/lib/features/
<verb>.py' (the naming law's dotted clause, as 'hwut.labels.*'): they act on
the requirement tree 'HWUT_ROOT/REQUIREMENTS/' (spec/46). '_common.py' holds what
they share, '_query.py' a query answered for a face, '_document.py' the
requirement document, '_shorthand.py' the shorthand faces.

    init        begins the tree: REQUIREMENTS/, GENERIC_REQUIREMENTS/, RETIRED_REQUIREMENTS/
    tree        prints the tree as written, collapsed or expanded
    find        the requirements a query finds, one id per line
    set         declared values into MATRIX.csv, for every hit of a query
    rename      a requirement moved, and everything that names it
    retire      a requirement moved into RETIRED_REQUIREMENTS/, its rows with it
    report      the tree joined with the runs that prove it

    matrix, open, links, compare, proof
                shorthands: each one call of 'report' or 'find'

The engine reads ('feature_tree', 'feature_attribute', 'feature_view'),
asks ('feature_query'), judges ('feature_detector') and writes
('feature_act', 'feature_edit'); a face only asks and prints. A requirement is
created and edited as a file (S-z).
______________________________________________________________________________
"""
