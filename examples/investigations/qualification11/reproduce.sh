#!/bin/sh
set -eu
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1
if [ "$#" -ne 1 ]; then echo 'Supply one fresh output directory' >&2; exit 2; fi
mkdir "$1"
out=$(cd "$1" && pwd)
cd "$(dirname "$0")"
python3 -B test_scorecard.py
sh ../v11/reproduce.sh "$out/replay"
python3 -B scorecard.py "$out/replay" "$out"
python3 -B brief.py "$out"
printf 'Report in %s/SCORECARD.md\n' "$out"
