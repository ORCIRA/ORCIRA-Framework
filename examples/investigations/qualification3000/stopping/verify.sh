#!/bin/sh
set -eu
if [ "$#" -ne 5 ]; then
  echo "Supply this run, retrieval, expansion, original intake and reconciliation archives."
  exit 2
fi
cd "$(dirname "$0")"
umask 077
python3 -B -m unittest test_stop test_time_scope
python3 -B cohort.py "$1" "$2" verify
python3 -B resolve_inputs.py "$1" "$4" "$5"
python3 -B lineage_review.py "$1" "$3" "$2" verify
python3 -B trial.py review "$1" 31 32 33 34 35
python3 -B partial.py "$1" verify
python3 -B order.py "$1"
python3 -B audit.py "$1" "$3" "$2"
python3 -B matched.py "$2" "$1"
python3 -B -m unittest test_results
