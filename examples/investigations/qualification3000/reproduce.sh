#!/bin/sh
set -eu
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
if [ "$#" -ne 1 ]; then echo 'Supply one fresh output directory' >&2; exit 2; fi
mkdir "$1"
out=$(cd "$1" && pwd)
cd "$(dirname "$0")"
python3 -B test_qualification.py
node paths.mjs "$out"
python3 -B cohort.py "$out/ledger.json"
python3 -B calibration.py "$out"
python3 -B review.py "$out"
printf 'Report in %s/REPORT.md\n' "$out"
