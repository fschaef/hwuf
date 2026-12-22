"""SPDX-License: MIT; Project HWURQ; (C) Frank-Rene Schaefer
______________________________________________________________________________

hwurq -- "hello worldler's universal requirements", said 'ürk' in French,
'herk' in English, 'hörk' in German.
The requirement management side-kick of hwut: the requirement tree
'HWUT_ROOT/REQUIREMENTS/', its queries, attributes and document, and the file
hwut reads, 'HWUT_ROOT/requirement_db.csv' (spec/47).

    engine/   reading and editing the tree; 'bridge' -- hwut through its
              faces only, never its modules (intend/47 S-ax)
    faces/    'hwurq.<face>' <=> 'faces/<face>.py';
              'hwurq.sanitize.<command>' <=> 'faces/sanitize/<command>.py'
______________________________________________________________________________
"""
__version__ = "0.0.1a2"
