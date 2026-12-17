"""Throwaway probe: import every hwut module outside TEST/, name what fails."""
import collections, importlib, os, sys

def main(root):
    """RETURN: int, 0 always; prints one 'IMPORT' line per failing module
    and a tally of the failures' first lines."""
    tally, total = collections.Counter(), 0
    for base, dir_list, file_list in os.walk(os.path.join(root, "hwut")):
        dir_list[:] = sorted(d for d in dir_list if d not in ("TEST", "__pycache__", "doc", "adm")
                             and not d.startswith("."))
        for name in sorted(file_list):
            if not name.endswith(".py"): continue
            rel = os.path.relpath(os.path.join(base, name), root)[:-3]
            module = rel.replace(os.sep, ".")
            if module.endswith(".__init__"): module = module[:-9]
            if any(not part.isidentifier() for part in module.split(".")): continue
            total += 1
            try:
                importlib.import_module(module)
            except BaseException as error:
                kind = "%s: %s" % (type(error).__name__, str(error).splitlines()[0][:90] if str(error) else "")
                tally[kind] += 1
                print("IMPORT %-70s %s" % (module, kind))
    print("IMPORT-TOTAL modules=%d failed=%d" % (total, sum(tally.values())))
    for kind, n in tally.most_common():
        print("IMPORT-KIND %4d  %s" % (n, kind))
    return 0

if __name__ == "__main__":
    sys.stdout.reconfigure(errors="replace")
    sys.exit(main(sys.argv[1]))
