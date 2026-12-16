#!/bin/sh
set -eu
cd "$(dirname "$0")"
shasum -a 256 -c *.sha256
python3 -B audit15.py
python3 -B -m unittest test_pairs15 test_intake15 test_gate15
python3 -B gate15.py ../data/ledger.json
sh ../families/verify.sh
