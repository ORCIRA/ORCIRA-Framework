#!/bin/sh
set -eu
cd "$(dirname "$0")"
umask 077
node --test timing.test.mjs ../disclosure/claim.test.mjs ../custody/attachment.test.mjs
python3 -B -m unittest test_panel test_dependency
if [ "$#" = 0 ]; then exit 0; fi
if [ "$#" != 1 ]; then echo 'Supply the absolute path of the historical reliability study.' >&2; exit 2; fi
python3 -B start.py "$1"
python3 -B analyze.py final "$1"
python3 -B misses.py "$1"
python3 -B coverage100.py "$1"
python3 -B analyze.py disputes "$1" 66 67 68 69 70
python3 -B disputes.py "$1"
python3 -B review_status.py "$1"
cd ..
python3 -B -m unittest test_progressive test_gate test_qualification
