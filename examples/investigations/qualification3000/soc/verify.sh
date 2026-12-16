#!/bin/sh
set -eu
if [ "$#" -ne 9 ]; then
  echo 'Supply SOC, contextual, opening, stopping, retrieval, expansion, initial field, original seal and reconciliation archives.'
  exit 2
fi
cd "$(dirname "$0")"
umask 077
python3 -B pilot.py prepare "$1" "$2" "$8"
python3 -B pairs.py "$1" "$2" "$8" "$9" verify
python3 -B pilot.py collect "$1"
python3 -B pilot.py review "$1"
python3 -B report.py "$1"
python3 -B checkpoint.py "$7" "$6" "$5" "$4" "$3" "$2" "$1"
python3 -B -m unittest test_counts
