"""Throwaway probe: why each failing case of a census failed, grouped.

    python failures.py <census output> <hwut directory>

Reads the census for its '[FAIL]' cases (directory, test, choice, word),
then looks at each case's OUT/ beside its GOOD/: the first differing line
of each subject, and the first line of its stderr ('.err'). Cases are
grouped by that line with digits, temp paths and separators made alike,
and the groups are printed largest first, with examples.
"""
import collections
import os
import re
import sys

_FAIL_RE = re.compile(r"^(?:START|END|SKIP|     )\s+(\S+)(?:\s+(\S+))?\s.*?(\S+)?\s*\[FAIL\]")


def failing_case_list(census_path):
    """RETURN: list[(directory, test, choice, word)], every '[FAIL]' case
    of the census output, in its order; 'choice' None where the line
    names none, 'word' the word before '[FAIL]' or ''."""
    answer, directory, test = [], None, None
    with open(census_path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if line.startswith("DIR "):
                directory, test = line.split()[1], None
                continue
            if directory is None or not line[:6].strip() in ("START", "END", "SKIP", ""):
                continue
            body = line[6:].split("||")[0].rstrip()
            if not body or " . . ." in body: continue
            token_list = body.split()
            if not token_list: continue
            if token_list[0] != ":": test = token_list[0]
            if not body.endswith("[FAIL]"): continue
            rest = token_list[1:-1]
            choice = rest[0] if rest and not rest[0].startswith(".") else None
            word = rest[-1] if rest and not rest[-1].startswith(".") \
                   and rest[-1] != choice else ""
            answer.append((directory, test, choice, word))
    return answer


def alike(text):
    """RETURN: str, 'text' with what differs between runs made alike."""
    text = text.replace("\\\\", "/").replace("\\", "/")
    text = re.sub(r"[A-Za-z]:/[^ '\"]*?/(Temp|_temp|tmp)/[^ '\"]*", "<tmp>", text)
    text = re.sub(r"/tmp/[^ '\"]*", "<tmp>", text)
    text = re.sub(r"[0-9a-f]{12,40}", "<hash>", text)
    text = re.sub(r"\d+", "N", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:150]


def first_difference(good_path, out_path):
    """RETURN: (str, str), the first line where GOOD and OUT differ --
    '<end>' where one has ended; ('<CR>', ...) where they differ only in
    line ends; None where they are equal byte for byte."""
    with open(good_path, "rb") as fh: good = fh.read()
    with open(out_path, "rb") as fh: out = fh.read()
    if good == out: return None
    if good.replace(b"\r\n", b"\n") == out.replace(b"\r\n", b"\n"):
        return ("<CR LF differs only>", "")
    if good.replace(b"\r\n", b"\n") == out.replace(b"\r\n", b"\n") \
                                         .replace(b"\\", b"/"):
        return ("<separator differs only>", "")
    #  The compare takes CR LF for LF (measured on Linux, 0eb27e78):
    #  a CR LF is no difference, so the first line that differs is
    #  read with line ends made alike.
    good = good.replace(b"\r\n", b"\n")
    out  = out.replace(b"\r\n", b"\n")
    g = good.decode("utf-8", "replace").split("\n")
    o = out.decode("utf-8", "replace").split("\n")
    for i in range(max(len(g), len(o))):
        a = g[i] if i < len(g) else "<end>"
        b = o[i] if i < len(o) else "<end>"
        if a != b: return (a, b)
    return ("?", "?")


def main(census_path, hwut_directory):
    case_list = failing_case_list(census_path)
    group_db = collections.defaultdict(list)
    word_db  = collections.Counter(word or "(diff)" for *_, word in case_list)
    for directory, test, choice, word in case_list:
        stem = test if choice is None else "%s--%s" % (test, choice)
        where = os.path.join(hwut_directory, directory)
        out_d = os.path.join(where, "OUT")
        good_d = os.path.join(where, "GOOD")
        name = "%s/%s" % (directory, stem)
        found_f = False
        err = os.path.join(out_d, stem + ".err")
        if os.path.isfile(err):
            with open(err, encoding="utf-8", errors="replace") as fh:
                line_list = [l.strip() for l in fh if l.strip()]
            if line_list:
                found_f = True
                key = ("stderr", alike(line_list[-1].split(":")[0]
                                       if "Error" in line_list[-1].split(":")[0]
                                       else line_list[-1]), "")
                group_db[key].append((name, line_list[-3:]))
        if os.path.isdir(out_d):
            for f in sorted(os.listdir(out_d)):
                if not (f == stem + ".txt" or f.startswith(stem + ".")) \
                   or f.endswith(".err"):
                    continue
                g = os.path.join(good_d, f)
                if not os.path.isfile(g):
                    found_f = True
                    group_db[("no GOOD", f.split(".")[-1], "")].append((name, []))
                    continue
                d = first_difference(g, os.path.join(out_d, f))
                if d is None: continue
                found_f = True
                key = ("diff", alike(d[0]), alike(d[1]))
                group_db[key].append((name, ["GOOD: " + d[0][:200],
                                             "OUT:  " + d[1][:200]]))
        if not found_f:
            group_db[("nothing found", word, "")].append((name, []))
    print("FAILURES cases=%d groups=%d" % (len(case_list), len(group_db)))
    for word, n in word_db.most_common():
        print("FAILURES word %-14s %d" % (word, n))
    for key, member_list in sorted(group_db.items(), key=lambda kv: -len(kv[1]))[:60]:
        print("GROUP %4d  %s | %s | %s" % (len(member_list), key[0], key[1], key[2]))
        for name, said in member_list[:3]:
            print("      e.g. %s" % name)
            for line in said: print("           %s" % line[:220])
    dir_db = collections.Counter(d for d, *_ in case_list)
    for d, n in dir_db.most_common(40):
        print("DIRFAIL %4d  %s" % (n, d))


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="replace")
    main(sys.argv[1], sys.argv[2])
