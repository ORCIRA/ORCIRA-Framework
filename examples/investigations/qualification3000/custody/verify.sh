#!/bin/sh
set -eu
cd "$(dirname "$0")"
umask 077
node --test ../disclosure/claim.test.mjs attachment.test.mjs
python3 -B -m unittest test_panel
if [ "$#" = 0 ]; then exit 0; fi
if [ "$#" != 1 ]; then echo 'Supply the absolute path of the historical custody study.' >&2; exit 2; fi
python3 -B start.py "$1"
python3 -B analyze.py final "$1"
python3 -B misses.py "$1"
python3 -B paths.py "$1"
python3 -B subjects.py "$1" score
python3 -B analyze.py disputes "$1" 61 62 63 64 65
python3 -B disputes.py "$1"
cd ..
python3 -B -m unittest test_progressive test_gate test_qualification
