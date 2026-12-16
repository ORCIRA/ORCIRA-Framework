#!/bin/sh
set -eu
cd "$(dirname "$0")"
umask 077
node --test claim.test.mjs
python3 -B -m unittest test_panel
if [ "$#" = 0 ]; then exit 0; fi
if [ "$#" != 1 ]; then echo 'Supply the absolute path of the historical disclosure study.' >&2; exit 2; fi
python3 -B start.py "$1"
python3 -B analyze.py final "$1"
python3 -B misses.py "$1"
python3 -B reading.py "$1"
python3 -B scope_review.py "$1"
python3 -B -c 'import sys,reading;reading.views(reading.Path(sys.argv[1]))' "$1"
python3 -B analyze.py disputes "$1" 56 57 58 59 60
cd ..
python3 -B -m unittest test_progressive test_gate test_qualification
