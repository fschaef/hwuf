"""SPDX-License: MIT; Project HWURQ; (C) Frank-Rene Schaefer
______________________________________________________________________________

PURPOSE: WHAT THE hwurq FACES SHARE IN WORDS -- a usage block wrapped to
         the page, and '--help' as a manual page (NAME, USAGE,
         DESCRIPTION, EXAMPLE). The same layout as hwut's faces.
______________________________________________________________________________
"""
USAGE_WIDTH = 78
MAN_INDENT  = "    "
EXAMPLE_DB  = {}


def usage_line(prefix, token_tuple, width=USAGE_WIDTH):
    """
    RETURN: str, a wrapped usage block -- 'prefix' ('usage: hwut.run'),
            then the tokens, every continuation line aligned under the
            first token.

    A face states its arguments as a tuple and never places its own
    line breaks, so a keyword added to a shared list ('plan/wish.py':
    USAGE_TOKEN_TUPLE) cannot leave another face's usage line stale.
    """
    indent    = " " * (len(prefix) + 1)
    line_list = []
    line      = prefix
    for token in token_tuple:
        if len(line) + 1 + len(token) > width:
            line_list.append(line)
            line = indent + token
        else:
            line = "%s %s" % (line, token)
    line_list.append(line)
    return "\n".join(line_list)


def man_page(name, text, usage=None, example=None):
    """
    RETURN: str, 'text' as a manual page for the face 'name': the
            sections NAME (the face and its first paragraph), USAGE (the
            'usage:' block found in 'text', or 'usage' where one is
            given), DESCRIPTION (everything else, as the face wrote it)
            and EXAMPLE (the lines of 'example'; the face's entry in
            EXAMPLE_DB where none is given; no section where neither
            stands). Where no
            usage is stated, the synopsis lines the face wrote below its
            first paragraph are it; where there are none, its bare name.
    """
    def usage_split(line_list):
        """RETURN: (usage lines without 'usage: ', the remaining lines)."""
        found, rest, i = [], [], 0
        while i < len(line_list):
            line = line_list[i]
            if not line.startswith("usage: "):
                rest.append(line); i += 1
                continue
            found.append(line[len("usage: "):])
            i += 1
            while i < len(line_list) and line_list[i].startswith(" ") \
                  and line_list[i].strip():
                found.append(line_list[i]); i += 1
        if len(found) > 1:
            #  THE CONTINUATION LINES keep their place under the first.
            cut = min(len(each) - len(each.lstrip()) for each in found[1:])
            cut = min(cut, len("usage: "))
            found = [found[0]] + [each[cut:] for each in found[1:]]
        return found, rest

    def ruleless(line_list):
        """RETURN: the lines without rule lines, blank ends dropped."""
        line_list = [each.rstrip() for each in line_list
                     if not (len(each.strip()) >= 10 and set(each.strip()) <= set("_"))]
        while line_list and not line_list[0]:  line_list.pop(0)
        while line_list and not line_list[-1]: line_list.pop()
        return line_list

    def broken(line):
        """RETURN: list[str], 'line' as it fits the page: whole where
                   it does, else broken before a ' [' with what follows
                   aligned under the line's second word."""
        room = USAGE_WIDTH - len(MAN_INDENT)
        if len(line) <= room: return [line]
        token_list = " ".join(line.split()).replace(" [", "\0[").split("\0")
        indent     = " " * (len(line) - len(line.lstrip())
                            + len(line.split()[0]) + 1)
        result, now = [], token_list[0]
        for token in token_list[1:]:
            if len(now) + 1 + len(token) > room:
                result.append(now); now = indent + token
            else:
                now = "%s %s" % (now, token)
        return result + [now]

    usage_list, body = usage_split(text.split("\n"))
    if usage is not None:
        usage_list, _ = usage_split(usage.split("\n"))
    stated_f = bool(usage_list)
    if not stated_f: usage_list = [name]
    body = ruleless(body)

    #  NAME: the first paragraph, said as '<face> -- <what it is>'.
    cut = body.index("") if "" in body else len(body)
    head, body = [each.strip() for each in body[:cut]], ruleless(body[cut:])
    if head:
        first = head[0]
        if first.startswith("PURPOSE:"): first = first[len("PURPOSE:"):].strip()
        for spelling in ("THE '%s' COMMAND LINE" % name, "'%s'" % name):
            if first.startswith(spelling):
                first = name + first[len(spelling):]
        if not first.startswith(name):
            first = "%s -- %s" % (name, first)
        head[0] = first
    else:
        head = [name]

    #  THE SYNOPSIS THE FACE WROTE BELOW ITS FIRST PARAGRAPH -- lines that
    #  open with the face's name and nothing else: it IS the usage where
    #  none was stated, and a repetition of it where one was.
    cut      = body.index("") if "" in body else len(body)
    synopsis = [each.strip() for each in body[:cut]]
    if synopsis and not stated_f \
       and all(each.startswith(name + " ") or each == name for each in synopsis):
        usage_list, body = synopsis, ruleless(body[cut:])
    elif synopsis and synopsis[0].startswith(name + " ") \
         and all(each.startswith(("hwurq.", "hwut.", "[", "==")) for each in synopsis):
        body = ruleless(body[cut:])

    #  NOTHING PAST THE PAGE'S WIDTH: the first paragraph is filled anew,
    #  a usage line too long is broken before an option's bracket.
    import textwrap
    head = textwrap.wrap(" ".join(head), USAGE_WIDTH - len(MAN_INDENT),
                         break_long_words=False, break_on_hyphens=False)
    usage_list = [part for line in usage_list for part in broken(line)]

    line_list = ["NAME"] + [MAN_INDENT + each for each in head] + [""] \
              + ["USAGE"] + [MAN_INDENT + each for each in usage_list]
    if body:
        line_list.append("")
        if "DESCRIPTION" not in body: line_list.append("DESCRIPTION")
        line_list.extend(body)
    if example is None: example = EXAMPLE_DB.get(name)
    if example:
        line_list.extend(["", "EXAMPLE"])
        line_list.extend((MAN_INDENT + each) if each else ""
                         for each in example.strip("\n").split("\n"))
    return "\n".join(line_list)
