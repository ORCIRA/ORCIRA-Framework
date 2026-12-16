#!/bin/sh
set -eu
if [ "$#" -ne 10 ]; then
  echo 'Supply field, expansion, retrieval, stopping, opening, contextual, SOC, current, original seal and reconciliation archives.'
  exit 2
fi
cd "$(dirname "$0")"
umask 077
python3 -B -m unittest test_run
node --test population.test.mjs
python3 -B reproduce.py "$8"
python3 -B origin_review.py "$8" "$6" "$7" "$9" "${10}" verify
python3 -B run.py collect "$8"
python3 -B run.py review "$8"
python3 -B development.py "$9" "$2" "$3" "$4" "$5" "$6" "$7" "$8"
python3 -B record_budget.py "$8"
python3 -B analysis.py "$1" "$2" "$3" "$4" "$5" "$6" "$7" "$8"
python3 -B scope_analysis.py "$8"
python3 -B -m unittest test_totals
cd ..
python3 -B -m unittest test_progressive test_qualification test_gate
