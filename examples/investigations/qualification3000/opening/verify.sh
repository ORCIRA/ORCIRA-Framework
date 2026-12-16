#!/bin/sh
set -eu
if [ "$#" -ne 7 ]; then
    echo 'Supply opening, stopping, retrieval, expansion, original intake, reconciliation and first field archives.'
    exit 2
fi
cd "$(dirname "$0")"
umask 077
python3 -B -m unittest test_opening
python3 -B cohort.py "$1" "$2" verify
python3 -B resolve_inputs.py "$1" "$5" "$6"
python3 -B lineage_review.py "$1" "$4" "$3" "$2" verify
python3 -B trial.py review "$1" 36 37 38 39 40
python3 -B results.py "$1" "$4" "$3" "$2"
python3 -B cumulative.py "$7" "$4" "$3" "$2" "$1"
python3 -B relevance.py "$1" verify
python3 -B gaps.py "$1" verify
python3 -B -m unittest test_totals
