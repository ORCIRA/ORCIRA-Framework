#!/bin/sh
# From the extracted study run sh framework/examples/investigations/v10/reproduce.sh ../rechecked replay-input
set -eu
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1
if [ "$#" -ne 2 ]; then echo 'Expected a new output folder and the draft.9 replay-input folder' >&2; exit 2; fi
src=$(cd "$2" && pwd)
mkdir "$1"
out=$(cd "$1" && pwd)
cd "$(dirname "$0")"
python3 -B author.py --check
node --test ./*.test.mjs
python3 -B trial/score.py "$out/trial"
python3 -B trial/long/study.py "$out/long"
python3 -B trial/long/paired.py "$out/long"
python3 -B trial/open/study.py "$out/open"
python3 -B historical.py "$out"
node replay.mjs "$src" "$out/replay.json"
python3 -B review.py "$out"
node challenge.mjs --out="$out/checks"
node sweep.mjs "$out/sweep" --exchange
