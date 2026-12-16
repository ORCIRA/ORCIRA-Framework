#!/bin/sh
set -eu
if [ "$#" -ne 7 ]; then
  echo 'Supply the contextual, opening, stopping, retrieval, expansion, intake and reconciliation archives.'
  exit 2
fi
cd "$(dirname "$0")"
umask 077
python3 -B -m unittest test_context
python3 -B cohort.py "$1" "$2" verify
python3 -B resolve_inputs.py "$1" "$6" "$7"
python3 -B lineage_review.py "$1" "$5" "$4" "$3" "$2" verify
python3 -B trial.py review "$1" 41 42 43 44
python3 -B results.py "$1" "$5" "$4" "$3" "$2"
python3 -B -m unittest test_totals
python3 -B targeting.py "$1" verify
