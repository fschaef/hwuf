#! /bin/sh
# SPDX-License: MIT; Project HWUF; (C) Frank-Rene Schaefer
# The launcher of hwuf.sanitize.feature: 'hwuf/faces/sanitize/feature.py' run as a module,
# from wherever it is called, by PATH or by path.
HERE=$(dirname "$(readlink -f "$0")")
PYTHONPATH="$HERE/..${PYTHONPATH:+:$PYTHONPATH}" \
    exec python3 -m hwuf._exit hwuf.faces.sanitize.feature "$@"
