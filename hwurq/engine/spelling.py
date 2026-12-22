"""SPDX-License: MIT; Project HWURQ; (C) Frank-Rene Schaefer
______________________________________________________________________________

PURPOSE: THE OLD SPELLINGS, EACH REFUSED ONCE, NAMING ITS SUCCESSOR (hwut's
         intend/64 T-2). hwurq was 'hwuf', and a requirement a 'feature':
         what a user wrote then is refused where it is read -- no alias, no
         grace period. The one place of the old words.

    refusal_text(old)        the words of the refusal
    old_name_tuple(record)   the old names standing in a 'HWUT_ROOT/'
______________________________________________________________________________
"""
import os

RULING = "intend/64"

#  WHAT WAS SPELT HOW, AND HOW IT IS SPELT NOW.
OLD_SPELLING_DB = {
    #  the directories and the file in 'HWUT_ROOT/'
    "FEATURES/":                      "REQUIREMENTS/",
    "FEATURES/GENERIC_FEATURES/":     "REQUIREMENTS/GENERIC_REQUIREMENTS/",
    "REQUIREMENTS/GENERIC_FEATURES/": "REQUIREMENTS/GENERIC_REQUIREMENTS/",
    "RETIRED_FEATURES/":              "RETIRED_REQUIREMENTS/",
    "feature_db.csv":                 "requirement_db.csv",
    #  the options of 'hwurq.report'
    "--feature-to-test":              "--requirement-to-test",
    "--test-to-feature":              "--test-to-requirement",
    #  the commands of a proposal
    "feature":                        "requirement",
    "unlink_feature":                 "unlink_requirement",
}


def refusal_text(old):
    """RETURN: str, "'<old>' is '<its successor>' now (intend/64)"."""
    return "'%s' is '%s' now (%s)" % (old, OLD_SPELLING_DB[old], RULING)


def old_name_tuple(record_directory):
    """RETURN: tuple of str, every old name of OLD_SPELLING_DB that stands
    as a file or directory in 'record_directory' ('HWUT_ROOT/'); empty
    where none does."""
    return tuple(old for old in OLD_SPELLING_DB
                 if (old.endswith("/")
                     and os.path.isdir(os.path.join(record_directory, old)))
                 or (old.endswith(".csv")
                     and os.path.isfile(os.path.join(record_directory, old))))
