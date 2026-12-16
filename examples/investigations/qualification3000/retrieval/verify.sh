#!/bin/sh
set -eu
if [ "$#" -ne 2 ]; then
    echo "Supply the retrieval and earlier expansion folders"
    exit 2
fi
cd "$(dirname "$0")"
umask 077
python3 -B -m unittest test_trial
python3 -B cohort.py "$1" "$2" verify
python3 -B lineage_review.py "$1" "$2" verify
python3 -B trial.py review "$1" 26 27 28 29 30
python3 -B stage.py "$1" "$2"
python3 -B diagnostic.py "$1"
python3 -B followup.py "$1"
python3 -B -m unittest test_results
