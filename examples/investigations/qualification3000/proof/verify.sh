#!/bin/sh
set -eu
cd "$(dirname "$0")"
shasum -a 256 -c ./*.sha256
python3 -B public.py
python3 -B derive.py
python3 -B -m unittest test_proof
node sweep.mjs
node --test revision.test.mjs ../../v12/revisions.test.mjs ../../v12/findings.test.mjs
(cd .. && python3 -B -m unittest test_gate test_matched && python3 -B qualification.py data/ledger.json)
