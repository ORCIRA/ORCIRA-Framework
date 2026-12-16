#!/bin/sh
set -eu
umask 077
cd "$(dirname "$0")"
node --test elapsed.test.mjs
python3 -B test_desk.py
python3 -B ../../v16/trial/test_support.py
if [ "$#" = 1 ]; then
  python3 -B grade.py "$1"
  python3 -B evidence_audit.py "$1"
  python3 -B work_detail.py "$1"
  python3 -B disputes.py "$1"
fi
python3 -B test_totals.py
(cd .. && python3 -B -m unittest test_gate test_qualification test_progressive)
