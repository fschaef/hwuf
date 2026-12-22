"""SPDX-License: MIT; Project HWURQ; (C) Frank-Rene Schaefer
______________________________________________________________________________

PURPOSE: THE EXIT STATUS -- the same codes hwut's faces return (hwut E-1),
         so a script reads hwurq as it reads hwut.

    OK        nothing refused, nothing failed
    FAULT     a fault was met; the face still printed what stands
    REFUSED   the command line cannot be read, or what it asks cannot be
              done -- said by name, with the remedy
    EMPTY     the command line asks for nothing
    SIGPIPE, SIGINT, SIGTERM   128 + the signal: an ending, not a crash

'guarded()' wraps a face's 'main': a terminal signal leaves ONE line on
stderr, '<face> ended forcefully.', and the shell's code.
______________________________________________________________________________
"""
from enum import IntEnum


class E_ExitCode(IntEnum):
    OK      = 0
    FAULT   = 1
    REFUSED = 2
    EMPTY   = 3
    SIGPIPE = 141
    SIGINT  = 130
    SIGTERM = 143


def guarded(name, main_f, *argument_tuple, **argument_db):
    """
    RETURN: int, what 'main_f' returns -- or SIGINT, SIGTERM, SIGPIPE
            where a terminal signal or a hung-up reader stopped it, one
            line '<name> ended forcefully.' on stderr for a signal.
    """
    import os
    import signal
    import sys
    ending = {"code": E_ExitCode.SIGINT}

    def stop(signal_n, frame):
        """RETURN: never. SIGTERM becomes the ending Ctrl-C is."""
        ending["code"] = 128 + signal_n
        raise KeyboardInterrupt

    previous = None
    try:
        previous = signal.signal(signal.SIGTERM, stop)
    except (ValueError, OSError, AttributeError):
        pass
    try:
        return main_f(*argument_tuple, **argument_db)
    except KeyboardInterrupt:
        sys.stderr.write("%s ended forcefully.\n" % name)
        sys.unraisablehook = lambda unraisable: None
        return ending["code"]
    except BrokenPipeError:
        try:
            os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        except OSError:
            pass
        return E_ExitCode.SIGPIPE
    finally:
        if previous is not None:
            try:                signal.signal(signal.SIGTERM, previous)
            except ValueError:  pass


def launched(module_name):
    """RETURN: never; runs 'module_name''s 'main' under 'guarded' and
    exits with its status -- what every 'bin/hwurq.<face>' does."""
    import importlib
    import sys
    module = importlib.import_module(module_name)
    face   = module_name.replace("hwurq.faces.", "hwurq.")
    sys.exit(int(guarded(face, module.main, sys.argv[1:]) or 0))


def console():
    """RETURN: never; runs the face named by the program's own name,
    'hwurq.<face>' -> module 'hwurq.faces.<face>' -- what pip's console
    scripts of an installed hwurq call (pyproject.toml)."""
    import os
    import sys
    name = os.path.basename(sys.argv[0])
    launched("hwurq.faces." + name[len("hwurq."):])


if __name__ == "__main__":
    import sys
    launched(sys.argv.pop(1))
