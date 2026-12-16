#!/bin/sh
set -eu
cd "$(dirname "$0")"
shasum -a 256 -c *.sha256
python3 -B audit14.py
python3 -B -m unittest test14
(cd ../separation && python3 -B -m unittest test_review && python3 -B check_summary.py)
(cd ../observations && shasum -a 256 -c *.sha256 && python3 -B -m unittest test_observations && python3 -B audit.py && node measures.mjs test)
(cd ../origins && python3 -B -m unittest test_policies test_prospective test_outcomes && python3 -B gate12.py ../data/ledger.json)
(cd ../continuity && python3 -B -m unittest test_links test_selection && python3 -B routes11.py)
(cd .. && python3 -B -m unittest test_gate test_matched)
