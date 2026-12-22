"""SPDX-License: MIT; Project HWURQ; (C) Frank-Rene Schaefer
______________________________________________________________________________

PURPOSE: THE LOGIC GRAMMAR of a query's filter -- 'NOT' binds tightest,
         then 'AND', then 'OR'; brackets group. The grammar of hwut's
         label expressions (intend/46 S-am), carried here because hwurq
         imports no module of hwut.

    parse_logic(token_list, atom) -> tuple   ('not', t), ('and', t, t),
                                             ('or', t, t), atom(token)
______________________________________________________________________________
"""


class LabelExprError(Exception):
    """An expression the grammar cannot mean: an unclosed bracket, a
    keyword where a label must stand, a word no label may be."""


def parse_logic(token_list, atom, or_word_tuple=("OR",), noun="a label"):
    """
    RETURN: tuple, 'token_list' as a tree of nested tuples -- ('not', t),
            ('and', t, t), ('or', t, t) and what 'atom(token)' answers for
            each term that is no keyword and no bracket.

    THE LOGIC GRAMMAR (intend/46 S-am): 'NOT' binds tightest,
    then 'AND', then 'OR' (and each word of 'or_word_tuple'); brackets
    group. Raises LabelExprError where the tokens cannot be meant; 'noun'
    names what must stand where a term is missing.
    """
    if not token_list:
        raise LabelExprError("the expression is empty")
    grammar = (atom, tuple(or_word_tuple), noun)
    tree, index = _parse_or(token_list, 0, grammar)
    if index != len(token_list):
        raise LabelExprError("'%s' stands after a complete expression"
                             % token_list[index])
    return tree


def _parse_or(token_list, index, grammar):
    """
    RETURN: [0] tuple, the 'or'-level tree read from 'index' on.
            [1] int, where the reading stopped.
    """
    tree, index = _parse_and(token_list, index, grammar)
    while index < len(token_list) \
          and token_list[index] in grammar[1]:
        right, index = _parse_and(token_list, index + 1, grammar)
        tree = ("or", tree, right)
    return tree, index


def _parse_and(token_list, index, grammar):
    """
    RETURN: [0] tuple, the 'and'-level tree read from 'index' on.
            [1] int, where the reading stopped.
    """
    tree, index = _parse_term(token_list, index, grammar)
    while index < len(token_list) and token_list[index] == "AND":
        right, index = _parse_term(token_list, index + 1, grammar)
        tree = ("and", tree, right)
    return tree, index


def _parse_term(token_list, index, grammar):
    """
    RETURN: [0] tuple, one term read from 'index' on -- a negation, a
            bracketed expression, or what the grammar's atom makes of
            the token.
            [1] int, where the reading stopped.

    Raises LabelExprError where no term stands: the text ended, a
    keyword or a stray bracket holds the place.
    """
    atom, or_word_tuple, noun = grammar
    if index >= len(token_list):
        raise LabelExprError("the expression ends where %s must stand"
                             % noun)
    token = token_list[index]
    if token == "NOT":
        tree, index = _parse_term(token_list, index + 1, grammar)
        return ("not", tree), index
    if token == "(":
        tree, index = _parse_or(token_list, index + 1, grammar)
        if index >= len(token_list) or token_list[index] != ")":
            raise LabelExprError("a '(' stands without its ')'")
        return tree, index + 1
    if token in ("AND", ")") + or_word_tuple:
        raise LabelExprError("'%s' stands where %s must stand"
                             % (token, noun))
    return atom(token), index + 1
